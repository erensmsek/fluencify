"""Kısa cevaplar için metin normalleştirme ve yazım toleransı (02 §5.1)."""

import re
import unicodedata

_UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})
_NON_WORD = re.compile(r"[^\w]+", re.UNICODE)


def normalize(text: str) -> str:
    """Küçük harf, ä/ö/ü/ß → ae/oe/ue/ss, noktalama → boşluk, fazla boşluk temizliği.

    "München" ve "Muenchen" aynı sonucu verir: "muenchen".
    """
    text = unicodedata.normalize("NFC", text).lower().translate(_UMLAUTS)
    text = _NON_WORD.sub(" ", text).replace("_", " ")
    return " ".join(text.split())


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def token_matches(given: str, expected: str) -> bool:
    """Tek kelime karşılaştırması: aynıysa veya 6 harften uzun kelimede 1 harf hata."""
    if given == expected:
        return True
    return len(expected) > 6 and levenshtein(given, expected) <= 1


def tokens_match(given: list[str], expected: list[str]) -> bool:
    return len(given) == len(expected) and all(
        token_matches(g, e) for g, e in zip(given, expected, strict=True)
    )


def contains_keyword(tokens: list[str], keyword: str) -> bool:
    """Anahtar kelime (bir veya birden çok kelime) cevapta geçiyor mu? Yazım toleransıyla."""
    kw = normalize(keyword).split()
    if not kw:
        return False
    n = len(kw)
    return any(tokens_match(tokens[i : i + n], kw) for i in range(len(tokens) - n + 1))
