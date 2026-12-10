"""İçerik ekibi tablosu (Google Sheets) → YAML dönüştürücüsü."""

import csv
import io
from pathlib import Path

import yaml

from app.content.loader import load_content
from app.content.sheet_import import TAB_BY_KEY, export, parse_csv, slug

ROOT = Path(__file__).resolve().parents[2]


def rows(tab_key: str, *records: dict) -> list:
    """Sekme sütunlarıyla bir CSV üretip `parse_csv` ile okur (gerçek indirmeyle aynı yol)."""
    tab = TAB_BY_KEY[tab_key]
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(tab.columns)
    for rec in records:
        unknown = set(rec) - set(tab.columns)
        assert not unknown, f"{tab_key}: bilinmeyen sütun {unknown}"
        w.writerow([rec.get(c, "") for c in tab.columns])
    return parse_csv(buf.getvalue(), tab)


def task_head(tid: str, ttype: str, **extra) -> dict:
    return {
        "Görev ID": tid,
        "Görev tipi": ttype,
        "Seviye": "A2",
        "Konu": "alltag",
        "Başlık": "Test",
        "Hazırlayan": "Mert",
        "Durum": "kontrol edildi",
        **extra,
    }


def sample_sheets() -> dict:
    return {
        "single_choice": rows(
            "single_choice",
            {
                **task_head("MM-001", "GEN-MC"),
                "Soru": "Ich ___ müde.",
                "A": "bin",
                "B": "bist",
                "C": "ist",
                "D": "sind",
                "Doğru": "A",
                "Açıklama": "ich → bin",
            },
            {"Görev ID": "MM-001", "Soru": "Du ___ nett.", "A": "bin", "B": "bist", "Doğru": "B"},
        ),
        "gap_select": rows(
            "gap_select",
            {
                **task_head("KG-001", "GEN-GAP"),
                "Metin": "Ich fahre [1] dem Bus [2] Hause.",
                "Boşluk no": "1",
                "A": "mit",
                "B": "zu",
                "C": "bei",
                "Doğru": "A",
            },
            {
                "Görev ID": "KG-001",
                "Boşluk no": "2",
                "A": "nach",
                "B": "zu",
                "C": "in",
                "Doğru": "A",
            },
        ),
        "match": rows(
            "match",
            {
                **task_head("MM-002", "GEN-MATCH"),
                "Sol taraf": "der Bahnhof",
                "Doğru eşi": "Hier fahren Züge ab.",
            },
            {
                "Görev ID": "MM-002",
                "Sol taraf": "die Bäckerei",
                "Doğru eşi": "Hier kauft man Brot.",
            },
            {"Görev ID": "MM-002", "Doğru eşi": "Hier schläft man."},
        ),
        "category": rows(
            "category",
            {
                **task_head("MM-003", "GEN-MATCH", Beceri="Wortschatz"),
                "Kategoriler": "der; die; das",
                "İfade": "Tisch",
                "Doğru kategori": "der",
            },
            {"Görev ID": "MM-003", "İfade": "Lampe", "Doğru kategori": "die"},
            {"Görev ID": "MM-003", "İfade": "Buch", "Doğru kategori": "das"},
        ),
        "order": rows(
            "order",
            {**task_head("KG-002", "GEN-ORDER"), "Soru no": "1", "Parça (doğru sırayla)": "Morgen"},
            {"Görev ID": "KG-002", "Soru no": "1", "Parça (doğru sırayla)": "fahre"},
            {"Görev ID": "KG-002", "Soru no": "1", "Parça (doğru sırayla)": "ich"},
            {"Görev ID": "KG-002", "Soru no": "1", "Parça (doğru sırayla)": "nach Berlin."},
        ),
        "text_select": rows(
            "text_select",
            {
                **task_head("KG-003", "GEN-READ"),
                "Talimat": "Finden Sie den Fehler.",
                "Parça": "Ich habe gestern",
                "İşaretlenmeli mi?": "Hayır",
            },
            {"Görev ID": "KG-003", "Parça": "nach Hause gegeht.", "İşaretlenmeli mi?": "Evet"},
        ),
        "short_answer": rows(
            "short_answer",
            {
                **task_head("AE-001", "GEN-READ"),
                "Metin": "Die Bibliothek öffnet um 9 Uhr.",
                "Soru": "Wann öffnet die Bibliothek?",
                "Kabul edilen cevaplar": "um 9 Uhr; 9 Uhr; neun Uhr",
            },
        ),
        "open_text": rows(
            "open_text",
            {
                "Görev ID": "AE-002",
                "Görev tipi": "GEN-WRITE",
                "Seviye": "B1",
                "Konu": "hochschule_alltag",
                "Başlık": "E-Mail",
                "Görev metni": "Schreiben Sie eine E-Mail an Ihre Dozentin.",
                "En az kelime": "80",
                "En çok kelime": "120",
                "Süre (dk)": "20",
                "Durum": "format onaylı",
            },
        ),
        "speech": rows(
            "speech",
            {
                "Görev ID": "ET-001",
                "Görev tipi": "GEN-SPEAK",
                "Seviye": "A2",
                "Konu": "freizeit",
                "Başlık": "Hobbys",
                "Görev metni": "Erzählen Sie von Ihren Hobbys.",
                "Hazırlık (sn)": "30",
                "Konuşma (sn)": "60",
                "Beklenen içerik": "zwei Hobbys, warum",
                "Durum": "kontrol edildi",
            },
            {
                "Görev ID": "ET-002",
                "Görev tipi": "GEN-SPEAK",
                "Seviye": "A2",
                "Konu": "freizeit",
                "Başlık": "Entwurf",
                "Görev metni": "…",
                "Durum": "taslak",
            },
        ),
        "hoeren_script": rows(
            "hoeren_script",
            {
                "Görev ID": "ET-003",
                "Satır no": "1",
                "Konuşmacı": "Anna",
                "Cinsiyet": "K",
                "Metin": "Hallo!",
            },
        ),
        "cards": rows(
            "cards",
            {
                "Deste": "Wohnen A1",
                "Wort": "Tisch",
                "Artikel": "der",
                "Plural": "die Tische",
                "Wortart": "Nomen",
                "Definition": "Möbelstück zum Essen",
                "Seviye": "A1",
                "Durum": "kontrol edildi",
            },
        ),
        "placement": rows(
            "placement",
            {
                "Soru ID": "A1-01",
                "Seviye": "A1",
                "Beceri": "Grammatik",
                "Soru": "Ich ___ Ali.",
                "A": "bin",
                "B": "ist",
                "Doğru": "A",
                "Durum": "kontrol edildi",
            },
        ),
        "strategy": rows(
            "strategy",
            {
                "Görev tipi": "GEN-MC",
                "Başlık": "So lösen Sie Multiple-Choice",
                "Ziel": "Grammatik üben.",
                "Schritte": "1. Satz lesen\n2. Lücke prüfen",
                "Durum": "kontrol edildi",
            },
        ),
        "redemittel": rows(
            "redemittel",
            {
                "Kategori": "Meinung äußern",
                "Redemittel": "Meiner Meinung nach …",
                "Seviye": "B1",
                "Durum": "kontrol edildi",
            },
        ),
    }


def test_slug_handles_turkish_and_case():
    assert slug("Mert-ÇÖ 01") == "mert-co-01"
    assert slug("ğüşıöç") == "gusioc"


def test_export_writes_valid_content(tmp_path):
    report = export(sample_sheets(), tmp_path)
    assert report.errors == []
    written = set(report.written)
    assert "uebungen/grammatik/GEN-MC/mm-001.yaml" in written
    assert "uebungen/wortschatz/GEN-MATCH/mm-003.yaml" in written
    assert "strategies/GEN-MC.yaml" in written
    assert "decks/wohnen-a1.yaml" in written
    assert "einstufung/fragen.yaml" in written
    assert "decks/redemittel.yaml" in written
    # taslak aktarılmaz; sesi olmayan Hören görevi yazılmaz ama senaryosu kaydedilir
    assert any("et-002: taslak" in s for s in report.skipped)
    assert (tmp_path / "media/_sources/hoeren").exists() is False  # ET-003'ün soru satırı yok

    # Uygulamanın kendi yükleyicisi dosyaları hatasız kabul etmeli.
    bundle = load_content(tmp_path, include_examples=False)
    assert bundle.errors == [], bundle.errors
    assert {
        "mm-001",
        "kg-001",
        "mm-002",
        "mm-003",
        "kg-002",
        "kg-003",
        "ae-001",
        "ae-002",
        "et-001",
    } <= set(bundle.tasks)

    gap = yaml.safe_load((tmp_path / "uebungen/grammatik/GEN-GAP/kg-001.yaml").read_text())
    assert gap["items"][0]["text"] == "Ich fahre {{g1}} dem Bus {{g2}} Hause."
    assert gap["items"][0]["answer"] == {"g1": "a", "g2": "a"}
    match = yaml.safe_load((tmp_path / "uebungen/wortschatz/GEN-MATCH/mm-002.yaml").read_text())
    assert len(match["items"][0]["options"]) == 3  # 2 doğru eş + 1 çeldirici
    mc = yaml.safe_load((tmp_path / "uebungen/grammatik/GEN-MC/mm-001.yaml").read_text())
    assert mc["meta"]["review_status"] == "auto_checked"
    assert mc["strategy_id"] == "GEN-MC"


def test_row_errors_are_reported_with_row_numbers(tmp_path):
    sheets = {
        "single_choice": rows(
            "single_choice",
            {**task_head("X-1", "GEN-MC"), "Soru": "?", "A": "a", "B": "b", "Doğru": "D"},
            {
                **task_head("X-2", "LES-3"),
                "Soru": "?",
                "A": "a",
                "B": "b",
                "C": "c",
                "D": "d",
                "Doğru": "A",
            },
            {
                **task_head("X-3", "GEN-MC", Konu="mond"),
                "Soru": "?",
                "A": "a",
                "B": "b",
                "Doğru": "A",
            },
        )
    }
    report = export(sheets, tmp_path)
    text = "\n".join(report.errors)
    assert "satır 2" in text and "'Doğru'" in text
    assert "satır 3" in text and "LES-3" in text  # LES-3: 7 soru ve uzun metin gerekir
    assert "satır 4" in text and "mond" in text
    assert report.written == []


def test_hoeren_task_waits_for_audio(tmp_path):
    sheets = {
        "single_choice": rows(
            "single_choice",
            {
                **task_head("ET-010", "GEN-LISTEN"),
                "Soru": "Wer ruft an?",
                "A": "Anna",
                "B": "Ben",
                "Doğru": "A",
            },
        ),
        "hoeren_script": rows(
            "hoeren_script",
            {
                "Görev ID": "ET-010",
                "Satır no": "1",
                "Konuşmacı": "Anna",
                "Cinsiyet": "K",
                "Metin": "Hallo, hier ist Anna.",
            },
            {
                "Görev ID": "ET-010",
                "Satır no": "2",
                "Konuşmacı": "Ben",
                "Cinsiyet": "E",
                "Metin": "Hallo Anna!",
            },
        ),
    }
    report = export(sheets, tmp_path)
    assert report.errors == [] and report.written == []
    src = yaml.safe_load((tmp_path / "media/_sources/hoeren/et-010.yaml").read_text())
    assert [line["speaker"] for line in src["lines"]] == ["Anna", "Ben"]

    # Ses üretildikten sonra görev yazılır ve yükleyiciden geçer.
    (tmp_path / "media/audio").mkdir(parents=True)
    (tmp_path / "media/audio/et-010.mp3").write_bytes(b"ID3")
    report = export(sheets, tmp_path)
    assert report.written == ["uebungen/hoeren/GEN-LISTEN/et-010.yaml"]
    bundle = load_content(tmp_path, include_examples=False)
    assert bundle.errors == []
    assert "Anna: Hallo, hier ist Anna." in bundle.tasks["et-010"].stimulus[0].transcript


def test_excel_template_roundtrip(tmp_path):
    """tools/make_content_template.py şablonu: örnekler 'taslak' → hiçbir şey aktarılmaz;
    durumlar 'kontrol edildi' yapılınca bütün örnekler geçerli içerik olur."""
    import importlib.util

    from openpyxl import load_workbook

    from app.content.sheet_import import read_xlsx

    spec = importlib.util.spec_from_file_location(
        "make_content_template", ROOT / "tools" / "make_content_template.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    xlsx = tmp_path / "tablo.xlsx"
    mod.build(xlsx)

    report = export(read_xlsx(xlsx), tmp_path / "a")
    assert report.written == [] and report.errors == []

    wb = load_workbook(xlsx)
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if cell.value == "taslak":
                    cell.value = "kontrol edildi"
    wb.save(xlsx)
    out = tmp_path / "b"
    report = export(read_xlsx(xlsx), out)
    assert report.errors == []
    assert len(report.written) >= 12
    bundle = load_content(out, include_examples=False)
    assert bundle.errors == []
