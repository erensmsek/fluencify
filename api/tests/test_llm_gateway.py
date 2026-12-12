"""LLM gateway testleri (P04-T01). Gerçek API çağrılmaz; httpx.MockTransport kullanılır."""

import json
from dataclasses import dataclass

import httpx
import pytest
from pydantic import BaseModel, Field

from app.ai.cache import DbCache
from app.ai.llm_gateway import (
    LLMGateway,
    LLMUnavailableError,
    ProviderConfig,
    extract_json,
    load_providers,
)
from app.core.config import Settings


class Answer(BaseModel):
    score: int = Field(ge=0, le=5)
    comment: str


MESSAGES = [{"role": "user", "content": "Bewerte: Ich habe nach Berlin gefahren."}]
GOOD = {"score": 3, "comment": "Perfekt mit 'sein'."}


def _settings(**kw) -> Settings:
    base = {"llm_max_retries": 1, "llm_backoff_seconds": 0.5, "demo_mode": False}
    base.update(kw)
    return Settings(**base)


def _provider(name: str, model: str = "m") -> ProviderConfig:
    return ProviderConfig(name=name, base_url=f"https://{name}.test/v1", api_key="k", model=model)


def _chat(content: str, status: int = 200) -> httpx.Response:
    if status != 200:
        return httpx.Response(status, json={"error": "x"})
    return httpx.Response(
        200,
        json={
            "choices": [{"message": {"content": content}}],
            "usage": {"total_tokens": 42},
        },
    )


class Recorder:
    """Sağlayıcı adına göre sıradaki yanıtı döndürür ve çağrıları kaydeder."""

    def __init__(self, script: dict[str, list[httpx.Response]]):
        self.script = script
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        host = request.url.host.split(".")[0]
        body = json.loads(request.content)
        self.calls.append((host, body))
        responses = self.script[host]
        return responses.pop(0) if len(responses) > 1 else responses[0]

    def hosts(self) -> list[str]:
        return [h for h, _ in self.calls]


@dataclass
class _Entry:
    provider: str
    model: str
    response: dict
    input_hash: str


class MemoryCache:
    def __init__(self):
        self.rows: dict[str, _Entry] = {}

    def get(self, key):
        return self.rows.get(key)

    def get_by_input(self, input_hash):
        return next((e for e in self.rows.values() if e.input_hash == input_hash), None)

    def put(self, *, key, input_hash, task_kind, provider, model, response):
        self.rows[key] = _Entry(provider, model, response, input_hash)


def _gateway(rec, providers, *, cache=None, **settings_kw):
    sleeps: list[float] = []
    gw = LLMGateway(
        providers,
        settings=_settings(**settings_kw),
        cache=cache,
        transport=httpx.MockTransport(rec),
        sleep=sleeps.append,
    )
    return gw, sleeps


# --- Sağlayıcı değişimi -------------------------------------------------------


def test_429_switches_to_next_provider_after_backoff():
    rec = Recorder({"groq": [_chat("", 429)], "openrouter": [_chat(json.dumps(GOOD))]})
    gw, sleeps = _gateway(rec, [_provider("groq"), _provider("openrouter")])

    result = gw.complete_json(MESSAGES, Answer, task_kind="test")

    assert result.provider == "openrouter"
    assert result.data == GOOD
    assert result.cached is False
    # groq: ilk deneme + 1 yeniden deneme (üstel bekleme), sonra openrouter
    assert rec.hosts() == ["groq", "groq", "openrouter"]
    assert sleeps == [0.5]


def test_backoff_is_exponential():
    rec = Recorder({"groq": [_chat("", 503)], "openrouter": [_chat(json.dumps(GOOD))]})
    gw, sleeps = _gateway(rec, [_provider("groq"), _provider("openrouter")], llm_max_retries=3)
    gw.complete_json(MESSAGES, Answer, task_kind="test")
    assert sleeps == [0.5, 1.0, 2.0]


def test_retry_on_same_provider_can_succeed():
    rec = Recorder({"groq": [_chat("", 500), _chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq"), _provider("openrouter")])
    result = gw.complete_json(MESSAGES, Answer, task_kind="test")
    assert result.provider == "groq"
    assert rec.hosts() == ["groq", "groq"]


def test_auth_error_switches_without_retry():
    rec = Recorder({"groq": [_chat("", 401)], "openrouter": [_chat(json.dumps(GOOD))]})
    gw, sleeps = _gateway(rec, [_provider("groq"), _provider("openrouter")])
    result = gw.complete_json(MESSAGES, Answer, task_kind="test")
    assert result.provider == "openrouter"
    assert rec.hosts() == ["groq", "openrouter"]
    assert sleeps == []


def test_timeout_switches_provider():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host.startswith("groq"):
            raise httpx.ReadTimeout("zu langsam", request=request)
        return _chat(json.dumps(GOOD))

    gw, _ = _gateway(handler, [_provider("groq"), _provider("openrouter")])
    assert gw.complete_json(MESSAGES, Answer, task_kind="test").provider == "openrouter"


def test_all_providers_fail_raises_llm_unavailable():
    rec = Recorder({"groq": [_chat("", 429)], "openrouter": [_chat("", 503)]})
    gw, _ = _gateway(rec, [_provider("groq"), _provider("openrouter")])
    with pytest.raises(LLMUnavailableError) as exc_info:
        gw.complete_json(MESSAGES, Answer, task_kind="test")
    assert exc_info.value.code == "LLM_UNAVAILABLE"
    assert len(exc_info.value.failures) == 2


def test_no_providers_raises_llm_unavailable():
    gw, _ = _gateway(Recorder({}), [])
    with pytest.raises(LLMUnavailableError):
        gw.complete_json(MESSAGES, Answer, task_kind="test")


# --- JSON doğrulama ve düzeltme --------------------------------------------------


def test_invalid_json_is_repaired_once():
    rec = Recorder(
        {"groq": [_chat("Hier ist meine Bewertung: score drei"), _chat(json.dumps(GOOD))]}
    )
    gw, _ = _gateway(rec, [_provider("groq")])

    result = gw.complete_json(MESSAGES, Answer, task_kind="test")

    assert result.data == GOOD
    assert rec.hosts() == ["groq", "groq"]
    repair_messages = rec.calls[1][1]["messages"]
    assert repair_messages[-2]["role"] == "assistant"
    assert "ungültig" in repair_messages[-1]["content"]


def test_schema_violation_is_repaired():
    bad = json.dumps({"score": 9, "comment": "zu hoch"})
    rec = Recorder({"groq": [_chat(bad), _chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq")])
    assert gw.complete_json(MESSAGES, Answer, task_kind="test").data == GOOD
    assert "score" in rec.calls[1][1]["messages"][-1]["content"]


def test_still_invalid_after_repair_switches_provider():
    rec = Recorder({"groq": [_chat("kein json")], "openrouter": [_chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq"), _provider("openrouter")])
    result = gw.complete_json(MESSAGES, Answer, task_kind="test")
    assert result.provider == "openrouter"
    assert rec.hosts() == ["groq", "groq", "openrouter"]


def test_request_contains_schema_json_mode_and_temperature():
    rec = Recorder({"groq": [_chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq")])
    gw.complete_json(MESSAGES, Answer, task_kind="test")
    body = rec.calls[0][1]
    assert body["response_format"] == {"type": "json_object"}
    assert body["temperature"] == 0.2
    assert '"score"' in body["messages"][-1]["content"]


@pytest.mark.parametrize(
    "text",
    [
        '```json\n{"score": 2, "comment": "ok"}\n```',
        '<think>hmm</think>{"score": 2, "comment": "ok"}',
        'Antwort: {"score": 2, "comment": "ok"} Ende',
    ],
)
def test_extract_json_tolerates_wrappers(text):
    assert extract_json(text) == {"score": 2, "comment": "ok"}


# --- Önbellek ----------------------------------------------------------------------


def test_cache_hit_does_not_call_api():
    cache = MemoryCache()
    rec = Recorder({"groq": [_chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq")], cache=cache)

    first = gw.complete_json(MESSAGES, Answer, task_kind="test")
    second = gw.complete_json(MESSAGES, Answer, task_kind="test")

    assert first.cached is False
    assert second.cached is True
    assert second.data == GOOD
    assert len(rec.calls) == 1


def test_cache_is_per_model_outside_demo_mode():
    cache = MemoryCache()
    rec = Recorder({"groq": [_chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq", model="a")], cache=cache)
    gw.complete_json(MESSAGES, Answer, task_kind="test")

    gw2, _ = _gateway(rec, [_provider("groq", model="b")], cache=cache)
    assert gw2.complete_json(MESSAGES, Answer, task_kind="test").cached is False
    assert len(rec.calls) == 2


def test_demo_mode_uses_any_cached_answer_for_input():
    cache = MemoryCache()
    rec = Recorder({"groq": [_chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq", model="a")], cache=cache)
    gw.complete_json(MESSAGES, Answer, task_kind="test")

    gw2, _ = _gateway(rec, [_provider("groq", model="b")], cache=cache, demo_mode=True)
    result = gw2.complete_json(MESSAGES, Answer, task_kind="test")
    assert result.cached is True
    assert len(rec.calls) == 1


def test_db_cache_roundtrip_no_second_api_call():
    rec = Recorder({"groq": [_chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq")], cache=DbCache())
    gw.complete_json(MESSAGES, Answer, task_kind="test")
    result = gw.complete_json(MESSAGES, Answer, task_kind="test")
    assert result.cached is True
    assert result.data == GOOD
    assert len(rec.calls) == 1


# --- Yapılandırma ---------------------------------------------------------------------


def test_load_providers_skips_missing_keys_and_keeps_chain_order():
    settings = _settings(
        llm_provider_chain="openrouter,groq,cloudflare,ollama",
        groq_api_key="g",
        openrouter_api_key="o",
        cloudflare_api_token="",
        ollama_base_url="",
    )
    names = [p.name for p in load_providers(settings)]
    assert names == ["openrouter", "groq"]


def test_load_providers_fills_cloudflare_account_id():
    settings = _settings(
        llm_provider_chain="cloudflare",
        cloudflare_api_token="t",
        cloudflare_account_id="abc123",
    )
    [cf] = load_providers(settings)
    assert cf.base_url == "https://api.cloudflare.com/client/v4/accounts/abc123/ai/v1"


# --- Toplam süre bütçesi ve loglar (P04-T09) -------------------------------------------


class FakeClock:
    """Sahte saat: istekler ve beklemeler zamanı ilerletir (gerçek bekleme yok)."""

    def __init__(self):
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, s: float) -> None:
        self.now += s


def _timed_gateway(handler, providers, clock, **settings_kw):
    return LLMGateway(
        providers,
        settings=_settings(**settings_kw),
        transport=httpx.MockTransport(handler),
        sleep=clock.sleep,
        clock=clock,
    )


def test_deadline_stops_fallback_after_hanging_provider():
    clock = FakeClock()
    seen: list[tuple[str, float]] = []

    def handler(request):
        host = request.url.host.split(".")[0]
        timeout = request.extensions["timeout"]["read"]
        seen.append((host, timeout))
        clock.now += timeout  # sağlayıcı yanıt vermiyor: zaman aşımı kadar sürer
        raise httpx.ReadTimeout("hängt", request=request)

    gw = _timed_gateway(
        handler,
        [_provider("groq"), _provider("openrouter")],
        clock,
        llm_timeout_seconds=45,
        llm_deadline_seconds=60,
    )
    with pytest.raises(LLMUnavailableError) as exc_info:
        gw.complete_json(MESSAGES, Answer, "schreiben")
    # 1. istek tam 45 sn; tekrar denemenin zaman aşımı kalan bütçeye göre kısalır (60 - 45 - 0,5)
    assert seen == [("groq", 45), ("groq", 14.5)]
    assert clock.now == pytest.approx(60)
    assert any("Zeitbudget" in f for f in exc_info.value.failures)


def test_fast_failure_still_falls_back_within_budget():
    clock = FakeClock()

    def handler(request):
        host = request.url.host.split(".")[0]
        clock.now += 2
        return _chat("", 503) if host == "groq" else _chat(json.dumps(GOOD))

    gw = _timed_gateway(handler, [_provider("groq"), _provider("openrouter")], clock)
    assert gw.complete_json(MESSAGES, Answer, "schreiben").provider == "openrouter"
    assert clock.now < 10


def test_retry_skipped_when_budget_too_small_for_another_request():
    clock = FakeClock()
    calls = []

    def handler(request):
        calls.append(request.url.host.split(".")[0])
        clock.now += 55
        return _chat("", 503)

    gw = _timed_gateway(handler, [_provider("groq")], clock, llm_deadline_seconds=60)
    with pytest.raises(LLMUnavailableError):
        gw.complete_json(MESSAGES, Answer, "schreiben")
    assert calls == ["groq"]  # 5 sn kaldı: tekrar denemeye değmez


def test_logs_are_key_value_and_never_contain_student_text(caplog):
    rec = Recorder({"groq": [_chat("", 503)], "openrouter": [_chat(json.dumps(GOOD))]})
    gw, _ = _gateway(rec, [_provider("groq"), _provider("openrouter")], llm_max_retries=0)
    with caplog.at_level("INFO", logger="app.ai.llm_gateway"):
        gw.complete_json(MESSAGES, Answer, "schreiben")
    text = "\n".join(r.getMessage() for r in caplog.records)
    assert "event=fail task=schreiben provider=groq model=m" in text
    assert "reason=http_503" in text
    assert "event=done task=schreiben provider=openrouter model=m latency_ms=" in text
    assert "cache=miss" in text
    assert "Berlin" not in text  # öğrenci metni loglanmaz


def test_all_providers_down_logs_unavailable(caplog):
    rec = Recorder({"groq": [_chat("", 503)], "openrouter": [_chat("", 502)]})
    gw, _ = _gateway(rec, [_provider("groq"), _provider("openrouter")], llm_max_retries=0)
    with caplog.at_level("INFO", logger="app.ai.llm_gateway"), pytest.raises(LLMUnavailableError):
        gw.complete_json(MESSAGES, Answer, "schreiben")
    assert any(
        "event=unavailable task=schreiben providers=2" in r.getMessage() for r in caplog.records
    )


def test_benchmark_summary_counts_only_fast_successes():
    from app.ai.benchmark import TEXT, summary

    assert 330 <= len(TEXT.split()) <= 370
    rows = [
        {"ok": True, "seconds": 8.0, "provider": "groq"},
        {"ok": True, "seconds": 61.0, "provider": "openrouter"},
        {"ok": False, "seconds": 3.0, "error": "LLM_UNAVAILABLE"},
    ]
    s = summary(rows)
    assert s.startswith("Ergebnis: 1/3 erfolgreich")
    assert "Fehler 1" in s and "'groq': 1" in s


def test_total_timeout_even_if_provider_keeps_sending_whitespace():
    """OpenRouter bağlantıyı boşlukla canlı tutar; httpx okuma zaman aşımı tetiklenmez.
    Gateway toplam süreyi kendisi keser (P04-T09)."""
    clock = FakeClock()

    def handler(request):
        host = request.url.host.split(".")[0]
        if host == "openrouter":

            def body():
                for _ in range(100):
                    clock.now += 5  # her 5 sn'de bir boşluk
                    yield b" "
                yield json.dumps({"choices": [{"message": {"content": json.dumps(GOOD)}}]}).encode()

            return httpx.Response(200, content=body())
        return _chat(json.dumps(GOOD))

    gw = _timed_gateway(
        handler,
        [_provider("openrouter"), _provider("groq")],
        clock,
        llm_timeout_seconds=45,
        llm_deadline_seconds=120,
        llm_max_retries=0,
    )
    result = gw.complete_json(MESSAGES, Answer, "schreiben")
    assert result.provider == "groq"  # openrouter 45 sn'de kesildi, groq'a geçildi
    assert clock.now <= 55


def test_groq_json_validate_failed_uses_failed_generation():
    """Groq JSON modunda 400 json_validate_failed + failed_generation döner (P04-T09)."""
    wrapped = "Hier ist die Bewertung:\n```json\n" + json.dumps(GOOD) + "\n```"
    err = {"error": {"code": "json_validate_failed", "failed_generation": wrapped, "message": "x"}}
    rec = Recorder({"groq": [httpx.Response(400, json=err)], "openrouter": [_chat("{}")]})
    gw, _ = _gateway(rec, [_provider("groq"), _provider("openrouter")])
    result = gw.complete_json(MESSAGES, Answer, "schreiben")
    assert result.provider == "groq" and result.data == GOOD
    assert rec.hosts() == ["groq"]


def test_other_400_logs_error_code_and_switches(caplog):
    err = {"error": {"code": "context_length_exceeded", "message": "zu lang"}}
    rec = Recorder(
        {"groq": [httpx.Response(400, json=err)], "openrouter": [_chat(json.dumps(GOOD))]}
    )
    gw, _ = _gateway(rec, [_provider("groq"), _provider("openrouter")])
    with caplog.at_level("INFO", logger="app.ai.llm_gateway"):
        assert gw.complete_json(MESSAGES, Answer, "schreiben").provider == "openrouter"
    assert any("reason=http_400_context_length_exceeded" in r.getMessage() for r in caplog.records)


def test_max_tokens_is_sent_only_when_configured():
    rec = Recorder({"cloudflare": [_chat(json.dumps(GOOD))], "groq": [_chat(json.dumps(GOOD))]})
    cf = ProviderConfig(
        name="cloudflare",
        base_url="https://cloudflare.test/v1",
        api_key="k",
        model="m",
        max_tokens=2048,
    )
    gw, _ = _gateway(rec, [cf])
    gw.complete_json(MESSAGES, Answer, "schreiben")
    gw2, _ = _gateway(rec, [_provider("groq")])
    gw2.complete_json(MESSAGES, Answer, "schreiben")
    assert rec.calls[0][1]["max_tokens"] == 2048
    assert "max_tokens" not in rec.calls[1][1]
