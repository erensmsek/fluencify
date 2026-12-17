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

### 17.12 · erenbag · Test günü: öğretmen modülü, canlı quiz (telefonsuz), Frau Weber'in verisi

`main` (5ca1303, #46 ve #47 dahil) + gruptaki `.env` satırları; `docker compose up -d --build`, `app.demo.reset --yes` FEHLER'siz. Masaüstü Chrome (Claude tarayıcısı), `demo.lehrkraft` ve `demo.lernende`.

- **Frau Weber'in verisi (5/5):** 9 öğrenci, kod B2KURS; 5 ödev doğru: Lesen (Noah „Überfällig“, Zeynep geç teslim), Schreiben 6/9, Hören açık ve Deniz yapmamış, Sprechen 5/9, Prüfungssimulation 0/9. Başlıklarda „(Beispiel)“ yok. Schreiben (Can) ve Sprechen (Can) satırı açılınca KI-Einschätzung 4/5, yorum, metin/transkript görünüyor; #47 sonrası „keine Antwort“ yok. Geçmiş 2 quiz listede, „Konnektoren – Wiederholung“ sıralaması açılıyor (Elif 1.).
- **Öğretmen modülü (4/4):** Yeni sınıf „Testtag Klasse“ → kod üretildi. Lena `/klassen/beitreten` ile kodla katıldı → öğretmen listesinde. Ödev (`mm-a1-wohnen-artikel`) atandı → Lena'nın „Meine Hausaufgaben“ında „Offen“ → çözdü (12/12) → öğretmen tablosunda „Erledigt 12/12, 100 %“.
- **Canlı quiz (1/9 tam, 3 kısmen; telefonlar bu oturumda yoktu):** Yeni quiz („Testtag Quiz“, 3 soru) oluştu, listede. Tahtada PIN ve QR var; lobi ekranında yenileme sonrası quiz sürüyor; „Quiz beenden“ onaylı kapatıyor. `/quiz`'de yanlış PIN → „Zu dieser PIN läuft kein Quiz…“ (anlaşılır). Telefonla katılım, sorular, sıralama, sınıf üyesinin PIN'siz katılımı ve oyun sırasında yenileme **test edilmedi** (yigithan'ın ön kontrolünde geçmişti, yukarıda).
- **Sıfırdan kurulum (4/4):** Repo boş klasöre (`C:\Users\erenb\fluencify-kurulum-test`) `gh repo clone` ile klonlandı, `.env.example` → `.env` (anahtarlar + 5 demo satırı), `docker compose up -d --build` hatasız (41 sn; Docker katmanları önbellekteydi, temiz bir bilgisayarda ilk kurulum çok daha uzun sürer, onu ölçmedim), api 41 sn'de, web 62 sn'de hazır. `alembic upgrade head` → `0010_a6_erklaerungen (head)`, `app.demo.reset --yes` FEHLER'siz (sınıf, 2 quiz, Deniz). `CONTENT_INCLUDE_EXAMPLES=false` ile `/ueben` ve `/pruefung`'da „Beispiel“ yok, veritabanında 62 etkin görevden 0'ının başlığında „Beispiel“ var. Test kurulumu sonra `docker compose down -v` ile kaldırıldı.
  - **Takıldığım yerler (sunum günü için):** (1) `DEMO_LEHRKRAFT_PASSWORD` `.env.example`'da yok ve README'nin demo bölümünde (§87) anılmıyor; yalnızca SUNUM.md'de yazıyor → elle eklenmeli. (2) `.env.example`'da `CONTENT_INCLUDE_EXAMPLES=true` ve `DEMO_MODE=false`; ikisi de değiştirilmeli. (3) Proje klasörü başka bir yerde çalışıyorsa önce o yığın `docker compose down` ile durdurulmalı (3000/8000 portları çakışır).

Bulgular:

- 17.12 · erenbag · Live-Quiz → „Wortschatz B2“ önizlemesi → 6 sorudan 4'ü kelime, 5. ve 6. Hören (Campusgarten) (beklenen: yalnızca kelime soruları) · önem: küçük (yigithan'ın „Konnektoren“ bulgusuyla aynı sebep; demoda oynanırsa göze batabilir)
- 17.12 · erenbag · Ödev sonucu „Ohne Abgabefrist“ → „Mit Lernenden teilen“ kutusu „Dort steht diese Aufgabe mit Frist.“ diyor (beklenen: süresiz ödevde „mit Frist“ yazmaması) · önem: küçük
- Bilinen: öğretmenin `/dashboard`'u öğrenci paneli („Erste Leseaufgabe machen“, „Sie haben noch keine Aufgabe abgegeben.“) · önem: orta (zaten listede)
- Not: test sırasında „Testtag Klasse“, „Testtag Quiz“ oluştu ve Lena bir sınıfa katıldı; testlerin sonunda `app.demo.reset --yes` ile temizlendi. Başkaları da test ettiği için **demodan önce reset yine çalıştırılmalı.**

Bitti: 14/22 madde, 2 hata (küçük), kritik yok. (Kalan 8: canlı quiz'in telefonla yapılan kısımları.)

### 2026-12-17 · ali · Test günü: Üben, Prüfungssimulation, Fortschritt, Deniz, genel görünüm

- 17.12 · ali · `/ueben?fertigkeit=grammatik` · Grammatik sekmesini açtım → "0 Aufgaben / Keine passende Aufgabe" (beklenen: en az bir Grammatik alıştırması). Sebep: tek Grammatik görevi `content/_examples/`'ta, `CONTENT_INCLUDE_EXAMPLES=false` ile gizleniyor · önem: orta
- 17.12 · ali · `/pruefung/<Deniz'in kâğıt LV sonucu>` · "Leseverstehen 2: Multiple-Choice üben"e tıkladım → katalog "0 Aufgaben" (beklenen: LV-2 görevleri). Sebep: Deniz `digital`, katalog kâğıt görevlerini gizliyor · önem: küçük (A7, demodan sonra)
- 17.12 · ali · `/aufgabe/les7-0001` · grafiğe baktım → x ekseninde "Freunde treffen" ile "Medien und Internet" yazıları bitişik; grafik başlığı resmin üstünde ikinci kez görünüyor (beklenen: ayrı etiketler, tek başlık) · önem: küçük
- 17.12 · ali · Deniz'in 2 Lesen simülasyonu · "Hier lohnt sich Üben" eski simülasyonda LES-3 + LES-4, yenisinde LES-5 + LES-6'da (test listesinde beklenen: LES-3 ve LES-5). Uygulama her sonuçta en zayıf 2 tipi işaretliyor, yani hata değil, test listesindeki beklenti farklı · önem: küçük (doküman)
- Not: Fortschritt'te Deniz'in 2 dijital simülasyonunun yanında kâğıt LV sonucu da var (3 satır; P24-T02 A7 demo verisi, beklenen). Simülasyonlar listede 0–20 tahmini puanla görünüyor (7/20, 13/20), ham puan (12/35, 22/35) sonuç sayfasında.
- Not: testlerim Deniz'in verisini değiştirdi (yeni 0/35 simülasyon → Lesen TDN 3'e düştü). Demodan önce `python -m app.demo.reset --yes` yeniden çalıştırılmalı.
- Geçenler: katalog sekmeleri ve filtreleri (Wortschatz 12 → B2 3), LES-1…LES-7 (puan, doğru/yanlış, çözüm ve açıklama; strateji kartı; LES-7 grafiği okunaklı), GEN-MATCH, kırmızı "Issue" yok · simülasyon (sayaç, sabit sıra, geri yok, sayfadan çıkınca süre devam ediyor ve cevaplar duruyor, süre bitince otomatik geçiş, sonuç + TDN + çözümler) · yeni sonuç Fortschritt'te · Deniz: Fortschritt, sonuç sayfaları, "Lösungen ansehen" puanla tutarlı, panel (hedef, 30 gün geri sayım, 5 günlük seri, "Heute für Sie"), Hausaufgaben (Hören "Offen"), "(Beispiel)" yok · 1366 px'te menü tek satır, dar ekranda ☰ açılıp kapanıyor, 375 px'te panel/katalog/görev/sonuç/Fortschritt'te yatay taşma yok.
- **Bitti: 15/16 madde, 2 hata (orta: Grammatik boş; küçük: kâğıt sonucunun "üben" bağlantısı) + 2 küçük not (LES-7 grafik etiketi, test listesindeki beklenti).**

### 17.12 · yigithan · test günü: öğretmen modülü, canlı quiz, demo verisi (kendi ön kontrolü, bulut)

`main` (5bf0ae1) + gruptaki `.env` (DEMO_MODE=true, CONTENT_INCLUDE_EXAMPLES=false, şifreler) ile `app.demo.reset` FEHLER'siz (3,3 sn). Test planı §3 erenbag'in yigithan maddeleri Playwright ile koşuldu: öğretmen modülü (sınıf, yeni sınıf + kod, Lena katılımı, ödev atama, sonuç tablosu), canlı quiz (QR, 3 telefon, Deniz panel kartından, yanlış PIN, 6 soru, tahta yenileme, podium, Quiz beenden, yeni quiz), Frau Weber verisi. **Hepsi geçti.** Bulgular:

- 17.12 · yigithan · Ödev sonucu → Schreiben/Sprechen öğrenci satırını aç → metnin üstünde kırmızı ✗ ile „Ihr Text: Antwort: keine Antwort“ (beklenen: yalnızca KI-Einschätzung, puan, metin/transkript) · önem: orta (demoda öğrenci yazmamış gibi görünüyor; Sprechen'de gerçek teslimlerde de) · **düzeltme `yigithan` dalında, PR açık — birleştirme kararı eren'in**
- 17.12 · yigithan · Live-Quiz → „Konnektoren – Wiederholung“ önizlemesi → 6 sorudan 1'i bağlaç, 5'i Hören (Lukas/Finnland) (beklenen: bağlaç soruları) · önem: küçük (örnek görevler kapalıyken bankada tek bağlaç sorusu var; demoda canlı oynanan „Wortschatz B2“ etkilenmiyor) · demodan sonra
- 17.12 · yigithan · Canlı quiz başladıktan sonra QR ile katılım → oyuncu o anki sorudan 0 puanla giriyor (beklenen: test planındaki „ne oluyor?“ sorusunun cevabı) · önem: yok, bilerek böyle
- Bilinen (dokunulmadı): öğretmenin `/dashboard`'unda „Sie haben noch keine Aufgabe abgegeben.“ (ortak dashboard).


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
