# P07 – Demo Hazırlığı ve Sağlamlaştırma

**Durum:** Bekliyor · **Hedef:** Demo (18.12.2026) · **Önerilen pencere:** 16–17.12 (kod dondurma 17.12 12:00)

## Amaç

Demonun canlıda internet, kota veya hata yüzünden aksamamasını sağlamak. İçeriği ve arayüzü cilalamak. Demo senaryosunu prova etmek. Final ders dokümanı için gerekli kanıtları (test sonuçları, ekran görüntüleri) toplamak.

## Ön koşullar

P03, P04, P05, P06'nın "M" görevleri.

## Görevler

- [x] **P07-T01 – Demo güvencesi (F-91)**
  - **Ne:**
    - `DEMO_MODE=true` davranışını doğrula: önbellekte yanıt varsa API çağrılmaz.
    - `tools/warm_cache.py`: demo senaryosundaki yazma ve konuşma görevlerinin önceden hazırlanmış cevaplarını gateway'den geçirip önbelleğe alır.
    - Demo konuşma kaydı için yedek ses dosyası yükleme seçeneği (yalnızca demo modunda).
  - **Kabul:** İnternet kapalıyken demo senaryosunun tamamı önbellekle çalışıyor.

- [x] **P07-T02 – Demo verisi ve sıfırlama**
  - **Ne:** `tools/demo_reset.py` (veya `make demo-reset`): veritabanını sıfırlar, migrasyonları uygular, içeriği yükler, demo hesaplarını oluşturur. Hesaplar: `demo.lernende` boş hesap; `demo.fortgeschritten` 2 haftalık sahte geçmişi olan ve paneli dolu hesap. Şifreler `.env` dosyasında tutulur.
  - **Kabul:** Tek komutla 2 dakikadan kısa sürede temiz demo durumu oluşuyor.

- [x] **P07-T03 – E2E smoke testleri (Playwright)**
  - **Ne:** 5 kritik akış:
    1. Kayıt ve giriş
    2. LES-3 alıştırması
    3. SCH-1 gönderimi → geri bildirim (mock'lu gateway)
    4. SPR-2 (sahte ses dosyasıyla)
    5. 2 görevli kısa simülasyon → sonuç ekranı

    CI'da veya en azından yerelde çalıştırılır.
  - **Kabul:** 5 test yeşil, nasıl çalıştırılacağı kök README'de.

- [ ] **P07-T04 – İçerik son kontrolü**
  - **Ne:** Demoda kullanılacak tüm görevleri bir TestDaF deneyimli üye baştan sona çözer. Yazım, ses ve cevap anahtarı hatalarını düzeltir. `review_status` değerini `approved` yapar.
  - **Kabul:** Demo görevlerinin hepsi `approved`. Düzeltme listesi Devir notlarında.

- [~] **P07-T05 – Hata temizliği ve arayüz cilası**
  - **Ne:** Herkes 30 dakika serbest test yapar. Bulunan hatalar önem sırasıyla giderilir. Kontrol listesi:
    - Yükleniyor durumları
    - Boş durumlar
    - Hata mesajlarının Almanca ve anlaşılır olması
    - Mobil görünüm
    - Tutarlı terimler (README sözlüğü)
    - Odak ve klavye erişimi
  - **Kabul:** Açık "kritik" hata yok. Kalan bilinen sorunlar Devir notlarında.

- [ ] **P07-T06 – Demo senaryosu ve prova**
  - **Ne:** [06-demo-plani.md §4](../06-demo-plani.md#4-demo-senaryosu-taslak-10-dakika) senaryosunu kesinleştir (kim konuşur, hangi hesap, hangi görev). 2 tam prova yapılır, süre tutulur. Sunum slaytları (problem, mimari, yol haritası) hazırlanır.
  - **Kabul:** 2 prova ≤ 10 dk'da hatasız tamamlandı.

- [ ] **P07-T07 – Yedek video**
  - **Ne:** Demo senaryosunun tamamının ekran kaydı (sesli anlatımla). Canlı demo aksarsa gösterilir.
  - **Kabul:** Video sunum bilgisayarında ve bulutta.

- [ ] **P07-T08 – Dokümantasyon kanıtları**
  - **Ne:** Final ders dokümanı için toplananlar:
    - Test ve coverage raporu
    - NFA ölçümleri (geri bildirim süresi, sayfa yükleme)
    - Ekran görüntüleri
    - Kalibrasyon sonuçları (P04-T02)
    - MS2'den kapsam değişikliklerinin gerekçesi ([01 sonu](../01-urun-kapsami.md#ms2-dokümanına-göre-değişenler))

    Hepsi `docs/final/` altına konur.
  - **Kabul:** Klasör dolu ve final dokümana aktarılmaya hazır.

## Fazın kabul kriterleri

- Demo, internet veya kota sorunu yaşansa bile senaryoya uygun şekilde, 10 dakikada sorunsuz gösterilebilir.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-17 · mert · Test günü (docs/test-gunu-17-12.md §3)

Ortam: güncel `main` (5bf0ae1), `docker compose up -d --build`, `app.demo.reset --yes` FEHLER yok, `DEMO_MODE=true`, `CONTENT_INCLUDE_EXAMPLES=false`, Chrome masaüstü + 375 px. Yeni hesap: `mert.testtag1@example.de`. Not: bu bilgisayarda LLM/STT anahtarları boş, KI-Einschätzung denenemedi.

- 17.12 · mert · /ueben (GEN, Grammatik) · Üben'de Grammatik sekmesini açtım, Niveau'yu A1…C1 tek tek seçtim → Grammatik "0 Aufgaben"; GEN-READ, GEN-LISTEN, GEN-GAP, GEN-ORDER, GEN-WRITE, GEN-SPEAK hiçbir seviyede yok (hepsi yalnızca `content/_examples` içinde, `CONTENT_INCLUDE_EXAMPLES=false` ile yüklenmiyor). Toplam görev: A1 4, A2 2 (yalnızca GEN-MATCH), B1 18, B2 20, C1 18 (beklenen: her seviyede görev, listedeki GEN tipleri açılabiliyor) · önem: kritik · **düzeltildi (mert dalı): 9 örnek GEN görevi docs/05 §3 kontrol listesiyle incelenip yeni kimliklerle `content/uebungen/` altına alındı (`gen-*`, `format_reviewed`, inceleyen: Claude, insan incelemesi bekliyor; 2 düzeltme: GEN-GAP'te ikinci doğru cevap olan "Damit" → "Obwohl", forumdaki "Lena" → "Jana"). Grammatik artık 1 görev, A2 4 görev; Konnektoren "Jetzt üben" → yeni GEN-GAP. eren birleştirmeden önce bakmalı**
- 17.12 · mert · /erklaerungen/konnektoren · "Jetzt üben → Aufgabe 1"e tıkladım → "Diese Aufgabe gibt es nicht" (`ex-gap-select`). Aynısı /erklaerungen/grafik-beschreiben → Aufgabe 1 (`ex-les7`) (beklenen: ilgili alıştırma açılır) · önem: kritik · **düzeltildi (mert dalı): `related_tasks` içinden `ex-gap-select` ve `ex-les7` silindi**
- 17.12 · mert · /dashboard · Yeni hesapla "Später machen" dedim, ayrıca Lena ile girdim → panelde "Einstufungstest machen" kartı/önerisi yok (beklenen: test yapılmadıysa kart; P18-T05 açık) · önem: orta
- 17.12 · mert · /profil, /ueben · Seviye testini bitirdim (20/20 → C1) → profilde sonuç ve tarih yok, Üben'in Niveau filtresi hâlâ "Alle" (beklenen: profilde sonuç + tarih, Üben varsayılan C1; P18-T05 açık) · önem: orta
- 17.12 · mert · /erklaerungen · C1, Wortschatz ve Prüfungswissen filtrelerini seçtim → hepsi "Keine Erklärung gefunden"; 25 anlatımın 8'i A1, 8'i A2, 8'i B1, 1'i B2, C1 yok; 23'ünde "Jetzt üben" bölümü yok (`related_tasks: []`) (beklenen: TestDaF seviyesinde B2/C1 içerik, boş filtre düğmesi olmaması) · önem: orta
- 17.12 · mert · /erklaerungen · Üben → Grammatik'ten anlatıma bağlantıyı denemek istedim → Grammatik sekmesi boş olduğu için denenemedi (ilk maddeye bağlı) · önem: orta
- 17.12 · mert · /dev/items · Çıkış yapmış ve öğrenciyken adresi yazdım → sayfa açılıyor (Docker'da web `next dev` ile çalıştığı için `NODE_ENV=development`) (beklenen: açılmaz) · önem: küçük
- 17.12 · mert · Menü (öğrenci) · Menüde Hausaufgaben/Klassen bağlantısı aradım → yok, /klassen'e yalnızca adres yazarak ulaşılıyor (beklenen: öğrenci ödevlerine menüden ulaşır) · önem: küçük
- 17.12 · mert · /profil → Abmelden · Profilden çıkış yaptım, başka hesapla girdim → `?next=/profil` yüzünden panel yerine profil açıldı (beklenen: başka kullanıcı panele düşer) · önem: küçük

Sorunsuz: giriş sayfası (düğmeler, footer), kayıt → "Hallo, Mert!" + seviye testi teklifi ("Später machen"), boş panel, çıkış/yanlış şifre ("E-Mail oder Passwort ist falsch.")/giriş, profilde hedef TDN + sınav tarihi (yenileyince duruyor, panelde "Noch 65 Tage"), seviye testi (ilerleme, doğru/yanlış gösterilmiyor, yenileyince Frage 2'den devam, sonuç C1 + açıklama), Erklärungen arama ve "keine Ergebnisse" mesajı, mini kontrol (7/8, yanlışta "Diesen Teil noch einmal lesen" → ilgili blok), 375 px görünüm, çıkışta /dashboard, /ueben, /lehrkraft → /login, öğrenciyle /lehrkraft ve /lehrkraft/quiz → "Kein Zugriff", /abc → 404 sayfası, /aufgabe/yok-123 → "Diese Aufgabe gibt es nicht", iki sekmede çıkış → /login, Lena'nın Fortschritt, Karteikarten ve Hausaufgaben boş durumları.

Not: `pytest`'te 6 test kırmızı (`test_demo_a4`, `test_demo_cache`, `test_demo_reset` ×2, `test_exam_sessions::test_speed_only_in_demo_mode`, `test_health`); bu değişiklikler olmadan da aynı 6'sı kırmızı, `.env`'de `DEMO_MODE=true` olmasından kaynaklanıyor olabilir.

Bitti: 21/21 madde, 9 hata

### 2026-12-12 · erenbag · P07-T05: kod denetimi (ekip serbest testi bekliyor)

Görev `[~]`: Claude ile yapılan otomatik denetim ve düzeltmeler bitti. Ekibin 30 dakikalık serbest testi (T06 provasıyla birleştirilebilir) hâlâ yapılmalı; bulunan hatalar buraya yazılır.

- **Nasıl denetlendi:** Geçici Playwright betikleriyle (commit'lenmedi) 24 sayfa, boş ve dolu hesapla, 375 px ve 1280 px'te: yatay taşma, adsız düğme, etiketsiz alan, `alt`'sız görsel, `h1`, konsol hataları; API 500 / ağ kesik / yavaş API durumları; Tab ile odak çerçevesi. Kodda gömülü arayüz metni taraması (yok).
- **Düzeltilenler:**
  - *Orta:* `/dashboard` API hatasında "Willkommen! Starten Sie Ihre erste Übung" ve "noch keine Aufgabe abgegeben" gösteriyordu (hata boş hesap gibi görünüyordu). Artık açık bir hata mesajı (`dashboard.stand.fehler`, `dashboard.zuletzt.fehler`).
  - *Orta:* `/fortschritt` 375 px'te simülasyon tablosu sayfayı 22 px taşırıyordu (`Section`'a `min-w-0`; tablo kendi içinde kayar).
  - *Tutarlılık:* Konuşma geri bildirimi ve "Deine Schwerpunkte" "du" ile hitap ediyordu, arayüzün geri kalanı (122 metin) "Sie". 11 metin "Sie"ye çevrildi; "Tippe auf …" → "Klicken Sie auf …" (yazma ile aynı). LLM prompt'ları zaten "Sie" istiyor.
  - *Erişilebilirlik:* 404, "Aufgabe nicht gefunden" ve yükleme hatası ekranlarında `h1` yoktu: `StatusPanel`'e `headingLevel` eklendi.
  - *İçerik (örnek):* `ex-les1` yönergesi "wählen Sie rechts eine Antwort" diyordu; mobilde seçenekler aşağıda. "eine Antwort aus" yapıldı. **İçerik ekibine not:** LES-1 yönergelerinde "rechts/links" gibi konum sözcükleri kullanılmasın.
- **Sorun olmayanlar:** Yükleniyor durumları her sayfada var ("Wird geladen …"); API hatalarında Almanca, anlaşılır mesajlar; sınav ekranı ve sonuç 375 px'te taşmıyor; klavye odağı görünür.
- **Bilinen, kritik olmayan:** Tarih alanının biçimi (tt.mm.jjjj / mm/dd/yyyy) tarayıcının diline bağlı. Geliştirme modunda Next.js araç çubuğu ekstra bir `h1` ve odaklanabilir öğe ekler (üretimde yok). E2E testleri CI'da yok (T03 notu).

### 2026-12-12 · erenbag · P07-T03: E2E smoke testleri

- **Kurulum:** `@playwright/test` (web devDependency), `web/playwright.config.ts`, testler `web/e2e/smoke.spec.ts` + `web/e2e/helpers.ts`, komut `npm run test:e2e`. Çalışan yığına karşı koşar (`E2E_BASE_URL`, varsayılan `http://localhost:3000`). Nasıl çalıştırılacağı kök README'de.
- **5 akış:** (1) kayıt → çıkış → giriş; (2) `ex-les3` her soruda bir seçenek → "Ihr Ergebnis"; (3) `ex-sch2` metin → Abgeben → geri bildirim + "KI-Einschätzung"; (4) `ex-spr2` Start → Überspringen → ~2,5 sn kayıt → Aufnahme senden → geri bildirim; (5) `ex-kurz-sim` Weiter → Prüfung abgeben → sonuç ekranı.
- **Taklit (mock):** `POST /api/submissions/{writing|speaking}` ve gönderim sorgusu tarayıcıda (`page.route`) yakalanır, sabit geri bildirim döner. `/api/attempts` ve diğer her şey gerçek API. Worker ve LLM/STT gateway bu testlerde çalışmaz; onlar pytest'te test ediliyor. Mikrofon: Chromium `--use-fake-device-for-media-stream`.
- **SCH-1 yerine SCH-2:** Örneklerde SCH-1 görevi yok, yazma akışı `ex-sch2` ile test ediliyor. SCH-1 içeriği gelince test kolayca değiştirilebilir.
- **Yeni örnek set:** `content/_examples/exam_sets/ex-kurz-sim.yaml` (ex-les1 + ex-les2), yalnızca örnekler yüklendiğinde görünür. `test_exam_set_info` artık listede tek set beklemiyor.
- **Sonuç:** 5/5 yeşil, art arda 3 çalıştırma ~20 sn. Her test `@e2e.example.com` uzantılı yeni bir hesap açar (README'de silme komutu var).
- **CI'da yok:** CI'da tüm Docker yığınını kurmak gerekiyor, şimdilik yalnızca yerelde çalışıyor. İleride `ci.yml`'e `docker compose up` + `npm run test:e2e` adımı eklenebilir.

### 2026-12-12 · erenbag · P07-T01: demo güvencesi

- **LLM önbelleği (zaten vardı, doğrulandı):** `DEMO_MODE`'da gateway aynı girdiye ait herhangi bir önbellek kaydını kullanır, API çağrılmaz. Yazma girdisi = görev + metin + LanguageTool sonuçları (LanguageTool yerel konteyner), yani birebir aynı metin → aynı anahtar.
- **Yeni: STT önbelleği** (`stt_gateway.transcribe`): yalnızca `DEMO_MODE`'da, 16 kHz wav içeriğinin SHA-256'sı ile `ai_cache`'e (`task_kind="stt"`). Gerçek öğrenci transkriptleri demo dışında yazılmaz. Konuşma LLM girdisi transkript + ölçülerden oluştuğu için aynı ses dosyası → STT ve LLM ikisi de önbellekten.
- **Hazır cevaplar:** `content/demo/answers.yaml` → `ex-sch2` metni (`content/demo/ex-sch2.txt`, 118 kelime, kasıtlı hatalar: "das" ↔ "dass", "den höchste Wert") ve `ex-spr2` sesi (`content/media/audio/demo-spr2-antwort.mp3`, Piper `thorsten`, 41 sn; kaynak `content/media/_sources/demo-spr2-antwort.yaml`). `content/demo` içerik yükleyicide atlanır (`SKIP_DIRS`).
- **`python -m app.demo.warm_cache`** (`api/app/demo/warm_cache.py`, kısayol `tools/warm_cache.py`): her cevap için geçici kullanıcı + deneme + gönderim açar, gerçek worker işleyicisini (`queue.run_job`) çalıştırır, sonunda kullanıcıyı siler. Çıktı: durum, puan, "neu im Cache", süre. Yalnızca `DEMO_MODE=true` ve `AI_CACHE_ENABLED=true`.
- **Web:** `GET /api/health` artık `demo_mode` döner; `GET /api/demo/answers/{task_id}` (yalnızca demo, giriş gerekli, yoksa 404). `lib/demo.ts`; yazma ekranında "Demo-Text einfügen" (`components/demo/demo-writing-answer.tsx`), SOPI giriş adımında "Demo-Aufnahme senden" + "Audiodatei hochladen" (`components/demo/demo-audio.tsx`). Yalnızca alıştırma modunda; sınav modunda yok.
- **Ölçüm (12.12):** ısıtma 1. çalıştırma: SCH-2 3/5 (6,9 sn, 1 kayıt), SPR-2 4/5 (10,4 sn, 2 kayıt: STT + LLM); 2. çalıştırma 0 yeni kayıt, ~1,3 sn. **İnternetsiz deneme:** API ve worker `HTTPS_PROXY=http://127.0.0.1:9` ile (Groq'a bağlantı `ConnectError`) ve `DEMO_MODE=true` ile başlatıldı; tarayıcıda "Demo-Text einfügen" → Abgeben → 3/5 geri bildirim; "Demo-Aufnahme senden" → 4/5, transkript ve işaretler. Sayfa yalnızca `localhost:3000`'e istek attı. LES/HÖR/simülasyon zaten yerel.
- **Testler:** `api/tests/test_demo_cache.py` (8): STT ikinci çağrıda ağa gitmez, yalnızca demo modunda yazar, cevap dosyası, demo uç noktası (demo kapalıyken 404, giriş zorunlu), ısıtma (geçici kullanıcı silinir, hatalar raporlanır), DEMO_MODE kontrolü.
- **Dikkat:** Docker'daki web yeni klasörleri (`components/demo/`) görmeyebilir: `docker compose restart web`. Demo günü sıra: `.env` (`DEMO_MODE=true`, demo şifreleri) → `docker compose up -d` → `app.demo.reset --yes` → `app.demo.warm_cache` (internet varken) → prova.

### 2026-12-12 · erenbag · P07-T02: demo verisi ve sıfırlama

- **Komut:** `docker compose exec api python -m app.demo.reset --yes` (kısayol `tools/demo_reset.py`). Kod `api/app/demo/reset.py`. Yalnızca `DEMO_MODE=true` ve iki demo şifresi `.env`'de varken çalışır (`DEMO_LERNENDE_PASSWORD`, `DEMO_FORTGESCHRITTEN_PASSWORD`, ≥ 8 karakter; e-postalar `DEMO_*_EMAIL`, varsayılan `demo.lernende@example.de`, `demo.fortgeschritten@example.de`). `--yes` olmadan çıkar.
- **Adımlar:** aynı veritabanındaki diğer bağlantılar kapatılır (API/worker bağlantıları `pool_pre_ping` ile kendini yeniler) → `DROP SCHEMA public CASCADE` → `alembic upgrade head` → içerik yüklenir (örnekler dahil: demo şimdilik `content/_examples` görevleriyle) → hesaplar. **`ai_cache` korunur** (P07-T01'de ısıtılan yanıtlar sıfırlamada kaybolmasın); `--clear-cache` ile o da silinir.
- **Hesaplar:** `demo.lernende` boş ("Lena"). `demo.fortgeschritten` ("Deniz"): `app.progress.demo_data` ile 30 günlük geçmiş (29 sonuç, 2 simülasyon), hedef TDN 4 + Schreiben TDN 5, sınav 30 gün sonra, öz değerlendirme B2; böylece P06-T07 hedef kutusu demoda dolu görünür. Faz dosyasındaki "2 haftalık geçmiş" yerine 30 gün: panel son 30 günü gösteriyor.
- **Ölçüm (12.12, Docker, geçici veritabanı):** 2,1–2,6 sn (komutun tamamı ~7 sn), iki kez art arda çalıştırıldı; iki hesapla API'den giriş ve ilerleme özeti doğrulandı. `DEMO_MODE=false` → çıkış kodu 2, hiçbir şey silinmedi.
- **Testler:** `api/tests/test_demo_reset.py` (7): DEMO_MODE/şifre kontrolü, `--yes` zorunlu, tam sıfırlama (eski hesap silinir, önbellek korunur, şifreler doğru, dolu/boş hesap, sürüm 0009), `--clear-cache`, sonrasında engine kullanılabilir.
- **Demo günü:** `.env`'e şifreleri yaz → `docker compose up -d` → reset → (P07-T01) önbellek ısıtma. Şifreleri sunum yapacak kişiye özelden ilet.
