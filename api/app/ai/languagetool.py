"""LanguageTool istemcisi (P04-T03, 04 §1 ve §4 adım 2).

Yerel LanguageTool konteynerine `/v2/check` (lang=de-DE) isteği atar ve sonucu platformun
hata kategorilerine çevirir:

    from app.ai.languagetool import check_text

    issues = check_text("Ich wohne seid zwei Jahren hier.")
    # [LTIssue(start=9, end=13, category="rechtschreibung", original="seid",
    #          suggestion="seit", message="...", rule_id="SEIT_VS_SEID")]

Kategori eşlemesi (LanguageTool kategori kimliği → platform):
- grammatik:       GRAMMAR, MISC (ör. kelime tekrarı)
- rechtschreibung: TYPOS, CASING, COMPOUNDING, CONFUSED_WORDS, OLD_SPELLING
- zeichensetzung:  PUNCTUATION, HILFESTELLUNG_KOMMASETZUNG, TYPOGRAPHY

Stil, öneri ve bölgesel kullanım kuralları atılır (`DEFAULT_IGNORED_CATEGORIES`,
`issueType` = style / locale-violation). Ek kategori ya da kural kimlikleri .env içinde
`LANGUAGETOOL_IGNORE_CATEGORIES` ve `LANGUAGETOOL_IGNORE_RULES` ile (virgülle) eklenebilir.
Eşlemede olmayan yeni bir kategori atılır ve loglanır (öğrenciye belirsiz uyarı gösterilmez).

Konum (`start`, `end`) Python dizesi indeksidir: `text[start:end] == original`.
LanguageTool UTF-16 birimleriyle saydığı için emoji gibi karakterlerde dönüştürme yapılır.
"""

from __future__ import annotations

import logging
from dataclasses import asdict, dataclass

import httpx

from app.core.config import Settings, get_settings

log = logging.getLogger("app.ai.languagetool")

CATEGORY_MAP: dict[str, str] = {
    "GRAMMAR": "grammatik",
    "MISC": "grammatik",
    "TYPOS": "rechtschreibung",
    "CASING": "rechtschreibung",
    "COMPOUNDING": "rechtschreibung",
    "CONFUSED_WORDS": "rechtschreibung",
    "OLD_SPELLING": "rechtschreibung",
    "PUNCTUATION": "zeichensetzung",
    "HILFESTELLUNG_KOMMASETZUNG": "zeichensetzung",
    "TYPOGRAPHY": "zeichensetzung",
}

# Stil ve öneri niteliğindeki kategoriler: TestDaF puanını etkileyen bir hata değildir.
DEFAULT_IGNORED_CATEGORIES: frozenset[str] = frozenset(
    {
        "STYLE",
        "REDUNDANCY",
        "COLLOQUIALISMS",
        "REGIONALISMS",
        "EMPFOHLENE_RECHTSCHREIBUNG",
        "GENDER_NEUTRALITY",
        "WIKIPEDIA",
        "CORRESPONDENCE",
        "SEMANTICS",
        "IDIOMS",
        "FALSE_FRIENDS",
        "PROPER_NOUNS",
    }
)
DEFAULT_IGNORED_ISSUE_TYPES: frozenset[str] = frozenset({"style", "locale-violation"})
DEFAULT_IGNORED_RULES: frozenset[str] = frozenset()


class LanguageToolError(Exception):
    """LanguageTool'a ulaşılamadı veya beklenmeyen yanıt verdi."""

    code = "LANGUAGETOOL_UNAVAILABLE"


@dataclass(frozen=True)
class LTIssue:
    start: int
    end: int
    category: str  # grammatik | rechtschreibung | zeichensetzung
    original: str
    suggestion: str | None
    message: str
    rule_id: str

    def as_dict(self) -> dict:
        return asdict(self)


def _split(value: str) -> set[str]:
    return {v.strip() for v in value.split(",") if v.strip()}


def _utf16_to_index(text: str) -> list[int]:
    """UTF-16 birim konumu → Python indeksi tablosu (uzunluk = UTF-16 uzunluğu + 1)."""
    table: list[int] = []
    for i, ch in enumerate(text):
        table.append(i)
        if ord(ch) > 0xFFFF:  # vekil çift: 2 UTF-16 birimi
            table.append(i)
    table.append(len(text))
    return table


class LanguageToolClient:
    def __init__(
        self,
        base_url: str | None = None,
        *,
        settings: Settings | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.base_url = (base_url or self.settings.languagetool_url).rstrip("/")
        self.ignored_categories = DEFAULT_IGNORED_CATEGORIES | _split(
            self.settings.languagetool_ignore_categories
        )
        self.ignored_rules = DEFAULT_IGNORED_RULES | _split(self.settings.languagetool_ignore_rules)
        self._client = httpx.Client(
            timeout=self.settings.languagetool_timeout_seconds, transport=transport
        )

    def close(self) -> None:
        self._client.close()

    def _request(self, text: str) -> dict:
        try:
            resp = self._client.post(
                f"{self.base_url}/v2/check", data={"text": text, "language": "de-DE"}
            )
        except httpx.HTTPError as exc:
            raise LanguageToolError(
                f"LanguageTool nicht erreichbar: {type(exc).__name__}"
            ) from None
        if resp.status_code != 200:
            raise LanguageToolError(f"LanguageTool antwortete mit HTTP {resp.status_code}")
        try:
            data = resp.json()
        except ValueError:
            raise LanguageToolError("LanguageTool lieferte kein JSON") from None
        if not isinstance(data, dict) or not isinstance(data.get("matches"), list):
            raise LanguageToolError("Unerwartetes Antwortformat von LanguageTool")
        return data

    def check(self, text: str) -> list[LTIssue]:
        if not text.strip():
            return []
        data = self._request(text)
        index = _utf16_to_index(text)
        issues: list[LTIssue] = []
        for m in data["matches"]:
            rule = m.get("rule") or {}
            rule_id = rule.get("id", "")
            lt_category = (rule.get("category") or {}).get("id", "")
            if (
                lt_category in self.ignored_categories
                or rule_id in self.ignored_rules
                or rule.get("issueType") in DEFAULT_IGNORED_ISSUE_TYPES
            ):
                continue
            category = CATEGORY_MAP.get(lt_category)
            if category is None:
                log.info(
                    "LanguageTool: unbekannte Kategorie %s (%s) ignoriert", lt_category, rule_id
                )
                continue
            try:
                start = index[int(m["offset"])]
                end = index[int(m["offset"]) + int(m["length"])]
            except (KeyError, IndexError, ValueError, TypeError):
                log.warning("LanguageTool: ungültige Position für %s ignoriert", rule_id)
                continue
            replacements = m.get("replacements") or []
            suggestion = replacements[0].get("value") if replacements else None
            issues.append(
                LTIssue(
                    start=start,
                    end=end,
                    category=category,
                    original=text[start:end],
                    suggestion=suggestion,
                    message=m.get("message", ""),
                    rule_id=rule_id,
                )
            )
        issues.sort(key=lambda i: (i.start, i.end))
        return issues


def check_text(text: str) -> list[LTIssue]:
    """Kısayol: varsayılan ayarlarla metni kontrol eder."""
    client = LanguageToolClient()
    try:
        return client.check(text)
    finally:
        client.close()
