# Fluencify

**Dijital TestDaF hazırlık platformu**: Almanca öğrenenleri A1'den TestDaF'ta TDN 4–5 seviyesine taşımayı hedefleyen, Almanca arayüzlü bir web platformu. Okuma, Dinleme, Yazma ve Konuşma'yı gerçek sınav formatında çalıştırır. Yazma ve Konuşma için ücretsiz açık kaynak yapay zekâ modelleriyle geri bildirim verir. Öğretmen modülü, canlı quiz ve kelime kartları yol haritasındadır.

> Türk-Alman Üniversitesi · INF303 Software Engineering Projekt · WiSe 2026/27

## Durum

P01 (temel altyapı) tamamlandı: kayıt/giriş, Almanca arayüz iskeleti, Docker ve CI çalışıyor. Güncel durum: [docs/STATUS.md](docs/STATUS.md) · İlk demo: **18.12.2026**

## Nereden başlamalı?

| Kim | Ne okumalı |
|---|---|
| Ekibe yeni katılan / Claude ile çalışan | [CLAUDE.md](CLAUDE.md): çalışma ve **Git kuralları** (herkes kendi isminde dalda çalışır) |
| Projeyi anlamak isteyen | [docs/README.md](docs/README.md): doküman ve faz haritası |
| Sıradaki işi arayan | [docs/STATUS.md](docs/STATUS.md) → ilgili `docs/phases/Pxx-*.md` |

## Klasör yapısı

```
docs/
├── README.md, STATUS.md         # harita ve canlı durum
├── 00–06-*.md                   # vizyon, kapsam, içerik modeli, mimari, KI, içerik süreci, demo planı
├── phases/P00…P15-*.md          # faz dosyaları (görevler, kabul kriterleri, devir notları)
├── research/                    # TestDaF sınav analizi
└── ders/                        # ders teslim dokümanları (MS2)
```

```
api/        # FastAPI (Python 3.12): app/, alembic/, tests/
web/        # Next.js (TypeScript): src/app, src/components, messages/de.json
content/    # görev içerikleri (YAML), P02'den itibaren
tools/      # yardımcı scriptler (validate_content.py vb.)
infra/      # veritabanı başlangıç scriptleri
```

## Çalıştırma

Gerekenler: Docker (Mac'te Docker Desktop veya Colima) ve Git.

```bash
cp .env.example .env
docker compose up --build
```

| Adres | Ne |
|---|---|
| http://localhost:3000 | Web arayüzü |
| http://localhost:8000/docs | API dokümantasyonu (Swagger) |
| http://localhost:8000/api/health | Sağlık kontrolü → `{"status":"ok","db":"ok"}` |
| http://localhost:8010 | LanguageTool |

Sık kullanılan komutlar:

```bash
docker compose exec api pytest                 # backend testleri
docker compose exec api ruff check . && docker compose exec api ruff format --check .
docker compose exec api alembic upgrade head   # migrasyonlar (api açılırken otomatik çalışır)
cd web && npm install && npm run lint && npx tsc --noEmit   # frontend kontrolleri (yerelde)
```

- Biri `api/pyproject.toml` dosyasına paket eklediyse: `docker compose up --build`.
- Biri `web/package.json` dosyasına paket eklediyse web konteyneri açılışta paketleri kendisi kurar.
- Proje harici bir diskteyse (`/Volumes/...`) ve Colima kullanıyorsanız, o diski Colima'ya bağlamanız gerekir (`~/.colima/default/colima.yaml` → `mounts`). Yoksa konteynerler klasörü boş görür.

## Teknoloji

Next.js · FastAPI · PostgreSQL · Docker Compose · LanguageTool · Whisper · Piper TTS · ücretsiz kotalı açık LLM'ler
