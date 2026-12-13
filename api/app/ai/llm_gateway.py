"""LLM gateway: ücretsiz açık modellere sağlayıcıdan bağımsız erişim (P04-T01, 04 §2).

Kullanım:

    from app.ai.llm_gateway import complete_json

    result = complete_json(messages, MySchema, task_kind="schreiben")
    result.data       # şemaya uyan dict
    result.provider   # "groq", "openrouter", ...
    result.model
    result.cached     # önbellekten mi geldi

Davranış:
- Sağlayıcılar `LLM_PROVIDER_CHAIN` sırasıyla denenir; anahtarı olmayan atlanır.
- Tümü OpenAI uyumlu `/chat/completions` uç noktası (httpx, 45 sn zaman aşımı).
- 429, 5xx, zaman aşımı ve ağ hatasında üstel bekleme (`LLM_MAX_RETRIES` kez), sonra sıradaki
  sağlayıcı. Diğer 4xx (ör. 401 yanlış anahtar) → hemen sıradaki sağlayıcı.
- Sağlayıcı başına eşzamanlılık sınırı (models.yaml `concurrency`, varsayılan 2).
- Yanıt JSON olarak ayrıştırılır ve Pydantic şemasıyla doğrulanır. Geçersizse aynı sağlayıcıya
  bir kez "JSON'u düzelt" isteği gönderilir; yine geçersizse sıradaki sağlayıcı.
- Önbellek (`ai_cache`): aynı girdi + aynı model için API çağrılmaz. `DEMO_MODE=true` ise
  modelden bağımsız olarak bu girdiye ait herhangi bir yanıt kullanılır.
- Toplam süre bütçesi `LLM_DEADLINE_SECONDS` (varsayılan 60, P04-T09): bütçe dolunca yeni deneme
  ya da sıradaki sağlayıcı başlatılmaz; her isteğin zaman aşımı kalan süreyle sınırlanır (en az
  `MIN_REQUEST_SECONDS`). Böylece takılan bir sağlayıcı öğrenciyi dakikalarca bekletmez.
- Hepsi başarısız olursa `LLMUnavailableError` (kod `LLM_UNAVAILABLE`).
- Log: tek satır `anahtar=değer` (`event`, `task`, `provider`, `model`, `latency_ms`, `tokens`,
  `cache`, `reason`). Mesaj içeriği (öğrenci metni) LOGLANMAZ.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx
import yaml
from pydantic import BaseModel, ValidationError

from app.ai.cache import DbCache, LLMCache
from app.core.config import Settings, get_settings

log = logging.getLogger("app.ai.llm_gateway")

DEFAULT_MODEL_MAP = Path(__file__).with_name("models.yaml")
RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}
MAX_RETRY_AFTER_SECONDS = 10.0
# Bütçe azalsa da bir isteğe en az bu kadar süre tanınır (çok kısa zaman aşımı boşa istektir).
MIN_REQUEST_SECONDS = 10.0

Message = dict[str, str]


class LLMUnavailableError(Exception):
    """Zincirdeki hiçbir sağlayıcı geçerli bir yanıt veremedi."""

    code = "LLM_UNAVAILABLE"

    def __init__(self, message: str, failures: list[str] | None = None) -> None:
        super().__init__(message)
        self.failures = failures or []


class _ProviderError(Exception):
    def __init__(self, reason: str, *, retryable: bool, retry_after: float | None = None):
        super().__init__(reason)
        self.reason = reason
        self.retryable = retryable
        self.retry_after = retry_after


class _InvalidOutputError(Exception):
    pass


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    base_url: str
    api_key: str
    model: str
    json_mode: bool = True
    concurrency: int = 2
    models_by_task: dict[str, str] = field(default_factory=dict)
    # Boşsa gönderilmez. Cloudflare'in varsayılanı (~256) uzun değerlendirmeyi yarıda keser.
    max_tokens: int | None = None

    def model_for(self, task_kind: str) -> str:
        return self.models_by_task.get(task_kind, self.model)


@dataclass(frozen=True)
class LLMResult:
    data: dict[str, Any]
    provider: str
    model: str
    latency_ms: int
    cached: bool = False
    usage: dict[str, Any] | None = None


# ---------------------------------------------------------------------------
# Yapılandırma
# ---------------------------------------------------------------------------


def load_model_map(path: str | Path | None = None) -> dict[str, Any]:
    p = Path(path) if path else DEFAULT_MODEL_MAP
    with p.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_providers(settings: Settings | None = None) -> list[ProviderConfig]:
    """`LLM_PROVIDER_CHAIN` sırasıyla kullanılabilir sağlayıcıları döndürür.

    Anahtarı veya adresi eksik sağlayıcı atlanır (uyarı loglanır).
    """
    settings = settings or get_settings()
    providers_cfg = load_model_map(settings.llm_model_map_file or None).get("providers", {})
    result: list[ProviderConfig] = []
    for raw_name in settings.llm_provider_chain.split(","):
        name = raw_name.strip()
        if not name:
            continue
        cfg = providers_cfg.get(name)
        if cfg is None:
            log.warning("LLM-Anbieter %s steht nicht in models.yaml, wird übersprungen.", name)
            continue
        base_url = cfg.get("base_url") or ""
        if cfg.get("base_url_setting"):
            base_url = getattr(settings, cfg["base_url_setting"], "") or ""
        if "{account_id}" in base_url:
            account_id = settings.cloudflare_account_id
            base_url = base_url.replace("{account_id}", account_id) if account_id else ""
        api_key = ""
        if cfg.get("api_key_setting"):
            api_key = getattr(settings, cfg["api_key_setting"], "") or ""
            if not api_key:
                log.info("LLM-Anbieter %s: kein API-Schlüssel, wird übersprungen.", name)
                continue
        if not base_url:
            log.info("LLM-Anbieter %s: keine Basis-URL, wird übersprungen.", name)
            continue
        result.append(
            ProviderConfig(
                name=name,
                base_url=base_url.rstrip("/"),
                api_key=api_key,
                model=cfg["model"],
                json_mode=bool(cfg.get("json_mode", True)),
                concurrency=int(cfg.get("concurrency", 2)),
                models_by_task=dict(cfg.get("models_by_task") or {}),
                max_tokens=int(cfg["max_tokens"]) if cfg.get("max_tokens") else None,
            )
        )
    return result


# ---------------------------------------------------------------------------
# Yardımcılar
# ---------------------------------------------------------------------------


def _error_body(raw: bytes) -> dict[str, Any]:
    """OpenAI uyumlu hata gövdesinden `error` nesnesi (yoksa boş)."""
    try:
        err = json.loads(raw).get("error")
    except (ValueError, AttributeError):
        return {}
    return err if isinstance(err, dict) else {}


def _logsafe(text: str) -> str:
    """`anahtar=değer` loglarında boşluksuz tek değer: "http 429" → "http_429"."""
    return re.sub(r"\s+", "_", text.strip())[:120] or "-"


_FENCE_RE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL)
_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)


def extract_json(text: str) -> dict[str, Any]:
    """Model çıktısından JSON nesnesini çıkarır (kod bloğu ve <think> etiketleri temizlenir)."""
    cleaned = _THINK_RE.sub("", text or "").strip()
    m = _FENCE_RE.match(cleaned)
    if m:
        cleaned = m.group(1).strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start == -1 or end <= start:
            raise _InvalidOutputError("Antwort enthält kein JSON-Objekt.") from None
        try:
            data = json.loads(cleaned[start : end + 1])
        except json.JSONDecodeError as exc:
            raise _InvalidOutputError(f"Ungültiges JSON: {exc.msg}") from None
    if not isinstance(data, dict):
        raise _InvalidOutputError("JSON-Wurzel ist kein Objekt.")
    return data


def _validate(text: str, schema: type[BaseModel]) -> dict[str, Any]:
    data = extract_json(text)
    try:
        return schema.model_validate(data).model_dump(mode="json")
    except ValidationError as exc:
        errors = "; ".join(
            f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors()[:10]
        )
        raise _InvalidOutputError(f"Schema verletzt: {errors}") from None


def _schema_instruction(schema: type[BaseModel]) -> Message:
    return {
        "role": "system",
        "content": (
            "Antworte ausschließlich mit einem einzigen JSON-Objekt, ohne Erklärtext und "
            "ohne Markdown. Das JSON muss diesem JSON-Schema entsprechen:\n"
            + json.dumps(schema.model_json_schema(), ensure_ascii=False)
        ),
    }


def _hash(*parts: Any) -> str:
    raw = json.dumps(parts, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def input_hash(messages: list[Message], schema: type[BaseModel], task_kind: str) -> str:
    return _hash("v1", task_kind, messages, schema.model_json_schema())


def cache_key(inp_hash: str, provider: str, model: str) -> str:
    return _hash(inp_hash, provider, model)


# ---------------------------------------------------------------------------
# Gateway
# ---------------------------------------------------------------------------


class LLMGateway:
    def __init__(
        self,
        providers: list[ProviderConfig],
        *,
        settings: Settings | None = None,
        cache: LLMCache | None = None,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.settings = settings or get_settings()
        self.providers = providers
        self.cache = cache
        self._sleep = sleep
        self._clock = clock
        self._client = httpx.Client(timeout=self.settings.llm_timeout_seconds, transport=transport)
        self._semaphores = {
            p.name: threading.BoundedSemaphore(max(1, p.concurrency)) for p in providers
        }

    def close(self) -> None:
        self._client.close()

    # --- Önbellek ---------------------------------------------------------

    def _cache_lookup(self, inp_hash: str, task_kind: str) -> LLMResult | None:
        if self.cache is None:
            return None
        for p in self.providers:
            model = p.model_for(task_kind)
            entry = self.cache.get(cache_key(inp_hash, p.name, model))
            if entry is not None:
                return LLMResult(entry.response, entry.provider, entry.model, 0, cached=True)
        if self.settings.demo_mode:
            entry = self.cache.get_by_input(inp_hash)
            if entry is not None:
                return LLMResult(entry.response, entry.provider, entry.model, 0, cached=True)
        return None

    # --- HTTP ---------------------------------------------------------------

    def _post(
        self, p: ProviderConfig, model: str, messages: list[Message], timeout: float
    ) -> tuple[str, dict]:
        body: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": self.settings.llm_temperature,
        }
        if p.json_mode:
            body["response_format"] = {"type": "json_object"}
        if p.max_tokens:
            body["max_tokens"] = p.max_tokens
        headers = {"Content-Type": "application/json"}
        if p.api_key:
            headers["Authorization"] = f"Bearer {p.api_key}"
        if p.name == "openrouter":
            headers["X-Title"] = "Fluencify"
        try:
            with (
                self._semaphores[p.name],
                self._client.stream(
                    "POST",
                    f"{p.base_url}/chat/completions",
                    json=body,
                    headers=headers,
                    timeout=timeout,
                ) as resp,
            ):
                # httpx'in zaman aşımı "son veri parçasından beri" ölçer. OpenRouter yanıt
                # hazırlanırken boşluk göndererek bağlantıyı canlı tutar; bu yüzden toplam süreyi
                # parça parça biz denetliyoruz (P04-T09 ölçümü: 115 sn'lik yanıtlar görüldü).
                started = self._clock()
                chunks: list[bytes] = []
                for chunk in resp.iter_bytes():
                    chunks.append(chunk)
                    if self._clock() - started > timeout:
                        raise _ProviderError("timeout (gesamt)", retryable=True)
                raw = b"".join(chunks)
        except httpx.TimeoutException:
            raise _ProviderError("timeout", retryable=True) from None
        except httpx.HTTPError as exc:
            raise _ProviderError(f"network: {type(exc).__name__}", retryable=True) from None

        if resp.status_code != 200:
            error = _error_body(raw)
            if resp.status_code == 400 and error.get("code") == "json_validate_failed":
                # Groq JSON modunda geçersiz çıktıyı 400 ile reddeder ama metni geri verir:
                # normal yanıt gibi doğrulamaya (ve gerekirse "JSON'u düzelt" adımına) gider.
                failed = error.get("failed_generation")
                if isinstance(failed, str) and failed.strip():
                    return failed, {}
            retry_after = None
            if resp.status_code == 429:
                try:
                    retry_after = float(resp.headers.get("retry-after", ""))
                except ValueError:
                    retry_after = None
            code = error.get("code") or error.get("type")
            raise _ProviderError(
                f"http {resp.status_code}" + (f" {code}" if isinstance(code, str) else ""),
                retryable=resp.status_code in RETRYABLE_STATUS,
                retry_after=retry_after,
            )
        try:
            payload = json.loads(raw)
            content = payload["choices"][0]["message"]["content"] or ""
        except (ValueError, KeyError, IndexError, TypeError):
            raise _ProviderError("unerwartetes Antwortformat", retryable=False) from None
        return content, payload.get("usage") or {}

    def _remaining(self, deadline: float) -> float:
        return deadline - self._clock()

    def _request_timeout(self, deadline: float) -> float:
        return min(
            self.settings.llm_timeout_seconds, max(self._remaining(deadline), MIN_REQUEST_SECONDS)
        )

    def _post_with_retry(
        self, p: ProviderConfig, model: str, messages: list[Message], deadline: float
    ) -> tuple[str, dict]:
        attempt = 0
        while True:
            try:
                return self._post(p, model, messages, self._request_timeout(deadline))
            except _ProviderError as exc:
                if not exc.retryable or attempt >= self.settings.llm_max_retries:
                    raise
                delay = self.settings.llm_backoff_seconds * (2**attempt)
                if exc.retry_after is not None:
                    delay = max(delay, min(exc.retry_after, MAX_RETRY_AFTER_SECONDS))
                if self._remaining(deadline) - delay < MIN_REQUEST_SECONDS:
                    # Beklemeden sonra anlamlı bir istek için süre kalmıyor: sıradaki sağlayıcı.
                    raise
                log.info(
                    "LLM event=retry provider=%s model=%s reason=%s delay_s=%.1f",
                    p.name,
                    model,
                    _logsafe(exc.reason),
                    delay,
                )
                self._sleep(delay)
                attempt += 1

    # --- Ana fonksiyon --------------------------------------------------------

    def complete_json(
        self, messages: list[Message], schema: type[BaseModel], task_kind: str
    ) -> LLMResult:
        inp_hash = input_hash(messages, schema, task_kind)
        cached = self._cache_lookup(inp_hash, task_kind)
        if cached is not None:
            log.info(
                "LLM event=done task=%s provider=%s model=%s latency_ms=0 cache=hit",
                task_kind,
                cached.provider,
                cached.model,
            )
            return cached

        full_messages = [*messages, _schema_instruction(schema)]
        failures: list[str] = []
        begin = self._clock()
        deadline = begin + self.settings.llm_deadline_seconds
        for p in self.providers:
            model = p.model_for(task_kind)
            if failures and self._remaining(deadline) < MIN_REQUEST_SECONDS:
                failures.append(f"{p.name}/{model}: übersprungen (Zeitbudget aufgebraucht)")
                log.warning(
                    "LLM event=skip task=%s provider=%s model=%s reason=deadline",
                    task_kind,
                    p.name,
                    model,
                )
                continue
            started = self._clock()
            usage: dict = {}
            try:
                content, usage = self._post_with_retry(p, model, full_messages, deadline)
                try:
                    data = _validate(content, schema)
                except _InvalidOutputError as exc:
                    log.info(
                        "LLM event=repair task=%s provider=%s model=%s reason=%s",
                        task_kind,
                        p.name,
                        model,
                        _logsafe(str(exc)),
                    )
                    repair = [
                        *full_messages,
                        {"role": "assistant", "content": content},
                        {
                            "role": "user",
                            "content": (
                                f"Deine Antwort war ungültig ({exc}). Gib nur das korrigierte "
                                "JSON-Objekt zurück, ohne weiteren Text."
                            ),
                        },
                    ]
                    content, usage = self._post_with_retry(p, model, repair, deadline)
                    data = _validate(content, schema)
            except (_ProviderError, _InvalidOutputError) as exc:
                reason = exc.reason if isinstance(exc, _ProviderError) else str(exc)
                failures.append(f"{p.name}/{model}: {reason}")
                log.warning(
                    "LLM event=fail task=%s provider=%s model=%s latency_ms=%d reason=%s",
                    task_kind,
                    p.name,
                    model,
                    int((self._clock() - started) * 1000),
                    _logsafe(reason),
                )
                continue

            latency_ms = int((self._clock() - started) * 1000)
            log.info(
                "LLM event=done task=%s provider=%s model=%s latency_ms=%d tokens=%s cache=miss",
                task_kind,
                p.name,
                model,
                latency_ms,
                usage.get("total_tokens"),
            )
            if self.cache is not None:
                try:
                    self.cache.put(
                        key=cache_key(inp_hash, p.name, model),
                        input_hash=inp_hash,
                        task_kind=task_kind,
                        provider=p.name,
                        model=model,
                        response=data,
                    )
                except Exception:  # önbellek hatası yanıtı bozmamalı
                    log.exception("ai_cache konnte nicht geschrieben werden.")
            return LLMResult(data, p.name, model, latency_ms, cached=False, usage=usage)

        if not self.providers:
            failures.append("kein LLM-Anbieter konfiguriert (API-Schlüssel in .env?)")
        log.error(
            "LLM event=unavailable task=%s providers=%d total_ms=%d",
            task_kind,
            len(self.providers),
            int((self._clock() - begin) * 1000),
        )
        raise LLMUnavailableError("Kein LLM-Anbieter verfügbar.", failures)


_default_gateway: LLMGateway | None = None
_default_lock = threading.Lock()


def get_gateway() -> LLMGateway:
    """Uygulama genelinde paylaşılan gateway (eşzamanlılık sınırı süreç içinde ortaktır)."""
    global _default_gateway
    with _default_lock:
        if _default_gateway is None:
            settings = get_settings()
            cache = DbCache() if settings.ai_cache_enabled else None
            _default_gateway = LLMGateway(load_providers(settings), settings=settings, cache=cache)
        return _default_gateway


def complete_json(messages: list[Message], schema: type[BaseModel], task_kind: str) -> LLMResult:
    """Kısayol: paylaşılan gateway ile `LLMGateway.complete_json`."""
    return get_gateway().complete_json(messages, schema, task_kind)
