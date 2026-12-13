# P23 – Demo sprinti (14–17.12.2026): 7 paralel akış

> **Karar (2026-12-13, Eren Şimşek):** Ders sunumu (18.12) için demo sonrası fazların bir kısmı **küçük, çalışan "vitrin" sürümleriyle** demoya çekildi: öğretmen modülü, Kahoot tarzı canlı quiz, kâğıt TestDaF, kelime kartları, seviye testi, konu anlatımları, "Heute" ana sayfası. Büyük kısımlar demo sunumunda **gelecek vizyonu** olarak anlatılır (§6). 7 kişinin hepsi Claude ile, kendi dalında, aynı anda çalışır.

## 1. Amaç

17.12 12:00'deki kod dondurmaya kadar: demo çekirdeği gerçek içerikle dolu, vitrin sürümleri uçtan uca çalışıyor, demo hesapları dolu görünüyor (P24).

## 2. Takvim

| Zaman | Ne |
|---|---|
| **14.12 sabah** | Kurulum (Claude yapar, §5). İlk iş: herkes akışını STATUS.md'de değil **bu dosyadaki tabloda** görür, kendi faz dosyasındaki görevleri `[~]` yapar |
| **14.12 akşam** | **P08-T01 (Lehrkraft rolü) `main`'de** (yigithan). Ali Eren'in sunum modu ve Kahoot buna dayanır |
| **15–16.12** | Akışlar çalışır. Her biten görev commit'lenir; akış bitince kendi dalına push + PR |
| **16.12 18:00** | **Son PR.** eren PR'ları sırayla `main`'e alır |
| **16.12 akşam – 17.12 10:00** | P15 UI cilası (erenbag), güncel `main` üzerinden |
| **17.12 08:00–11:00** | P24 demo verisi (yigithan) |
| **17.12 12:00** | **Kod dondurma.** Sonrası: prova, yedek video (P07-T06/T07) |

## 3. Akışlar (her satır bir kişi, aynı anda yürür)

Vitrin = gösterilecek kadar küçük ama gerçekten çalışan sürüm. Listede olmayan görevler bu sprintte **yapılmaz** (§6).

| Akış | Kişi (dal) | Görevler (sırayla) | Kendi klasörleri |
|---|---|---|---|
| **A1 İçerik: Lesen + koordinasyon** | eren | ✅ P03-T07 Lesen içeriği + `lesen-sim-01` (13.12; format incelemesi) · P03-T09 strateji kartları (13) · P21 ekip içeriği aktarımı (16–17.12) · PR'ları `main`'e almak | `content/testdaf/lesen/`, `content/strategies/`, `tools/` |
| **A2 İçerik: Hören + Sprechen** | kayra | P03-T08 Hören (HOE-1/4/6/7 × 2–3, Piper sesleri, **her sesi dinleyip onaylama**) · P05-T08 Sprechen (SPR-1/2/3 × 2–3) · P05-T01 süreler, P05-T02 tarayıcıda mikrofon testi | `content/testdaf/hoeren/`, `content/testdaf/sprechen/`, `content/media/`, `tools/prompts/HOE-*`, `SPR-*` |
| **A3 İçerik: Schreiben + UI cilası** | erenbag | P04-T08 Schreiben (SCH-1/2 × 2–3, grafikler) · P04-T02/T05 kalibrasyon · **P15 cilası** (16.12 akşam – 17.12 10:00, en çok gösterilen 3–4 ekran) | `content/testdaf/schreiben/`, `content/calibration/`; cilada yalnızca seçilen ekranların stil dosyaları |
| **A4 Öğretmen + Kahoot + demo verisi** | yigithan | **P08-T01** rol (14.12 akşam `main`'e) · P08-T02 sınıf + katılım kodu · P08-T03/T04 ödev · P08-T05 sonuç tablosu · **P12 vitrin:** T01 quiz tanımı (5–10 soru, mevcut sorulardan) · T02 canlı oturum (WebSocket) · T03 tahta ekranı · T04 telefon ekranı (PIN + takma ad, sıralama) · **P24 demo verisi** (17.12 08:00–11:00) | `api/app/classes/`, `api/app/quiz/`, `web/src/app/(app)/lehrkraft/`, `web/src/app/quiz/`, `api/app/demo/` |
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

Kişinin elle yaptığı: Claude masaüstü uygulamasını kurmak ve giriş yapmak, GitHub hesabı açmak (yoksa) ve eren'in gönderdiği **repo davetini kabul etmek**, istenirse kendi ücretsiz Groq anahtarını `.env`'e yapıştırmak. Gerisini (Git, GitHub CLI, Docker/Colima, Node, depo, dal, `.env`, `docker compose up`, migrasyon, seed, testler) kişiye özel başlangıç prompt'uyla Claude yapar; her kurulumdan önce kişiye sorar.

- Repo: `https://github.com/erensmsek/fluencify` (özel).
- `.env`: `cp .env.example .env`. Anahtarsız da çalışır (yazma/konuşma geri bildirimi `LLM_UNAVAILABLE` verir). İçerik üreten akışlar (A1–A3) için kendi Groq anahtarı: console.groq.com → API Keys (ücretsiz, kart gerekmez). **Anahtar asla commit'lenmez, sohbete yazılmaz**; kişi `.env` dosyasını kendisi düzenler.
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

- **13.12 değişiklik:** P15 UI cilası Ali Eren'den erenbag'a, P24 demo verisi erenbag'dan yigithan'a geçti (Eren Şimşek kararı). Her gün 3 Claude penceresi (09–14, 14–19, 19–24); ara PR 15.12 18:30.
- Plan bu dosyada; kişiye özel başlangıç prompt'ları sohbette verildi (repoya konmadı). Vizyon listesi (§6) sunum slaytına girer.
