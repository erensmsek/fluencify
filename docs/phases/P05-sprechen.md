# P05 – Sprechen (Kayıt, STT, Geri Bildirim)

**Durum:** Devam ediyor (eren, 12.12) · **Hedef:** Demo · **Önerilen pencere:** 12–16.12

## Amaç

Dijital TestDaF'ın yarı doğrudan (SOPI) konuşma bölümünü simüle etmek. Durum ve görev gösterilir, kurgusal muhatap konuşur, hazırlık süresi işler, kayıt otomatik başlar ve durur. Ardından transkript, akıcılık metrikleri ve rubriğe dayalı geri bildirim verilir.

## Ön koşullar

P04-T01 (gateway), P04-T03 (LanguageTool), P04-T04 (worker ve gönderimler). T06 için P02-T08 (görev ekranı).

## Kapsam / Kapsam dışı

- **Kapsam:** F-27, F-28, F-29. SPR-1, SPR-2, SPR-3 (SPR-5 zaman kalırsa).
- **Kapsam dışı:** fonem düzeyinde telaffuz analizi, SPR-4/6/7 (P09), gerçek zamanlı (canlı) transkripsiyon.

## Görevler

- [~] **P05-T01 – Hazırlık sürelerinin teyidi ve SOPI akış tasarımı** (süreler teyit edildi 15.12, kayra; akış diyagramı ekip onayı bekliyor)
  - **Ne:** Resmi demo sürümündeki Sprechen ses kayıtlarını ([research §5](../research/01-testdaf-sinav-analizi.md#5-konuşma-sprechen--7-görev-35-dk)) dinleyip 7 görevin hazırlık sürelerini çıkar. [02 §4](../02-icerik-modeli-ve-mufredat.md#4-testdaf-görev-tipleri-23) tablosundaki geçici değerleri güncelle. SOPI ekran akışını (durumlar ve geçişler) kısa bir diyagramla Devir notlarına ekle.
  - **Kabul:** 7 görevin hazırlık ve konuşma süreleri kaynaklı olarak dokümanda. Akış diyagramı ekipçe onaylandı.

- [~] **P05-T02 – Kayıt bileşeni (`Recorder`)**
  - **Ne:**
    - MediaRecorder; tarayıcıya göre MIME seçimi (Chrome/Firefox `audio/webm`, Safari `audio/mp4`).
    - Mikrofon izni ve reddedilme durumunda Almanca yönlendirme.
    - Ses seviyesi göstergesi, maksimum süre (`answer_seconds`) dolunca otomatik durdurma.
    - Alıştırma modunda kaydı dinleme ve "Neu aufnehmen".
    - Kayıt öncesi "Mikrofontest" ekranı.
  - **Kabul:** Chrome, Firefox, Edge ve Safari'de (güncel sürümler) kayıt alınıp yüklenebiliyor. Kontrol listesi Devir notlarında.

- [x] **P05-T03 – STT gateway ve konuşma işleyicisi (worker)**
  - **Ne:**
    - `api/app/ai/stt_gateway.py`: `STT_PROVIDER_CHAIN` (Groq Whisper large-v3 ücretsiz kota → yerel faster-whisper `small`/int8). İstek: `language=de`, segment ve kelime zaman damgaları, dolgu sözcükleri için başlangıç istemi.
    - `POST /api/submissions/speaking` (multipart, ≤ 10 MB, ≤ 3 dk).
    - Worker'da `speaking` işleyicisi: ffmpeg ile wav 16 kHz mono → STT → boş veya < 5 kelime ise `failed (NO_SPEECH)` → transkripti kaydet → **ses dosyasını sil** → durum `analyzing`.
    - Yerel model Docker'da ayrı bir profil olarak eklenir (`--profile stt-local`) ki varsayılan imaj şişmesin.
  - **Kabul:** 60 sn'lik Almanca kayıt Groq ile ≤ 15 sn'de transkribe ediliyor. Groq kapalıyken yerel yedek çalışıyor (daha yavaş olabilir). İşlem bitince ses dosyası diskte kalmıyor (test).

- [x] **P05-T04 – Akıcılık metrikleri**
  - **Ne:** `api/app/ai/speech_metrics.py`: zaman damgalarından konuşma süresi, kelime/dk, 0,5 sn ve 1,5 sn'den uzun duraklama sayısı, dolgu sözcüğü sayısı (äh, ähm, hm, also … yapılandırılabilir liste), konuşma süresinin verilen süreye oranı, (varsa) ortalama kelime güveni. Sonuç `speech_metrics` tablosuna yazılır. Arayüz için basit bir "Flüssigkeit (Schätzung)" bandı (niedrig/mittel/hoch) hesaplanır. Eşikler yapılandırma dosyasında tutulur.
  - **Kabul:** Sabit zaman damgalı test verileriyle birim testleri. Eşikler Devir notlarında gerekçelendirilmiş.

- [~] **P05-T05 – Sprechen rubrikleri ve değerlendirme hattı**
  - **Ne:**
    - `content/rubrics/sprechen/SPR-2.yaml`, `SPR-3.yaml` (0–5, [04 §5](../04-yapay-zeka-stratejisi.md#5-sprechen-akışı-spr-17) kriterleri). SPR-3 için kaynak metne sadakat göstergeleri eklenir.
    - SPR-1 puanlanmaz (ısınma), yalnızca kısa geri bildirim alır.
    - `speaking_pipeline.py`: transkript + metrikler + görev (+ SPR-3 kaynak metni) → LLM → doğrulama → sert kurallar (ör. konuşma süresinin %30'undan azı kullanıldıysa en fazla 2) → kayıt.

    Gerektiğinde transkript LanguageTool'dan da geçer, ama konuşma diline özgü kurallar (büyük harf, noktalama) filtrelenir.
  - **Kabul:** Birim testleri (sert kurallar, SPR-1 puansız akış). Ekipten 3 kişinin 6 örnek kaydı makul bantlarda puanlanıyor (Devir notlarında tablo).

- [x] **P05-T06 – SOPI arayüz akışı**
  - **Ne:** `components/speaking/SopiFlow`:
    1. Durum ekranı (rol, yer, muhatap görseli) ve görev metni.
    2. Muhatabın sesli girişi (TTS ile önceden üretilmiş).
    3. Hazırlık geri sayımı (not alanı açık).
    4. Sinyal sesi → kayıt otomatik başlar, konuşma geri sayımı.
    5. Süre dolunca otomatik durur → gönderim → durum göstergesi.

    SPR-3'te metin `stimulus_visible_seconds` (240 sn) boyunca görünür, sonra gizlenir. Alıştırma modunda "Erneut aufnehmen" ve süreyi atlama seçenekleri var.
  - **Kabul:** SPR-1/2/3 akışı uçtan uca çalışıyor. Sınav modu bayrağıyla (P06 kullanacak) atlama ve tekrar kapatılabiliyor.

- [x] **P05-T07 – Konuşma geri bildirim görünümü**
  - **Ne:**
    - Transkript ve üzerinde işaretli dil hataları.
    - Metrik kartları (kelime/dk, duraklamalar, dolgu sözcükleri, kullanılan süre).
    - Kriter puanları ve yorumlar, Redemittel önerileri, "bessere Formulierung" örnekleri.
    - "KI-Einschätzung" rozeti ve "Aussprache wird nicht bewertet" bilgi notu.
  - **Kabul:** Örnek verilerle görsel kontrol, mobilde okunaklı.

- [x] **P05-T08 – Sprechen içeriği** (15.12, kayra)
  - **Ne:** SPR-1, SPR-2, SPR-3 için **3–4'er görev (B1 · B2 · C1)**: durum metni, muhatap girdisi (TTS sesi), SPR-3 için 250–300 kelimelik okuma metni, göreve özgü rubrik beklentileri. Görevler `format_reviewed` seviyesine getirilir.
  - **Bağımlılık:** P03-T05 (TTS).
  - **Kabul:** 9–12 görev doğrulamadan geçer, katalogda görünür ve uçtan uca geri bildirim üretir.

## Fazın kabul kriterleri

- Öğrenci SPR-1/2/3'ü gerçek sınav akışında çözer. 60 saniyelik bir kayıt için transkript, akıcılık metrikleri ve rubrik geri bildirimi en fazla ~60 saniyede gelir.
- Ses dosyaları saklanmaz. Telaffuz sınırı arayüzde açıkça belirtilir.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-15 · kayra · P05-T01: süreler teyit edildi

- kayra dijital TestDaF demo sürümünün Sprechen bölümünü dinledi (testdaf.de). Hazırlık + konuşma: A1 0:30+0:45 · A2 **0:45**+1:30 · A3 4:00 (metin görünür) + 2:00 · A4 **1:30**+1:30 · A5 **2:00**+2:30 · A6 **1:30**+2:00 · A7 **1:30**+1:30. Konuşma süreleri resmi sitedeki tabloyla da aynı. Kalın olanlar geçici değerden farklı; tablo aşağıda güncellendi, 02 §4 notu da.
- `spr2-000*` görevleri 45 sn hazırlığa çekildi. **eren için açık:** `content/_examples/ex-spr2.yaml` (60 sn) ve `content/strategies/SPR-2.yaml` ("etwa 60 Sekunden") hâlâ eski değerde; SPR-3'te demo metin kapandıktan sonra ayrı hazırlık vermiyor, bizim görevlerde `prep_seconds: 30` duruyor (0 yapılırsa `TimingLine` "Vorbereitung: 0 Sek." gösterir) – istenirse arayüzle birlikte düzeltilir. SPR-4…7 içeriği demoda yok, değerler yalnızca kayıt için.

### 2026-12-15 · kayra · P05-T08 bitti (Sprechen içeriği)

- 9 görev `content/testdaf/sprechen/SPR-1|2|3/`: her tipten B1/B2/C1. Süreler 02 §4'teki geçici değerler (SPR-1 30+45 sn, SPR-2 60+90 sn, SPR-3 metin 240 sn görünür + 30 + 120 sn); P05-T01 teyidiyle değişirse `timing` alanları güncellenir.
- SPR-1: muhatabın sesli mesajı Piper ile (`content/media/_sources/spr1-*.yaml` → `content/media/audio/spr1-*.mp3`), Hören'deki ses kuralı geçerli (yalnızca kerstin + thorsten). SPR-2 yalnızca durum metni. SPR-3 okuma metinleri 256–269 kelime, özgün.
- `check --promote` 9/9 temiz (konuşma görevlerinde çözüm testi yok, 0/0 normal), doğrulayıcı 0 hata. kayra SPR-1 seslerini dinledi, sayfaları ve bir kaydı denedi → `format_reviewed`.
- Sonraki pencerede: P05-T01/T02 test talimatı (süre teyidi, 4 tarayıcıda mikrofon testi).

### 2026-12-12 · eren · P05-T06: SOPI akışı

- **Bileşen:** `web/src/components/speaking/sopi-flow.tsx` (`SopiFlow`), saf mantık `web/src/lib/sopi-core.ts` (aşamalar, süreler, uyaran görünürlüğü, mod izinleri; testli). `SpeakingTask` artık kayıt için bunu kullanıyor; tek `speech` item'lı görevler **her iki modda** buraya gelir (`?modus=pruefung` → `exam`).
- **Aşamalar:** Situation (görev metni, süreler, mikrofon testi, "Start" = mikrofon izni) → Lesen (yalnız `stimulus_visible_seconds` ve metin uyaranı varsa; metin yalnızca burada görünür, "Start"tan önce de gizli) → Gesprächspartner (audio uyaranı varsa, bir kez, otomatik; tarayıcı engellerse "Abspielen" düğmesi) → Vorbereitung (geri sayım, not alanı; notlar kaydedilmez) → sinyal sesi (Web Audio, 880 Hz) → kayıt otomatik başlar, `answer_seconds` dolunca durur (üst sınır 180 sn).
- **Alıştırma:** Lesen/Vorbereitung "Überspringen", partner "Weiter", "Aufnahme beenden", kayıt sonrası dinle / "Neu aufnehmen" (hazırlıktan tekrar) / "Aufnahme senden".
- **Sınav (`exam`, P06 kullanacak):** atlama, erken bitirme, dinleme ve yeniden kayıt yok; kayıt bitince hemen gönderilir (deneme `mode: exam`); hata ekranında da "Neu aufnehmen" yok.
- **Şemadan sapma (T01 taslağı):** SPR-3'te metin okuma aşamasından sonra (hazırlıkta) gizleniyor; "4 dk görünür + 30 sn hazırlık" böyle uygulandı. Hazırlık süreleri hâlâ T01 teyidini bekliyor.
- **Yeni örnek:** `ex-spr1` (B1, "Laute Mitbewohnerin", Lena'nın sesli girişi `content/media/_sources/ex-spr1.yaml` → `audio/ex-spr1.mp3`, 21,5 sn).
- **Deneme (12.12, tarayıcı, sahte mikrofon):** SPR-1 (partner sesi kendiliğinden çaldı ve bitince hazırlığa geçti → hazırlık bitince sinyal + kayıt → 45 sn'de otomatik durdu → Neu aufnehmen → Überspringen → erken bitir → gönder → puansız geri bildirim), SPR-3 (metin intro'da gizli, Lesen'de görünür 4:00, hazırlıkta gizli), SPR-2 sınav modu (düğme yok, 90 sn sonra otomatik gönderim, geri bildirim, tekrar düğmesi yok).

### 2026-12-12 · eren · P05-T07: konuşma geri bildirim görünümü

- **Bileşen:** `web/src/components/speaking/speaking-feedback.tsx`. Değerlendirme bitince `SpeakingTask` bunu gösterir; analiz sürerken eski sade görünüm (`speaking-result.tsx`: transkript + ölçüler) kalır.
- **İçerik:** puan (SPR-1'de "nicht bewertet" notu, kriterlerde yalnız yorum), sert kural notları, "Aussprache wird nicht bewertet" bilgisi, işaretli transkript (kategori renkleri yazma görünümüyle aynı), **uzun duraklamalar transkriptte süreleriyle** (API artık `speech_metrics.words` döndürüyor; konum hesabı `web/src/lib/speaking-core.ts`, testli), ölçü kartları, kriterler, kaynak hataları (SPR-3), güçlü yönler/öneriler, Redemittel, "So kannst du es besser sagen" çiftleri, "Feedback melden". `ListCard` ve `ReportFeedback` yazma görünümünden (`feedback-view.tsx`) dışa aktarılarak yeniden kullanıldı; davranışları değişmedi.
- **Mobil:** işaretler `<button>` yerine `span role="button"` (klavye: Enter/Boşluk). Chrome'da buton satır kırılınca blok gibi davranıyor ve uzun alıntılarda düzen bozuluyordu. **Not (P04 görünümü):** yazma geri bildiriminde uzun işaretlerde aynı sorun olabilir, sahibine bildirilmeli.
- **Whisper sessizlik uydurması:** tarayıcı denemesinde kaydın sonundaki sessizlikte Whisper "Vielen Dank." ekledi ve konuşma süresini 29 sn → 59 sn şişirdi. `speech_metrics.trim_hallucinations`: uzun sessizlikten (≥ 3 sn) sonra gelen ve tamamı listede olan kapanış ifadesi (`speech_metrics.yaml › hallucinations`) ve ses süresinden sonra başlayan kelimeler atılır; transkript de kesilir.
- **Deneme (12.12):** Piper ile üretilmiş 30 sn'lik SPR-2 cevabı, sahte mikrofonla tarayıcıdan gönderildi → Groq STT + gpt-oss-120b → ekranda 3/5 (kısa cevap), 5 duraklama işareti, 3 işaret, Redemittel ve daha iyi formülasyonlar. 375 px'te yatay taşma yok.

### 2026-12-12 · eren · P05-T05: rubrikler ve değerlendirme hattı (kod bitti, gerçek kayıtlarla kalibrasyon bekliyor)

- **Rubrikler:** `content/rubrics/sprechen/` → `SPR-1` (`scored: false`), `SPR-2`, `SPR-3` (`source_based: true`), `GEN-SPEAK` (ex-speech için). 7 kriter: inhalt, aufgabenerfuellung, situationsangemessenheit, kohaerenz, sprachliche_mittel, korrektheit, fluessigkeit (04 §5). Yazma rubrikleriyle (`content/rubrics/*.yaml`, P04-T05, erenbag) karışmasın diye **alt klasörde** ve ayrı modülde (`app/ai/speaking_rubric.py`); erenbag'in dosyalarına dokunulmadı (yalnızca `writing_pipeline`'dan `locate_quote`/`merge_annotations` içe aktarılıyor).
- **Hat:** `app/submissions/speaking_pipeline.py` + istem `app/ai/prompts/sprechen.md`. Girdi: görev (SPR-3'te kaynak metin), transkript, T04 metrikleri. LLM'e transkriptin STT çıktısı olduğu (yazım/noktalama değerlendirilmez), duraklamaların yalnızca metriklerde göründüğü söylenir. LanguageTool transkriptte yalnızca dilbilgisi için (yazım, noktalama ve büyük harf kuralları atılır). Çıktı: puan, 7 kriter + yorum, güçlü yönler, öneriler, işaretler (transkriptte bulunan alıntılar), Redemittel, `better_phrasings` (T07'deki "bessere Formulierung").
- **Sert kurallar:** sürenin < %30'u → en fazla 2 (`SHORT_ANSWER`); `inhalt` ≤ 1 → en fazla 1; SPR-3'te kaynak dışı bilgi → `aufgabenerfuellung` −1; metrik bandı "niedrig" → `fluessigkeit` en fazla 2. SPR-1: `Feedback.score` boş, kriterlerde yalnızca yorum. Telaffuzdan söz eden güçlü yön/öneri maddeleri kodla atılır (LLM istemdeki yasağa rağmen bir kez "klare Aussprache" yazdı).
- **Worker:** `speaking.analyze_speaking` artık bu hattı çağırıyor; hata kodları `LLM_UNAVAILABLE` (yeniden denenebilir, STT tekrarlanmaz), `RUBRIC_MISSING`.
- **Örnek görevler:** `ex-spr2` (B2, Wohnheim oder WG), `ex-spr3` (B2, 267 kelimelik özgün metin "Klausur per Mausklick", metin 240 sn görünür).
- **Gerçek LLM denemesi (12.12, Groq gpt-oss-120b, uydurma transkriptler, gerçek kayıt değil):**

| Örnek | Not | Kurallar | Yorum |
|---|---|---|---|
| SPR-2 güçlü (C1'e yakın, 86/90 sn) | 5 | – | beklenen 4–5 |
| SPR-2 orta (B1, sık „äh“) | 3 | – | beklenen 2–3; `korrektheit` 4 cömert („weil es ist billig“) |
| SPR-2 zayıf (A2, 24/90 sn) | 1 | – | beklenen 1 |
| SPR-3 iyi özet | 5 | – | beklenen 4–5 |
| SPR-3 kaynak hataları + kendi görüşü | 1 | SOURCE_ERRORS | 3 kaynak hatasını doğru buldu |
| SPR-1 (puansız) | – | – | puan gizlendi; test görevi ile transkript uyuşmadığı için „konu dışı“ dedi (benim test hatam) |

  Sıralama tutarlı. **Groq ücretsiz kotası** art arda istekte 429 verdi (dakikalık token sınırı); worker'da sorun değil (zincir sıradaki sağlayıcıya geçer, yeniden deneme var), ama demo öncesi önbellek (`DEMO_MODE`) düşünülmeli.
- **Kabul için kalan:** ekipten 3 kişinin 6 gerçek kaydı (ör. ex-spr2 ve ex-spr3, farklı seviyeler) → buraya tablo: kişi, görev, beklenen bant, KI notu. Görülen eğilim: korrektheit cömert olabilir; gerekirse rubrik örnekleri artırılır.


### 2026-12-12 · eren · P05-T03 bitti (STT gateway, yükleme, worker)

- **STT gateway:** `api/app/ai/stt_gateway.py`. Zincir `STT_PROVIDER_CHAIN=groq,local`; anahtarı/adresi boş olan atlanır, 429/5xx/zaman aşımında sıradakine geçilir. İkisi de OpenAI uyumlu `/audio/transcriptions` (`verbose_json`, kelime + segment zaman damgaları, `language=de`, dolgu içeren başlangıç istemi). Groq `GROQ_API_KEY`'i LLM ile paylaşır (ek anahtar yok).
- **Yerel yedek:** `infra/stt-local/` (faster-whisper `small`, int8, CPU). `docker compose --profile stt-local up -d stt-local` + `.env`: `STT_LOCAL_URL=http://stt-local:9000/v1`. Model ilk istekte iner (~480 MB, `whisper_models` volume'unda kalır). Girdi her zaman worker'ın hazırladığı 16 kHz mono wav; PyAV kullanılmıyor (sürüm uyumsuzluğu çıkmıştı).
- **Yükleme:** `POST /api/submissions/speaking` (multipart `attempt_id`, `audio`). webm/opus, mp4/aac (Safari), ogg, wav, mp3. Sınırlar: ≤ 10 MB (413), ffprobe ile ≤ 3 dk + 2 sn pay (422), okunamayan dosya 422 `AUDIO_INVALID`. Dosya adı rastgele, yalnızca ad saklanır. Hata durumunda dosya hemen silinir.
- **Worker (`app/submissions/speaking.py`):** ffmpeg → wav 16 kHz → STT → < 5 kelime ise `failed (NO_SPEECH)` → transkript, süre ve `speech_metrics` (T04; kelime zamanları da `details.words`'te, T07 için) kaydedilir → **ses silinir** → `analyzing` (ara commit). Değerlendirme (`analyze_speaking`) şimdilik puansız `Feedback` döner; **T05 burayı değiştirecek**. Değerlendirme başarısız olup yeniden denenirse STT tekrarlanmaz.
- **Ses dosyası kalmaz:** başarılı STT, `NO_SPEECH`/`AUDIO_INVALID`/`AUDIO_MISSING` (yeniden denenemez, `can_retry=false`) ve 3. denemede `STT_UNAVAILABLE` sonrası silinir. `STT_UNAVAILABLE`'da ilk iki denemede ses bekler (retry için). Worker 60 sn'de bir 24 saatten eski dosyaları da siler (`SPEECH_ORPHAN_HOURS`). API ve worker `speech_uploads` volume'unu paylaşır (`/data/speech`).
- **Web:** Tek `speech` item'lı görevler (alıştırma modu) yeni `SpeakingTask` ekranını kullanır: Mikrofontest → kayıt (süre `answer_seconds`'tan, en fazla 3 dk) → "Aufnahme senden" → durum → transkript + ölçüler (KI-Einschätzung etiketi, "Aussprache wird nicht bewertet"). SOPI akışı (T06) ve ayrıntılı geri bildirim (T07) bunun yerine/üstüne gelir.
- **Ölçümler (12.12, Claude; 60 sn'lik Piper Almanca örneği `ex-hoe1.mp3`'ten):**

| Sağlayıcı | Süre | Kelime | Not |
|---|---|---|---|
| Groq whisper-large-v3 | **2,1 sn** (kabul: ≤ 15 sn) | 147 | metin doğru |
| Yerel faster-whisper small int8 (Mac, Docker CPU) | **8,9 sn** (model önbellekte) | 149 | birkaç kelime hatası ("Ein Name ist Eibas"), ortalama güven 0,93 |

  Tarayıcıda uçtan uca (sahte mikrofon = Piper sesi, 16 sn): yükleme → Groq (1,4 sn) → transkript + ölçüler ekranda, ses klasörü boş, `audio_path` boş.
- **Testler:** `api/tests/test_speaking.py` (17 test: sağlayıcı zinciri ve istek alanları, segmentten kelime türetme, yükleme sınırları ve dosya kalmaması, Safari mp4, başkasının denemesi, NO_SPEECH, bozuk ses, STT kesintisi ve 3. denemede silme, yeniden deneme, analiz hatasında transkriptin korunması, yetim dosya temizliği). Testler ffmpeg ister (API imajında var).
- **Dikkat:** `python-multipart` bağımlılığı eklendi → `docker compose build api worker` gerekir. Gerçek mikrofonla 4 tarayıcı denemesi (T02 tablosu) artık "yükleme" sütununu da kapsayabilir.


### 2026-12-12 · eren · P05-T04 bitti (akıcılık metrikleri)

- **Kod:** `api/app/ai/speech_metrics.py` → `compute_metrics(words, answer_seconds)`. Girdi STT'nin kelime zaman damgaları (`Word(text, start, end, probability)`), ses gerekmez. Çıktı: konuşma süresi (ilk kelime → son kelime), kelime sayısı ve kelime/dk (**dolgular hariç**), duraklama (> 0,5 sn) ve uzun duraklama (> 1,5 sn) sayısı, dolgu sayısı ve listesi, kullanılan süre oranı, ortalama kelime güveni (yalnızca STT verirse; Groq vermez, faster-whisper verir), "Flüssigkeit (Schätzung)" bandı.
- **Tablo:** `speech_metrics` (migration `0007`, `submission_id` başına bir satır, gönderim silinince silinir). `SpeechMetricsRow.from_metrics()` ile yazılır. Worker'a bağlanması T03/T05'te.
- **Eşikler** `api/app/ai/speech_metrics.yaml` dosyasında; kalibrasyonda (T05, örnek kayıtlar) yalnızca bu dosya değişir. Gerekçeler:
  - *Duraklama 0,5 / 1,5 sn:* 04 §5'teki tanım. 0,5 sn akıcılık araştırmalarında yaygın "sessiz duraklama" alt sınırı (daha kısası nefes/doğal ara); 1,5 sn üstü genelde kelime veya fikir arama.
  - *Kelime/dk 75 / 110:* Ana dilde rahat konuşma ~140–180 kelime/dk. B1 öğrenciler sınavda çoğunlukla 70–100, C1'e yakın konuşanlar 110+ civarında. Dolgular sayılmadığı için eşikler muhafazakâr tutuldu.
  - *Uzun duraklama/dk ≤ 1 iyi, ≤ 3 kabul; dolgu/dk ≤ 4 iyi, ≤ 8 kabul:* 2 dakikalık bir cevapta 2'den az uzun duraklama ve ~8 "äh" doğal sayılır; daha sık olanı dinleyeni yorar.
  - *Süre oranı 0,4 / 0,7 ve 0,3 tavanı:* Verilen sürenin %30'undan azı kullanılırsa band en fazla "niedrig" (T05'teki sert kuralla uyumlu: < %30 → puan en fazla 2).
  - Band: 4 ölçüt × 0–2 puan; ≥ 6 hoch, ≥ 3 mittel. Ölçek kaba ve bilerek üç kademeli: ince puan rubrikte LLM'in işi, band yalnızca yön gösterir.
- **Dolgular:** "äh, ähm, öh, hm …" ve uzatılmış yazımlar ("äähm", "hmm") her zaman sayılır. "also, sozusagen, halt, genau …" gerçek sözcük de olduğu için yalnızca önünde ve arkasında duraklama varsa veya başka bir dolguya bitişikse sayılır; cevabın başındaki "Also, …" sayılmaz. Whisper dolguları zaman zaman yazmadan atar; bu yüzden T03'te başlangıç istemi ("Ähm, also, äh, ich denke …") verilmeli, yine de dolgu sayısı alt sınır olarak okunmalı.
- **Testler:** `api/tests/test_speech_metrics.py` (11 test: eşik sınırları, dolgu türleri ve bağlam, sırasız girdi, band ve tavan, kararsız B1 profili, veritabanına yazma). Migration geri alma/yeniden kurma denendi.


### 2026-12-12 · eren · P05-T02: kayıt bileşeni (kod bitti, tarayıcı listesi açık)

- **Dosyalar:** `web/src/lib/recorder-core.ts` (saf mantık + test: MIME seçimi, uzantı, süre biçimi, seviye, hata türü, tarayıcı tespiti), `web/src/components/speaking/`: `use-recorder.ts` (getUserMedia + MediaRecorder + AnalyserNode seviye; `maxSeconds` dolunca otomatik durur), `recorder.tsx` (başlat/durdur, süre çubuğu, seviye; alıştırmada dinle + "Neu aufnehmen"; `allowRetake={false}` sınav için), `mic-test.tsx` ("Wir hören Sie" + 5 sn deneme kaydı, `onDone` ile T06'da akışa bağlanır), `mic-error.tsx` (izin reddi için tarayıcıya göre Almanca yönlendirme), `level-meter.tsx`. Metinler `de.json` → `aufnahme`.
- **MIME:** sıra `audio/webm;codecs=opus` → `audio/webm` → `audio/mp4` (Safari) → `audio/ogg`. Backend (T03) ffmpeg ile hepsini wav'a çevirecek; uzantı `extensionFor()`.
- **Şimdilik yükleme yok:** `speech` item'ı kaydı yalnızca tarayıcıda tutar (bilgi notu ekranda). Yükleme T03'te `onRecorded` üzerinden eklenecek. Item'daki üst sınır 3 dk (yükleme sınırı); göreve özgü `answer_seconds` T06'da SOPI akışından gelir.
- **Kontrol edilen (12.12, Claude, sahte ses kaynağıyla):** kayıt başlat/durdur, seviye göstergesi, süre sayacı, 5 sn'de otomatik durma, kaydı dinleme, Neu aufnehmen, izin reddi mesajı (Chrome metni). Konsol temiz.
- **Tarayıcı kontrol listesi (kabul kriteri, gerçek mikrofonla insan yapmalı):**

| Tarayıcı | İzin isteği | Kayıt + dinleme | Otomatik durma | İzin reddi mesajı | Kim / tarih |
|---|---|---|---|---|---|
| Chrome (macOS/Win) | ✓ | ✓ | ? | ? | kayra, 15.12, Windows (kayıt + gönderim çalışıyor; otomatik durma ve red mesajı ayrıca işaretlenmedi) |
| Edge | ✓ | ✓ | ? | ? | kayra, 15.12, Windows (aynı not) |
| Firefox | ✓ | ✓ | ? | ? | kayra, 15.12, Windows (aynı not) |
| Safari (macOS/iOS) | ✓ | ✓ | ? | ? | kayra, 15.12, iPhone Safari (geçici https tüneli üzerinden; kayıt + gönderim çalışıyor) |

Yükleme sütunu T03 bitince eklenecek. Not: mikrofon yalnızca https veya localhost'ta çalışır.


### 2026-12-12 · eren · P05-T01: SOPI akışı (taslak) ve süre tablosu

**Süreler (teyit bekliyor).** Konuşma süreleri resmi sayfadan ([research §5](../research/01-testdaf-sinav-analizi.md#5-konuşma-sprechen--7-görev-35-dk)); hazırlık süreleri yalnızca demo ses kayıtlarında söyleniyor. Claude kayıtları dinleyemediği için aşağıdaki hazırlık değerleri **hâlâ geçici** ([02 §4](../02-icerik-modeli-ve-mufredat.md)). Bir ekip üyesi (öneri: Kayra, Hören + Sprechen) TestDaF sitesindeki dijital demo Sprechen bölümünü dinleyip "Teyit" sütununu doldurmalı; sonra `timing.prep_seconds` değerleri ve 02 §4 güncellenir.

| Görev | Hazırlık (geçici) | Konuşma | Özel | Teyit (demo sesi, dk:sn) |
|---|---|---|---|---|
| SPR-1 Rat geben | 30 sn | 0:45 | puanlanmaz | ✓ 0:30 + 0:45 |
| SPR-2 Optionen abwägen | 60 sn | 1:30 | | ✓ **0:45** + 1:30 (görevler 45 sn'ye çekildi) |
| SPR-3 Text zusammenfassen | metin 4 dk görünür + 30 sn | 2:00 | metin hazırlıktan sonra gizlenir | ✓ 4:00 (metin görünür) + 2:00; ayrı +30 sn yok |
| SPR-4 Informationen abgleichen | 60 sn | 1:30 | grafik + yorum | ✓ **1:30** + 1:30 |
| SPR-5 Thema präsentieren | 90 sn | 2:30 | slayt/el notu | ✓ **2:00** + 2:30 |
| SPR-6 Argumente wiedergeben | 60 sn | 2:00 | önce uzun ses | ✓ **1:30** + 2:00 |
| SPR-7 Maßnahmen kritisieren | 60 sn | 1:30 | duyuru/program | ✓ **1:30** + 1:30 |

**SOPI ekran akışı (T06 bunu uygular; ekip onayı bekliyor).**

```
 ┌───────────┐   ilk kez   ┌──────────────┐  izin yok   ┌───────────────┐
 │  Start    │────────────▶│ Mikrofontest │────────────▶│ Hinweis: Mikro│
 └─────┬─────┘  (oturumda  └──────┬───────┘             │ freigeben     │
       │         bir kez)         │ ok                  └───────────────┘
       ▼                          ▼
 ┌───────────────────────────────────────┐
 │ 1. Situation: Rolle, Ort, Gesprächs-  │  (SPR-3: Lesetext sichtbar,
 │    partner (Bild) + Aufgabentext      │   stimulus_visible_seconds)
 └──────────────────┬────────────────────┘
                    ▼
 ┌───────────────────────────────────────┐
 │ 2. Partner spricht (TTS, einmal)      │  (SPR-6: langer Hörtext)
 └──────────────────┬────────────────────┘
                    ▼
 ┌───────────────────────────────────────┐  alıştırma: "Vorbereitung
 │ 3. Vorbereitung: Countdown prep_sec.  │  überspringen"
 │    Notizfeld offen                    │  SPR-3: metin burada gizlenir
 └──────────────────┬────────────────────┘
                    ▼  Signalton
 ┌───────────────────────────────────────┐  alıştırma: "Aufnahme beenden"
 │ 4. Aufnahme: startet automatisch,     │  sınav: yalnızca süre biter
 │    Countdown answer_seconds, Pegel    │
 └──────────────────┬────────────────────┘
                    ▼  Zeit um / beendet
 ┌───────────────────────────────────────┐  alıştırma: "Anhören",
 │ 5. Abgabe → Status (wird transkri-    │  "Neu aufnehmen" (göndermeden önce)
 │    biert / analysiert) → Feedback     │  sınav: hemen gönderilir
 └───────────────────────────────────────┘
```

Sınav modu bayrağı (`exam`) atlama, tekrar kayıt ve dinlemeyi kapatır (P06). Mikrofon reddedilirse akış 1'e geçmez; tarayıcıya göre Almanca yönlendirme gösterilir (T02).

