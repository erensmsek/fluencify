"""İçerik ekibinin Google Sheets tablosunu YAML'a çevirir (repo kökünden).

    python tools/sheet_to_yaml.py --sheet <TABLO_ID>        # herkese açık tabloyu indirir
    python tools/sheet_to_yaml.py --xlsx tablo.xlsx         # elle indirilmiş Excel dosyası
    python tools/sheet_to_yaml.py --csv-dir indirilen/      # elle indirilmiş CSV'ler
    python tools/sheet_to_yaml.py --sheet <ID> --out /tmp/x # content/ yerine başka klasöre

Sonra: python tools/validate_content.py
Tablo yapısı ve kurallar: api/app/content/sheet_import.py, docs/icerik-ekibi-rehberi.md
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "api"))

from app.content.sheet_import import export, fetch_sheet, read_dir, read_xlsx  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sheets içerik tablosu → content/ YAML"
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--sheet", help="Google Sheets dosya kimliği (URL'deki /d/<ID>/)")
    src.add_argument(
        "--xlsx", type=Path, help="indirilmiş tablo (Dosya → İndir → Excel)"
    )
    src.add_argument("--csv-dir", type=Path, help="sekme başına bir CSV dosyası")
    parser.add_argument(
        "--out", type=Path, default=ROOT / "content", help="varsayılan: content/"
    )
    args = parser.parse_args()

    if args.sheet:
        sheets = fetch_sheet(args.sheet)
    elif args.xlsx:
        sheets = read_xlsx(args.xlsx)
    else:
        sheets = read_dir(args.csv_dir)
    report = export(sheets, args.out)

    for line in report.written:
        print(f"yazıldı   {line}")
    for line in report.skipped:
        print(f"atlandı   {line}")
    for line in report.errors:
        print(f"HATA      {line}")
    print(
        f"\n{len(report.written)} dosya yazıldı, {len(report.skipped)} atlandı, "
        f"{len(report.errors)} hata. Sonra: python tools/validate_content.py"
    )
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
