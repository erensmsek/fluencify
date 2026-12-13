# P04 – KI-Gateway ve Schreiben

**Durum:** Devam ediyor · **Hedef:** Demo · **Önerilen pencere:** 09–16.12

## Amaç

Ücretsiz açık modellere sağlayıcıdan bağımsız erişen **LLM gateway**'i ve asenkron **worker** akışını kurmak. Bunların üstünde SCH-1 ve SCH-2 için LanguageTool + LLM destekli, rubriğe dayalı yazma geri bildirimi üretmek. Gateway ve worker P05 (Sprechen) ve sonraki fazlar tarafından da kullanılır.

## Ön koşullar

P01. T05 ve sonrası için P02-T01 (şema) ve P02-T05 (attempts).

## Kapsam / Kapsam dışı

- **Kapsam:** F-25, F-26. Gateway, önbellek, worker, LanguageTool, rubrikler, yazma arayüzü, geri bildirim görünümü, kalibrasyon.
- **Kapsam dışı:** öğretmenin puanı düzeltmesi (P13), belirsiz kısa cevaplar için LLM hakemi (P09).

## Görevler

- [x] **P04-T01 – LLM gateway ve sağlayıcı hesapları**
  - **Ne:**
    - Groq, OpenRouter ve Cloudflare (veya Gemini-Gemma) ücretsiz hesaplarını aç. Anahtarlar yalnızca `.env` dosyasına yazılır.
    - Her sağlayıcının **güncel** ücretsiz limitlerini ve açık ağırlıklı modellerini kendi sayfasından kontrol et, sonucu `api/app/ai/models.yaml` dosyasına ve bu dosyanın Devir notlarına yaz.
    - `api/app/ai/llm_gateway.py` dosyasında `complete_json(messages, schema, task_kind)` fonksiyonunu yaz. Davranış: OpenAI uyumlu `httpx` istemcisi, `LLM_PROVIDER_CHAIN` sırası, 45 sn zaman aşımı, 429/5xx'te üstel bekleme ve sağlayıcı değişimi, sağlayıcı başına eşzamanlılık sınırı, `ai_cache` tablosu (`DEMO_MODE` desteğiyle), Pydantic doğrulama + bir kez düzeltme isteği. Bkz. [04 §2](../04-yapay-zeka-stratejisi.md#2-llm-sağlayıcı-zinciri).
  - **Kabul:**
    - Mock'lu testler geçer: ilk sağlayıcı 429 dönünce ikinciye geçer, geçersiz JSON düzeltilir, önbellek isabetinde API çağrılmaz.
    - `tools/llm_smoke.py` gerçek sağlayıcılarla bir test isteği atıp sağlayıcı, model ve süreyi yazdırır.

- [x] **P04-T02 – Kalibrasyon seti ve model seçimi**
  - **Ne:** `content/calibration/` altına SCH-1 ve SCH-2 için 12 metin ve her birinin beklenen bandı ([04 §3](../04-yapay-zeka-stratejisi.md#3-model-seçimi-ve-kalibrasyon-p04-t02)). `tools/eval_feedback.py`: aday modellerle seti çalıştırır, JSON geçerliliğini, banda uyumu (±1), tutarlılığı (3 tekrar) ve gecikmeyi raporlar.
  - **Bağımlılık:** P04-T01. Tam çalıştırma için P04-T05.
  - **Kabul:** En az 3 aday model karşılaştırılmış, sonuç tablosu Devir notlarında. Seçilen model zincirin başında, karar STATUS.md'de.

- [x] **P04-T03 – LanguageTool istemcisi**
  - **Ne:** `api/app/ai/languagetool.py`: `/v2/check` (lang=de-DE) çağrısı. Kural kategorilerini platform kategorilerine eşler (`grammatik`, `rechtschreibung`, `zeichensetzung`). Stil ve öneri kurallarını filtreler (liste yapılandırılabilir). Sonuç: `[{start, end, category, original, suggestion, message}]`.
  - **Kabul:** İçinde bilinen 10 hata olan bir test metninde beklenen hatalar dönüyor (entegrasyon testi, CI'da LanguageTool konteyneriyle veya kayıtlı yanıtla).

- [x] **P04-T04 – Gönderim tabloları ve worker**
  - **Ne:** `submissions`, `feedback`, `error_annotations`, `ai_cache` tabloları + migrasyon. Durum makinesi ([03 §4](../03-mimari.md#submissionsstatus-durum-makinesi)). `worker.py`: `status='queued'` kayıtları `FOR UPDATE SKIP LOCKED` ile alır ve `kind` alanına göre işleyiciye (writing/speaking) yönlendirir. Takılı kalan işleri (`locked_at` > 5 dk) kurtarır. API uç noktaları: `POST /api/submissions/writing` (202), `GET /api/submissions/{id}`, `POST /api/submissions/{id}/retry` (en fazla 3 deneme).
  - **Kabul:** İki worker aynı işi almıyor (eşzamanlılık testi). Başarısız iş metni kaybetmiyor, retry çalışıyor.

- [x] **P04-T05 – Schreiben rubrikleri ve değerlendirme hattı**
  - **Ne:**
    - `content/rubrics/SCH-1.yaml` ve `SCH-2.yaml`: 0–5 bant tanımları, kriterler ve göstergeler, 2'şer few-shot örnek.
    - `api/app/ai/prompts/schreiben.md`: Almanca sistem istemi; geri bildirim sade Almanca.
    - `api/app/submissions/writing_pipeline.py`: [04 §4](../04-yapay-zeka-stratejisi.md#4-schreiben-akışı-sch-1-sch-2) adımları. Ön kontrol → LanguageTool → LLM (SCH-2'de kaynak metin ve grafik verisiyle) → şema ve alıntı doğrulaması → sert kurallar (`rubric.py`) → birleştirme → kayıt.
  - **Kabul:**
    - Birim testleri: sert kurallar (kısa metin puan tavanı, konu dışı), alıntının metinde bulunup konuma çevrilmesi, bulunamayan alıntının atılması, LT ve LLM çakışmasında LT önceliği.
    - Kalibrasyon setinde banda uyum ≥ %70.

- [x] **P04-T06 – Yazma ekranı**
  - **Ne:** `components/writing/`:
    - `Editor`: düz metin, paragraflar.
    - `WordCounter`: hedef aralığı renkle gösterir (SCH-1 ≥ 200, SCH-2 100–150).
    - `UmlautBar`: ä ö ü Ä Ö Ü ß düğmeleri ve klavye kısayolu ipucu.
    - Taslağın tarayıcıya otomatik kaydı (localStorage).
    - Alıştırma modunda opsiyonel süre, sınav modunda zorunlu süre (P06'da kullanılacak).

    SCH-2 için solda metin + grafik, sağda editör. "Abgeben" → durum göstergesi ("Text wird geprüft … / Feedback wird erstellt …").
  - **Kabul:** Sayfa yenilenince taslak kaybolmuyor. Gönderimden sonra durum sorgulaması çalışıyor. Hata durumunda metin editörde kalıyor ve "Erneut senden" düğmesi çıkıyor.

- [x] **P04-T07 – Geri bildirim görünümü**
  - **Ne:** `FeedbackView`:
    - Metin üzerinde kategori renkleriyle işaretli hatalar. Tıklanınca açıklama + öneri gösterilir.
    - Genel puan (0–5) ve TDN yorumu.
    - Kriter kartları (puan + yorum).
    - "Stärken" ve "Verbesserungen" listeleri, Redemittel önerileri.
    - "Verbesserter Absatz" (açılır-kapanır).
    - "KI-Einschätzung – kein offizielles Ergebnis" rozeti.
    - "Feedback melden" düğmesi (gerekçeyle birlikte kaydedilir).
  - **Kabul:** Örnek geri bildirimlerle görsel kontrol, mobilde okunaklı. Bildirim kaydı veritabanına düşüyor.

- [x] **P04-T08 – Schreiben içeriği**
  - **Ne:** SCH-1 ve SCH-2 için **3–4'er görev (B1 · B2 · C1)** (SCH-2: metin + grafik + veri; P03-T06 aracıyla). Her biri `format_reviewed`. Rubriğe göreve özgü beklentiler (ör. hangi görev noktaları) eklenir.
  - **Bağımlılık:** P03-T06, P04-T05.
  - **Kabul:** 6–8 görev doğrulamadan geçer, katalogda görünür ve geri bildirim üretir.

- [x] **P04-T09 – Sağlamlık ve performans**
  - **Ne:** Sağlayıcı kesintisi ve zaman aşımı senaryolarını mock'larla ve elle test et. Kullanıcıya anlaşılır hata mesajları (`LLM_UNAVAILABLE`, `TEXT_TOO_SHORT`, `NOT_GERMAN`). Yapılandırılmış log (sağlayıcı, model, süre, önbellek). 20 gerçek istekle süre ölçümü.
  - **Kabul:** 350 kelimelik metinde 20 istekten ≥ 18'i 60 sn içinde sonuçlanıyor (ölçüm Devir notlarında). Bütün sağlayıcılar kapalıyken veri kaybı yok.

## Fazın kabul kriterleri

- Öğrenci SCH-1 veya SCH-2 yazıp 60 saniye içinde işaretli hatalar, kriter puanları ve önerilerden oluşan bir geri bildirim alır.
- Sağlayıcı sorunlarında sistem yedek sağlayıcıya geçer veya metni koruyarak anlaşılır bir hata verir.

## Devir notları

### 2026-12-13 · erenbag · P04-T09: sağlamlık ve performans

- **Toplam süre bütçesi** `LLM_DEADLINE_SECONDS=60` (`llm_gateway.py`): bütçe dolunca yeni deneme/sağlayıcı başlatılmaz, her isteğin zaman aşımı kalan süreyle sınırlanır (en az 10 sn). Yanıt **parça parça okunur ve toplam süre denetlenir**: OpenRouter bağlantıyı boşlukla canlı tuttuğu için httpx'in okuma zaman aşımı hiç tetiklenmiyordu (ilk ölçümde 115 sn'lik yanıtlar).
- **Groq `400 json_validate_failed`**: gövdede `failed_generation` varsa normal yanıt gibi doğrulamaya/düzeltmeye gider. Diğer 4xx'lerde hata kodu loga yazılır (`reason=http_400_context_length_exceeded`).
- **`max_tokens`** (models.yaml, sağlayıcı başına): Cloudflare'in varsayılanı değerlendirme JSON'unu yarıda kesiyordu (3/3 başarısız → 2048 ile 3/3 başarılı, 12–22 sn).
- **Yeni sağlayıcı girişi `groq_alt`** (`openai/gpt-oss-20b`, aynı Groq anahtarı; Groq limitleri model başına). Varsayılan zincire EKLENMEDİ.
- **Loglar** tek satır `anahtar=değer`: `LLM event=done|fail|retry|repair|skip|unavailable task= provider= model= latency_ms= tokens= cache= reason=` ve worker'da `JOB event=done|failed id= kind= score= code= ms= cache= try=`. Öğrenci metni loglanmaz (testli). **Alembic** `fileConfig(..., disable_existing_loggers=False)`: testlerde ve `app.demo.reset`'te migrasyon uygulama loglarını kapatıyordu.
- **Ölçüm aracı** `python -m app.ai.benchmark [--n 20] [--chain ...]`: worker'ın yaptığı yazma değerlendirmesi (ön kontrol → LanguageTool → LLM), önbellek kapalı, 345 kelimelik özgün metin, `ex-sch2` (görev 100–150 kelime ister; uzun metin en kötü durum). İstekler arka arkaya (Groq dakikalık token sınırını zorlar).
- **Ölçümler (12–13.12, 20 istek):**
  | Zincir | ≤ 60 sn | Medyan | p90 | En uzun | Not |
  |---|---|---|---|---|---|
  | `groq,openrouter,cloudflare` (eski, süre sınırı yokken) | 12/20 | 35 sn | 96 sn | 115 sn | Groq her 2 istekte 429; OpenRouter 53–115 sn |
  | `groq,groq_alt,openrouter,cloudflare` (süre sınırıyla) | 14/20 | 12,5 sn | 63 sn | 65 sn | 6× `LLM_UNAVAILABLE`: OpenRouter 45 sn'de kesildi, Cloudflare'e süre kalmadı |
  | **`groq,groq_alt,cloudflare,openrouter`** | **20/20** | **18 sn** | 35 sn | 45 sn | Groq 10, Cloudflare 9, groq_alt 1 |
- **Elle kesinti testi:** worker'ın interneti kesildi (`HTTPS_PROXY` ölü adres) → 6 sn'de `failed / LLM_UNAVAILABLE`, metin korundu, `can_retry`; internet geri gelince aynı gönderim retry ile 10 sn'de `done` (deneme 2).
- **Testler:** gateway 9 yeni (süre bütçesi, boşlukla canlı tutulan bağlantı, json_validate_failed, 400 kodu, max_tokens, log biçimi, öğrenci metni logda yok), pipeline (gerçek gateway + tüm sağlayıcılar 503 → `LLM_UNAVAILABLE`), worker log satırı.
- **Karar (13.12, Eren Bağ):** varsayılan zincir `groq,groq_alt,cloudflare,openrouter,ollama` (`config.py`, `.env.example`, 03-mimari, 04 §2). **Herkes kendi `.env`'indeki `LLM_PROVIDER_CHAIN` satırını bu değere çekmeli** (`.env` varsayılanı ezer), sonra `docker compose up -d api worker`. **Dikkat (P04-T02 kalibrasyonu):** aynı metne Groq 120b 1–3, Cloudflare llama-3.3 hep 3 verdi; yedek model puanı kayabilir, kalibrasyonda iki model de ölçülmeli.

<!-- En yeni en üstte. P04-T01: sağlayıcı limitleri ve seçilen modeller buraya. -->

### 2026-12-14 · erenbag · P04-T02 + P04-T05 kalibrasyonu bitti

- **Set:** `content/calibration/kal-01…12.yaml` (README aynı klasörde). Okuldan hoca puanlı SA metinleri gelmediği için 04 §3'teki yedek yol: 12 özgün metin, 6 SCH-1 (sch1-0001…0003) + 6 SCH-2 (sch2-0001…0003), A2'den C1'e; beklenen puan (0–5) rubrik bantlarına ve sert kurallara göre verildi, gerekçe her dosyada `rationale`. Kasıtlı vakalar: konu dışı (kal-05 → OFF_TOPIC ≤ 1), SCH-1 < 120 kelime (kal-06 → ≤ 2), SCH-2 > 200 kelime (kal-12 → ≤ 3), grafikle çelişen bilgi + kendi görüş (kal-10), eksik görev noktası (kal-04). Her bant (0–1 / 2–3 / 4–5) temsil ediliyor. "Hoca notu TDN mi puan mı" sorusu bu sette yok: beklenen değer doğrudan 0–5 puan. Hoca puanlı metin gelirse aynı biçimde eklenir.
- **Araç:** `python tools/eval_feedback.py [--models groq,groq_alt,cloudflare] [--repeats 3] [--only …] [--pause 35]` → `app/ai/calibration.py`. Gerçek hattı (`evaluate_writing`) her model için yedeksiz, önbelleksiz çalıştırır; başarı, ±1 uyum, aynı bant, tutarlılık (tekrarlarda en yüksek − en düşük ≤ 1), sapma (model − beklenen), süre. İçerik yükleyici `calibration/` klasörünü atlar (`loader.SKIP_DIRS`). Testler `api/tests/test_calibration.py`.
- **Sonuçlar (14.12):**
  | Model | Puanlanan | ±1 uyum | Aynı bant | Tutarlılık (3 tekrar) | Sapma | Ort. süre |
  |---|---|---|---|---|---|---|
  | groq `gpt-oss-120b` | 12/12 (35 sn aralıkla) | 100 % | 100 % | 3/3 metin | −0,25 | 6,9 sn |
  | cloudflare `llama-3.3-70b` | 12/12 | 100 % | 100 % | 6/6 metin | −0,17 | 13,4 sn |
  | groq_alt `gpt-oss-20b` | 4/12 | 100 % | 100 % | – | 0 | 6,2 sn |
  Tam eşleşme: groq 9/12, cloudflare 10/12. İki model de üst uçta sert: beklenen 5 olan C1 metinlerine çoğunlukla 4 veriyor (arayüzde 4 ve 5 aynı TDN 5'e denk geldiği için TDN tahmini değişmiyor).
- **Karar:** Zincir değişmedi: `groq,groq_alt,cloudflare,openrouter,ollama`. Groq hem doğru hem en hızlı; Cloudflare eşit doğrulukta güvenilir yedek. groq_alt kalibrasyonda zayıf: çoğu istekte 429 (aynı anahtarın kotası) ve `json_validate_failed`. Zincirde kalabilir çünkü ~2,5 sn'de hata verip Cloudflare'e geçiyor, ama puan vermesine güvenilmemeli; ileride çıkarılabilir. (STATUS "Kararlar" tablosuna eren yazar; P23 §4.)
- **Dikkat:** Groq ücretsiz kotası arka arkaya isteklerde 429 veriyor (6 sn aralıkla 12'de 6 başarısız). Kalibrasyonu `--pause 35` ile çalıştırın; tam set yaklaşık 8 dk.
- **Sonraki iyileştirme (isteğe bağlı):** C1'de 5'e ulaşmayan sertlik için `schreiben.md` istemine "5 = tam puan da verilebilir" örneği; istem değişince aynı araçla regresyon ölçümü.

### 2026-12-14 · erenbag · P04-T08 bitti (2/2): SCH-2 görevleri

- `content/testdaf/schreiben/SCH-2/sch2-0001` (B1, Wohnformen, Balken), `sch2-0002` (B2, Lehrveranstaltungen nach Format, Balken 3 seri), `sch2-0003` (C1, Auslandsaufenthalte nach Fachgruppe, Balken). Metinler 264–276 kelime, özgün; grafik verileri kurgusal ("fiktive Daten") ve metinle çelişmez, birbirini tamamlar.
- Grafik tanımları `content/media/_sources/sch2-000X.chart.yaml`, PNG'ler `content/media/charts/` (Docker `tools`). **Dikkat:** `chart_generate.py` uzun kategori adlarını kaydırmıyor, x ekseninde üst üste biniyor → kısa etiket kullan (WG, Eltern …). Çizgi grafikte yakın değerlerin etiketleri çakışıyor → çok serili veride `bar`. Var olan `alt` metni yeniden üretimde güncellenmiyor; etiket değişince `alt` satırını silip yeniden üret.
- `check --promote` temiz → `format_reviewed`. Tarayıcıda uçtan uca: sch2-0002 grafik yüklendi, 126 kelimelik özet → ~30 sn'de KI-Einschätzung 4/5 (TDN 5).
- Toplam 6 Schreiben görevi (SCH-1 ve SCH-2 × B1/B2/C1), hepsi katalogda.

### 2026-12-14 · erenbag · P04-T08 (1/2): SCH-1 görevleri

- `content/testdaf/schreiben/SCH-1/sch1-0001` (B1, Anwesenheitspflicht), `sch1-0002` (B2, fleischfreier Mensatag), `sch1-0003` (C1, KI-Werkzeuge bei Hausarbeiten). Özgün içerik; her görevde iki zıt forum/uzman görüşü (`stimulus` text) ve talimatta görev noktaları (pro/contra, iki görüşe değinme, gerekçeli kendi görüş). Görev noktaları talimatta olduğu için LLM'e `_task_context` ile gider; rubriğe ayrıca ekleme gerekmedi.
- `generate_task.py check --promote` temiz (şema + LanguageTool; open_text'te çözüm testi yok) → `format_reviewed` (Eren Bağ). Katalog yalnızca `format_reviewed` ve üstünü yükler.
- Gerçek değerlendirme: sch1-0001'e B1 örnek metni → 7 sn, Groq, puan 3, beş kriter + özet.
- **Sonraki pencerede:** SCH-2 görevleri (B1/B2/C1, metin 250–300 kelime + `tools/chart_generate.py` grafiği), sonra hepsinin `check`'i. Not: 13.12 gecesi Cloudflare 429 verdi (günlük kota), çözüm testi yedeği o gün yoktu.

**2026-12-10 · eren (Claude ile) · Devir: Eren Şimşek → Eren Bağ (`erenbag`)**

- **Durum:** T06 (yazma ekranı) ve T07 (geri bildirim görünümü) bitti. Ayrıca P17 (Figma tasarım dili) T01–T05 bitti ve P18/P19/P20 faz dokümanları eklendi. Hepsi `eren` dalında, **PR #6** (CI yeşil, birleştirilebilir, inceleme bekliyor). `main`'de henüz yok: PR #6 alınmadan `git merge origin/main` bu dokümanları ve ekranları getirmez.
- **Sırada:** (1) PR #6 incelemesi; (2) **T02 + T05 kalibrasyonu** erenbag'de: SA metinleri → `content/calibration/`, `content/rubrics/SA-1.yaml`, `tools/eval_feedback.py`, en az 3 model karşılaştırması, ≥ %70 bant uyumu (09.12 notundaki dikkat maddeleri geçerli; açık soru: hoca notu TDN mi puan mı). Son tarih 15–16.12. (3) Metinler gecikirse P03-T01 (Lesen düzenleri), P03 şu an boşta.
- **Yeni ekran yazarken:** `docs/tasarim-sistemi.md` kurallarına uy (gömülü renk yok, `PageTitle`, `KiTag`, `StatusPanel` …).
- **Bilinen açıklar:** yeni ekranlar Figma'ya çizilmedi; Figma paletinde küçük yazı kontrastı 4.38–4.48:1 olan çiftler var (ekip kararı).

**2026-12-10 · eren (Claude ile) · P04-T07 bitti**

- **Kod:** `web/src/components/writing/feedback-view.tsx` (`FeedbackView`). Yazma ekranı gönderim `done` olunca editörün yerine bunu gösterir (SCH-2'de kaynak solda kalır). Yardımcılar `writing-core.ts`'te: `segmentText` (işaretli metin parçaları; Python kod noktası konumlarını JS UTF-16'ya çevirir, çakışanları atar), `tdnForWritingScore`, `ruleNotes`. Testler `writing-core.test.ts`'te (toplam 19).
- **Görünüm:** KI rozeti + 0–5 puan; yalnızca `SCH-*` görevlerinde TDN tahmini (02 §9'a göre puan × 4: 0–1 → TDN 3 altı, 2 → TDN 3, 3 → TDN 4, 4–5 → TDN 5; **kalibrasyonla (T02) gözden geçirilmeli**). Sert kurallar (`meta.applied_rules`) uygulandıysa açıklama satırı. İşaretli metin: 6 kategori renkli (grammatik kırmızı, rechtschreibung turuncu, zeichensetzung mavi, wortschatz mor, kohaerenz turkuaz, aufgabe pembe), tıklanınca kategori + kaynak (Regelprüfung/KI) + orijinal → öneri + açıklama. Kriter kartları (5 kriter, puan çubuğu + yorum), Stärken/Verbesserungen, Redemittel, açılır "Verbesserter Absatz", model adı.
- **Feedback melden:** `POST /api/submissions/{id}/report {reason, comment?}` → `feedback_reports` (migrasyon `0005_feedback_reports`). Gerekçeler: `bewertung`, `fehlermarkierung`, `unverstaendlich`, `sonstiges`; yorum ≤ 1000 karakter. Yalnızca `done` gönderimde (yoksa 409 `FEEDBACK_NOT_READY`), başkasının gönderiminde 404. `GET /api/submissions/{id}` artık `reported` alanı döner (yenilemeden sonra "bereits gemeldet"). Testler `api/tests/test_submissions.py` (5 yeni; Docker'da toplam 243 geçti). Bildirimler T02 kalibrasyonunda ve istem iyileştirmesinde okunmalı: `select reason, comment, submission_id from feedback_reports;`.
- **Kontrol:** Tarayıcıda örnek geri bildirimle (DB'ye elle yazıldı) masaüstü ve 375 px mobilde bakıldı; markaya tıklama, açılır paragraf, bildirim formu → DB kaydı, yenilemede "bereits gemeldet" denendi. Gerçek LLM çıktısıyla henüz denenmedi (anahtar yok).
- **Bilinen sınır:** Uygulamada karanlık mod henüz sınıf tabanlı açılmıyor; renk sınıflarının `dark:` varyantları hazır ama görsel olarak denenmedi (P15).

**2026-12-10 · eren (Claude ile) · P04-T06 bitti**

- **Kod:** `web/src/components/writing/` (`writing-task.tsx` ana ekran, `editor.tsx`, `word-counter.tsx`, `umlaut-bar.tsx`, `writing-timer.tsx`, `submission-status.tsx`), `web/src/lib/writing.ts` (gönderim kancaları), `web/src/lib/writing-core.ts` (saf yardımcılar). Ortak görev parçaları (`TaskHeader`, `StimulusView`, `BackLink`) `components/practice/task-parts.tsx`'e taşındı. Metinler `de.json` → `schreiben`.
- **Yönlendirme:** Tek bir `open_text` item'ı olan her görev (`isWritingTask`: SCH-1, SCH-2, GEN-WRITE …) `/aufgabe/[id]`'de yazma ekranıyla açılır; diğer görevler eskisi gibi.
- **Gönderim akışı:** "Abgeben" → `POST /api/attempts` → `POST /api/attempts/{id}/submit` (cevap kaydı, geçmişte görünsün) → `POST /api/submissions/writing` → 2 sn'de bir `GET /api/submissions/{id}` (`done`/`failed`'a kadar). Tamamlanan adımlar taslakta saklanır, hata sonrası tekrarlanmaz. **"Erneut senden":** metin değişmediyse ve hak varsa `/retry`, metin değiştiyse aynı denemeye yeni gönderim. Bu yüzden yazma görevlerinde asıl metin `submissions.text`'tir (`attempt_responses`'taki ilk gönderilen metindir).
- **Taslak:** `localStorage` → `fluencify:schreiben:<taskId>` (metin, deneme/gönderim kimliği, süre başlangıcı). Sayfa yenilenince metin, süre ve gönderim durumu geri gelir. "Neuen Text schreiben" taslağı siler. Gizli pencerede kaydedilemiyorsa uyarı çıkar.
- **Kelime hedefi:** item'daki `min_words`/`max_words`, yoksa SCH-1 ≥ 200, SCH-2 100–150. Renk: altında sarı, aralıkta yeşil, üstünde kırmızı. Not: `task_type_rules.py`'deki SCH-2 `words=(250, 300)` **kaynak metnin** uzunluğudur, öğrenci metninin değil.
- **Umlaut:** düğmeler + `Alt`/`⌥` + a/o/u/s (Shift ile büyük harf; `KeyboardEvent.code` kullanıldığı için klavye düzeninden bağımsız). Ekleme `execCommand("insertText")` ile yapılır, Strg+Z çalışır. Tarayıcı yazım denetimi kapalı.
- **Süre:** alıştırmada "Mit Zeitlimit üben" ile isteğe bağlı; `<WritingTask mode="exam">` ile zorunlu ve süre bitince metin otomatik gönderilir (P06 kullanacak). API şimdilik yalnızca `mode: "practice"` kabul ediyor; P06'da `attempts` şemasına `exam` eklenince `lib/writing.ts`'teki sabit değiştirilmeli.
- **SCH-2 düzeni:** `stimulus` varsa solda metin + grafik (masaüstünde yapışkan), sağda editör; mobilde alt alta. `chart` stimulus'unda `src` (PNG, P03-T06) yoksa `data` tablo olarak gösterilir (JSONB anahtar sırasını korumadığı için metin sütunları önce).
- **Sonuç:** `done` olunca T07'deki `FeedbackView` gösterilir (ilk sürümdeki geçici sonuç kartı kaldırıldı).
- **Test:** `web/src/lib/writing-core.test.ts` (14 test, Node'un yerleşik test aracı, ek paket yok): `cd web && npm test`. CI'a `npm test` adımı eklendi; bunun için `tsconfig.json`'a `allowImportingTsExtensions` eklendi. Tarayıcıda elle denendi (ayrı lokal stack, anahtarsız): yazma, umlaut düğmesi ve kısayolu, yenilemede taslak + süre, gönderim → `LLM_UNAVAILABLE` → metin duruyor → "Erneut senden" (retry ve metin değişince yeni gönderim), `done` görünümü (DB'ye elle yazılmış örnek geri bildirimle), SCH-2 düzeni, mobil 375 px.
- **Bilinen sınır:** Groq/OpenRouter anahtarları olmadan gerçek geri bildirim gelmez (`LLM_UNAVAILABLE`), bu beklenen davranış. Docker Desktop harici diske (`/Volumes/...`) erişimi kaybederse `docker compose up` bind mount hatası verir ("mkdir /Volumes/...: file exists"); Docker Desktop'ı yeniden başlatın veya Settings → Resources → File sharing'i kontrol edin.

**2026-12-09 · erenbag (Claude ile) · Devir: Eren Bağ → Eren Şimşek (`eren`)**

- **Durum:** T01, T03, T04 bitti; T05'in kodu bitti (`[~]`). Hepsi `main`'de (PR #3, #4, #5). `erenbag` dalında `main`'den fazla olarak yalnızca STATUS/devir notu commit'leri var. Sırada **T06 (yazma ekranı)**, ardından T07 (geri bildirim görünümü); ikisi kalibrasyon setine bağlı değil.
- **Kalibrasyon (T02 + T05'in son kabul maddesi) için plan, henüz karar değil:** Eren Bağ, okulundaki TestDaF hazırlık öğrencilerinin hocalarca notlandırılmış **SA (kâğıt sınav, Schriftlicher Ausdruck)** metinlerini getirmeyi öneriyor. Dikkat:
  - Öğrenci ve hoca izni alınmalı; ad, okul, imza silinmeli.
  - Görev soruları resmi Modellsatz'dan geliyorsa projeye kopyalanmaz; görev kendi cümlelerimizle özetlenir.
  - SA, dijital SCH-1/SCH-2'den farklı (grafik + argümantasyon, 60 dk; F-35, P16). Bu metinler için küçük bir `content/rubrics/SA-1.yaml` gerekir (`rubric.py` diğer rubrikler gibi yükler; sert kural eklenmezse genel kelime sınırları kullanılır).
  - Metinler harfi harfine (yazım hataları dahil) aktarılmalı.
  - **Açık soru:** Hocaların notu TDN 3/4/5 (unter TDN 3) mü, puan mı? Karşılaştırma ona göre (bant ↔ TDN eşlemesi) yazılacak.
  - Metinler gelmezse 04 §3'teki gibi ekip 12 metin yazar. Son tarih: model seçimi T08/T09'dan önce, en geç 15–16.12.
- **Kurulum:** Her geliştirici kendi ücretsiz anahtarlarını `.env`'e yazar (`GROQ_API_KEY`, `OPENROUTER_API_KEY`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`; adlar `.env.example`'da). Anahtar yoksa LLM çağrıları `LLM_UNAVAILABLE` verir; testler anahtarsız da geçer (mock'lu). Kontrol: `python tools/llm_smoke.py`. Windows'ta `.gitattributes` `*.sh` satır sonlarını korur; web konteyneri "set: illegal option" verirse dosyaları yeniden checkout et.
- **Testlerin tamamı (Docker):** `docker compose exec -T api sh -c "TEST_DATABASE_URL=postgresql+psycopg://fluencify:fluencify@db:5432/fluencify_test LANGUAGETOOL_INTEGRATION=1 LANGUAGETOOL_URL=http://languagetool:8010 python -m pytest -q"` (son durum: 238 test geçti).

**2026-12-08 · erenbag (Claude ile) · P04-T05 kodu bitti, kalibrasyon bekliyor**

- **Durum `[~]`:** Kod, testler ve canlı deneme tamam. Kalan tek kabul maddesi "kalibrasyon setinde banda uyum ≥ %70"; bunun için T02'nin kalibrasyon seti (puanlanmış öğrenci metinleri) gerekiyor. Set yazılınca `evaluate_writing` her metne çalıştırılıp bantlar karşılaştırılmalı.
- **Kod:** `content/rubrics/SCH-1.yaml`, `SCH-2.yaml`, `GEN-WRITE.yaml` (0–5 bantlar; kriterler `inhalt, aufgabenerfuellung, kohaerenz, wortschatz, grammatik`; 2'şer örnek; özgün metin). `api/app/ai/prompts/schreiben.md` (`{RUBRIK}` yer tutuculu sistem istemi). `api/app/ai/rubric.py` (`load_rubric`, `count_words`, `apply_hard_rules`). `api/app/submissions/writing_pipeline.py` (`evaluate_writing(task, text, llm=, lt=)`, `handle_writing`). `queue.HANDLERS["writing"]` artık bu hatta bağlı. Testler: `api/tests/test_writing_pipeline.py`.
- **Sert kurallar:** SCH-1: < 120 kelime → en fazla 2, < 200 → en fazla 3. SCH-2: < 70 veya > 200 → en fazla 3. Diğer rubrikler (`open_text` item'ının `min_words`/`max_words`'ü): < min/2 → 2, < min → 3, > max×1,5 → 3. `inhalt` ≤ 1 (konu dışı) → toplam en fazla 1. `source_errors` (SCH-2'de kaynakla çelişen bilgi) → `aufgabenerfuellung` −1. Uygulanan kurallar `feedback.criteria.meta.applied_rules`'da.
- **Ön kontrol hata kodları:** `TEXT_EMPTY`, `TEXT_TOO_SHORT` (< 10 kelime), `NOT_GERMAN` (Almanca sık kelime oranıyla). Diğer: `LLM_UNAVAILABLE`, `RUBRIC_MISSING`, `TASK_NOT_FOUND`.
- **Birleştirme:** LLM alıntısı metinde birebir bulunamazsa atılır (`meta.dropped_quotes`). LT ile çakışan LLM işaretlemesi atılır (LT öncelikli). LanguageTool kapalıysa hat yalnızca LLM ile devam eder (`meta.languagetool: "unavailable"`). Grußformelden sonraki kısa imzadaki yazım uyarıları atılır (LT özel adları hata sayıyordu: "Eren" → "Eden").
- **Canlı deneme (Groq `openai/gpt-oss-120b`, 93 kelimelik B1 e-postası):** ~6 sn, ~2.100 girdi + ~2.100 çıktı token'ı (çıktının ~1.500'ü modelin "düşünme" token'ı). Groq'un ~200K token/gün sınırıyla günde ~45 değerlendirme eder; sonrası OpenRouter'a geçer. İleride `reasoning_effort: low` denenerek token azaltılabilir (T02).
- **Bilinen sınır:** LLM önerileri bazen eksik/yanlış ("das ich" için bir denemede "das, ich" önerdi, diğerinde öneri vermedi). Prompt iyileştirmesi T02 kalibrasyonuyla birlikte yapılmalı.

**2026-12-08 · erenbag (Claude ile) · P04-T04 bitti**

- **Kod:** `api/app/submissions/` (`models.py`, `queue.py`, `router.py`, `schemas.py`), migrasyon `0004_submissions`, `api/app/worker.py`. Testler: `api/tests/test_submissions.py`.
- **Akış:** `POST /api/submissions/writing {attempt_id, text}` → 202 `{id, status: "queued"}`. Deneme kullanıcıya ait olmalı, görevde `open_text` item'ı olmalı, metin boş olmamalı (≤ 10.000 karakter); aynı denemenin işlenmekte olan gönderimi varsa 409 `SUBMISSION_IN_PROGRESS`. `GET /api/submissions/{id}` durum + `done` ise geri bildirim (puan, kriterler, işaretlemeler). `POST /api/submissions/{id}/retry` yalnızca `failed` ve `attempts_count < 3` iken.
- **Worker:** `queue.claim_next_job` en eski `queued` işi `FOR UPDATE SKIP LOCKED` ile alır, `analyzing` (konuşmada `transcribing`) yapar, `attempts_count`'u artırır. `run_job` işi `HANDLERS[kind]`'e verir. İşleyici sözleşmesi: `handler(db, submission) -> Feedback` (commit etmez); `JobError(code)` → `failed` + `error_code`, beklenmeyen hata → `INTERNAL_ERROR`. Metin hiçbir durumda değişmez. Her 60 sn'de `recover_stale_jobs`: 5 dk'dan eski kilitli işler yeniden kuyruğa, deneme hakkı bittiyse `failed (WORKER_TIMEOUT)`.
- **T05 için (yapıldı):** `HANDLERS["writing"]` önceden bilerek `PIPELINE_NOT_READY` hatası veriyordu. `writing_pipeline.py` yazılınca `queue.HANDLERS["writing"]` ona bağlanmalı. `LLMUnavailableError`/`LanguageToolError` işleyici içinde `JobError("LLM_UNAVAILABLE")` vb. olarak fırlatılmalı.
- **Dikkat:** Worker ayrı süreçte çalıştığı için `app/worker.py` başında `import app.models` şart (yoksa `attempts` tablosu bilinmez, `NoReferencedTableError`). Testi: `test_worker_module_registers_all_tables`.
- **Test:** iki worker aynı işi almıyor (kilitli satır atlanıyor + 4 iş parçacığı 12 işi paylaşıyor, tekrar yok); başarısız işte metin korunuyor, retry çalışıyor, 3 deneme sınırı; takılı iş kurtarma. Docker'da gerçek worker ile uçtan uca denendi (gönderim ~1 sn'de alındı).

**2026-12-08 · erenbag (Claude ile) · P04-T03 bitti**

- **Kod:** `api/app/ai/languagetool.py` → `check_text(text)` / `LanguageToolClient.check(text)` → `list[LTIssue]` (`start, end, category, original, suggestion, message, rule_id`; `as_dict()`). Hata durumunda `LanguageToolError` (`LANGUAGETOOL_UNAVAILABLE`); T05'te hattın bu durumda LLM ile devam edip etmeyeceğine karar verilmeli.
- **Kategori eşlemesi:** GRAMMAR, MISC → `grammatik`; TYPOS, CASING, COMPOUNDING, CONFUSED_WORDS (das/dass), OLD_SPELLING → `rechtschreibung`; PUNCTUATION, HILFESTELLUNG_KOMMASETZUNG, TYPOGRAPHY → `zeichensetzung`. Stil/öneri kategorileri ve `issueType` style/locale-violation atılır; listede olmayan yeni bir kategori de atılır ve loglanır. Ek filtre: `.env` → `LANGUAGETOOL_IGNORE_CATEGORIES`, `LANGUAGETOOL_IGNORE_RULES`. 03 §4'teki `error_annotations.category` listesine `zeichensetzung` eklendi.
- **Konumlar** Python indeksidir (`text[start:end] == original`); LanguageTool UTF-16 saydığı için emoji vb. karakterlerde dönüştürülür.
- **Test:** `api/tests/test_languagetool.py`. Kabul testi, LanguageTool 6.8'in 10 bilinen hatalı metne (`tests/fixtures/languagetool/zehn_fehler.txt`) verdiği **kayıtlı yanıtla** çalışır; CI LanguageTool'a çıkmaz. Canlı sürüm: `LANGUAGETOOL_INTEGRATION=1` (Docker'da 10/10 geçti). `.gitattributes` fixture dosyalarını satır sonu dönüşümünden korur.
- **Bilinen sınır:** LanguageTool varsayılan seviyede "habe … gefahren" (sein/haben) ve "schön aber" (eksik virgül) hatalarını yakalamadı; `level=picky` yalnızca yan cümle sırası hatasını ekledi. Bu tür hatalar LLM'e (T05) kalıyor.

**2026-12-08 · erenbag (Claude ile) · P04-T01 bitti**

- **Kod:** `api/app/ai/llm_gateway.py` (`complete_json(messages, schema, task_kind) -> LLMResult`), `api/app/ai/cache.py` (`ai_cache` tablosu + `DbCache`), migrasyon `0003_ai_cache`, `api/app/ai/models.yaml`, `api/app/ai/smoke.py` + `tools/llm_smoke.py`. Testler: `api/tests/test_llm_gateway.py` (mock'lu; CI gerçek API'ye çıkmaz).
- **`ai_cache` tablosu T01'de eklendi** (faz dosyasında T04'te listeleniyordu; gateway önbelleği için şimdi gerekli). T04 yalnızca `submissions`, `feedback`, `error_annotations` tablolarını ekler.
- **Önbellek anahtarı:** girdi (mesajlar + şema + `task_kind`) + sağlayıcı + model. `DEMO_MODE=true` iken modelden bağımsız olarak aynı girdiye ait herhangi bir yanıt kullanılır. Öğrenci metni tabloya ve loga yazılmaz, yalnızca hash'i anahtara girer.
- **Yeniden deneme:** 429/5xx/zaman aşımında aynı sağlayıcıda `LLM_MAX_RETRIES` (varsayılan 1) kez üstel bekleme (1 sn, 2 sn …; `Retry-After` en fazla 10 sn), sonra sıradaki sağlayıcı. 401/400 gibi hatalarda beklemeden geçilir.
- **Sağlayıcılar ve modeller (2026-12-08; model adları her sağlayıcının API'sinden doğrulandı, limitler ikincil kaynak):**
  | Sağlayıcı | Ücretsiz limit | Varsayılan model | Smoke süresi | Alternatifler (T02'de denenecek) |
  |---|---|---|---|---|
  | Groq | model başına ~30 istek/dk, ~1.000 istek/gün, ~200K token/gün | `openai/gpt-oss-120b` | 0,5–1,2 sn | `openai/gpt-oss-20b`, `qwen/qwen3.8-27b` |
  | OpenRouter | `:free` modellerde 20 istek/dk, 50 istek/gün (kredi alınmazsa) | `nvidia/nemotron-3-ultra-550b-a55b:free` | ~3,5 sn | `google/gemma-4-31b-it:free`, `google/gemma-4-26b-a4b-it:free` (ikisi de testte sık 429 verdi) |
  | Cloudflare Workers AI | günde 10.000 Neuron (Free plan) | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | 0,6–0,8 sn | `@cf/openai/gpt-oss-120b`, `@cf/qwen/qwen3.8-27b`, `@cf/mistralai/mistral-small-3.1-24b-instruct`, `@cf/google/gemma-4-26b-a4b-it` |
  | Ollama (yerel) | kota yok, CPU'da yavaş | `qwen2.5:3b` | denenmedi | – |
- **Dikkat:** Groq'ta `llama-3.3-70b-versatile` ve `qwen/qwen3-32b` artık yok; OpenRouter'daki `:free` listesi de çok değişken. Model adını değiştirmeden önce `python tools/llm_smoke.py --list-models` çalıştırın.
- **Smoke:** `python tools/llm_smoke.py` (her sağlayıcıyı ayrı dener) ve `--chain` (zinciri bir kez çağırır). Repo kökündeki `.env` dosyasını okur. 2026-12-08'de üç sağlayıcı da geçerli JSON döndürdü.
- **Uçtan uca (Docker):** `docker compose up` ile api içinde `complete_json` gerçek Groq'a gitti (~1 sn), ikinci çağrı `ai_cache`'ten geldi (0 ms). 183 test geçti.
- **Windows uyarısı:** Git, Windows'ta `.sh` dosyalarını CRLF'ye çeviriyordu ve `web` konteyneri `set: illegal option -` hatasıyla açılmıyordu. Kökte `.gitattributes` (`*.sh text eol=lf`) eklendi. Eski bir klonda hata hâlâ görülürse dosyayı silip yeniden çıkarın: `del web\docker-entrypoint.sh` ve `git checkout -- web/docker-entrypoint.sh`.
- **Sıradaki:** T02 (kalibrasyon) gateway'i kullanır; T03 (LanguageTool) ve T04 (submissions + worker) bağımsız başlanabilir.
