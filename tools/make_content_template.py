"""İçerik ekibi için boş Excel şablonu üretir (Google Drive'a yüklenince Google E-Tablolar olur).

    python tools/make_content_template.py                  # → fluencify-icerik-tablosu.xlsx
    python tools/make_content_template.py --out x.xlsx

Sekme ve sütunlar api/app/content/sheet_import.py içindeki TABS listesinden gelir; ikisi hep
uyumludur. Örnek satırların durumu "taslak" olduğu için içe aktarılmaz.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))

from openpyxl import Workbook  # noqa: E402
from openpyxl.comments import Comment  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402
from openpyxl.worksheet.datavalidation import DataValidation  # noqa: E402

from app.content.schema import TOPICS  # noqa: E402
from app.content.sheet_import import LEVELS, SKILLS, STATUS, TABS  # noqa: E402

AUTHORS = ["Mert", "Kayra", "Ali Eren", "Emir"]
REVIEWERS = [*AUTHORS, "Eren", "Muhammed", "Yiğithan"]
CARD_TYPES = [
    "Nomen",
    "Verb",
    "Adjektiv",
    "Adverb",
    "Präposition",
    "Konjunktion",
    "Ausdruck",
]

HELP = {
    "Görev ID": "Görevin kısa adı: baş harflerin + numara, ör. MM-001. Aynı görevin bütün satırlarına "
    "aynı ID yazılır (ilk satırdan sonrakiler boş da kalabilir).",
    "Görev tipi": "Listeden seç. GEN-… = serbest alıştırma. LES-/HOE-/SCH-/SPR- = TestDaF formatı "
    "(yalnızca Eren onaylarsa).",
    "Beceri": "Boş bırakılabilir. Yalnızca farklı bir beceri seçmek istersen doldur.",
    "Seviye": "A1, A2, B1, B2 veya C1.",
    "Konu": "Listeden bir konu. Birden fazlaysa ; ile ayır.",
    "Başlık": "Kısa Almanca başlık, ör. 'Im Supermarkt'.",
    "Talimat": "Öğrenciye gösterilecek Almanca talimat. Boşsa standart talimat kullanılır.",
    "Metin": "Okuma metni (varsa). Boşluk doldurmada boşluklar [1], [2] … diye yazılır.",
    "Süre (dk)": "Önerilen süre (dakika). Boş kalabilir.",
    "Soru": "Almanca soru veya cümle. Boşluk için ___ kullan.",
    "A": "Seçenek A",
    "B": "Seçenek B",
    "C": "Seçenek C (boş kalabilir)",
    "D": "Seçenek D (boş kalabilir)",
    "Doğru": "Doğru seçeneğin harfi: A, B, C veya D. Tek doğru cevap olmalı.",
    "Açıklama": "Doğru cevabın neden doğru olduğu (Almanca veya basit Türkçe, 1 cümle).",
    "Hazırlayan": "Senin adın.",
    "Durum": "taslak → kontrol edildi (çapraz kontrol yapan) → format onaylı / onaylandı (Eren). "
    "'taslak' satırlar platforma aktarılmaz.",
    "Kontrol eden": "Çapraz kontrolü yapan kişinin adı.",
    "Not": "Serbest not, platforma gitmez.",
    "Boşluk no": "Metindeki boşluğun numarası: [1] için 1, [2] için 2 …",
    "Sol taraf": "Eşleştirilecek ifade (ör. kelime).",
    "Doğru eşi": "Sol taraftaki ifadenin doğru eşi. Sol tarafı boş, yalnız 'Doğru eşi' dolu satır = "
    "fazladan yanlış seçenek (çeldirici).",
    "Kategoriler": "Yalnızca ilk satıra: kategori adları ; ile ayrılmış, ör. der; die; das",
    "İfade": "Kategoriye yerleştirilecek kelime/cümle.",
    "Doğru kategori": "Kategoriler listesindeki adlardan biri, birebir aynı yazılır.",
    "Soru no": "Aynı görevde birden fazla sıralama sorusu varsa numarası (1, 2 …).",
    "Parça (doğru sırayla)": "Parçaları DOĞRU sırayla alt alta yaz; platform karıştırır.",
    "Parça": "Metnin bir parçası (cümle veya kelime grubu), sırayla alt alta.",
    "İşaretlenmeli mi?": "Evet = öğrenci bu parçayı işaretlemeli (ör. hatalı parça).",
    "Kabul edilen cevaplar": "Doğru sayılacak bütün yazımlar ; ile ayrılmış, ör. um 9 Uhr; 9 Uhr",
    "Görev metni": "Öğrenciye verilen yazma/konuşma görevi (Almanca).",
    "Okuma metni": "Görevle birlikte gösterilecek kısa metin (varsa).",
    "Grafik verisi": "Grafik varsa: Etiket: sayı; Etiket: sayı … ör. 2020: 35; 2024: 52",
    "En az kelime": "Beklenen en az kelime sayısı.",
    "En çok kelime": "Beklenen en çok kelime sayısı.",
    "Hazırlık (sn)": "Hazırlık süresi (saniye).",
    "Konuşma (sn)": "Konuşma süresi (saniye).",
    "Beklenen içerik": "İyi bir cevapta olması gerekenler (KI değerlendirmesi için ipucu).",
    "Satır no": "Diyalogdaki sıra: 1, 2, 3 …",
    "Konuşmacı": "Konuşan kişinin adı, ör. Anna.",
    "Cinsiyet": "K veya E (ses üretimi için).",
    "Deste": "Kart destesinin adı, ör. 'Wohnen A1'. Aynı destedeki kartlara aynı ad.",
    "Wort": "Almanca kelime (artikelsiz).",
    "Artikel": "der / die / das (isimse).",
    "Plural": "Çoğul hali, ör. die Tische.",
    "Wortart": "Kelime türü.",
    "Definition": "Basit Almanca tanım (Türkçe değil).",
    "Beispielsatz": "Kelimeyi kullanan kısa örnek cümle.",
    "Türkçe": "Türkçe karşılığı (isteğe bağlı).",
    "Soru ID": "Ör. A1-001, B2-014.",
    "Kısa metin": "Soru için gereken kısa metin (varsa).",
    "Ziel": "Bu görev tipinin amacı (sade Almanca, 1–2 cümle).",
    "Schritte": "Adımlar, her biri ayrı satırda (hücrede Alt+Enter / Cmd+Enter).",
    "Typische Fehler": "Sık yapılan hatalar, her biri ayrı satırda.",
    "Zeitmanagement": "Zaman önerisi, 1–2 cümle.",
    "Redemittel": "Kalıp ifadeler, her biri ayrı satırda (Strateji) / tek ifade (Redemittel sekmesi).",
    "Kategori": "Redemittel grubu, ör. 'Meinung äußern'.",
}

D = "taslak"
EXAMPLES: dict[str, list[dict]] = {
    "single_choice": [
        {
            "Görev ID": "ORNEK-01",
            "Görev tipi": "GEN-MC",
            "Seviye": "A1",
            "Konu": "alltag",
            "Başlık": "Das Verb sein",
            "Soru": "Ich ___ Student.",
            "A": "bin",
            "B": "bist",
            "C": "ist",
            "D": "sind",
            "Doğru": "A",
            "Açıklama": "ich → bin",
            "Hazırlayan": "Kayra",
            "Durum": D,
        },
        {
            "Görev ID": "ORNEK-01",
            "Soru": "Wir ___ aus der Türkei.",
            "A": "bin",
            "B": "ist",
            "C": "sind",
            "D": "seid",
            "Doğru": "C",
            "Açıklama": "wir → sind",
        },
    ],
    "gap_select": [
        {
            "Görev ID": "ORNEK-02",
            "Görev tipi": "GEN-GAP",
            "Seviye": "A2",
            "Konu": "reisen",
            "Başlık": "Mit dem Zug",
            "Metin": "Am Samstag fahre ich [1] dem Zug [2] Hamburg.",
            "Boşluk no": "1",
            "A": "mit",
            "B": "bei",
            "C": "von",
            "Doğru": "A",
            "Hazırlayan": "Kayra",
            "Durum": D,
        },
        {
            "Görev ID": "ORNEK-02",
            "Boşluk no": "2",
            "A": "zu",
            "B": "nach",
            "C": "in",
            "Doğru": "B",
            "Açıklama": "Städte: nach",
        },
    ],
    "match": [
        {
            "Görev ID": "ORNEK-03",
            "Görev tipi": "GEN-MATCH",
            "Seviye": "A1",
            "Konu": "wohnen",
            "Başlık": "In der Wohnung",
            "Sol taraf": "die Küche",
            "Doğru eşi": "Hier kocht man.",
            "Hazırlayan": "Mert",
            "Durum": D,
        },
        {
            "Görev ID": "ORNEK-03",
            "Sol taraf": "das Bad",
            "Doğru eşi": "Hier duscht man.",
        },
        {
            "Görev ID": "ORNEK-03",
            "Sol taraf": "das Schlafzimmer",
            "Doğru eşi": "Hier schläft man.",
        },
        {"Görev ID": "ORNEK-03", "Doğru eşi": "Hier parkt man das Auto."},
    ],
    "category": [
        {
            "Görev ID": "ORNEK-04",
            "Görev tipi": "GEN-MATCH",
            "Seviye": "A1",
            "Konu": "wohnen",
            "Başlık": "der, die oder das?",
            "Kategoriler": "der; die; das",
            "İfade": "Tisch",
            "Doğru kategori": "der",
            "Hazırlayan": "Mert",
            "Durum": D,
        },
        {"Görev ID": "ORNEK-04", "İfade": "Lampe", "Doğru kategori": "die"},
        {"Görev ID": "ORNEK-04", "İfade": "Sofa", "Doğru kategori": "das"},
    ],
    "order": [
        {
            "Görev ID": "ORNEK-05",
            "Görev tipi": "GEN-ORDER",
            "Seviye": "A2",
            "Konu": "freizeit",
            "Başlık": "Satzbau",
            "Soru no": "1",
            "Parça (doğru sırayla)": "Am Wochenende",
            "Hazırlayan": "Kayra",
            "Durum": D,
        },
        {"Görev ID": "ORNEK-05", "Soru no": "1", "Parça (doğru sırayla)": "spiele"},
        {"Görev ID": "ORNEK-05", "Soru no": "1", "Parça (doğru sırayla)": "ich"},
        {"Görev ID": "ORNEK-05", "Soru no": "1", "Parça (doğru sırayla)": "Fußball."},
    ],
    "text_select": [
        {
            "Görev ID": "ORNEK-06",
            "Görev tipi": "GEN-READ",
            "Seviye": "A2",
            "Konu": "alltag",
            "Başlık": "Finde den Fehler",
            "Talimat": "Klicken Sie auf den Satzteil mit dem Fehler.",
            "Parça": "Gestern bin ich",
            "İşaretlenmeli mi?": "Hayır",
            "Hazırlayan": "Ali Eren",
            "Durum": D,
        },
        {"Görev ID": "ORNEK-06", "Parça": "nach Hause", "İşaretlenmeli mi?": "Hayır"},
        {
            "Görev ID": "ORNEK-06",
            "Parça": "gegeht.",
            "İşaretlenmeli mi?": "Evet",
            "Açıklama": "Partizip von gehen: gegangen",
        },
    ],
    "short_answer": [
        {
            "Görev ID": "ORNEK-07",
            "Görev tipi": "GEN-READ",
            "Seviye": "A2",
            "Konu": "hochschule_alltag",
            "Başlık": "Die Bibliothek",
            "Metin": "Die Bibliothek ist von Montag bis Freitag von 9 bis 20 Uhr geöffnet.",
            "Soru": "Wann schließt die Bibliothek?",
            "Kabul edilen cevaplar": "um 20 Uhr; 20 Uhr; um acht Uhr abends",
            "Hazırlayan": "Ali Eren",
            "Durum": D,
        },
    ],
    "open_text": [
        {
            "Görev ID": "ORNEK-08",
            "Görev tipi": "GEN-WRITE",
            "Seviye": "B1",
            "Konu": "hochschule_alltag",
            "Başlık": "E-Mail an die Dozentin",
            "Görev metni": "Sie sind krank und können nicht zum Seminar kommen. Schreiben Sie Ihrer "
            "Dozentin eine E-Mail: Entschuldigung, Grund, Frage nach den Unterlagen.",
            "En az kelime": "80",
            "En çok kelime": "120",
            "Süre (dk)": "20",
            "Hazırlayan": "Ali Eren",
            "Durum": D,
        },
    ],
    "speech": [
        {
            "Görev ID": "ORNEK-09",
            "Görev tipi": "GEN-SPEAK",
            "Seviye": "A2",
            "Konu": "freizeit",
            "Başlık": "Mein Wochenende",
            "Görev metni": "Erzählen Sie: Was machen Sie am Wochenende gern? Warum?",
            "Hazırlık (sn)": "30",
            "Konuşma (sn)": "60",
            "Beklenen içerik": "zwei Aktivitäten, Begründung mit weil",
            "Hazırlayan": "Emir",
            "Durum": D,
        },
    ],
    "hoeren_script": [
        {
            "Görev ID": "ORNEK-10",
            "Satır no": "1",
            "Konuşmacı": "Lena",
            "Cinsiyet": "K",
            "Metin": "Hallo Tom, hast du heute Abend Zeit?",
        },
        {
            "Görev ID": "ORNEK-10",
            "Satır no": "2",
            "Konuşmacı": "Tom",
            "Cinsiyet": "E",
            "Metin": "Leider nicht, ich muss für die Prüfung lernen.",
        },
    ],
    "cards": [
        {
            "Deste": "Wohnen A1",
            "Wort": "Tisch",
            "Artikel": "der",
            "Plural": "die Tische",
            "Wortart": "Nomen",
            "Definition": "ein Möbelstück, an dem man isst oder arbeitet",
            "Beispielsatz": "Der Tisch steht in der Küche.",
            "Seviye": "A1",
            "Konu": "wohnen",
            "Türkçe": "masa",
            "Hazırlayan": "Mert",
            "Durum": D,
        },
    ],
    "placement": [
        {
            "Soru ID": "A1-001",
            "Seviye": "A1",
            "Beceri": "Grammatik",
            "Soru": "Wie ___ du?",
            "A": "heiße",
            "B": "heißt",
            "C": "heißen",
            "D": "heißt ihr",
            "Doğru": "B",
            "Hazırlayan": "Kayra",
            "Durum": D,
        },
    ],
    "strategy": [
        {
            "Görev tipi": "GEN-MC",
            "Başlık": "So lösen Sie Multiple-Choice-Aufgaben",
            "Ziel": "Sie wählen die grammatisch richtige Form.",
            "Schritte": "Lesen Sie den ganzen Satz.\nSuchen Sie das Subjekt.\nPrüfen Sie jede Option.",
            "Typische Fehler": "Nur die Lücke lesen, nicht den ganzen Satz.",
            "Zeitmanagement": "Etwa 30 Sekunden pro Frage.",
            "Hazırlayan": "Kayra",
            "Durum": D,
        },
    ],
    "redemittel": [
        {
            "Kategori": "Meinung äußern",
            "Redemittel": "Meiner Meinung nach …",
            "Seviye": "B1",
            "Görev tipi": "GEN-WRITE",
            "Hazırlayan": "Mert",
            "Durum": D,
        },
    ],
}
# Hören örneği: soru satırı Çoktan seçmeli sekmesinde, diyalog Hören senaryo sekmesinde.
EXAMPLES["single_choice"].append(
    {
        "Görev ID": "ORNEK-10",
        "Görev tipi": "GEN-LISTEN",
        "Seviye": "A2",
        "Konu": "alltag",
        "Başlık": "Keine Zeit",
        "Soru": "Warum hat Tom keine Zeit?",
        "A": "Er arbeitet.",
        "B": "Er lernt.",
        "C": "Er ist krank.",
        "Doğru": "B",
        "Hazırlayan": "Emir",
        "Durum": D,
    }
)

INTRO = [
    ["Fluencify içerik tablosu"],
    [""],
    [
        "Her sekme bir alıştırma biçimidir. Ayrıntılı anlatım: ekip rehberi (aynı klasörde)."
    ],
    ["1. Kendi sekmende, örnek satırların ALTINA yaz. Örnek satırlara dokunma."],
    ["2. Aynı görevin bütün satırlarına aynı Görev ID'yi yaz (ör. MM-001)."],
    ["3. Başlık hücrelerinin üstüne gelince açıklama çıkar (küçük üçgen)."],
    [
        "4. Bitince Durum: taslak. Çapraz kontrol yapan kişi düzeltip 'kontrol edildi' yapar."
    ],
    [
        "5. Satır silme, sütun ekleme, sekme adını değiştirme YOK: kod sekme ve sütun adlarını okur."
    ],
    [
        "6. Resmi TestDaF / Goethe / telc / kitap içeriği kopyalanmaz, çevrilmez. Hepsi özgün olmalı."
    ],
]

HEAD_FILL = PatternFill("solid", fgColor="1F3A5F")
EX_FILL = PatternFill("solid", fgColor="F1F3F5")
WIDE = {
    "Metin",
    "Görev metni",
    "Okuma metni",
    "Schritte",
    "Typische Fehler",
    "Redemittel",
    "Definition",
    "Beispielsatz",
    "Soru",
    "Açıklama",
    "Kısa metin",
    "Talimat",
    "Not",
    "Beklenen içerik",
    "Ziel",
    "Parça (doğru sırayla)",
    "Parça",
    "Doğru eşi",
    "İfade",
    "Kabul edilen cevaplar",
    "Sol taraf",
}


def build(path: Path) -> None:
    wb = Workbook()
    intro = wb.active
    intro.title = "Başla"
    for row in INTRO:
        intro.append(row)
    intro["A1"].font = Font(bold=True, size=14)
    intro.column_dimensions["A"].width = 110

    lists = wb.create_sheet("Listeler")
    columns = {
        "Seviye": LEVELS,
        "Konu": sorted(TOPICS),
        "Durum": list(STATUS),
        "Hazırlayan": AUTHORS,
        "Kontrol eden": REVIEWERS,
        "Beceri": list(SKILLS),
        "Wortart": CARD_TYPES,
        "Evet/Hayır": ["Evet", "Hayır"],
        "Cinsiyet": ["K", "E"],
        "Doğru": ["A", "B", "C", "D"],
        "Artikel": ["der", "die", "das"],
    }
    refs = {}
    for c, (name, values) in enumerate(columns.items(), start=1):
        letter = get_column_letter(c)
        lists.cell(1, c, name).font = Font(bold=True)
        for r, v in enumerate(values, start=2):
            lists.cell(r, c, v)
        refs[name] = f"Listeler!${letter}$2:${letter}${len(values) + 1}"
        lists.column_dimensions[letter].width = 18

    col_list = {
        "Seviye": "Seviye",
        "Durum": "Durum",
        "Hazırlayan": "Hazırlayan",
        "Kontrol eden": "Kontrol eden",
        "Beceri": "Beceri",
        "Wortart": "Wortart",
        "İşaretlenmeli mi?": "Evet/Hayır",
        "Cinsiyet": "Cinsiyet",
        "Doğru": "Doğru",
        "Artikel": "Artikel",
    }
    for tab in TABS:
        ws = wb.create_sheet(tab.title)
        ws.append(tab.columns)
        for c, name in enumerate(tab.columns, start=1):
            cell = ws.cell(1, c)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = HEAD_FILL
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            if name in HELP:
                cell.comment = Comment(HELP[name], "Fluencify")
            ws.column_dimensions[get_column_letter(c)].width = (
                42 if name in WIDE else 15
            )
        for rec in EXAMPLES.get(tab.key, []):
            ws.append([rec.get(c, "") for c in tab.columns])
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                cell.fill = EX_FILL
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B2"
        ws.row_dimensions[1].height = 32

        last = 1000
        for c, name in enumerate(tab.columns, start=1):
            letter = get_column_letter(c)
            source = None
            if name == "Görev tipi" and tab.task_types:
                source = '"' + ",".join(tab.task_types) + '"'
            elif name == "Konu" and tab.key != "cards":
                source = refs["Konu"]
            elif name in col_list:
                source = refs[col_list[name]]
            if source:
                dv = DataValidation(type="list", formula1=source, allow_blank=True)
                dv.error = "Listeden seçin."
                dv.showErrorMessage = name not in (
                    "Konu",
                )  # birden fazla konu (;) yazılabilsin
                ws.add_data_validation(dv)
                dv.add(f"{letter}2:{letter}{last}")

    wb.move_sheet("Listeler", offset=len(wb.sheetnames))
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def main() -> int:
    parser = argparse.ArgumentParser(description="İçerik ekibi Excel şablonu")
    parser.add_argument(
        "--out", type=Path, default=Path("fluencify-icerik-tablosu.xlsx")
    )
    args = parser.parse_args()
    build(args.out)
    print(f"yazıldı: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
