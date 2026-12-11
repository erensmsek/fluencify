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

- [~] **P05-T01 – Hazırlık sürelerinin teyidi ve SOPI akış tasarımı**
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

- [ ] **P05-T03 – STT gateway ve konuşma işleyicisi (worker)**
  - **Ne:**
    - `api/app/ai/stt_gateway.py`: `STT_PROVIDER_CHAIN` (Groq Whisper large-v3 ücretsiz kota → yerel faster-whisper `small`/int8). İstek: `language=de`, segment ve kelime zaman damgaları, dolgu sözcükleri için başlangıç istemi.
    - `POST /api/submissions/speaking` (multipart, ≤ 10 MB, ≤ 3 dk).
    - Worker'da `speaking` işleyicisi: ffmpeg ile wav 16 kHz mono → STT → boş veya < 5 kelime ise `failed (NO_SPEECH)` → transkripti kaydet → **ses dosyasını sil** → durum `analyzing`.
    - Yerel model Docker'da ayrı bir profil olarak eklenir (`--profile stt-local`) ki varsayılan imaj şişmesin.
  - **Kabul:** 60 sn'lik Almanca kayıt Groq ile ≤ 15 sn'de transkribe ediliyor. Groq kapalıyken yerel yedek çalışıyor (daha yavaş olabilir). İşlem bitince ses dosyası diskte kalmıyor (test).

- [ ] **P05-T04 – Akıcılık metrikleri**
  - **Ne:** `api/app/ai/speech_metrics.py`: zaman damgalarından konuşma süresi, kelime/dk, 0,5 sn ve 1,5 sn'den uzun duraklama sayısı, dolgu sözcüğü sayısı (äh, ähm, hm, also … yapılandırılabilir liste), konuşma süresinin verilen süreye oranı, (varsa) ortalama kelime güveni. Sonuç `speech_metrics` tablosuna yazılır. Arayüz için basit bir "Flüssigkeit (Schätzung)" bandı (niedrig/mittel/hoch) hesaplanır. Eşikler yapılandırma dosyasında tutulur.
  - **Kabul:** Sabit zaman damgalı test verileriyle birim testleri. Eşikler Devir notlarında gerekçelendirilmiş.

- [ ] **P05-T05 – Sprechen rubrikleri ve değerlendirme hattı**
  - **Ne:**
    - `content/rubrics/SPR-2.yaml`, `SPR-3.yaml` (0–5, [04 §5](../04-yapay-zeka-stratejisi.md#5-sprechen-akışı-spr-17) kriterleri). SPR-3 için kaynak metne sadakat göstergeleri eklenir.
    - SPR-1 puanlanmaz (ısınma), yalnızca kısa geri bildirim alır.
    - `speaking_pipeline.py`: transkript + metrikler + görev (+ SPR-3 kaynak metni) → LLM → doğrulama → sert kurallar (ör. konuşma süresinin %30'undan azı kullanıldıysa en fazla 2) → kayıt.

    Gerektiğinde transkript LanguageTool'dan da geçer, ama konuşma diline özgü kurallar (büyük harf, noktalama) filtrelenir.
  - **Kabul:** Birim testleri (sert kurallar, SPR-1 puansız akış). Ekipten 3 kişinin 6 örnek kaydı makul bantlarda puanlanıyor (Devir notlarında tablo).

- [ ] **P05-T06 – SOPI arayüz akışı**
  - **Ne:** `components/speaking/SopiFlow`:
    1. Durum ekranı (rol, yer, muhatap görseli) ve görev metni.
    2. Muhatabın sesli girişi (TTS ile önceden üretilmiş).
    3. Hazırlık geri sayımı (not alanı açık).
    4. Sinyal sesi → kayıt otomatik başlar, konuşma geri sayımı.
    5. Süre dolunca otomatik durur → gönderim → durum göstergesi.

    SPR-3'te metin `stimulus_visible_seconds` (240 sn) boyunca görünür, sonra gizlenir. Alıştırma modunda "Erneut aufnehmen" ve süreyi atlama seçenekleri var.
  - **Kabul:** SPR-1/2/3 akışı uçtan uca çalışıyor. Sınav modu bayrağıyla (P06 kullanacak) atlama ve tekrar kapatılabiliyor.

- [ ] **P05-T07 – Konuşma geri bildirim görünümü**
  - **Ne:**
    - Transkript ve üzerinde işaretli dil hataları.
    - Metrik kartları (kelime/dk, duraklamalar, dolgu sözcükleri, kullanılan süre).
    - Kriter puanları ve yorumlar, Redemittel önerileri, "bessere Formulierung" örnekleri.
    - "KI-Einschätzung" rozeti ve "Aussprache wird nicht bewertet" bilgi notu.
  - **Kabul:** Örnek verilerle görsel kontrol, mobilde okunaklı.

- [ ] **P05-T08 – Sprechen içeriği**
  - **Ne:** SPR-1, SPR-2, SPR-3 için **3–4'er görev (B1 · B2 · C1)**: durum metni, muhatap girdisi (TTS sesi), SPR-3 için 250–300 kelimelik okuma metni, göreve özgü rubrik beklentileri. Görevler `format_reviewed` seviyesine getirilir.
  - **Bağımlılık:** P03-T05 (TTS).
  - **Kabul:** 9–12 görev doğrulamadan geçer, katalogda görünür ve uçtan uca geri bildirim üretir.

## Fazın kabul kriterleri

- Öğrenci SPR-1/2/3'ü gerçek sınav akışında çözer. 60 saniyelik bir kayıt için transkript, akıcılık metrikleri ve rubrik geri bildirimi en fazla ~60 saniyede gelir.
- Ses dosyaları saklanmaz. Telaffuz sınırı arayüzde açıkça belirtilir.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-12 · eren · P05-T02: kayıt bileşeni (kod bitti, tarayıcı listesi açık)

- **Dosyalar:** `web/src/lib/recorder-core.ts` (saf mantık + test: MIME seçimi, uzantı, süre biçimi, seviye, hata türü, tarayıcı tespiti), `web/src/components/speaking/`: `use-recorder.ts` (getUserMedia + MediaRecorder + AnalyserNode seviye; `maxSeconds` dolunca otomatik durur), `recorder.tsx` (başlat/durdur, süre çubuğu, seviye; alıştırmada dinle + "Neu aufnehmen"; `allowRetake={false}` sınav için), `mic-test.tsx` ("Wir hören Sie" + 5 sn deneme kaydı, `onDone` ile T06'da akışa bağlanır), `mic-error.tsx` (izin reddi için tarayıcıya göre Almanca yönlendirme), `level-meter.tsx`. Metinler `de.json` → `aufnahme`.
- **MIME:** sıra `audio/webm;codecs=opus` → `audio/webm` → `audio/mp4` (Safari) → `audio/ogg`. Backend (T03) ffmpeg ile hepsini wav'a çevirecek; uzantı `extensionFor()`.
- **Şimdilik yükleme yok:** `speech` item'ı kaydı yalnızca tarayıcıda tutar (bilgi notu ekranda). Yükleme T03'te `onRecorded` üzerinden eklenecek. Item'daki üst sınır 3 dk (yükleme sınırı); göreve özgü `answer_seconds` T06'da SOPI akışından gelir.
- **Kontrol edilen (12.12, Claude, sahte ses kaynağıyla):** kayıt başlat/durdur, seviye göstergesi, süre sayacı, 5 sn'de otomatik durma, kaydı dinleme, Neu aufnehmen, izin reddi mesajı (Chrome metni). Konsol temiz.
- **Tarayıcı kontrol listesi (kabul kriteri, gerçek mikrofonla insan yapmalı):**

| Tarayıcı | İzin isteği | Kayıt + dinleme | Otomatik durma | İzin reddi mesajı | Kim / tarih |
|---|---|---|---|---|---|
| Chrome (macOS/Win) | ☐ | ☐ | ☐ | ☐ | |
| Edge | ☐ | ☐ | ☐ | ☐ | |
| Firefox | ☐ | ☐ | ☐ | ☐ | |
| Safari (macOS/iOS) | ☐ | ☐ | ☐ | ☐ | |

Yükleme sütunu T03 bitince eklenecek. Not: mikrofon yalnızca https veya localhost'ta çalışır.


### 2026-12-12 · eren · P05-T01: SOPI akışı (taslak) ve süre tablosu

**Süreler (teyit bekliyor).** Konuşma süreleri resmi sayfadan ([research §5](../research/01-testdaf-sinav-analizi.md#5-konuşma-sprechen--7-görev-35-dk)); hazırlık süreleri yalnızca demo ses kayıtlarında söyleniyor. Claude kayıtları dinleyemediği için aşağıdaki hazırlık değerleri **hâlâ geçici** ([02 §4](../02-icerik-modeli-ve-mufredat.md)). Bir ekip üyesi (öneri: Kayra, Hören + Sprechen) TestDaF sitesindeki dijital demo Sprechen bölümünü dinleyip "Teyit" sütununu doldurmalı; sonra `timing.prep_seconds` değerleri ve 02 §4 güncellenir.

| Görev | Hazırlık (geçici) | Konuşma | Özel | Teyit (demo sesi, dk:sn) |
|---|---|---|---|---|
| SPR-1 Rat geben | 30 sn | 0:45 | puanlanmaz | ☐ |
| SPR-2 Optionen abwägen | 60 sn | 1:30 | | ☐ |
| SPR-3 Text zusammenfassen | metin 4 dk görünür + 30 sn | 2:00 | metin hazırlıktan sonra gizlenir | ☐ |
| SPR-4 Informationen abgleichen | 60 sn | 1:30 | grafik + yorum | ☐ |
| SPR-5 Thema präsentieren | 90 sn | 2:30 | slayt/el notu | ☐ |
| SPR-6 Argumente wiedergeben | 60 sn | 2:00 | önce uzun ses | ☐ |
| SPR-7 Maßnahmen kritisieren | 60 sn | 1:30 | duyuru/program | ☐ |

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

