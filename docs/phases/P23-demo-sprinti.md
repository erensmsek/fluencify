# P23 – Demo sprinti (14–17.12.2026): 7 paralel akış

> **Karar (2026-12-13, Eren Şimşek):** Ders sunumu (18.12) için demo sonrası fazların bir kısmı **küçük, çalışan "vitrin" sürümleriyle** demoya çekildi: öğretmen modülü, Kahoot tarzı canlı quiz, kâğıt TestDaF, kelime kartları, seviye testi, konu anlatımları, "Heute" ana sayfası. Büyük kısımlar demo sunumunda **gelecek vizyonu** olarak anlatılır (§6). 7 kişinin hepsi Claude ile, kendi dalında, aynı anda çalışır.

> **17.12 12:00'den sonra: kod dondu, test günü (13:00–18:00).** Her kişinin test listesi: **[docs/test-gunu-17-12.md §3](../test-gunu-17-12.md#3-kontrol-listeleri)** (kayra, erenbag, mert, emir, ali; eren ve yigithan test etmez). Demo hesapları ve sunum akışı: [SUNUM.md](../../SUNUM.md). Hatalar [P07 Devir notları](P07-demo-hazirligi.md)'na; yalnızca kritik hatalar düzeltilir.

## 1. Amaç

17.12 12:00'deki kod dondurmaya kadar: demo çekirdeği gerçek içerikle dolu, vitrin sürümleri uçtan uca çalışıyor, demo hesapları dolu görünüyor (P24).

## 2. Takvim ve Claude pencereleri

> **Claude kullanım limiti:** Ücretli planlarda Claude kullanımı yaklaşık **5 saatlik pencerelerle** sınırlı (ayrıca haftalık üst sınır var). Bu yüzden gün 3 pencereye bölündü ve her pencereye **tek, küçük bir iş** kondu. Takvim Pro planı varsayar.

| Pencere | Saat | Commit |
|---|---|---|
| **P1** | 09:00 – 14:00 | 13:30 |
| **P2** | 14:00 – 19:00 | 18:30 |
| **P3** | 19:00 – 24:00 | 23:30 |

**Pencere kuralları (herkes):**
1. Her pencerede yalnızca aşağıdaki tablodaki o işi yaptır; iş büyükse parçala.
2. Uygulamadaki kullanım göstergesi %80'i geçince Claude'a **"limit doluyor"** yaz. Claude testleri çalıştırır, çalışan noktada commit'ler (yarımsa mesajda `WIP`), faz dosyasının Devir notlarına "Sonraki pencerede: …" yazar.
3. Yeni pencerede Claude önce `git status` ve o notu okur, oradan devam eder.
4. Limit erken dolarsa pencerenin kalanında insan işleri yapılır: tarayıcıda kontrol, ses dinleme, mikrofon testi, metin okuma.
5. 14.12 sabahı herkes kalan **haftalık** kullanımına bakar; azsa eren'e yazar.

**Ortak saatler:**

| Ne zaman | Ne | Sebep |
|---|---|---|
| Her gün 21:00 | Gruba tek satır: "bitti / takıldım" | Takılmayı aynı akşam fark etmek |
| 14.12 13:00 | Kurulum bitmiş, http://localhost:3000 açılıyor | Öğleden sonra herkes göreve başlar |
| **14.12 18:30** | **P08-T01 (Lehrkraft rolü) PR'ı** (yigithan) | Ali Eren'in sunum modu ve Kahoot buna dayanır; eren aynı akşam birleştirir |
| **15.12 18:30** | **Ara PR** (o ana kadar bitenler) | Migrasyonlar erken `main`'e girer; eren P3'te birleştirir |
| **16.12 18:00** | **Son PR** (+ kendi modülünün `seed_demo`'su) | eren akşam birleştirir; P24 sabah bunların üstüne kurulur |
| 16.12 ~20:00 – 17.12 10:00 | P15 UI cilası (erenbag), güncel `main` üzerinden | Herkesin işi `main`'deyken cilalanır |
| 17.12 08:00 – 11:00 | P24 demo verisi (yigithan) | Bütün `seed_demo`'lar `main`'de |
| **17.12 12:00** | **Kod dondurma.** Sonrası: prova, yedek video (P07-T06/T07) | Son dakika değişikliği demoyu bozmasın |


> **Karar (2026-12-13 gece, Eren Şimşek + Yiğithan):** Yiğithan şehir dışında, yalnızca **Claude Code bulut oturumlarıyla** çalışıyor (yerel Docker yok, Pro planı yetiyor). Bu yüzden A1/A4 iş bölümü değişti: **kodu yiğithan yazar** (A4 + P21'in YAML dönüşümü), **eren yerel test eder ve revizyon listesi çıkarır** (Docker, migrasyon, seed, tarayıcı, telefonla canlı quiz). yiğithan'ın test kapısı GitHub CI'dır (her push'ta Postgres'li pytest + web lint/tsc/build). Bulgular PR yorumu olarak yazılır, düzeltmeyi yiğithan yapar; eren yalnızca kendi dalında düzeltir.

**Kişi × pencere tablosu:**

| Zaman | eren (A1) | kayra (A2) | erenbag (A3) | yigithan (A4) | mert (A5) | emir (A6) | ali (A7) |
|---|---|---|---|---|---|---|---|
| 14.12 P1 | ✅ Strateji kartları 1–7 · Lesen format incelemesi | Kurulum | SCH-1 görevleri | P08-T01 rol (bulut, CI) | Kurulum | Kurulum · seviye belgesi 10:00'a kadar `content-inbox/emir/` | Kurulum |
| 14.12 P2 | ✅ Kartlar 8–16 → PR #20 (main'de) | HOE-1, HOE-4 (senaryo + ses) | SCH-2 + grafikler | **P08-T01 → PR 18:30** | P11-T01 veri modeli | P18 model + sorular | P16-T01 + profil seçimi |
| 14.12 P3 | **P08-T01 yerel test** → bulgular PR yorumu · birleştir · kurulum yardımı | HOE-6, HOE-7 | Denetim (`check`) | P08-T02 sınıf + kod · T01 bulgularını düzelt | 6 destenin aktarımı | P18 test ekranı | P16 katalog filtresi |
| 15.12 P1 | P21 hazırlığı: Drive teslimleri → `content-inbox/<kişi>/` · P08-T02 yerel test | Ses düzeltmeleri | Kalibrasyon koşusu | P08-T03/T04 ödev | P11-T02 tekrar | Seviye kaydı + öneri | P16-T03 LV görevleri |
| 15.12 P2 | (akşam için sakla) | Hören → **ARA PR** | Kalibrasyon → **ARA PR** | P08-T05 → **ARA PR** | P11-T03 Lernen → **ARA PR** | P22 model + API → **ARA PR** | P16-T04 kâğıt mod → **ARA PR** |
| 15.12 P3 | Ara PR'ları test et + birleştir (0010 zinciri) | SPR-1, SPR-2 | Kalibrasyon · cila ekran listesi | P12-T01 + T02 sunucu · ara PR bulguları | P20 "Heute" | P22 ekran + anlatım 1 | P13-T04 sunum modu |
| 16.12 P1 | P12 canlı quiz yerel test (2–3 telefon) · P21 dönüşümünü incele | SPR-3 · mikrofon testi | Kalibrasyon düzeltme | P12-T02 + T03 tahta | P20 bitir + demo verisi | Anlatım 2–3 + mini kontrol | Sunum modu + demo verisi |
| 16.12 P2 | P21 format incelemesi + revizyon | **SON PR 18:00** | **SON PR 18:00** (kısa tut) | P12-T04 telefon → **SON PR** | **SON PR 18:00** | Demo verisi → **SON PR** | **SON PR 18:00** |
| 16.12 P3 | Son PR'ları birleştir | – | P15 UI cilası (~20:00) | **P21 dönüşümü** (`content-inbox` → YAML) → PR · son PR bulguları | – | – | – |
| 17.12 08–12 | P24'ü demo bilgisayarında çalıştır · son birleştirmeler · **12:00 dondurma** | – | Cila → PR 10:00 | P24 demo verisi → PR 11:00 | – | – | – |

**Yetişmezse ilk kesilecekler:** kayra: her tipten 2 görev · erenbag: SCH C1 sürümü, cilada 2 ekran · yigithan: P08-T05 basit liste, P12-T04 sıralama sona · mert: 3 deste, "Heute"de 2 kural · emir: 3. konu anlatımı · ali: tek LV görevi. Bir iş yetişmeyecekse 21:00 mesajında söylenir, sıradakine geçilir; yetişmeyen kısım sunumda vizyon olarak anlatılır.

## 3. Akışlar (her satır bir kişi, aynı anda yürür)

Vitrin = gösterilecek kadar küçük ama gerçekten çalışan sürüm. Listede olmayan görevler bu sprintte **yapılmaz** (§6).

| Akış | Kişi (dal) | Görevler (sırayla) | Kendi klasörleri |
|---|---|---|---|
| **A1 İçerik: Lesen + koordinasyon** | eren | ✅ P03-T07 Lesen içeriği + `lesen-sim-01` (13.12; format incelemesi) · ✅ P03-T09 strateji kartları (16) · **A4'ün yerel testi ve revizyon listesi** · P21: Drive → `content-inbox/` ve format incelemesi · PR'ları `main`'e almak | `content/testdaf/lesen/`, `content/strategies/`, `tools/` |
| **A2 İçerik: Hören + Sprechen** | kayra | P03-T08 Hören (HOE-1/4/6/7 × 2–3, Piper sesleri, **her sesi dinleyip onaylama**) · P05-T08 Sprechen (SPR-1/2/3 × 2–3) · P05-T01 süreler, P05-T02 tarayıcıda mikrofon testi | `content/testdaf/hoeren/`, `content/testdaf/sprechen/`, `content/media/`, `tools/prompts/HOE-*`, `SPR-*` |
| **A3 İçerik: Schreiben + UI cilası** | erenbag | P04-T08 Schreiben (SCH-1/2 × 2–3, grafikler) · P04-T02/T05 kalibrasyon · **P15 cilası** (16.12 akşam – 17.12 10:00, en çok gösterilen 3–4 ekran) | `content/testdaf/schreiben/`, `content/calibration/`; cilada yalnızca seçilen ekranların stil dosyaları |
| **A4 Öğretmen + Kahoot + demo verisi** | yigithan | **P08-T01** rol (14.12 akşam `main`'e) · P08-T02 sınıf + katılım kodu · P08-T03/T04 ödev · P08-T05 sonuç tablosu · **P12 vitrin:** T01 quiz tanımı (5–10 soru, mevcut sorulardan) · T02 canlı oturum (WebSocket) · T03 tahta ekranı · T04 telefon ekranı (PIN + takma ad, sıralama) · **P24 demo verisi** (17.12 08:00–11:00) · **P21 dönüşümü** (16.12 akşam) | `api/app/classes/`, `api/app/quiz/`, `web/src/app/(app)/lehrkraft/`, `web/src/app/quiz/`, `api/app/demo/` |
| **A5 Kartlar + Heute** | mert | **P11 vitrin:** T01 veri modeli + Mert'in 6 destesinin aktarımı (`content-inbox/mert/`) · T02 basit tekrar ("Gewusst / Nochmal") · T03 "Lernen" modu (kart çevirme) · **P20 vitrin:** bugün listesi basit kurallarla (P19 algoritması yok), `/dashboard`'da | `api/app/cards/`, `content/decks/`, `web/src/app/(app)/karteikarten/`, `web/src/components/heute/` |
| **A6 Seviye testi + konu anlatımları** | emir | **P18 vitrin:** 15–20 soruluk test (Emir'in teslimindeki seviye soruları), `users.level`'a yazma, kayıttan sonra teklif · **P22 vitrin:** model + API + ekranlar + 3 interaktif anlatım (ör. Konnektoren, Passiv, Grafik beschreiben) + sonunda mini kontrol | `api/app/placement/`, `content/einstufung/`, `api/app/erklaerungen/`, `content/erklaerungen/`, `web/src/app/(app)/einstufung/`, `web/src/app/(app)/erklaerungen/` |
| **A7 Kâğıt TestDaF + sunum modu** | ali (Ali Eren) | **P16 vitrin:** T01 kurallar (LV) · T02 profilde "digital / papierbasiert" seçimi + katalog filtresi · T03 1–2 LV görevi · T04 kâğıt sınav modu (bölüm süresi, bölümde serbest gezinme) ile kısa LV seti · **P13-T04 sunum modu** ("Präsentieren") | `content/papier/`, `web/src/components/exam/papier-*`, `web/src/components/present/` |

Her akış ayrıca **P24 için kendi modülünün demo verisini** yazar: `api/app/<modül>/demo_data.py` içinde `seed_demo(db, users)` (bkz. P24-T02).

## 4. Çakışmayı önleme kuralları (herkes, Claude dahil)

1. **Yalnızca kendi akışının görevleri ve kendi klasörleri.** Başka bir akışın dosyasına dokunmak gerekiyorsa önce eren'e sor.
2. **STATUS.md'yi akış sahipleri değiştirmez** (7 kişi aynı dosyada çakışır). Görev durumu yalnızca kendi faz dosyasındaki `[ ]` / `[~]` / `[x]` işaretleriyle ve **Devir notları** ile takip edilir. STATUS.md'yi eren günceller.
3. **Ortak dosyalar** (çakışma çıkabilir, eren birleştirirken çözer): `web/messages/de.json` (her akış **kendi üst anahtarını** ekler: `lehrkraft`, `quiz`, `karteikarten`, `heute`, `einstufung`, `erklaerungen`, `papier`, `praesentation`), `api/app/main.py` (router satırı), menü (`web/src/components/layout/app-header.tsx`, tek satır).
4. **Veritabanı migrasyonu:** dosya adı `0010_<akış>_<konu>.py` (ör. `0010_a4_classes.py`), `down_revision = "0009_user_goals"`. Birden çok akış 0010 açacağı için **birleştirirken eren zinciri sıraya koyar** (`down_revision`'ları ardışık yapar). Kendi dalında `alembic upgrade head` çalışıyor olmalı.
5. **Yapay zekâ:** yalnızca `api/app/ai/` gateway'i, yalnızca ücretsiz açık modeller. Arayüz metinleri `de.json`'dan ve "Sie" ile. KI puanları "KI-Einschätzung" etiketli.
6. **Her görevin sonunda:** testler (pytest/ruff, web lint/tsc/test), Claude'un "Şimdi kontrol etmen gerekenler" listesi, kişinin tarayıcıda gözle kontrolü, sonra commit (`P08-T02: Klassen und Beitrittscode`).
7. **Push yalnızca kendi dalına**, akış bitince **PR** (`<dal> → main`). Kimse `main`'e merge etmez; PR'ları eren alır.

## 5. Kurulum (her kişinin Claude'u yapar)

Kişinin elle yaptığı: Claude masaüstü uygulamasını kurmak ve giriş yapmak, GitHub hesabı açmak (yoksa) ve eren'in gönderdiği **repo davetini kabul etmek**, gerekiyorsa kendi ücretsiz API anahtarlarını `.env`'e yapıştırmak (aşağıda). Gerisini (Git, GitHub CLI, Docker/Colima, Node, depo, dal, `.env`, `docker compose up`, migrasyon, seed, testler) kişiye özel başlangıç prompt'uyla Claude yapar; her kurulumdan önce kişiye sorar.

- Repo: `https://github.com/erensmsek/fluencify` (özel).
- `.env`: `cp .env.example .env`. Anahtarsız da çalışır (yazma/konuşma geri bildirimi `LLM_UNAVAILABLE` verir).
- **Telefondan veya alan adından test:** Next geliştirme sunucusu `localhost` dışındaki adreslerden gelen sayfa dosyalarını engeller (sayfa açılır, düğmeler çalışmaz). `.env`'e `ALLOWED_DEV_ORIGINS=<IP veya alan adı>` yazıp `docker compose up -d` yap. Mikrofon ve "Link kopieren" yalnızca HTTPS veya `localhost`'ta çalışır; telefonda deneyeceksen Cloudflare Tunnel gibi HTTPS bir adres gerekir. Eren demo/test sırasında `fluencify.smsekdev.com` adresini kendi Mac'inden açar; site yalnızca o zamanlarda açıktır.
- **API anahtarları kişiseldir.** Ücretsiz kotalar anahtar başına sayılır; ortak anahtar 7 kişinin kullanımını tek kotada toplar (Groq günlük kotası tek kişinin içerik üretiminde bile doldu). Bu yüzden **herkes kendi anahtarını alır, kimse `.env`'ini paylaşmaz.**
  - Gerekli: **eren, kayra, erenbag, yigithan** (içerik denetimi, Schreiben/Sprechen geri bildirimi, kalibrasyon, `warm_cache`). Gerekmez: mert, emir, ali (kartlar, seviye testi, anlatımlar, kâğıt sınav yapay zekâ kullanmaz).
  - `GROQ_API_KEY` (zorunlu): console.groq.com → API Keys → Create API Key. Ses tanıma (Whisper) da bu kotayı kullanır.
  - `OPENROUTER_API_KEY` (yedek): openrouter.ai → Keys → Create Key.
  - `CLOUDFLARE_ACCOUNT_ID` + `CLOUDFLARE_API_TOKEN` (yedek): dash.cloudflare.com → Workers AI (Account ID) ve profil → API Tokens → "Workers AI" şablonu.
  - Groq kotası dolunca gateway sırayla yedeklere geçer (`LLM_PROVIDER_CHAIN=groq,groq_alt,cloudflare,openrouter,ollama`).
  - **Anahtar asla commit'lenmez, sohbete veya mesaja yazılmaz**; kişi `.env` dosyasını kendisi düzenler. Claude `.env`'i okumaz, yalnızca alanların dolu/boş olduğunu ve etkin sağlayıcı adlarını kontrol eder.
  - Demo bilgisayarındaki (eren) anahtarlar demoya saklanır; 17.12'de yanıtlar `warm_cache` ile önbelleğe alınır.
- Kontrol: http://localhost:3000 açılıyor, kayıt olunabiliyor.
- Windows'ta Docker Desktop (WSL 2), macOS'ta Colima veya Docker Desktop. Docker'sız çalışılmaz (veritabanı, LanguageTool, API konteynerde).

**İçerik akışları (A1–A3) için:** Görev üretim aracı hazır: `tools/generate_task.py` (kullanım: [P03 devir notları](P03-lesen-hoeren.md#devir-notları), docs/05 §2). Yeni görev tipi için önce `tools/prompts/<KOD>.md` yazılır (LES-*.md örnek). Groq ücretsiz kotası günde ~7 uzun görevde doluyor ve ücretsiz modellerin taslakları zayıf. Bu yüzden önerilen yol: görevi Claude doğrudan YAML olarak yazar (`content/_examples` ve `content/testdaf/lesen` örnek), sonra `python3 tools/generate_task.py check <dosya> --promote` ile denetlenir (şema, LanguageTool, başka modelle çözüm testi). Hören sesleri `tools/tts_generate.py`, grafikler `tools/chart_generate.py` ile (Docker `tools` profili).

## 6. Demoya alınmayanlar → sunumda "Vizyon / yol haritası"

| Faz | Vizyonda anlatılacak |
|---|---|
| P09 | TestDaF'ın 23 görev tipinin tamamı, video görevleri, 4 bölümlük tam deneme sınavı |
| P10 | A1'den C1'e öğrenme yolu ("sıfırdan TestDaF'a") |
| P11 (kalan) | Akıllı aralıklı tekrar (FSRS), görevlerden otomatik deste, deste paylaşımı, sesli kartlar |
| P12 (kalan) | Quiz raporu, tek kişilik quiz, XP, seri, rozetler |
| P13 (kalan) | Görev editörü + KI taslağı, medya yükleme, KI puanını düzeltme, not defteri, sınav oluşturucu |
| P14 | Okul pilotu, KVKK, admin paneli, izleme |
| P16 (kalan) | Kâğıt SA (yazma) ve MA (konuşma), tam kâğıt deneme sınavı |
| P18 (kalan) | Geniş soru bankası ve kalibrasyon |
| P19 | Kişisel çalışma planı algoritması |
| P22 (kalan) | Tam dilbilgisi ve akademik dil kütüphanesi |
| Yeni fikirler | KI konuşma partneri, hata defteri, Redemittel-Trainer, Türkçe yardım katmanı, mobil uygulama (PWA) |

## 7. Fazın kabul kriterleri

- 16.12 18:00'de her akışın PR'ı açık, CI yeşil; 17.12 12:00'de hepsi `main`'de ve `docker compose up` + `app.demo.reset --yes` ile demo hesapları dolu açılıyor.
- Her vitrin özelliği demo senaryosunda en az bir kez uçtan uca gösterilebiliyor.

## Devir notları

<!-- En yeni en üstte. Her akış sahibi kendi akışının notunu buraya değil, kendi faz dosyasına yazar; burada yalnızca sprint geneli. -->

### 2026-12-13 · eren · Sprint planı

- **13.12 son hal (kesin):** P15 UI cilası Ali Eren'den erenbag'a, P24 demo verisi erenbag'dan yigithan'a geçti (Eren Şimşek kararı). Takvim Claude'un 5 saatlik kullanım pencerelerine göre yeniden kuruldu (§2). API anahtarları kişisel (§5). Kişiye özel prompt'lar ve tablo görseli WhatsApp grubunda.
- Plan bu dosyada; kişiye özel başlangıç prompt'ları sohbette verildi (repoya konmadı). Vizyon listesi (§6) sunum slaytına girer.
