# Durum Takibi (STATUS)

> Bu dosya projenin canlı durumunu gösterir. Her görev başlangıcında ve bitişinde güncellenir (bkz. [README §5](README.md#5-devam-etme-protokolü)).
> Son güncelleme: 2026-12-14 (Demo sprinti: A1–A7 dalları `main`'de, son PR #29 emir; durum faz dosyalarındaki işaretlerden derlendi)

## Genel durum

- **Güncel durum (2026-12-14, demo sprinti):** Tüm akış dalları (eren, mert, kayra, ali, emir, yigithan, erenbag) `main`'de; son birleştirme PR #29 (emir: P18-T03…T05, P22-T03/T07, P24-T02). Alembic zinciri tek uçlu: `0009_user_goals` → `0010_a5_cards`/`0010_a4_classes` → `0010_a4_assignments` → `0010_a4_quiz` → `0010_a7_exam_format` → `0010_a6_placement` → `0010_a6_erklaerungen`. CI yeşil, API 564 test geçiyor. **Açık:** A2 P05-T08 Sprechen içeriği ve süre/mikrofon teyidi (kayra) · A3 P15 cilası 16.12 akşam–17.12 10:00 (erenbag) · A4 P24 demo verisi ve P21 dönüşümü (yigithan) · A5 P11/P20 vitrinlerinin kalanı (mert) · A6 P18-T06 kalibrasyon, P22-T08 uçtan uca kontrol (emir) · A7 P16-T03/T04 ve P13-T04 sunum modu (ali) · A1 P21 aktarımı, P03-T07 format incelemesi (eren) · P07-T04/T06/T07/T08. Teslimler: ara PR 15.12 18:30, son PR 16.12 18:00, kod dondurma 17.12 12:00.
- **Aktif hedef:** 18.12.2026 demosu (P01–P07; P08 zaman kalırsa).
- **Kod durumu:** P01 ve P02 bitti: altyapı, kayıt/giriş, içerik şeması + doğrulayıcı + seed, görev kataloğu, 9 item tipiyle alıştırma ve otomatik puanlama. PR #1 ile `main` dalına alındı (2026-12-08). P04-T01 (LLM gateway, `ai_cache`) PR #3 ile `main`'e alındı (2026-12-08). P04-T06/T07, P17 (tasarım dili) ve içerik ekibi rehberi + P21 PR #6 ile `main`'e alındı (2026-12-10).
- **Sıradaki adım (2026-12-13, erenbag → eren devri):** erenbag'ın işleri (P06-T07, P07-T01/T02/T03/T05 kod, P04-T09) PR #13–#17 ile `main`'de. eren sırasıyla: (1) ✅ P03-T07 içerik üretim aracı + Lesen içeriği + `lesen-sim-01` (format incelemesi açık); (2) P04-T08 Schreiben ve P05-T08 Sprechen içeriği; (3) 15.12 sabahı P08 kararı için durum özeti; (4) P03-T08 Hören, P03-T09 strateji kartları; (5) 17.12 P21 aktarımı, 12:00 kod dondurma. P04-T02/T05 kalibrasyonu ve GEN-MATCH incelemesi erenbag'da.
- **Önceki adım (2026-12-12, eren → erenbag devri):** P03 düzenleri, P05 (T01–T07) ve P06 (T01–T06) PR #12 ile `main`'e alındı. Kod işleri erenbag'da, sırasıyla: (1) P06-T07 profil ve hedef; (2) P07 demo hazırlığı: T02 demo verisi ve sıfırlama (hazır parça: `app.progress.demo_data`) → T01 demo güvencesi (önbellek, yedek ses) → T03 Playwright smoke testleri → T05 hata temizliği; T04/T06/T07/T08 ekip ve insan işleri. (3) Kendi işi P04-T02/T05 kalibrasyonu (son tarih 15–16.12). (4) Zaman kalırsa P21 içerik aktarımı (en erken 17.12) ve P04-T09. Bekleyen insan kontrolleri: P05 T01 (süreler), T02 (4 tarayıcıda mikrofon), T05 (6 gerçek kayıtla kalibrasyon).
- **Önceki adım (2026-12-11, yigithan → eren devri):** (1) ✅ `yigithan` incelendi, PR #11 ile `main`'e alındı (T03 AudioPlayer + T05 Piper TTS). (2) P03 kalan kod görevleri: T01/T02 Lesen düzenleri → T04 Hören düzenleri → T06 grafik. (3) erenbag'in P04 kalibrasyonu sürüyor.
- **Önceki adım (2026-12-10, eren → yigithan ve erenbag devri):** (1) P04-T02 + P04-T05 kalibrasyonu (erenbag, son tarih 15–16.12); (2) P03 kod görevleri (yigithan): T03 ses oynatıcı → T05 Piper TTS → T01/T02/T04 düzenleri → T06 grafik. Demo için en büyük açık iş P03. (3) İçerik ekibi teslimlerinin aktarımı ayrı fazda: P21, P03–P06'dan sonra.
- **İçerik ekibi (kod dışı, 10.12'de başladı):** Mert (Wortschatz), Emir (Grammatik + seviye testi), Ali Eren (Lesen + Schreiben), Kayra (Hören + Sprechen). Soru ve materyallerini Google Dokümanlar/Word/Markdown olarak Drive'daki "Fluencify İçerik → Teslim" klasörüne yüklüyorlar; biçim ve çapraz kontrol yok, herkes kendi bölümünü kontrol ediyor. Rehber: [icerik-ekibi-rehberi.md](icerik-ekibi-rehberi.md). Son teslim 16.12. Platforma aktarım: P21.

## Faz durumu

| Faz | Durum | İlerleme | Not |
|---|---|---|---|
| P00 Planlama | Tamamlandı | 6/6 | Ekip incelemesi bekleniyor |
| P01 Temel altyapı | Tamamlandı | 8/8 | `main`'de (PR #1). Dal koruması atlandı (ekip kararı) |
| P02 İçerik modeli ve alıştırma motoru | Tamamlandı | 9/9 | `main`'de (PR #1) |
| P03 Lesen ve Hören | Tamamlandı | 9/9 | T01–T09 bitti, `main`'de (Lesen içeriği ve strateji kartları PR #18/#20, Hören PR #24). Ekip içeriğinin aktarımı P21'de |
| P04 KI-Gateway ve Schreiben | Tamamlandı | 9/9 | T08 Schreiben içeriği (PR #27) ve T02/T05 kalibrasyon (PR #28) `main`'de |
| P05 Sprechen | Devam ediyor | 4/8 | T03, T04, T06, T07 bitti. T01, T02, T05 yarım (süre teyidi, 4 tarayıcıda mikrofon, gerçek kayıtla kalibrasyon). T08 içerik açık (kayra, A2) |
| P06 Sınav simülasyonu ve ilerleme | Tamamlandı | 7/7 | T07 (profil ve hedef) bitti, erenbag'de (12.12). T01–T06 `main`'de (PR #12). 12.12'de eren başladı: T01 (oturum backend), T02 (ExamShell), T03 (Lesen simülasyonu, şimdilik `ex-lesen-sim`), T04 (tahmini puan + sonuç ekranı), T05 (ilerleme API'si), T06 (`/fortschritt` paneli) bitti. Karar 10.12: ilerleme grafikleri `/fortschritt`'te, `/dashboard` sade kalır (P06-T06) |
| P07 Demo hazırlığı | Devam ediyor | 3/8 | T01–T03 `main`'de. T05 ekip testi sürüyor. T04, T06, T07, T08 açık |
| P08 Öğretmen modülü (temel) | Tamamlandı | 6/6 | T01–T06 `main`'de (PR #22, yigithan): rol, sınıf, ödev, sonuç tablosu |
| P09 TestDaF komplett | Demodan sonra | – | |
| P10 Öğrenme yolu A1–C1 | Demodan sonra | – | |
| P11 Kelime kartları | Vitrin hazır | 1/8 | T01 bitti; T02 (Leitner) ve T03 (Lernen) vitrin sürümü `main`'de (PR #23, mert). T04–T08 demodan sonra |
| P12 Canlı quiz ve oyunlaştırma | Vitrin hazır | 4/7 | T01–T04 `main`'de (PR #22, yigithan). T05–T07 demodan sonra |
| P13 Öğretmen modülü (genişletilmiş) | Demodan sonra | – | |
| P14 Okul pilotu ve işletme | Demodan sonra | – | |
| P15 Tasarım ve UI iyileştirme | Sırada (demo) | 0/6 | erenbag: ekran listesi hazır (PR #28); cila 16.12 akşam – 17.12 10:00 |
| P17 Tasarım dili entegrasyonu (Figma) | Tamamlandı (kod) | 6/6 | T01–T06 bitti, `main`'de (PR #6; T06 = Figma'dan favicon). Açık: yeni ekranların Figma'ya eklenmesi, palet kontrastı kararı (P17 devir notları). Kurallar: `docs/tasarim-sistemi.md` |
| P18 Seviye tespit testi (Einstufungstest) | Vitrin hazır | 1/6 | T03 itembank (55 madde), T04 ekranlar, T05 kayıt sonrası teklif `main`'de (PR #29, emir); işaretleri yarım. Açık: T06 kalibrasyon |
| P19 Kişisel çalışma planı (algoritma) | Bekliyor | 0/6 | 2026-12-10'da eklendi (önceden P10-T08). P18 ve P06'dan sonra |
| P20 Ana sayfa "Heute" | Devam ediyor | 0/6 | T02 vitrin (basit kurallı bugün listesi) `main`'de (PR #23, mert). Kalanı demodan sonra |
| P21 İçerik ekibi aktarımı | Devam ediyor | 0/8 | 2026-12-10'da eklendi. Ekip 16.12'ye kadar belge yüklüyor; aktarım P03–P06'dan sonra (en erken 17.12) |
| P22 Konu anlatımları | Vitrin hazır | 1/8 | Model, API, ekranlar ve 24 anlatım (A1/A2/B1) `main`'de (PR #29, emir). Açık: T08 uçtan uca kontrol |
| P23 Demo sprinti (14–17.12) | Başlıyor | – | 2026-12-13'te eklendi. 7 paralel akış, her kişi kendi dalında. Vitrin sürümleri: P08, P11, P12, P13-T04, P15, P16, P18, P20, P22. Son PR 16.12 18:00, kod dondurma 17.12 12:00 |
| P24 Demo verisi | Devam ediyor | 1/4 | T02: A4 (öğretmen/quiz), A5 ve A6 `seed_demo`'ları `main`'de. 17.12 08:00–11:00 yigithan birleştirir, T04 kontrol |
| P16 Kâğıt tabanlı TestDaF | Devam ediyor | 1/7 | T01 bitti; T02 profilde sürüm seçimi ve katalog filtresi `main`'de (PR #26, `exam_format`). Sırada T03 LV içerikleri, T04 kâğıt sınav modu (ali) |

## Şu an üzerinde çalışılan

| Görev | Kim (= dal adı) | Başlangıç | Not |
|---|---|---|---|
| P03-T07 format incelemesi (21 Lesen görevi `auto_checked` → `format_reviewed`) | Eren Şimşek | 2026-12-13 | `content/testdaf/lesen/`. İnceleme bitmeden görevler katalogda görünmez (`seed --include-drafts` ile yerelde görülür). Kontrol listesi: docs/05 §3 |
| P23 akışları A1–A7 (14–17.12) | eren, kayra, erenbag, yigithan, mert, emir, ali | 2026-12-14 | Kim neyi yapıyor ve hangi klasörlere dokunuyor: [P23 §3](phases/P23-demo-sprinti.md#3-akışlar-her-satır-bir-kişi-aynı-anda-yürür). Akış sahipleri bu tabloya yazmaz |
| P07-T05 ekip serbest testi (30 dk/kişi) | ekip | 2026-12-12 | Kod denetimi ve düzeltmeler bitti (erenbag). Bulunan hatalar P07 devir notlarına |
| P21-T03 (Mert'in GEN-MATCH alıştırmaları) format incelemesi | Eren Bağ | 2026-12-12 | 12 YAML `content/uebungen/wortschatz/GEN-MATCH/` PR #14 ile `main`'de (PR #10 kapatıldı), `auto_checked`; inceleme sonrası `format_reviewed` |
| P04-T02 + P04-T05 (kalibrasyon) | erenbag (10.12'de eren'den geri devredildi) | 2026-12-08 | Kod `main`'de (PR #5); kalan: kalibrasyon seti (SA metinleri) ve ≥ %70 bant uyumu. Plan: P04 devir notları 09.12 ve 10.12 |

## Son tamamlananlar

| Tarih | Görev | Kim | Not |
|---|---|---|---|
| 2026-12-13 | P03-T07 | eren | İçerik üretim aracı `tools/generate_task.py` (brief → LLM taslağı → şema/kural/LanguageTool/çözüm testi → `auto_checked`), istemler `tools/prompts/`, briefler `tools/briefs/lesen.yaml`. 21 Lesen görevi (LES-1…7 × B1/B2/C1) + 3 LES-7 grafiği + `lesen-sim-01` (7 × B2). Hepsi `auto_checked`; **format incelemesi açık**. GEN alıştırmaları P21'den gelecek. Ayrıntı: P03 devir notları |
| 2026-12-13 | P04-T09 | erenbag | 60 sn süre bütçesi (toplam süre parça parça denetlenir), yapılandırılmış loglar, `python -m app.ai.benchmark`. Yeni varsayılan zincir `groq,groq_alt,cloudflare,openrouter,ollama`: 20/20 ≤ 60 sn (eski 12/20). **Herkes `.env`'deki `LLM_PROVIDER_CHAIN`'i güncellemeli.** Ayrıntı: P04 devir notları |
| 2026-12-12 | P07-T05 (kod) | erenbag | 24 sayfa × 2 hesap × 2 genişlik denetimi. Düzeltilen: dashboard hata = boş durum gibi görünüyordu, `/fortschritt` mobil taşma, du/Sie tutarsızlığı (11 metin), 404/hata ekranlarında `h1`, `ex-les1` yönergesi. Ayrıntı: P07 devir notları |
| 2026-12-12 | P07-T03 | erenbag | Playwright smoke testleri (`web/e2e/`, `npm run test:e2e`): kayıt/giriş, LES-3, yazma, SPR-2 (sahte mikrofon), kısa simülasyon. AI adımları tarayıcıda taklit. 5/5 yeşil, ~20 sn. Ayrıntı: P07 devir notları |
| 2026-12-12 | P07-T01 | erenbag | `python -m app.demo.warm_cache`, STT önbelleği (yalnızca demo), hazır cevaplar `content/demo/`, demo düğmeleri (yazma/konuşma). İnternetsiz demo tarayıcıda denendi. Ayrıntı: P07 devir notları |
| 2026-12-12 | P07-T02 | erenbag | `python -m app.demo.reset --yes`: şema sıfırlama, migrasyon, içerik, `demo.lernende` (boş) ve `demo.fortgeschritten` (dolu, hedefli) hesapları; `ai_cache` korunur; ~3 sn. Ayrıntı: P07 devir notları |
| 2026-12-12 | P06-T07 | erenbag | `/profil`'de hedef TDN (bölüm bazında opsiyonel), sınav tarihi, öz değerlendirme (`PATCH /api/auth/me`, migration 0009). `/dashboard` ve `/fortschritt`'te hedef durumu ve kalan gün. Ayrıntı: P06 devir notları |
| 2026-12-12 | P06-T06 | eren | `/fortschritt` paneli: beceri kartları, günlük puan grafiği (Recharts), Schwerpunkte, sık hatalar, simülasyonlar, boş durum. `/dashboard`'da kısa beceri özetleri. Demo verisi komutu `app.progress.demo_data` |
| 2026-12-12 | P06-T05 | eren | `GET /api/progress/summary`: beceri özetleri (0–20, TDN, eğilim), günlük seri, en zayıf 3 görev tipi, en sık hata kategorileri, simülasyon geçmişi, çalışma süresi. Boş kullanıcıda geçerli boş yanıt |
| 2026-12-12 | P06-T04 | eren | `score_estimate.py` (linear_v1, kâğıt, Schreiben, Sprechen; bant sınırları testli) + sonuç ekranı: x/20, TDN, görev tipi oranları (zayıf 2 tip → tek tıkla alıştırma), bitince çözümler |
| 2026-12-12 | P06-T02/T03 | eren | `/pruefung` başlangıç ekranı + `/pruefung/[sessionId]` sınav kabuğu (menüsüz, sunucu saatine göre geri sayım, ara kayıt, onaylı Weiter, otomatik geçiş, sürdürme). `?speed=` yalnızca DEMO_MODE |
| 2026-12-12 | P06-T01 | eren | `exam_sessions` (migration 0008) + `/api/exam-sessions` (sıra, sunucu tarafı süre, 409 geri dönüş, sürdürme), `/api/exam-sets/{id}`, örnek set `ex-lesen-sim` |
| 2026-12-12 | P05-T06 | eren | SOPI akışı (`sopi-flow.tsx`): Situation → Lesen (SPR-3) → Gesprächspartner → Vorbereitung → Signalton + otomatik kayıt; sınav modu (`?modus=pruefung`) atlama/tekrar kapalı, otomatik gönderim. Örnek `ex-spr1` |
| 2026-12-12 | P05-T07 | eren | Konuşma geri bildirim ekranı (`speaking-feedback.tsx`): puan, işaretli transkript + uzun duraklamalar, ölçüler, kriterler, Redemittel, daha iyi formülasyonlar. Whisper'ın sessizlikteki uydurma kapanışları atılıyor |
| 2026-12-12 | P05-T05 (kod) | eren | Konuşma rubrikleri `content/rubrics/sprechen/`, `speaking_pipeline.py` (LLM + sert kurallar, SPR-1 puansız), örnekler `ex-spr2`, `ex-spr3`. 6 gerçek kayıtla kalibrasyon bekliyor |
| 2026-12-12 | P05-T03 | eren | STT gateway (Groq → yerel faster-whisper), `POST /api/submissions/speaking`, worker konuşma işleyicisi (ses silinir), web konuşma ekranı. `eren` dalında. API imajı yeniden kurulmalı |
| 2026-12-12 | P05-T04 | eren | `speech_metrics.py` + eşik dosyası + `speech_metrics` tablosu (migration 0007). `eren` dalında |
| 2026-12-12 | P03-T06 | eren | `tools/chart_generate.py` (çubuk/çizgi/pasta, Almanca biçim), LES-7 grafiği PNG, yeni `ex-sch2`. `eren` dalında |
| 2026-12-11 | İçerik ekibi: Wortschatz teslimi | mert | 150 kart, 12 alıştırma, 53 Redemittel, 2 strateji kartı. Kaynak: `content-inbox/mert/`. Ayrıntı: P21 devir notları |
| 2026-12-11 | P03-T04 | eren | HOE-1/4/6/7 düzenleri, gönderimden sonra işaretli transkript, `/media/_sources` kapatıldı, örnekler `ex-hoe*` (Piper sesleri). `eren` dalında |
| 2026-12-11 | P03-T02 | eren | LES-5…7 düzenleri, ortak `SplitLayout`/`MatchPanel`, `text_select`'te fazla işaret uyarısı, örnekler `ex-les5…7`. `eren` dalında |
| 2026-12-11 | P03-T01 | eren | LES-1…4 düzenleri, `components/tasks/registry.ts`, örnekler `ex-les1…4`. `eren` dalında. Ayrıntı: P03 devir notları |
| 2026-12-11 | P03-T05 | yigithan | `tools/tts_generate.py` (Piper, ekip diyalog biçimi `İsim (K/E):`, tekrarlanabilir çıktı), `tools/voices.yaml` (2K + 2E ölçümle seçildi, dinleme onayı bekliyor), Docker `tools` profili. Ayrıntı: P03 devir notları |
| 2026-12-10 | P03-T03 | yigithan | `AudioPlayer` (practice/exam), `attempts.audio_played_at` (migrasyon 0006), `/media` servisi, transkript API'si. `yigithan` dalında. Ayrıntı: P03 devir notları |
| 2026-12-10 | İçerik ekibi düzeni | eren | Rehber `docs/icerik-ekibi-rehberi.md` (kodsuz, türlere göre örnekler, materyal kuralları), aktarım fazı P21 açıldı |
| 2026-12-10 | P17-T01…T06 | eren | Figma tasarım dili bütün ekranlarda (logo, renkler, yazılar, Figma'daki ve Figma'da olmayan ekranlar, 404/hata). Yeni ekranlar için: `docs/tasarim-sistemi.md`. Ayrıntı: P17 devir notları |
| 2026-12-10 | P04-T07 | eren | Geri bildirim görünümü (`FeedbackView`), "Feedback melden" (`feedback_reports` tablosu, migrasyon 0005). `eren` dalında. Ayrıntı: P04 devir notları |
| 2026-12-10 | P04-T06 | eren | Yazma ekranı: editör, kelime sayacı, umlaut çubuğu, taslak kaydı, süre, gönderim ve durum sorgulaması. `eren` dalında. Ayrıntı: P04 devir notları |
| 2026-12-08 | P04-T04 | erenbag | `submissions`/`feedback`/`error_annotations`, worker kuyruğu (SKIP LOCKED), gönderim API'si. Ayrıntı: P04 devir notları |
| 2026-12-08 | P04-T03 | erenbag | LanguageTool istemcisi, kategori eşlemesi ve stil filtresi. Ayrıntı: P04 devir notları |
| 2026-12-08 | P04-T01 | erenbag | LLM gateway (Groq → OpenRouter → Cloudflare → Ollama), `ai_cache`, smoke aracı. Ayrıntı: P04 devir notları |
| 2026-12-08 | P02 (T01–T09) | eren | İçerik modeli, katalog, alıştırma motoru. Ayrıntı: P02 devir notları |
| 2026-12-07 | P01 (T01–T08) | eren | Altyapı, auth, web iskeleti, CI. Ayrıntı: P01 devir notları |
| 2026-12-07 | P00 (tamamı) | Planlama oturumu | Dokümanlar oluşturuldu |

## Engeller

| Görev | Engel | Ne gerekiyor |
|---|---|---|
| – | – | – |

## Kararlar

| Tarih | Karar | Gerekçe |
|---|---|---|
| 2026-12-13 | **Demo sprinti (P23):** 7 kişi 14–17.12'de paralel çalışır; öğretmen modülü, canlı quiz, kâğıt TestDaF, kelime kartları, seviye testi, konu anlatımları ve "Heute" ana sayfası küçük "vitrin" sürümleriyle demoya çekildi, kalanı sunumda vizyon olarak anlatılır (P23 §6). Akış sahipleri STATUS.md'yi değiştirmez, PR'ları eren alır. | Ders sunumu (18.12) için geniş kapsam gösterilmeli; tam sürümler 4 günde yetişmez. Tek dosyada 7 kişinin çakışmasını önlemek. |
| 2026-12-11 | **Kitaptan yalnızca kelime:** `uni-sicher.pdf`'den (P11-T08) yalnızca kelimeler alınır; alıştırma, cümle ve kutu metinleri alınmaz, kart açıklamaları ve örnekleri özgün. Uygulamada kaynakça gösterilmez, kaynak deste `meta`'sında iç kayıt. PDF commit edilmez. | Kelimeler tek başına telifli içerik sayılmaz; kitabın metinleri ve alıştırmaları kopyalanmaz (CLAUDE.md §3). |
| 2026-12-11 | **LES-2'de sabit metin başı puanlanmaz:** metin başı görevin metin uyaranıdır, sıralanan 5 parça 5 puan eder. | Şema değişmeden P03-T01'deki açık soru kapandı; gerçek sınavdaki gibi başlangıç sabit, puan öğrenciye anlaşılır (ekrandaki 5 parça = 5 puan). |
| 2026-12-10 | **Tek görevlik sınav modu:** `POST /api/attempts` `mode: "exam"` kabul eder; aynı görevde açık sınav denemesi varsa onu döndürür. Arayüzde `/aufgabe/<id>?modus=pruefung`. Sesin ilk çalınma anı `attempts.audio_played_at`'te; yenilemede ses baştan çalmaz, gerçek zamana göre kaldığı yerden sürer. | P03-T03 kabul kriteri (yenilemeye dayanıklı tek dinleme) sunucu kaydı gerektiriyor. P06'nın oturumlu sınavı (`exam_session_id`) bunun üstüne kurulur; sürdürme yalnızca oturumsuz denemeler için. |
| 2026-12-10 | **Yeni fazlar P19 (çalışma planı algoritması, önceden P10-T08) ve P20 (ana sayfa "Heute": yapılacaklar listesi).** P19 seviye, sınav tarihi, hedef TDN, günlük süre ve sonuçlardan gerekçeli haftalık plan üretir; P20 bu planı girişte bugünün yapılacakları olarak gösterir. P20, ilerleme grafiklerini `/fortschritt`'e taşımayı öneriyor (P06-T06 ile koordinasyon gerekli). | Kullanıcı kararı (eren): öğrenci girişte ne yapacağını görmeli. Algoritma kural tabanlı ve deterministik, yapay zekâ yok. |
| 2026-12-10 | **Yeni faz P18: Seviye tespit testi (Einstufungstest)**, P10-T05'ten ayrı faza alındı. Kayıttan sonra teklif edilen, ≤ 15 dk, seviye bloklarıyla ilerleyen kısa test; sonuç `users.level`'a yazılır ve Üben/panel buna göre açılır. Zaman kalırsa demoya (P03'ten sonra). | Kullanıcı kararı (eren): yeni kullanıcının nereden başlayacağını bilmesi önemli; öğrenme yolunun (P10) tamamını beklemeden değer üretiyor. Puanlama kural tabanlı, yapay zekâ yok. |
| 2026-12-10 | **Yeni faz P17: Figma tasarım dilinin uygulanması, P03/P05/P06'dan önce.** Figma'daki öneri ("Die Stimme" logosu, Tinte + Papier + Textmarker, Bricolage Grotesque / Geist / Literata) uygulamaya aktarılır; Figma'da olmayan sayfalar aynı dille tasarlanır. P15 demodan önceki son cila olarak kalır. | Kullanıcı kararı (eren). Yeni ekranlar baştan bu dille yazılırsa sonradan tek tek elden geçirmek gerekmez. Öneri ekipçe henüz resmen onaylanmadı; renkler tek dosyadan (`globals.css`) değiştirilebilir. |
| 2026-12-08 | **Sıralama (`order`) görevleri parça başına puanlanır** (5 parça = 5 puan). Parça doğru yerdeyse veya bir komşusuyla doğru ikili oluşturuyorsa puan alır; ekrandaki yeşil satır sayısı = puan. | Kullanıcı kararı: "5 cümle var ama 4/4" öğrenciye anlaşılmaz geliyordu. Gerçek sınav 4 geçişi puanlar; tahmini puan hesabında (P06) bu fark dikkate alınmalı. |
| 2026-12-08 | **Demo içeriği: çok görev tipi, her tipten 3–4 görev, farklı seviyelerde** (TestDaF tipleri B1/B2/C1, GEN alıştırmaları A1/A2/B1). 05 §7, P03-T07/T08, P04 Schreiben içeriği, P05 Sprechen içeriği ve 06 kesme listesi güncellendi. | Kullanıcı kararı: demo, platformun çeşitliliğini göstermeli; derinlik sonra gelir. |
| 2026-12-08 | **Öğretmen hesaplarına alıştırma ve sınav ekleme alanları** eklenecek (kendi görevini ve kendi sınavını/testini oluşturup sınıfa atama). P13-T01–T03 ve yeni P13-T08 (F-77) olarak not edildi. | Kullanıcı isteği; okul işbirliği hedefi. Zamanlama ekipçe netleşecek (demo sonrası; P08 erken biterse temel sürüm öne çekilebilir). |
| 2026-12-07 | Hedef sınav **TestDaF'ın iki sürümü: dijital ve kâğıt tabanlı**. Demoda öncelik dijital sürüm; kâğıt sürüm P16'da. İçerik şeması baştan iki sürümü destekler. (İlk karar "yalnızca dijital" idi, aynı gün değiştirildi.) İngilizce/IELTS çıkarıldı. | Kâğıt sürüm hâlâ uygulanıyor, yurt dışında birçok merkez yalnızca onu sunuyor. Item tipleri büyük ölçüde ortak, fark çoğunlukla sınav modu ve içerikte. |
| 2026-12-07 | Platform **A1'den C1'e** "sıfırdan" hazırlık hedefler. Demoda öncelik TestDaF (B2–C1) hazırlığıdır. | Kullanıcı hedefi; demo süresi 11 gün. |
| 2026-12-07 | Arayüz dili **Almanca**, dokümanlar **Türkçe**. Altyapı i18n destekli kurulur. | Öğrenci arayüzden de dil öğrensin; ileride TR yardım eklenebilir. |
| 2026-12-07 | Yalnızca **ücretsiz açık kaynak / açık ağırlıklı** modeller kullanılır. LLM ve STT için **ücretsiz kotalı API**'ler, yerel model yedek olarak. | Bütçe yok, ekipte GPU yok, demo herkese açık değil. |
| 2026-12-07 | Yığın PDF'teki gibi kalıyor: Next.js + FastAPI + PostgreSQL + Docker Compose. Eklenenler: LanguageTool, Piper TTS, Whisper. | Zorunlu bir değişiklik sebebi yok; Python yapay zekâ ekosistemi güçlü. |
| 2026-12-07 | Tüm özellikler **tek ortak içerik/görev modelini** kullanır (alıştırma, sınav, ödev, canlı quiz, kartlar). | Öğretmen, quiz ve kart özelliklerini ucuzlatır. |
| 2026-12-07 | Öğretmen modülü (P08) demoda **opsiyoneldir**; öncelik öğrencinin TestDaF hazırlığıdır. | Kullanıcı kararı. |
| 2026-12-07 | MS2'de kapsam dışı olan akıcılık/telaffuz, **tahmini metrikler** olarak kapsama alındı. | TestDaF Sprechen'de resmi kriter. |
| 2026-12-07 | **Herkes kendi isminde bir dalda çalışır**; `main` dalına yalnızca çalıştığı doğrulanmış değişiklikler PR ile alınır. Claude `main` dalına kendiliğinden merge veya push yapmaz. | Ekipte Git ve Claude'u yeni öğrenenler var; `main` her zaman çalışır kalmalı. |
| 2026-12-07 | Ekipte C1 seviyesinde Almanca bilen yok. İçerik, yapay zekâ taslağı + LanguageTool + otomatik kontroller + TestDaF deneyimli üyelerin format incelemesiyle üretilir. | İçerik kalitesi riski (bkz. 05). |
