# P16 – Kâğıt Tabanlı TestDaF (papierbasierter TestDaF)

**Durum:** Bekliyor · **Hedef:** Demodan sonra. Zaman kalırsa T01–T03 (LV/HV alıştırmaları) demodan önce yapılabilir.

## Amaç

Platformu dijital TestDaF'ın yanında **kâğıt tabanlı TestDaF**'a da hazırlayan hale getirmek. Öğrenci profilinde hangi sürüme gireceğini seçer. Katalog, alıştırmalar, sınav simülasyonu ve tahmini sonuç bu seçime göre çalışır.

Format ayrıntıları: [research/02-papierbasierter-testdaf-analizi.md](../research/02-papierbasierter-testdaf-analizi.md).

## Ön koşullar

- P02 (içerik şeması; `exam_format` alanı ve `listen_count` P02-T01'de baştan eklenir)
- P03 (Lesen/Hören alıştırma ekranları), P04 (yazma ve KI geri bildirimi), P05 (konuşma kaydı), P06 (sınav motoru)

Kâğıt sürümün item tipleri (`match`, `single_choice`, `short_answer`, `open_text`, `speech`) dijital sürümde zaten var. Bu fazın işi çoğunlukla **içerik, kurallar ve sınav modu**dur, yeni bir altyapı kurulmaz.

## Kapsam / Kapsam dışı

- **Kapsam:** LV-1…3, HV-1…3, SA-1, MA-1…7 görev tipleri; bölüm süreli sınav modu (bölüm içinde serbest gezinme, cevap kâğıdına aktarma süresi); profilde sürüm seçimi; SA-1 ve MA rubrikleri; yazdırılabilir yazma kâğıdı.
- **Kapsam dışı:** Fotoğraftan el yazısı okuma (OCR), resmi Modelltest içeriklerinin kopyalanması.

## Görevler

- [x] **P16-T01 – Format teyidi ve görev kuralları**
  - **Ne:** Resmi Modelltest'lerden (yalnızca formatı incelemek için) araştırma dokümanındaki "⚠️ Teyit edilecek" noktaları kontrol et: LV metin–item tipi eşlemesi, LV-2 seçenek sayısı, MA-1…7 görevleri, hazırlık ve konuşma süreleri. `api/app/content/task_type_rules.py` dosyasına LV/HV/SA/MA kurallarını ekle (item sayısı, seçenek sayısı, metin uzunluğu, süre).
  - **Dosyalar:** `docs/research/02-papierbasierter-testdaf-analizi.md`, `docs/02-icerik-modeli-ve-mufredat.md` §4b, `api/app/content/task_type_rules.py`
  - **Kabul:** Araştırma dokümanında "⚠️" işareti kalmaz (veya neden kaldığı yazılır). Kurallar için birim testleri geçer.

- [x] **P16-T02 – Profilde sürüm seçimi ve katalog filtresi**
  - **Ne:** `users` tablosuna `exam_format` alanı (`digital` | `papier`, varsayılan `digital`; Alembic migrasyonu). Profilde seçim ("Welche TestDaF-Version planen Sie?"). Görev kataloğu ve panel seçilen sürümün görevlerini gösterir. Sürümden bağımsız görevler (`exam_format: null`, ör. GEN-*) her iki seçimde de görünür.
  - **Kabul:** Sürüm değişince katalog anında değişir. Testler: migrasyon, API filtresi.

- [x] **P16-T03 – LV ve HV içerikleri**
  - **Ne:** Her görev tipinden en az 2 özgün görev (LV-1…3, HV-1…3). HV-3 için `listen_count: 2`. Kısa cevaplar için [02 §5.1](../02-icerik-modeli-ve-mufredat.md#51-kısa-cevap-puanlaması-hoe-125) kuralları. Ses kayıtları Piper TTS ile ([05](../05-icerik-uretim-sureci.md)).
  - **Kabul:** Tüm içerikler `validate_content.py` kontrolünden geçer ve en az `format_reviewed` durumundadır.

- [x] **P16-T04 – Kâğıt sınav modu (bölüm süresi + aktarma)**
  - **Ne:** Sınav motoruna (P06) `ExamSet.rules` ile kâğıt modu: `timing_scope: section` (bölüm başına tek süre), `allow_back: true` (bölüm içinde metinler arası serbest gezinme), `transfer_seconds: 600` (süre sonunda "Antwortbogen" ekranı: kitapçıktaki cevaplar özet olarak gösterilir, 10 dk içinde onaylanır; aktarılmayan cevap puanlanmaz). HV'de kayıtlar sırayla çalar, HV-3 iki kez.
  - **Kabul:** Tam bir LV simülasyonu (3 metin, 60 dk) ve HV simülasyonu uçtan uca çalışır. Sonuç ekranı bölüm başına tahmini TDN gösterir (`papier_linear_v1`).

- [ ] **P16-T05 – Schriftlicher Ausdruck (SA-1)**
  - **Ne:** SA-1 görev tipi: giriş metni + grafik, 60 dk, kelime sınırı yok (yalnızca bilgi amaçlı kelime sayacı). "Prüfungsnah" seçeneği: otomatik düzeltme ve kopyala-yapıştır kapalı. SA-1 rubriği (genel izlenim, görevin yerine getirilmesi, dil) → KI geri bildirimi P04 altyapısıyla. Yazdırılabilir PDF yazma kâğıdı (el yazısı pratiği için; öğrenci sonra metni yazarak da gönderebilir).
  - **Kabul:** En az 2 SA-1 görevi. KI geri bildirimi her ölçüt için yorum ve tahmini TDN verir, "KI-Einschätzung" etiketiyle.

- [ ] **P16-T06 – Mündlicher Ausdruck (MA-1…7)**
  - **Ne:** MA-1…7 görev tipleri P05'in kayıt akışıyla (hazırlık → kayıt). Görev başına rubrik ve tahmini TDN. Sürelerde T01'de teyit edilen değerler kullanılır.
  - **Kabul:** En az MA-1…7'nin her biri için 1 görev. Tam bir MA simülasyonu çalışır.

- [ ] **P16-T07 – Tam kâğıt deneme sınavı ve ilerleme**
  - **Ne:** `full_exam` türünde kâğıt deneme seti (LV → HV → SA → MA, aralarda mola ekranı). İlerleme panelinde sürüme göre ayrı istatistik.
  - **Kabul:** Bir öğrenci tam kâğıt denemeyi bitirip dört bölümün tahmini TDN'sini görebilir.

## Fazın kabul kriterleri

- Öğrenci profilde "papierbasiert" seçince yalnızca kâğıt formatına uygun görevleri ve sınav simülasyonlarını görür.
- Kâğıt sınav modu bölüm süresi, serbest gezinme ve cevap kâğıdına aktarma ile gerçeğe yakın çalışır.
- Resmi materyal kopyalanmamıştır, tüm içerik özgündür.

## Devir notları

<!-- Her görev sonunda 1–3 satır: ne yapıldı, nerede, neye dikkat edilmeli. En yeni en üstte. -->

### 2026-12-14 · ali · P24-T02 (A7 demo verisi)

- `api/app/papier/demo_data.py` → `seed_demo`: Deniz (fortgeschritten) 3 gün önce `papier-lesen-kurz`'u bitirmiş (LV-2 7/10, LV-3 6/10, ikisi de aktarılmış → 13/20, `papier_linear_v1`). Deniz'in `exam_format`'ı `digital` kalır. Set/görev yoksa hiçbir şey yazılmaz. Test: `api/tests/test_papier_demo.py` (tekrar çalıştırılabilirlik dahil).
- Not: testler aynı test veritabanını paylaşır; iki pytest aynı anda çalıştırılırsa TRUNCATE ile kilitlenir.
- Sonraki: 15.12 18:30 ara PR (sormadan push yok), sonra 16.12 düzeltmeler + son PR.

### 2026-12-14 · ali · P16-T04 (demo kapsamı: kâğıt mod + kısa LV seti, görev [x])

- Kâğıt modu `api/app/exams/papier.py`: `rules.timing_scope: section` olan setlerde kitapçık (bölüm süresi − aktarma, metinler arası serbest gezinme) → Antwortbogen (`transfer_seconds`, görev görev "übertragen") → bitiş. Aktarılmayan görev 0 puan. Durum `exam_sessions.draft["papier"]`'de (migrasyon yok); denemeler bitişte açılıp puanlanır, sonuç ekranı aynı. Uç noktalar: `/api/exam-sessions/{id}/papier/answer|antwortbogen|transfer|abgeben`; dijital `/answer` ve `/next` kâğıt oturumunda 409.
- Arayüz `web/src/components/exam/papier-exam-shell.tsx` (+ saf yardımcılar `papier-core.ts`, testli); `exam-shell.tsx` kâğıt oturumunu buraya yönlendirir, `exam-start.tsx` kâğıt kurallarını gösterir. Metinler `de.json` → `papier.pruefung`.
- Set: `content/papier/exam_sets/papier-lesen-kurz.yaml` (lv2-0001 + lv3-0001, 2000 sn kitapçık + 600 sn aktarma, `papier_linear_v1`). Testler `api/tests/test_papier_exam.py` (7). Ali Eren tarayıcıda uçtan uca denedi.
- Kapsam dışı kaldı: HV kâğıt simülasyonu (HV içeriği yok; ses sırası/HV-3 iki kez çalma bu modda yok), tam 3 metinli LV (LV-1 yok).
- Sonraki: 15.12 18:30 ara PR (ali → main, sormadan push yok) · P13-T04 sunum modu (önce `git fetch && git merge origin/main`, P08-T01 main'de mi kontrol).

### 2026-12-14 · ali · P16-T03 (demo kapsamı: 2 LV görevi, görev [x])

- Sprint kapsamı (P23 §3: "1–2 LV görevi"): `content/papier/LV-2/lv2-0001.yaml` (Repair-Café, B2, 10 MC × 3 seçenek) ve `content/papier/LV-3/lv3-0001.yaml` (Stadtbäume, C1, 10 × Ja/Nein/Text sagt dazu nichts). Özgün metin, `validate` 0 hata, `review_status: format_reviewed`, Ali Eren tarayıcıda okudu.
- `generate_task.py check` (model çözüm testi) çalıştırılmadı: ali'de API anahtarı yok (P23 §5). Tam T03 kapsamı (LV-1, HV-1…3) demodan sonra.
- Sonraki: P16-T04 kâğıt sınav modu; bu iki görevle kısa LV seti (`content/exam_sets/`), süreler `PAPIER_SECTIONS`'tan.

### 2026-12-14 · ali · P16-T02 (katalog filtresi, görev [x])

- Katalog (`catalog-view.tsx`) `useTasks`'a `exam_format: user.exam_format` gönderiyor (API filtresi zaten vardı; GEN-* her iki sürümde). Simülasyon listesi (`exam-start.tsx`) setleri istemcide sürüme göre süzüyor. İki sayfada da `papier-version-hint.tsx` ("Sie sehen Aufgaben für … · Im Profil ändern"). Test: `test_catalog_filter_keeps_version_independent_tasks`.
- Henüz `exam_format: papier` içerik yok: kâğıt seçilince katalogda yalnızca GEN-*, simülasyon listesi boş. T03/T04 ile dolacak.
- Sonraki: P16-T03 (1–2 LV görevi, `content/papier/`).

### 2026-12-13 · ali · P16-T02 (profil kısmı)

- `users.exam_format` (`digital` | `papier`, varsayılan `digital`), migrasyon `0010_a7_exam_format.py`. eren'in istediği zincirde `0010_a4_quiz`'e bağlı (0009 → a5_cards → a4_classes → a4_assignments → a4_quiz → a7_exam_format). `PATCH /api/auth/me` alanı kabul eder (null 422). Testler: `api/tests/test_papier_profile.py`.
- Arayüz: `web/src/components/exam/papier-version-select.tsx` (tıklayınca kaydeder), profil sayfasına eklendi. Metinler `de.json` → `papier.version`. Ortak dosyalarda küçük ekler: `auth/models.py`, `auth/schemas.py`, `lib/api.ts`, `profile-view.tsx` (eren'e bildirildi).
- Sonraki pencerede: T02 katalog filtresi (katalog ve panel `user.exam_format`'a göre; `exam_format: null` görevler her iki seçimde görünür) + API filtre testi. Bitince T02 → [x].

### 2026-12-13 · ali · P16-T01

- Kâğıt kuralları `api/app/content/task_type_rules.py`: LV-3 ve HV-2 için sabit seçenek metinleri (`fixed_options`), HV-1/2/3 için `listen_count` (1/1/2), bölüm süreleri `PAPIER_SECTIONS` (LV 60 dk, HV 40 dk, ikisinde de 10 dk aktarma; SA 60, MA 35). T04 sınav modu süreleri buradan almalı. Testler: `api/tests/test_papier_rules.py`.
- Resmi "Aufbau" sayfasıyla teyit edildi. Açık kalan ⚠️: LV-2 seçenek sayısı (kuralda 3), LV-1'de "uygun metin yok" seçeneği, MA-1…7 süreleri. Bunlar yalnızca Modelltest PDF'lerinde var (araştırma dok. §3, §6).
- Sonraki: P16-T02 profil seçimi (`users.exam_format`, migrasyon `0010_a7_exam_format.py`).
