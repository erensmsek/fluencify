# P02 – İçerik Modeli ve Alıştırma Motoru

**Durum:** Bekliyor · **Hedef:** Demo · **Önerilen pencere:** 09–11.12

## Amaç

[02-icerik-modeli-ve-mufredat.md](../02-icerik-modeli-ve-mufredat.md) dosyasındaki ortak içerik modelini koda dökmek. YAML içeriğini doğrulayıp veritabanına yüklemek. Seçmeli soru tiplerini çözdürüp otomatik puanlayan genel bir **alıştırma motoru** kurmak. Bundan sonraki her görev tipi bu motorun üstüne biner.

## Ön koşullar

P01 (özellikle T02, T03, T04, T05).

## Kapsam / Kapsam dışı

- **Kapsam:** F-10…F-14. İçerik şeması, doğrulama, seed, katalog, deneme ve puanlama, 7 item bileşeni, alıştırma modu ekranı.
- **Kapsam dışı:** `open_text` ve `speech` puanlaması (P04/P05), sınav modu (P06), Hören'in tek dinleme kuralı (P03).

## Görevler

- [ ] **P02-T01 – İçerik şeması (Pydantic)** ⚠️ *Erken bitmeli: P03 içerik yazımı ve P04 bu göreve bağlı.*
  - **Ne:** `api/app/content/schema.py`: `Task`, `Stimulus`, item tipleri (`single_choice`, `gap_select`, `order`, `match`, `category`, `text_select`, `short_answer`, `open_text`, `speech`; discriminated union), `Timing`, `Scoring`, `Meta`, `ExamSet`, `StrategyCard`. Şema baştan iki sınav sürümünü destekler: `exam_format` (`digital` | `papier` | `null`), `Timing.listen_count`, `ExamSet.rules.timing_scope` / `section_seconds` / `transfer_seconds` (bkz. 02 §3, §4b, §8). Kâğıt sürümün görev kuralları P16'da eklenir. Görev tipine özgü kurallar (§4 tablosu): item sayısı, seçenek sayısı, metin uzunluğu aralığı. `content/_examples/` altına her item tipi için bir örnek YAML.
  - **Dosyalar:** `api/app/content/schema.py`, `api/app/content/task_type_rules.py`, `content/_examples/*.yaml`
  - **Kabul:** Örnek YAML'lar şemadan geçer. Hatalı örnekler (eksik cevap, yanlış item sayısı) anlaşılır hata mesajıyla reddedilir (birim testleri). Şema sabitlendiğinde STATUS.md'ye "P02-T01 şema sabit" notu düşülür.

- [ ] **P02-T02 – Doğrulama aracı ve CI adımı**
  - **Ne:** `tools/validate_content.py`: `content/` altındaki tüm YAML'ları şemaya ve [02 §3](../02-icerik-modeli-ve-mufredat.md#3-görev-şeması-task-schema_version-1) doğrulama kurallarına göre kontrol eder (benzersiz id, medya dosyası var mı, cevap seçenekte var mı, uzunluk). Çıktıda dosya ve satır bazında hata/uyarı verir. CI iş akışına eklenir.
  - **Kabul:** Hatalı bir dosya CI'ı kırar. Uzunluk sapması uyarı verir ama CI'ı kırmaz.

- [ ] **P02-T03 – Veritabanı modelleri ve seed**
  - **Ne:** `tasks`, `exam_sets` tabloları (03 §4) + migrasyon. `tools/seed_content.py`: doğrulanmış içeriği `id` üzerinden upsert eder. `content_hash` değişmediyse atlar. `CONTENT_INCLUDE_DRAFTS=false` iken `review_status < format_reviewed` olan içerik yüklenmez.
  - **Kabul:** Seed iki kez çalıştırılınca tekrar kayıt oluşmaz. Değiştirilen görev güncellenir. Taslak filtresi çalışır.

- [ ] **P02-T04 – Katalog API'si**
  - **Ne:** `GET /api/tasks` (skill, level, task_type, topic filtreleri, sayfalama), `GET /api/tasks/{id}`, `GET /api/strategies/{task_type}`. Yanıt modeli (`TaskPublic`) `answer`, `accepted`, `keywords_*`, `explanation` alanlarını **hiçbir zaman** içermez.
  - **Kabul:** Testler: filtreler doğru sonuç verir, yanıtta cevap alanı yok (her item tipi için ayrı test).

- [ ] **P02-T05 – Deneme ve otomatik puanlama**
  - **Ne:** `attempts`, `item_responses` tabloları. `POST /api/attempts`, `POST /api/attempts/{id}/submit`. `attempts/scoring/` altında her item tipi için puanlayıcı ([02 §5](../02-icerik-modeli-ve-mufredat.md#5-item-tipleri)): `order` komşu geçiş puanı, `match` tekil kullanım, `text_select` fazla işaret cezası, `short_answer` §5.1 kuralları (normalleştirme, `accepted`, `keywords_all`, Levenshtein ≤ 1). Alıştırma modunda yanıt: item bazında doğru/yanlış, doğru cevap, açıklama.
  - **Kabul:** Her puanlayıcı için sınır durumlarını da kapsayan birim testleri (boş cevap, kısmi doğru, umlaut varyantı "Muenchen" = "München").

- [ ] **P02-T06 – Görev kataloğu ekranı (`/ueben`)**
  - **Ne:** Beceri sekmeleri (Lesen, Hören, Schreiben, Sprechen), görev tipi ve seviye filtreleri, görev kartları (başlık, görev tipi adı, süre, seviye, daha önce çözüldüyse son puan).
  - **Kabul:** Filtreler URL'ye yansır (paylaşılabilir). Boş sonuçta "Keine passende Aufgabe" ve filtre önerisi gösterilir.

- [ ] **P02-T07 – Item bileşenleri**
  - **Ne:** `components/items/`: `SingleChoice`, `GapSelect` (metin içinde), `Order` (dnd-kit + klavye/ok tuşu alternatifi), `Match` (n'den m, kullanılan seçenek soluklaşır), `Category` (tablo), `TextSelect` (cümle/kelime tıklama), `ShortAnswer`. Hepsi aynı arayüze uyar: `value`, `onChange`, `disabled`, `result?` (doğru/yanlış gösterimi).
  - **Kabul:** Her bileşen klavyeyle kullanılabilir ve mobilde (360 px) çalışır. Storybook gerekmez, `/dev/items` sayfasında örneklerle gösterilir (yalnızca geliştirme ortamında).

- [ ] **P02-T08 – Görev çözme ekranı (`/aufgabe/[id]`, alıştırma modu)**
  - **Ne:** Düzen: masaüstünde solda stimulus (metin/grafik), sağda item'lar; mobilde alt alta. Üstte talimat, görev tipi adı ve "Strategie" düğmesi (strateji kartı yan panelde açılır). "Abgeben" → puan özeti + item bazında doğru/yanlış + açıklama. "Nochmal üben" düğmesi.
  - **Kabul:** `content/_examples` içindeki her item tipiyle uçtan uca çözülebilir. Sonuç `attempts` tablosuna yazılır.

- [ ] **P02-T09 – Geliştirme içeriği ve deneme geçmişi**
  - **Ne:** Geliştirme ortamı için `content/_examples` görevlerinin seed'e eklenmesi (`--include-examples`). `GET /api/attempts?mine` ile son denemeler. Panelde "Zuletzt geübt" listesi (son 5 deneme).
  - **Kabul:** Yeni bir geliştirici seed sonrası her item tipini deneyebilir. Panel son denemeleri gösterir.

## Fazın kabul kriterleri

- YAML ile yazılan bir görev doğrulanır, veritabanına yüklenir, katalogda görünür, çözülür, puanlanır ve sonucu saklanır.
- Cevap anahtarı hiçbir API yanıtında istemciye sızmaz.

## Devir notları

<!-- En yeni en üstte -->
