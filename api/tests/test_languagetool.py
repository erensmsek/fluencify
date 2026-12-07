"""LanguageTool istemcisi testleri (P04-T03).

CI gerçek LanguageTool'a çıkmaz: `fixtures/languagetool/zehn_fehler.response.json`, yerel
LanguageTool 6.8 konteynerinin aynı metne verdiği kayıtlı yanıttır. Canlı test için:
`LANGUAGETOOL_INTEGRATION=1 LANGUAGETOOL_URL=http://localhost:8010 pytest tests/test_languagetool.py`
"""

import json
import os
from pathlib import Path

import httpx
import pytest

from app.ai.languagetool import LanguageToolClient, LanguageToolError
from app.core.config import Settings

FIXTURES = Path(__file__).parent / "fixtures" / "languagetool"
TEXT = (FIXTURES / "zehn_fehler.txt").read_text(encoding="utf-8")
RECORDED = json.loads((FIXTURES / "zehn_fehler.response.json").read_text(encoding="utf-8"))

# Metne bilerek konan 10 hata: (hatalı kısım, platform kategorisi, ilk öneri)
EXPECTED = [
    ("Meine Freund", "grammatik", "Mein Freund"),
    (" ,", "zeichensetzung", ","),
    ("Studenten muss", "grammatik", None),
    (",.", "zeichensetzung", ","),
    ("Jahre", "grammatik", "Jahren"),
    ("hause", "rechtschreibung", "Hause"),
    ("tag", "rechtschreibung", "Tag"),
    ("das", "rechtschreibung", "dass"),
    ("seid", "rechtschreibung", "seit"),
    ("nähmlich", "rechtschreibung", "nämlich"),
]


def _client(handler, **settings_kw) -> LanguageToolClient:
    settings = Settings(languagetool_url="http://lt.test", **settings_kw)
    return LanguageToolClient(settings=settings, transport=httpx.MockTransport(handler))


def _match(offset, length, category, rule_id="R", issue_type="uncategorized", repl=("x",)):
    return {
        "message": "msg",
        "offset": offset,
        "length": length,
        "replacements": [{"value": r} for r in repl],
        "rule": {"id": rule_id, "issueType": issue_type, "category": {"id": category}},
    }


def test_ten_known_errors_from_recorded_response():
    requests = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=RECORDED)

    issues = _client(handler).check(TEXT)

    assert [(i.original, i.category, i.suggestion) for i in issues] == EXPECTED
    for i in issues:
        assert TEXT[i.start : i.end] == i.original
        assert i.message
    form = dict(httpx.QueryParams(requests[0].content.decode()))
    assert requests[0].url.path == "/v2/check"
    assert form["language"] == "de-DE"
    assert form["text"] == TEXT


def test_result_dict_shape():
    def handler(_):
        return httpx.Response(200, json=RECORDED)

    first = _client(handler).check(TEXT)[0].as_dict()
    assert set(first) >= {"start", "end", "category", "original", "suggestion", "message"}


def test_style_and_suggestion_rules_are_filtered():
    text = "Das ist ein Satz, der eigentlich gut ist."
    matches = [
        _match(0, 3, "STYLE"),
        _match(4, 3, "COLLOQUIALISMS"),
        _match(8, 3, "GRAMMAR", issue_type="style"),
        _match(12, 4, "TYPOGRAPHY", issue_type="locale-violation"),
        _match(22, 10, "UNBEKANNT_NEU"),
        _match(33, 3, "GRAMMAR", rule_id="ECHTER_FEHLER"),
    ]

    def handler(_):
        return httpx.Response(200, json={"matches": matches})

    issues = _client(handler).check(text)
    assert [i.rule_id for i in issues] == ["ECHTER_FEHLER"]


def test_ignore_lists_are_configurable():
    text = "Das ist ein Satz."
    matches = [_match(0, 3, "GRAMMAR", rule_id="A"), _match(4, 3, "TYPOS", rule_id="B")]

    def handler(_):
        return httpx.Response(200, json={"matches": matches})

    assert [i.rule_id for i in _client(handler, languagetool_ignore_rules="A").check(text)] == ["B"]
    assert _client(handler, languagetool_ignore_categories="TYPOS, GRAMMAR").check(text) == []


def test_offsets_with_emoji_are_converted_from_utf16():
    text = "Super 😀 tag heute."
    # LanguageTool zählt in UTF-16: das Emoji belegt 2 Einheiten → "tag" beginnt bei 9.
    matches = [_match(9, 3, "TYPOS", repl=("Tag",))]

    def handler(_):
        return httpx.Response(200, json={"matches": matches})

    [issue] = _client(handler).check(text)
    assert issue.original == "tag"
    assert text[issue.start : issue.end] == "tag"


def test_empty_text_makes_no_request():
    def handler(_):
        raise AssertionError("darf nicht aufgerufen werden")

    assert _client(handler).check("   \n") == []


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(500, text="boom"),
        httpx.Response(200, text="kein json"),
        httpx.Response(200, json={"unerwartet": True}),
    ],
)
def test_bad_responses_raise_languagetool_error(response):
    with pytest.raises(LanguageToolError) as exc_info:
        _client(lambda _: response).check("Ein Satz.")
    assert exc_info.value.code == "LANGUAGETOOL_UNAVAILABLE"


def test_unreachable_server_raises_languagetool_error():
    def handler(request):
        raise httpx.ConnectError("weg", request=request)

    with pytest.raises(LanguageToolError):
        _client(handler).check("Ein Satz.")


@pytest.mark.skipif(
    os.environ.get("LANGUAGETOOL_INTEGRATION") != "1",
    reason="Nur mit laufendem LanguageTool (LANGUAGETOOL_INTEGRATION=1)",
)
def test_live_languagetool_finds_the_ten_errors():
    client = LanguageToolClient(os.environ.get("LANGUAGETOOL_URL", "http://localhost:8010"))
    issues = client.check(TEXT)
    assert [(i.original, i.category) for i in issues] == [(o, c) for o, c, _ in EXPECTED]
