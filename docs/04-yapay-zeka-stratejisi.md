# 04 – Yapay Zekâ Stratejisi

> Kısıt: Yalnızca **ücretsiz** ve **açık kaynak / açık ağırlıklı** modeller kullanılır. Ekipte GPU yok ve demo herkese açık değil. Bu yüzden ana yol **ücretsiz kotalı API'ler**, yedek yol **yerel modellerdir**.

## 1. Bileşenler ve görevleri

| Bileşen | Ne yapar | Nerede çalışır |
|---|---|---|
| **LanguageTool** | Almanca yazım, dilbilgisi ve noktalama hatalarını **kurala dayalı** olarak bulur. Konum bilgisi kesindir. | Yerel Docker konteyneri (ücretsiz, açık kaynak) |
| **LLM** | Rubriğe göre 0–5 bütüncül puan verir. Kritere göre yorum yazar. İçerik, yapı ve görevin yerine getirilmesi gibi kural dışı hataları bulur. Daha iyi bir örnek metin önerir. | Ücretsiz kotalı API zinciri → yerel Ollama |
| **STT (Whisper)** | Konuşma kaydını metne çevirir. Kelime ve segment zaman damgaları üretir. | Groq Whisper large-v3 ücretsiz kotası → yerel faster-whisper |
| **Akıcılık metrikleri** | Zaman damgalarından kelime/dk, duraklama ve dolgu sözcüğü sayısı hesaplar. | Kendi kodumuz (deterministik) |
| **TTS (Piper)** | Dinleme kayıtlarını üretir (çevrimdışı). | Geliştirici bilgisayarı veya CI |

**Temel ilke:** Kesin konum gereken hata işaretlemesini **LanguageTool**, yorum ve bütüncül değerlendirmeyi **LLM** yapar. LLM'den metin konumu (offset) istenmez, LLM'ler bu konuda güvenilmezdir. LLM hatalı ifadeyi **alıntılar**, sunucu bu alıntıyı metinde arayıp konumu kendisi hesaplar. Bulunamayan alıntılar atılır.

## 2. LLM sağlayıcı zinciri

`api/app/ai/llm_gateway.py` OpenAI uyumlu tek bir arayüz sunar: `complete_json(messages, schema, task_kind) -> LLMResult` (`schema` bir Pydantic modeli; `result.data` şemaya uyan dict, ayrıca `provider`, `model`, `latency_ms`, `cached`). Sağlayıcılar `LLM_PROVIDER_CHAIN` sırasıyla denenir:

| Sıra | Sağlayıcı | Neden | Dikkat |
|---|---|---|---|
| 1 | **Groq** (ücretsiz plan, `gpt-oss-120b`) | Çok hızlı (6–8 sn). Açık ağırlıklı modeller sunuyor (ör. gpt-oss, Llama, Qwen aileleri). Whisper da aynı yerde. | Dakika başı token limiti düşük: arka arkaya isteklerde her ikide bir 429 |
| 2 | **Groq `groq_alt`** (`gpt-oss-20b`) | Limitler model başına ayrı; aynı anahtarla ikinci şans | Uzun değerlendirmede sık geçersiz JSON (`json_validate_failed`); ~2,5 sn kaybettirir |
| 3 | **Cloudflare Workers AI** (`llama-3.3-70b`) | Kartsız ücretsiz günlük kota; 12–45 sn | `max_tokens` verilmezse JSON yarıda kesilir (models.yaml'da 2048) |
| 4 | **OpenRouter** (`:free` modeller) | Çok sayıda ücretsiz açık model | Ücretsiz model 50–115 sn sürüyor; 60 sn bütçesinde genelde yetişmez |
| 5 | **Ollama** (yerel, küçük model) | İnternet ve kota gerektirmez | CPU'da yavaş (1–2 dk); yalnızca son çare |

Sıra P04-T09 ölçümüyle belirlendi (20 gerçek istek, 345 kelime: bu sırayla 20/20 ≤ 60 sn, eski `groq,openrouter,cloudflare` sırasıyla 12/20). Ayrıntı: P04 devir notları.

> **Güncellik uyarısı:** Ücretsiz kotalar ve model listeleri sık değişir. P04-T01'de her sağlayıcının **kendi fiyatlandırma ve limit sayfası** kontrol edilir ve `api/app/ai/models.yaml` dosyası güncel model adlarıyla doldurulur. Bu dokümana sabit model adı yazılmaz. Kriter: **açık ağırlıklı** olmalı, Almancası iyi olmalı, JSON çıktısı güvenilir olmalı, ücretsiz kotası bir demo gününü kaldırmalı.

**Gateway davranışı:**
- İstek başına zaman aşımı 45 sn, değerlendirme başına toplam bütçe 60 sn (`LLM_DEADLINE_SECONDS`). 429 veya 5xx durumunda üstel bekleme + sıradaki sağlayıcıya geçiş.
- Sağlayıcı başına eşzamanlılık sınırı (varsayılan 2).
- **Önbellek** (`ai_cache`): aynı girdi, aynı model ve aynı rubrik için tekrar API çağrısı yapılmaz. `DEMO_MODE=true` ise önce önbelleğe bakılır.
- Her yanıt Pydantic şemasıyla doğrulanır. Geçersizse bir kez "JSON'u düzelt" istemiyle tekrar denenir. Yine geçersizse sıradaki sağlayıcıya geçilir. Hepsi başarısız olursa `failed (LLM_UNAVAILABLE)` döner ve metin kaybolmaz.
- Loglanan bilgiler: sağlayıcı, model, gecikme, token sayısı (varsa), önbellek isabeti. Öğrenci metni loglanmaz.

## 3. Model seçimi ve kalibrasyon (P04-T02)

1. **Kalibrasyon seti** (`content/calibration/`): SCH-1 ve SCH-2 için 12 metin, farklı seviyelerde yazılmış (A2 düzeyinde zayıf metinden C1 düzeyine). Ekip yazar. TestDaF deneyimli üyeler her metne beklenen bandı verir (0–1, 2–3, 4–5). Kasıtlı hatalar eklenir (ör. konu dışı, eksik görev noktası, çok kısa metin).
2. `tools/eval_feedback.py` her aday model için seti çalıştırır ve şunları raporlar:
   - JSON geçerlilik oranı
   - Beklenen banda uyum (± 1 puan)
   - Aynı metne 3 kez sorulduğunda tutarlılık
   - Ortalama gecikme
3. En iyi model zincirin başına konur. Sonuç STATUS.md "Kararlar" tablosuna yazılır.
4. İstem (prompt) değiştikçe değerlendirme tekrar çalıştırılır (regresyon kontrolü).

## 4. Schreiben akışı (SCH-1, SCH-2)

```
1. Ön kontrol    : boş mu, Almanca mı (basit dil tespiti), kelime sayısı
2. LanguageTool  : hata listesi (stil kuralları filtrelenir; kategori → grammatik/rechtschreibung/zeichensetzung)
3. LLM           : girdiler = görev + (SCH-2'de) kaynak metin ve grafik verisi + rubrik + LT hataları + öğrenci metni
                   çıktı = JSON (aşağıda)
4. Doğrulama     : şema, puan aralığı, alıntılar metinde var mı
5. Kurallar      : sert sınırlar (aşağıda) LLM puanının üstüne uygulanır
6. Birleştirme   : LT ve LLM işaretlemeleri; çakışan aralıklarda LT önceliklidir
7. Kayıt         : feedback + error_annotations → status=done
```

**LLM çıktı şeması (özet):**

```json
{
  "score": 3,
  "criteria": {
    "inhalt":            {"score": 4, "comment": "..."},
    "aufgabenerfuellung":{"score": 3, "comment": "Ein Leitpunkt fehlt: ..."},
    "kohaerenz":         {"score": 3, "comment": "..."},
    "wortschatz":        {"score": 3, "comment": "..."},
    "grammatik":         {"score": 2, "comment": "..."}
  },
  "strengths": ["..."],
  "improvements": ["..."],
  "issues": [
    {"quote": "aus diesem Grund ist es wichtig", "category": "kohaerenz", "explanation": "...", "suggestion": "..."}
  ],
  "redemittel": ["Einerseits ..., andererseits ...", "Daraus lässt sich schließen, dass ..."],
  "improved_paragraph": "..."
}
```

**Sert kurallar** (LLM puanından bağımsız, `rubric.py`):
- SCH-1 < 120 kelime → en fazla 2. 120–199 kelime → en fazla 3.
- SCH-2 > 200 kelime veya < 70 kelime → en fazla 3.
- Konu dışı (LLM `inhalt.score ≤ 1` dediyse) → toplam en fazla 1.
- SCH-2: kaynakta olmayan bilgi veya grafikle çelişen veri varsa `aufgabenerfuellung` puanından düşülür.

**Rubrik dosyası** (`content/rubrics/SCH-1.yaml`): resmi kriterlerden türetilmiş 6 kademeli (0–5) bant tanımları, her kriter için gözlemlenebilir göstergeler ve 2 örnek değerlendirme (few-shot). Geri bildirim **sade Almanca** yazılır (B1–B2 düzeyinde anlaşılır).

## 5. Sprechen akışı (SPR-1…7)

```
1. Yükleme       : webm/mp4 ≤ 10 MB; ffmpeg ile wav 16 kHz mono
2. STT           : dil=de; segment ve kelime zaman damgaları; dolgu sözcüklerini korumak için
                   ilk istem (initial prompt) olarak "Ähm, also, äh, ich denke ..." verilir
3. Kontrol       : transkript boş veya < 5 kelime → "Keine Sprache erkannt", yeniden kayıt
4. Ses dosyası   : transkript kaydedilince silinir
5. Metrikler     : konuşma süresi, kelime/dk, 0,5 sn'den ve 1,5 sn'den uzun duraklamalar,
                   dolgu sözcüğü sayısı (äh, ähm, hm, also…), ortalama kelime güveni (yerel modelde)
6. LLM           : görev + (SPR-3'te kaynak metin) + rubrik + transkript + metrikler → JSON (Schreiben'e benzer)
7. Kayıt         : feedback + speech_metrics
```

**Sprechen kriterleri:** Inhalt, Aufgabenerfüllung, Situationsangemessenheit (hitap ve register), Kohärenz, sprachliche Mittel, Korrektheit, Flüssigkeit.

**Telaffuz konusunda dürüstlük:** Transkriptten telaffuz ölçülemez. Arayüzde şunlar gösterilir:
- "Flüssigkeit (Schätzung)": metriklerden hesaplanır.
- "Verständlichkeit (Schätzung)": STT güveni ve tanınamayan kelime oranından hesaplanır.

Fonem düzeyinde telaffuz analizi kapsam dışıdır. Arayüzde bunu belirten kısa bir bilgi notu bulunur.

## 6. Diğer yapay zekâ kullanımları

| Kullanım | Faz | Not |
|---|---|---|
| İçerik taslağı üretimi (görev, soru, çeldirici) | P03+ | Çevrimdışı, `tools/` üzerinden; her zaman insan incelemesinden geçer (05) |
| Kısa cevap hakemi (belirsiz HOE cevapları) | P09 | Yalnızca kural tabanlı eşleşme belirsizse |
| Öğretmenin taslak görev üretmesi | P13 | Aynı şemada JSON üretir, öğretmen düzenler |
| Kelime kartı örnek cümleleri | P11 | Tatoeba (CC BY) öncelikli; yoksa LLM + LanguageTool kontrolü |

## 7. Riskler ve önlemler

| Risk | Önlem |
|---|---|
| Ücretsiz kota veya sağlayıcı kesintisi (özellikle demo sırasında) | Sağlayıcı zinciri, önbellek, `DEMO_MODE`, demo görevleri için önceden ısıtılmış yanıtlar, son çare olarak yerel Ollama |
| LLM'in hata uydurması veya yanlış puan vermesi | LanguageTool konum doğruluğu, alıntı doğrulaması, sert kurallar, kalibrasyon seti, düşük temperature (0.2), few-shot örnekler, "KI-Einschätzung" etiketi, "Feedback melden" düğmesi |
| Geçersiz JSON | Şema doğrulama + düzeltme isteği + sağlayıcı değişimi |
| Ekipte C1 seviyesi olmaması | LanguageTool + birden fazla modelin çapraz kontrolü (içerik üretiminde) + TestDaF deneyimli üyelerin format incelemesi |
| Ücretsiz katmanda veri kullanımı | Kişisel veri gönderilmez; gizlilik notu; P14'te KVKK değerlendirmesi |
