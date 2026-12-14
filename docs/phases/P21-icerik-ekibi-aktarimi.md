# P21 – İçerik Ekibi Materyallerinin Platforma Aktarılması

**Durum:** Bekliyor · **Hedef:** İçerik ekibinin son teslimi 16.12 akşamı. Aktarım P03–P06'dan sonra başlar (en erken 17.12). Demoya yetişen kısım (GEN alıştırmaları) demoya girer, kalanı demodan sonraki ilk iş olarak aktarılır.

## Amaç

Kod yazmayan ekip üyeleri (Mert, Emir, Ali Eren, Kayra), [docs/icerik-ekibi-rehberi.md](../icerik-ekibi-rehberi.md) rehberine göre soru ve materyal hazırlıyor. Bunları Google Dokümanlar, Word veya Markdown dosyası olarak Drive'daki "Fluencify İçerik → Teslim → <isim>" klasörüne yüklüyorlar. Bu faz, o dosyaları platformun içerik biçimine ([02 §3](../02-icerik-modeli-ve-mufredat.md)) dönüştürür, doğrular ve yayına alır.

**Ekip kararı (10.12):** İçerik ekibi biçimle (YAML, şablon, tablo) uğraşmaz ve çapraz kontrol yapmaz; herkes kendi bölümünü kendisi kontrol eder. Dönüştürme ve biçim kontrolü tamamen kod ekibinde.

## Ön koşullar

- P02 (şema, doğrulayıcı, seed).
- P03-T05 (Piper TTS): dinleme görevlerinin sesi.
- P03-T06 (grafik üretimi): grafik verili yazma/okuma görevleri.
- P11 (kelime kartları) ve P18 (seviye testi): kart ve seviye testi içeriği bu fazlarda tanımlanan şemaya göre aktarılır. Bu fazlar hazır değilse o içerik bekletilir.

## Kapsam / Kapsam dışı

- **Kapsam:** Teslim dosyalarının toplanması, YAML'a dönüştürülmesi (yapay zekâ destekli, `api/app/ai/` gateway'i veya geliştiricinin kendi asistanı), doğrulama, Eren'in format incelemesi, seed ve geri bildirim.
- **Kapsam dışı:** Yeni içerik üretmek (ekibin işi), kart ve seviye testi ekranları (P11, P18).

## Teslim edilen içerik (hedefler)

| Kişi | İçerik | Hedef |
|---|---|---|
| Mert | Kelime kartları, kelime alıştırmaları (eşleştirme, gruplama), Redemittel | ~150 kart, 8–10 alıştırma, 40+ Redemittel |
| Emir | Dilbilgisi alıştırmaları A1–B1, seviye testi soruları | 10–12 alıştırma, 50–60 soru |
| Ali Eren | Okuma alıştırmaları, yazma görevleri | 8 + 4–6 |
| Kayra | Dinleme (diyalog + sorular), konuşma görevleri | 8 + 4–6 |

Her biri ayrıca 1–2 strateji kartı yazar.

## Görevler

- [ ] **P21-T01 – Toplama ve envanter.** Drive'daki teslimler indirilip `content-inbox/<isim>/` altında tutulur (kaynak belge olarak, repoya girer). Envanter tablosu Devir notlarına yazılır: kişi, dosya, alıştırma sayısı, türü.
  - **Kabul:** Her teslim dosyası envanterde.
- [ ] **P21-T02 – Dönüştürme aracı.** `tools/convert_inbox.py`: belge (.docx/.md/.txt) → LLM gateway'e görev türüne uygun istem ve [content/_examples](../../content/_examples) şablonları → taslak YAML (`review_status: draft`, `origin: ai_draft`, `authors: [<isim>]`) → `validate_content`. Kelimesi kelimesine aktarım esastır: soru, cevap ve açıklama değiştirilmez. Belirsiz yerler `meta` notu olarak işaretlenir.
  - **Kabul:** Rehberdeki her türden örnek, hatasız YAML'a dönüşüyor. Test var.
- [~] **P21-T03 – GEN alıştırmaları.** Dilbilgisi, kelime ve okuma alıştırmaları aktarılır: `content/uebungen/<skill>/<GEN-…>/<id>.yaml`. ID'ler: Mert `mm-`, Emir `et-`, Ali Eren `ay-`, Kayra `kg-`.
  - **Kabul:** Hepsi `validate_content`'ten geçiyor ve katalogda görünüyor. Her GEN tipi en az 2 seviyede.
- [ ] **P21-T04 – Dinleme ve konuşma.** Diyaloglar Piper ile seslendirilir (P03-T05; "İsim (K/E)" → ses seçimi), transkript görevin içine yazılır. Konuşma görevleri `GEN-SPEAK` ve rubrik ile eklenir.
  - **Kabul:** Her ses baştan sona dinlenmiş ve sorularla eşleştiği onaylanmış.
- [ ] **P21-T05 – Yazma görevleri ve grafikler.** Yazma görevleri `GEN-WRITE` (veya Eren onayıyla SCH-1/2) olarak eklenir. Grafik verisi P03-T06 ile çizilir. Dış materyallerin kaynak ve lisansı `meta.source_refs` alanına yazılır.
  - **Kabul:** Doğrulamadan geçiyor, yapay zekâ değerlendirmesi örnek bir metinle çalışıyor.
- [ ] **P21-T06 – Strateji kartları ve Redemittel.** Strateji kartları `content/strategies/<KOD>.yaml` olarak eklenir, görevlerin `strategy_id`'si bağlanır. Redemittel, ilgili strateji kartlarının `redemittel` alanına eklenir.
  - **Kabul:** Görev ekranında "Strategie" paneli açılıyor.
- [ ] **P21-T07 – Kelime kartları ve seviye testi.** P11 ve P18 şemalarına göre aktarılır. O fazlar hazır değilse dönüştürülmüş dosyalar `content-inbox/` altında bekletilir.
  - **Kabul:** İlgili fazın doğrulayıcısından geçiyor.
- [ ] **P21-T08 – Geri bildirim ve onay.** Sorunlu sorular (birden fazla doğru cevap, seviye dışı, kaynağı belirsiz materyal) kişiye alıştırma numarasıyla bildirilir. Eren format incelemesi yapar: `auto_checked` → `format_reviewed`. Ardından seed edilir.
  - **Kabul:** Aktarılan bütün içerik en az `auto_checked`. Demoda gösterilecekler `format_reviewed`.

## Fazın kabul kriterleri

- Teslim edilen içeriğin tamamı (veya bekletilenlerin listesi ve nedeni) Devir notlarında.
- Aktarılan görevler sitede çözülebiliyor.
- Kaynağı veya lisansı belirsiz hiçbir materyal yayında değil.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-14 · erenbag · P21-T03: Mert'in GEN-MATCH alıştırmaları format incelemesi

- 12 dosya `content/uebungen/wortschatz/GEN-MATCH/` incelendi (05 §3 kontrol listesi): cevap anahtarları, artikeller, kategori atamaları doğru; her item'ın tek doğru cevabı var. Hepsi `format_reviewed` (`reviewed_by: Eren Bağ`).
- Düzeltme yalnızca çeldiricilerde (B1–C1 eşleştirme): konu dışı, tahmini çok kolay seçenekler makul ama yanlış olanlarla değişti. C1: "Bedingung, die erfüllt sein muss" (Voraussetzung), "kurze Darstellung der wichtigsten Ergebnisse" (Zusammenfassung); B2: Klausur, Semesterbeitrag (+ Vorlesung tanımı isim öbeği yapıldı); B1: Teilzeit. Açıklamalar buna göre güncellendi. A1/A2 çeldiricileri basit seviye için bilerek bırakıldı.
- `generate_task.py check`: üç dosya temiz, çözüm testi 6/6. Tarayıcıda C1 alıştırması açıldı.

### 2026-12-11 · mert (Claude ile) · Mert'in teslimi ve ön aktarım

- Mert'in Wortschatz teslimi tamam: 6 deste × 25 kart (A1 Wohnen, A1 Essen und Einkaufen, A2 Freizeit und Reisen, B1 Arbeit und Beruf, B2 Hochschule und Studium, B2–C1 Umwelt und Wissenschaft), 12 alıştırma, 53 Redemittel, 2 strateji kartı. Kaynak belgeler `content-inbox/mert/` altında (Drive'a da yükleniyor).
- **Ön aktarım (P21-T03 ve T06'nın bir kısmı):** 12 alıştırma `content/uebungen/wortschatz/GEN-MATCH/mm-*.yaml` olarak YAML'a çevrildi (6 `match`, 6 `category`). `review_status: auto_checked`, yani Eren'in format incelemesi (`format_reviewed`) yapılmadan seed'de görünmezler (geliştirmede: `--include-drafts`). Strateji kartı `content/strategies/GEN-MATCH.yaml`.
- Bekleyenler: kartlar P11 şemasını bekliyor (T07). Redemittel, SCH/SPR strateji kartları oluşunca T06'da eklenecek. "So lernen Sie neue Wörter" kartı P11 için.
- Test düzeltmesi: `tests/conftest.py` → `load_example_bundle()`. `seeded` ve `test_seed` artık yalnızca `_examples` ile çalışıyor. Önceden `content/` altına gerçek içerik gelince katalog ve seed testleri kırılıyordu.

### 2026-12-10 · eren · Faz açıldı

- Önce bir Google tablosu sistemi, sonra "ekip yapay zekâyla YAML'a çevirsin" akışı denendi. İkisi de içerik ekibi için fazla karmaşık bulundu ve geri alındı (PR #6 geçmişinde). Son karar: ekip yalnızca içerik hazırlar, dönüştürme bu fazda yapılır.
- Ekip rehberi: [docs/icerik-ekibi-rehberi.md](../icerik-ekibi-rehberi.md). Google Dokümanlar sürümünü Eren paylaşıyor.
- Loader `einstufung/` klasörünü atlıyor (seviye testi içeriği P18 şeması gelene kadar oraya konabilir).
