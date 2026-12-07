# Fluencify

**Dijital TestDaF hazırlık platformu**: Almanca öğrenenleri A1'den TestDaF'ta TDN 4–5 seviyesine taşımayı hedefleyen, Almanca arayüzlü bir web platformu. Okuma, Dinleme, Yazma ve Konuşma'yı gerçek sınav formatında çalıştırır. Yazma ve Konuşma için ücretsiz açık kaynak yapay zekâ modelleriyle geri bildirim verir. Öğretmen modülü, canlı quiz ve kelime kartları yol haritasındadır.

> Türk-Alman Üniversitesi · INF303 Software Engineering Projekt · WiSe 2026/27

## Durum

Planlama tamamlandı, kodlama başlıyor. Güncel durum: [docs/STATUS.md](docs/STATUS.md) · İlk demo: **18.12.2026**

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
├── phases/P00…P14-*.md          # faz dosyaları (görevler, kabul kriterleri, devir notları)
├── research/                    # TestDaF sınav analizi
└── ders/                        # ders teslim dokümanları (MS2)
```

Kod klasörleri (`api/`, `web/`, `content/`, `tools/`) P01'de oluşturulacak ([docs/phases/P01-temel-altyapi.md](docs/phases/P01-temel-altyapi.md)).

## Teknoloji

Next.js · FastAPI · PostgreSQL · Docker Compose · LanguageTool · Whisper · Piper TTS · ücretsiz kotalı açık LLM'ler
