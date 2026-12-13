# 03 – Mimari

## 1. Genel bakış

3 katmanlı bir web uygulaması. Uzun süren yapay zekâ işleri ayrı bir **worker** sürecinde, asenkron çalışır.

```
Tarayıcı (Next.js, Almanca arayüz)
   │  HTTPS, /api/* → Next.js rewrite (aynı origin, httpOnly cookie)
   ▼
api (FastAPI) ───────────────► PostgreSQL 16
   │  submission kaydeder (status=queued)        ▲
   ▼                                             │
worker (aynı kod, `python -m app.worker`) ───────┘
   ├─► LanguageTool (yerel Docker konteyneri)
   ├─► LLM gateway ──► ücretsiz kotalı sağlayıcı zinciri (Groq → OpenRouter → Cloudflare/Gemini-Gemma → yerel Ollama)
   └─► STT gateway ──► Groq Whisper (ücretsiz kota) → yerel faster-whisper (yedek)

tools/ (çevrimdışı): validate_content · seed_content · tts_generate (Piper) · chart_generate
```

**Neden ayrı bir worker?** Ücretsiz API'ler yavaş veya kotalı olabilir. Bir yazma geri bildirimi 5–40 saniye sürebilir. HTTP isteğini bekletmek yerine istek `202 Accepted` döner, arayüz durumu 2 saniyede bir sorgular. Kuyruk olarak ayrı bir servis (Redis) yerine PostgreSQL kullanılır: `SELECT … FOR UPDATE SKIP LOCKED`. Az parça, az sorun.

## 2. Teknoloji yığını

| Katman | Teknoloji | Not |
|---|---|---|
| Frontend | Next.js 16 (App Router, Turbopack, Cache Components) · React 19 · TypeScript | API farkları için `web/node_modules/next/dist/docs/` |
| UI | Tailwind CSS · shadcn/ui · lucide ikonları | Hızlı ve tutarlı bileşenler |
| i18n | next-intl (`de` varsayılan) | Tüm metinler `web/messages/de.json` dosyasında |
| Veri çekme | TanStack Query | Sorgulama (polling) ve önbellek |
| Sürükle-bırak | dnd-kit | `order`, `match` tipleri |
| Grafik | Recharts | İlerleme paneli |
| Ses | MediaRecorder API, özel `<AudioPlayer>` | Tek dinleme modunda ileri/geri sarma kapalı |
| Backend | FastAPI · Python 3.12 · Pydantic v2 | OpenAPI otomatik üretilir |
| ORM / migrasyon | SQLAlchemy 2.0 · Alembic | |
| Veritabanı | PostgreSQL 16 | Görev içeriği `JSONB` olarak tutulur |
| Dilbilgisi kontrolü | LanguageTool (Docker, ör. `erikvl87/languagetool`) | Kurala dayalı Almanca hata tespiti |
| LLM | Sağlayıcıdan bağımsız, OpenAI uyumlu istemci (`httpx`) | Bkz. [04](04-yapay-zeka-stratejisi.md) |
| STT | Groq Whisper large-v3 (ücretsiz kota) / faster-whisper (yerel yedek) | |
| TTS (çevrimdışı) | Piper (MIT) | Dinleme kayıtlarının üretimi |
| Ses dönüştürme | ffmpeg | webm/mp4 → wav 16 kHz mono |
| Çalıştırma | Docker Compose | `docker compose up` ile her şey ayağa kalkar |
| CI | GitHub Actions | ruff, pytest, eslint, tsc, `validate_content` |
| E2E (P07) | Playwright | Demo akışlarının smoke testleri |

## 3. Depo yapısı

```
fluencify_code/
├── CLAUDE.md
├── docker-compose.yml          # web, api, worker, db, languagetool
├── .env.example
├── .github/workflows/ci.yml
├── docs/                       # planlama (bu klasör)
├── content/                    # YAML görevler, sınav setleri, rubrikler, medya (bkz. 02)
├── tools/
│   ├── validate_content.py
│   ├── seed_content.py
│   ├── tts_generate.py         # Piper ile diyalog/sunum sesleri
│   └── chart_generate.py       # SCH-2 / LES-7 grafikleri (matplotlib, veriden)
├── api/
│   ├── pyproject.toml
│   ├── alembic/
│   ├── app/
│   │   ├── main.py
│   │   ├── worker.py
│   │   ├── core/               # config, db session, security (JWT, bcrypt), errors
│   │   ├── auth/               # router · service · models · schemas
│   │   ├── content/            # Task/ExamSet modelleri, içerik Pydantic şeması, katalog API
│   │   ├── attempts/           # deneme, cevaplar, otomatik puanlama (scoring/)
│   │   ├── submissions/        # yazma/konuşma gönderimleri, durum makinesi, geri bildirim
│   │   ├── ai/                 # llm_gateway, providers/, stt_gateway, languagetool, prompts/, rubric
│   │   ├── exams/              # sınav oturumu motoru, tahmini puan
│   │   ├── progress/           # panel istatistikleri
│   │   └── classes/            # P08
│   └── tests/
└── web/
    ├── package.json
    ├── messages/de.json        # tüm arayüz metinleri (next-intl, dil yönlendirmesi yok)
    ├── src/proxy.ts            # korumalı yollar (Next 16'da middleware → proxy)
    ├── src/i18n/request.ts     # sabit dil: de
    ├── src/app/
    │   ├── (auth)/login, register
    │   ├── (app)/dashboard, profil, fortschritt (+ aşağıdakiler)
    │   ├── ueben/              # görev kataloğu ve alıştırma
    │   ├── aufgabe/[id]/       # görev çözme ekranı
    │   ├── pruefung/[sessionId]/   # sınav simülasyonu
    │   └── klasse/             # P08
    ├── src/components/
    │   ├── ui/                 # shadcn
    │   ├── items/              # SingleChoice, GapSelect, Order, Match, Category, TextSelect, ShortAnswer
    │   ├── stimulus/           # TextStimulus, AudioPlayer, ChartImage, SlideView
    │   ├── writing/            # Editor, WordCounter, UmlautBar, FeedbackView
    │   ├── speaking/           # Recorder, SopiFlow (hazırlık → kayıt), SpeechFeedbackView
    │   └── exam/               # ExamShell, TaskTimer, ProgressStepper
    └── src/lib/                # api client, auth, types (OpenAPI'dan üretilir)
```

## 4. Veri modeli

### Demo tabloları

| Tablo | Önemli alanlar |
|---|---|
| `users` | id (uuid), email (unique), password_hash, display_name, role (`lernende`/`lehrkraft`/`admin`), failed_logins, locked_until, target_tdn, target_tdn_by_skill (jsonb, bölüm hedefi), exam_date, self_level (A1–C1), created_at |
| `tasks` | id (text, içerikteki id), task_type, exam_format (`digital`/`papier`/null), skill, level, topics (text[]), title, content (jsonb, tüm YAML), review_status, is_example, active (silinen görev `false` olur), content_hash, updated_at |
| `exam_sets` | id, kind, section, exam_format, title, task_ids (text[]), rules (jsonb), content, active, content_hash |
| `strategy_cards` | id (görev tipi kodu, ör. LES-3), content (jsonb), active, content_hash |
| `attempts` | id, user_id, task_id, mode (`practice`/`exam`/`assignment`), exam_session_id?, assignment_id?, started_at, submitted_at, raw_score, max_score, status |
| `item_responses` | id, attempt_id, item_id, response (jsonb), is_correct, points, max_points, needs_review |
| `submissions` | id, attempt_id, kind (`writing`/`speaking`), text, audio_path?, transcript?, duration_sec?, status, attempts_count, error_code?, locked_at?, created_at, finished_at? |
| `feedback` | id, submission_id, score (0–5), criteria (jsonb: kritere göre puan ve yorum), summary, improved_version, provider, model, latency_ms, from_cache, created_at |
| `error_annotations` | id, feedback_id, start, end, category (`grammatik`/`rechtschreibung`/`zeichensetzung`/`wortschatz`/`kohaerenz`/`aufgabe`), source (`languagetool`/`llm`), original, suggestion, explanation |
| `feedback_reports` | id, submission_id, user_id, reason (`bewertung`/`fehlermarkierung`/`unverstaendlich`/`sonstiges`), comment?, created_at ("Feedback melden", P04-T07) |
| `speech_metrics` | submission_id, words_per_minute, pause_count, long_pause_count, filler_count, mean_word_confidence, speaking_time_ratio |
| `exam_sessions` | id, user_id, exam_set_id, current_index, current_deadline, started_at, finished_at, raw_score, scaled_score, tdn |
| `ai_cache` | key (prompt + model + girdi hash'i), response (jsonb), created_at |

### `submissions.status` durum makinesi

```
queued ─► transcribing (yalnızca speaking) ─► analyzing ─► done
   │             │                               │
   └─────────────┴───────────► failed ◄──────────┘
                                 │ retry (attempts_count < 3) ─► queued
```

### Sonraki fazların tabloları

- **P08:** `classes`, `class_members`, `assignments`, `assignment_targets`
- **P10:** `units`, `lessons`, `lesson_progress`
- **P18:** `placement_attempts`, `placement_answers`; `users.level`, `users.level_source`
- **P19:** `study_preferences`, `study_plans`, `plan_items`; plan algoritması `api/app/planning/`
- **P11:** `decks`, `cards`, `card_reviews` (SRS durumu)
- **P12:** `live_quizzes`, `live_quiz_players`, `live_quiz_answers`, `xp_events`, `badges`
- **P13:** `task_drafts`, `feedback_overrides`

## 5. API (v1, özet)

| Metot ve yol | Açıklama |
|---|---|
| `POST /api/auth/register` · `POST /api/auth/login` · `POST /api/auth/logout` · `GET /api/auth/me` | JWT httpOnly cookie |
| `GET /api/tasks?skill=&level=&task_type=&topic=` | Katalog (cevap anahtarı yok) |
| `GET /api/tasks/{id}` | Görev; cevaplar ve açıklamalar **asla** gönderilmez |
| `POST /api/attempts` `{task_id, mode}` | Deneme başlatır. `mode: exam` iken aynı görevde açık sınav denemesi varsa onu döndürür (200), dinleme durumu korunur (P03-T03) |
| `POST /api/attempts/{id}/audio/{stimulus_id}/played` | Sesin ilk çalınma anını `attempts.audio_played_at`'e yazar (bir kez, idempotent). Sınav modunda tek dinleme kuralı |
| `GET /api/tasks/{id}/transcripts` | Ses/video transkriptleri (alıştırma modunda dinledikten sonra). Açık sınav denemesi varken 403 `TRANSCRIPT_LOCKED` |
| `POST /api/attempts/{id}/submit` `{responses}` | Otomatik puanlar. Alıştırma modunda çözüm ve açıklamaları döner. |
| `POST /api/submissions/writing` `{attempt_id, text}` | 202 + submission id |
| `POST /api/submissions/speaking` (multipart: audio) | 202 + submission id (≤ 10 MB, ≤ 3 dk) |
| `GET /api/submissions/{id}` | Durum + (hazırsa) geri bildirim |
| `POST /api/submissions/{id}/retry` | Başarısız gönderimi yeniden kuyruğa alır |
| `POST /api/submissions/{id}/report` `{reason, comment?}` | "Feedback melden": geri bildirimi gerekçeyle bildirir (201; yalnızca `done` iken) |
| `GET /api/exam-sets` · `POST /api/exam-sessions` `{exam_set_id}` | Sınav başlatır |
| `GET /api/exam-sessions/{id}/current` | Geçerli görev + sunucu tarafı son süre |
| `POST /api/exam-sessions/{id}/answer` · `POST /api/exam-sessions/{id}/next` | Cevap kaydeder ve ilerler (geri dönüş yok) |
| `GET /api/exam-sessions/{id}/result` | Ham puan, tahmini 0–20, TDN, çözümler |
| `GET /api/progress/summary` | Panel verisi |
| `GET /api/strategies/{task_type}` | Strateji kartı |
| `GET /media/...` | Statik medya (ses, görsel, grafik): `content/media/` klasörü, Range destekli. Web `next.config.ts` ile aynı kökten iletir; görev API'si `src`'yi `/media/...` adresi olarak verir |

**Süre kuralı sunucu tarafındadır:** Sınav modunda her görevin `current_deadline` değeri sunucuda tutulur. Süresi geçen cevap (5 sn tolerans) kabul edilmez ve oturum otomatik olarak sonraki göreve geçer. İstemcideki sayaç yalnızca gösterim içindir.

## 6. Güvenlik ve gizlilik

- Şifreler bcrypt ile saklanır (12 tur). JWT 60 dakika geçerlidir ve httpOnly + SameSite=Lax cookie içinde taşınır. 5 hatalı girişte 5 dakika kilit uygulanır.
- Cevap anahtarları yalnızca sunucuda kalır. `GET /tasks` yanıtında `answer`, `accepted`, `explanation` alanları her zaman çıkarılır.
- Ses dosyaları transkripsiyondan sonra silinir. Yalnızca transkript ve metrikler saklanır.
- API anahtarları yalnızca `.env` dosyasında durur, repoya girmez (`.env.example` şablon olarak verilir).
- Ücretsiz kotalı sağlayıcılara yalnızca öğrenci metni gönderilir, kişisel veri (isim, e-posta) gönderilmez. Bazı ücretsiz kotalar veriyi model geliştirmede kullanabilir. Bu durum gizlilik notunda belirtilir (P14'te KVKK değerlendirmesi).

## 7. Ortam değişkenleri (`.env.example`)

```
DATABASE_URL=postgresql+psycopg://fluencify:fluencify@db:5432/fluencify
JWT_SECRET=change-me
CONTENT_INCLUDE_DRAFTS=false
LANGUAGETOOL_URL=http://languagetool:8010
LLM_PROVIDER_CHAIN=groq,groq_alt,cloudflare,openrouter,ollama   # sırayla denenir (P04-T09)
GROQ_API_KEY=
OPENROUTER_API_KEY=
CLOUDFLARE_ACCOUNT_ID=
CLOUDFLARE_API_TOKEN=
OLLAMA_BASE_URL=
LLM_MODEL_MAP_FILE=api/app/ai/models.yaml               # sağlayıcı → model adı eşlemesi
STT_PROVIDER_CHAIN=groq,local
AI_CACHE_ENABLED=true
DEMO_MODE=false                                         # true: önbellekte yanıt varsa API çağrılmaz
```

## 8. Çalıştırma

- **Geliştirme:** `docker compose up` → web `localhost:3000`, api `localhost:8000/docs`. İlk kurulum: `docker compose exec api alembic upgrade head && python tools/seed_content.py`.
- **Demo:** Sunum bilgisayarında Docker Compose ile yerel olarak çalışır (herkese açık yayın yok). `DEMO_MODE=true` ve önceden ısıtılmış `ai_cache` ile internet veya kota sorununa karşı güvence sağlanır (P07).
- **Sonrası (P14):** Okul pilotu için sunucuya yayın, HTTPS (nginx/Caddy), yedekleme.

## 9. Kodlama kuralları

- **Python:** ruff (lint + format), tip ipuçları zorunlu. Katmanlar: router → service → repository. Servisler HTTP bilmez.
- **TypeScript:** strict mode, eslint + prettier. API tipleri OpenAPI'dan üretilir (`openapi-typescript`).
- **Testler:** Her servis için birim testi. Dış servisler (LLM, STT, LanguageTool) testlerde **mock**lanır, CI hiçbir zaman gerçek API'ye çıkmaz.
- **Commit ve PR:** başlık `P03-T04: Kurzantwort-Bewertung`. PR açıklamasında kabul kriterlerinin işaretli listesi bulunur. En az bir kişi inceler.
- **Arayüz metinleri** yalnızca `de.json` dosyasında durur. Anahtar biçimi: `bereich.komponente.text` (ör. `exam.timer.remaining`).
