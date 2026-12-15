# P18 – Seviye Tespit Testi (Einstufungstest)

**Durum:** Bekliyor · **Hedef:** **Demo**, zaman kalırsa (P03'ten sonra); kalmazsa demodan sonraki ilk iş

## Amaç

Yeni kayıt olan öğrencinin Almanca seviyesini (A1–C1) kısa bir testle belirlemek ve uygulamayı ona göre açmak: Üben kataloğu varsayılan olarak bu seviyedeki görevleri gösterir, panel ona uygun bir başlangıç önerir. Bugün herkes aynı boş panelle başlıyor ve hangi görevle başlayacağını bilmiyor; A1'deki biri C1 göreviyle, C1'deki biri A1 göreviyle vakit kaybediyor.

Bu görev önce P10-T05 olarak planlanmıştı. 2026-12-10'da ayrı faza alındı (kullanıcı kararı), çünkü öğrenme yolunun (P10) tamamını beklemeden tek başına değer üretiyor.

## Ön koşullar

- P02 (item motoru: `single_choice`, `gap_select`, `short_answer` bileşenleri yeniden kullanılır).
- P17 (tasarım dili; ekranlar baştan bu dille yazılır).
- Hören maddeleri için P03'teki ses akışı (Piper TTS) hazır olmalı. Hazır değilse ilk sürüm Hören olmadan çıkar.

## Kapsam / Kapsam dışı

- **Kapsam:** 15 dakikayı geçmeyen, seviye bloklarıyla ilerleyen bir test (Wortschatz, Grammatik, kısa Lesen, kısa Hören), sonuç ekranı, sonucun profile kaydedilmesi, kayıt sonrası akışa bağlanması, katalogun ve panelin seviyeye göre açılması.
- **Kapsam dışı:** Schreiben ve Sprechen bölümü (yapay zekâ gerektirir ve süreyi uzatır; sonraki sürüm), resmi bir belge veya sertifika, öğrenme yolunda ünite açma (P10), tam uyarlamalı (IRT) test.
- **Kurallar:** Resmi seviye testleri (ör. TestDaF-Institut'un **onSET**'i, Goethe'nin testleri) kopyalanmaz; maddeler [05](../05-icerik-uretim-sureci.md) süreciyle özgün üretilir. Puanlama kural tabanlıdır, yapay zekâ kullanılmaz; sonuç ekranında "Orientierung, kein offizielles Ergebnis" yazar.

## Görevler

- [ ] **P18-T01 – Test tasarımı.** Seviye blokları: her seviye (A1, A2, B1, B2, C1) için 5–6 madde. Test A2'den başlar. Bir blokta ≥ %60 doğru → bir üst blok, < %40 → bir alt blok, arası → o seviyede durulur. En fazla 4 blok (≈ 24 madde, ≤ 15 dk). Her madde için beceri (Wortschatz/Grammatik/Lesen/Hören), seviye ve can-do etiketi (GER/CEFR). Kısa tasarım notu `docs/research/` altında. **Kabul:** Ekip tasarımı onayladı. Durma kuralı kâğıt üzerinde 5 örnek profille (A1 … C1) denenmiş.
- [~] **P18-T02 – Madde bankası.** Seviye başına en az 10 madde (iki form için yedek), toplam ≥ 50. `content/einstufung/` altında ortak şemada ([02](../02-icerik-modeli-ve-mufredat.md)). Hören maddeleri kısa (≤ 30 sn) ve Piper ile seslendirilmiş. `tools/validate_content.py` geçiyor, maddeler insan incelemesinden geçmiş (`approved`). **Kabul:** Her seviye ve beceri için yeterli madde var. Seviye uygunluğu kelime sıklığı ve cümle uzunluğuyla kontrol edildi.
- [x] **P18-T03 – Veri modeli ve API.** `placement_attempts` (kullanıcı, başlangıç/bitiş, durum) ve `placement_answers` tabloları; `users.level` ve `users.level_source` (`placement` / `manual`). Uçlar: `POST /api/placement` (başlat), `GET /api/placement/{id}/next` (sıradaki blok), `POST /api/placement/{id}/answers`, `POST /api/placement/{id}/finish`. Doğru cevaplar istemciye gönderilmez. Alembic migration. **Kabul:** Durma kuralı ve seviye hesabı birim testleriyle (5 profil) doğrulandı. Yarıda bırakılan test kaldığı yerden sürüyor.
- [~] **P18-T04 – Test ekranları.** Giriş ekranı (süre, ne ölçüldüğü, "Später machen"), test ekranı (ilerleme çubuğu, test sırasında doğru/yanlış gösterilmez, geri dönülmez), sonuç ekranı (seviye rozeti, beceri bazında kısa döküm, "Mit diesen Aufgaben beginnen" → seviyeye göre filtrelenmiş Üben). P17 tasarım diliyle; metinler `de.json`'da. Figma'ya da eklenir. **Kabul:** Masaüstü ve mobilde (375 px) uçtan uca tamamlanabiliyor. Klavyeyle kullanılabiliyor.
- [~] **P18-T05 – Akışa bağlama.** Kayıttan sonra test teklif edilir (zorunlu değil). Test yapılmadıysa panelde "Einstufungstest machen" kartı. Profilde sonuç, tarih ve "Test wiederholen" (en erken 7 gün sonra) ile "Niveau selbst wählen". Üben kataloğunun varsayılan seviye filtresi `users.level`'dan gelir (URL'deki filtre her zaman önceliklidir). **Kabul:** Yeni kullanıcı kayıt → test → sonuç → kendi seviyesindeki görevler akışını kesintisiz yaşıyor. Testi atlayan kullanıcı her şeyi eskisi gibi kullanabiliyor.
- [~] **P18-T06 – Kalibrasyon ve kontrol.** Seviyesi bilinen en az 8 kişi (ekip, öğretmenin tanıdığı öğrenciler) testi çözer. Sonuçlar bilinen seviyeyle karşılaştırılır; eşikler ve maddeler gerekirse düzeltilir. **Kabul:** Kişilerin ≥ %80'inde sonuç bilinen seviyeden en fazla bir seviye uzakta. Ortalama süre ≤ 15 dk. Karşılaştırma tablosu Devir notlarında (isimsiz).

## Fazın kabul kriterleri

- Yeni bir kullanıcı 15 dakikadan kısa sürede bir seviye önerisi alıyor ve uygulama ona göre açılıyor.
- Test atlanabiliyor ve tekrarlanabiliyor; atlayan kullanıcının deneyimi bozulmuyor.
- Maddeler özgün; testler, lint ve build yeşil.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-14 · emir · P18-T06 kalibrasyon aracı (veri bekleniyor)

- **Durum:** Araç hazır, ölçüm yapılmadı. Kabul için seviyesi bilinen ≥ 8 kişinin testi çözmesi gerekiyor; bu yapılmadan T06 [x] olmaz.
- **Araç:** `api/app/placement/calibration.py`. Girdi CSV `email,bekannt` (ör. `ali@example.de,B1`), her kişinin son bitmiş testini alır, İSİMSİZ Markdown tablo üretir: kişi no, bilinen seviye, test sonucu, fark, süre (başlangıçtan son cevaba, dk), soru sayısı. Altında özet ve "BESTANDEN / NICHT BESTANDEN" (≥ 8 kişi, ≥ %80'i ±1 seviye, ortalama ≤ 15 dk). Herkesin doğru ya da herkesin yanlış yaptığı maddeler (≥ 3 cevap) düzeltme adayı olarak listelenir.
- **Kullanım:** CSV'yi git'e girmeyen `tmp/` klasörüne koy (e-postalar kişisel veri):
  `docker compose exec -T api python -m app.placement.calibration < tmp/kalibrasyon.csv`
  Çıktıdaki tabloyu buraya yapıştır. Sonuç tutmazsa `engine.py` eşikleri (%60 / %40) ve işaretlenen maddeler düzeltilir.
- **Testler:** `api/tests/test_placement_calibration.py` (CSV okuma, kabul hesabı, isimsiz çıktı).
- **Sonraki pencerede:** 8 kişinin sonucu gelince komutu çalıştır, tabloyu bu nota ekle, gerekirse eşik/madde düzelt.

### 2026-12-13 · emir · P18-T05 akışa bağlama (vitrin kısmı)

- **Yapıldı:** `POST /api/placement/{id}/finish` sonucu `users.level` + `users.level_source = "placement"` olarak yazar (`test_finish_writes_user_level`). Kayıttan sonra `/dashboard` yerine `/einstufung` açılır (`web/src/components/auth/register-form.tsx`, tek satır); "Später machen" panele götürür. `web/e2e/helpers.ts` içindeki `register` yardımcısı buna göre "Später machen"e tıklıyor (Playwright yerelde çalıştırılmadı).
- **Yapılmadı (`[~]`, başka akışların dosyaları):** panelde "Einstufungstest machen" kartı (`/dashboard`, A5 "Heute"), profilde sonuç / "Test wiederholen" / "Niveau selbst wählen" (`profil`), Üben kataloğunda `users.level`'dan varsayılan filtre (`catalog-view.tsx`), `/api/auth/me` çıktısında `level`, menü bağlantısı. eren'le konuşulup sprint sonrasına bırakılabilir.
- **Denendi:** Tarayıcıda kayıt → `/einstufung` → test → sonuç; veritabanında `level = A2`, `level_source = placement`. Web konteyneri değişen dosyayı görmezse `docker compose restart web`.
- **Demo verisi (P24-T02):** `api/app/placement/demo_data.py` → `seed_demo(db, users)`; `users["fortgeschritten"]` (Deniz) bitmiş testle B2 olur (A2 5/5 → B1 4/5 → B2 3/5 → C1 1/5), Lena boş kalır. `app.demo.reset`'e bağlanmadı (P24-T03, yigithan/eren). Test: `tests/test_a6_demo_data.py`.

### 2026-12-13 · emir · P18-T04 test ekranları (vitrin)

- **Sayfa:** `web/src/app/(app)/einstufung/` → `page.tsx`, `einstufung-view.tsx` (giriş → soru → sonuç, tek istemci bileşeni), `einstufung-core.ts` (+ `.test.ts`, saf yardımcılar). Metinler `de.json` → `einstufung`. Beceri adları mevcut `fertigkeiten` anahtarından.
- **Akış:** Her cevap hemen `POST /answers` ile tek tek gider → geri dönülmez, doğru/yanlış gösterilmez, sayfa yenilenip "Test starten"e basılınca kaldığı sorudan sürer. Sonuçta "Mit diesen Aufgaben beginnen" → `/ueben?niveau=<seviye>`, "Später machen" → `/dashboard`.
- **Denendi:** Masaüstü ve 375 px'te uçtan uca (kayıt → test → sonuç → A2 filtreli Üben), klavyeyle (Tab, ok tuşları, Enter), yenileme sonrası sürdürme. lint, tsc, `npm test` yeşil.
- **Dikkat:** Durma kuralı gereği ilk blokta 2/5 (%40) doğru gelirse test 5 soruda biter; giriş metni bu yüzden "5 bis 20 Fragen" diyor. Yeni bir rota klasörü eklenince web konteyneri yeni sayfayı görmüyordu (Windows'ta dosya izleme): `docker compose restart web` gerekti.
- **Eksik (`[~]` nedeni):** Figma'ya eklenmedi. Yarıda kalan testte giriş ekranı "Test fortsetzen" yerine yine "Test starten" diyor (işlev doğru).
- **Sonraki pencerede (15.12 P1):** P18-T05 – `finish` içinde `users.level`/`level_source` yazımı, kayıttan sonra teste yönlendirme, panelde "Einstufungstest machen" kartı.

### 2026-12-13 · emir · P18-T03 veri modeli + API, P18-T02 madde bankası (vitrin)

- **Madde bankası:** `content/einstufung/items.yaml` – Emir'in "Seviye testi A1-C1" teslimi (`content-inbox/emir/`), 55 `single_choice` madde, seviye başına 11, hepsi Grammatik. Şema `api/app/placement/bank.py` (dosyadan okunur, DB'ye seed edilmez; içerik yükleyicisi `einstufung/`'u zaten atlıyor). `explanation_tr` sonuç ekranında yanlışların açıklaması için kullanılabilir. T02 `[~]` kalıyor: Wortschatz/Lesen/Hören maddesi yok, `review_status: draft`.
- **Durma kuralı:** `api/app/placement/engine.py` (saf fonksiyon). A2'den başlar, blok 5 madde (seviyenin 11 maddesinden rastgele), ≥ %60 yukarı, < %40 aşağı, en fazla 4 blok (≤ 20 soru). Aynı seviyeye geri dönülmez. Bankada üst seviye yoksa `ceiling_reached` ("mindestens …").
- **DB:** `0010_a6_placement` (`down_revision = "0009_user_goals"`): `placement_attempts` (bloklar JSONB'de sabit → yarıda kalan test aynı maddelerle sürer), `placement_answers`, `users.level` + `users.level_source`.
- **API:** `POST /api/placement` (başlat / sürdür), `GET /{id}/next`, `POST /{id}/answers` (blok dolunca sıradaki blok veya `completed`), `POST /{id}/finish` (sonuç: seviye, blok ve beceri dökümü). Cevaplar istemciye gitmez.
- **Ortak dosyalar:** `api/app/auth/models.py` (2 sütun), `api/app/models.py`, `api/app/main.py` (router satırı). `tests/test_demo_reset.py`'deki sabit `0009` kontrolü mert'in dalındaki düzeltmeyle birebir aynı değiştirildi (en son migrasyon).
- **Sonraki pencerede (14.12 P3):** P18-T04 test ekranı (`web/src/app/(app)/einstufung/`, metinler `de.json` → `einstufung`). 15.12 P1: `finish` içinde `users.level`/`level_source` yazımı (router'da işaretli yorum) ve kayıt sonrası teklif.
