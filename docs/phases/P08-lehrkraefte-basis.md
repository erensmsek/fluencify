# P08 – Öğretmen Modülü (Temel)

**Durum:** Vitrin sürümü hazır (T01–T06, 13.12; T06 = P24 demo verisi) · **Hedef:** Demo, yalnızca [06 §5](../06-demo-plani.md#5-karar-noktası-p08-1512-sabahı) karar noktası olumluysa; değilse demodan sonra

## Amaç

Okul işbirliğinin temelini atmak. Öğretmen sınıf oluşturur, öğrenciler katılım koduyla katılır, öğretmen mevcut görevleri veya simülasyonları ödev olarak atar ve sonuçları tek ekranda görür.

## Ön koşullar

P02 (görevler ve denemeler). Öğrenci ekranları için P03 ve P04'ün çalışır olması.

## Kapsam / Kapsam dışı

- **Kapsam:** F-70, F-71, F-72. Rol: `lehrkraft`.
- **Kapsam dışı:** kendi görevini ve kendi sınavını oluşturma (P13-T01, P13-T08), sunum modu, KI puanını düzeltme, not defteri dışa aktarma (P13). Okul ve kurum yönetimi (P14).

## Görevler

- [x] **P08-T01 – Lehrkraft rolü ve kayıt**
  - **Ne:** Öğretmen hesabı oluşturma. Demo ve pilot için admin script'i veya davet kodu kullanılır (`tools/create_teacher.py`). Herkes kendini öğretmen olarak kaydedemez. Öğretmen menüsü: "Meine Klassen".
  - **Kabul:** Öğretmen hesabı ayrı bir menü görür. Öğrenci öğretmen uç noktalarına erişince 403 alır.

- [x] **P08-T02 – Sınıflar ve katılım**
  - **Ne:** `classes`, `class_members` tabloları. Öğretmen: sınıf oluştur, adlandır, 6 karakterlik katılım kodu üret ve yenile, üyeleri listele ve çıkar. Öğrenci: "Klasse beitreten" → kod gir.
  - **Kabul:** Testler: geçersiz kod, aynı sınıfa ikinci katılım, başka öğretmenin sınıfına erişim (403).

- [x] **P08-T03 – Ödev atama (backend)**
  - **Ne:** `assignments` tablosu (sınıf, başlık, hedef: `task_id` veya `exam_set_id`, mod: practice/exam, başlangıç, son tarih). Ödev üzerinden yapılan denemeler `attempts.assignment_id` alanıyla bağlanır. Uç noktalar: oluştur, listele (öğretmen ve öğrenci görünümleri), sil.
  - **Kabul:** Öğrenci yalnızca kendi sınıflarının ödevlerini görüyor. Son tarih geçince yeni deneme "verspätet" (gecikmiş) işaretleniyor.

- [x] **P08-T04 – Ödev arayüzü**
  - **Ne:**
    - Öğretmen: katalogdan görev veya sınav seti seçip "Als Hausaufgabe zuweisen" ile tarih belirler.
    - Öğrenci: panelde "Meine Hausaufgaben" kartı (açık, tamamlanan, gecikmiş). Tıklayınca görev doğru modda açılır.
  - **Kabul:** Atama → öğrenci panelinde görünme → çözme → durum "erledigt" akışı uçtan uca çalışıyor.

- [x] **P08-T05 – Sonuç tablosu**
  - **Ne:** Ödev başına tablo: öğrenci, durum, puan veya KI puanı, teslim tarihi. Bir satıra tıklayınca öğrencinin cevapları ve KI geri bildirimi (salt okunur) görünür. Sınıf ortalaması ve en zor item'lar gösterilir.
  - **Kabul:** 3 öğrencili demo sınıfıyla doğru tablo. Başka sınıfın verisine erişim yok.

- [x] **P08-T06 – Demo verisi** (P24 ile yapıldı: 1 sınıf, 9 öğrenci, 4 ödev; bkz. P24 Devir notları)
  - **Ne:** `demo_reset` aracına öğretmen hesabı, 1 sınıf, 3 öğrenci ve 2 ödev (biri tamamlanmış) eklenir.
  - **Kabul:** Demo senaryosuna 1 dakikalık "Lehrkraft-Sicht" adımı eklenebilir.

## Fazın kabul kriterleri

- Öğretmen sınıf kurar, ödev atar ve sonuçları görür. Öğrenci ödevi panelinden çözer.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-17 · yigithan · P08: KI teslimli sonuçta yanıltıcı „keine Antwort“ satırı kaldırıldı

- `GET /api/lehrkraft/hausaufgaben/{id}/ergebnisse/{user_id}`: tamamlanma bir KI teslimiyle (yazma/konuşma) olduysa `attempts` boş döner; arayüz yalnızca KI-Einschätzung, puan, yorum ve metin/transkripti gösterir (önceden üstte kırmızı ✗ ile „Ihr Text: Antwort: keine Antwort“ vardı — konuşmada gerçek teslimlerde de, çünkü arayüz `responses: {}` gönderir). Web değişmedi (`ergebnisse.tsx` bu durumu zaten destekliyor). Değişen satır: `api/app/classes/router.py` `assignment_result_detail` içinde `elif c.submission_id is not None: attempts = []`.
- **Test kaydı:** *Claude, otomatik:* `test_hausaufgaben_ki.py` yazma ve konuşma testlerine `detail["attempts"] == []` eklendi; API 597 geçti / 4 atlandı, ruff temiz. Playwright (DEMO_MODE, örnek görevler kapalı): Schreiben ve Sprechen sonucunda satır açılınca „keine Antwort“ yok, KI 4/5 + yorum + metin/transkript var. *Yiğithan, gözle:* yok. *Hiç test edilmedi → Eren:* Docker'da aynı ekran.

### 2026-12-13 (gece) · yigithan · Eren'in bulguları 4–5: link kopyalama, yazma/konuşma ödevi uçtan uca

- **4) Link kopyalama:** `navigator.clipboard` yalnızca HTTPS/localhost'ta var; okulda `http://192.168.x.x` ile yoktu ve hata sessizce yutuluyordu. Yeni `_lib/kopieren.ts`: önce Clipboard API, olmazsa gizli textarea + `execCommand("copy")`, o da olmazsa "Kopieren nicht möglich – Link markieren" ve link seçili gösterilir (sessiz hata yok, + test). Yeni bileşen `link-teilen.tsx`: link seçilebilir alanda + büyük "Link kopieren" düğmesi + "Kopiert" geri bildirimi (`aria-live`). Sınıf "Code" kartında ("Einladungslink") ve **ödev sonuç sayfasında** yeni "Mit Lernenden teilen" bölümü: "Hausaufgaben-Link" + **"Hausaufgabe teilen"** düğmesi. Link sayfanın adresiyle oluşur (telefona IP adresinden açılan sayfada IP'li link). Katılım sayfası: zaten üye olan veya yeni katılan öğrenciye "Zu den Hausaufgaben" düğmesi (link her iki durumda da işe yarar).
- **5) Yazma/konuşma ödevi — bulunan asıl hata:** yazma ve konuşma ekranı denemeyi önce `/submit` ile kapatıp sonra gönderimi oluşturuyor (`web/src/lib/writing.ts`, `speaking.ts`). Tamamlama mantığı bu durumda puansız denemeyi seçiyordu: ödev hemen "Erledigt", KI puanı hiç görünmüyordu (Eren'in göremediği şey buydu). Düzeltme (`assignments.py` › `_task_completion`): denemenin gönderimi varsa ölçü gönderimdir; birden fazla kanıt varsa en erkeni seçilir (tarayıcı testinde bulunan ikinci hata: tamamlanmış eski ödev, aynı görevin yeni ödevine yapılan teslimi sahipleniyordu).
- **Yeni durumlar:** `in_bewertung` ("In Bewertung": teslim edildi, KI sürüyor) ve `bewertung_fehler` ("Bewertung fehlgeschlagen" + `fehler_code`, ör. `LLM_UNAVAILABLE` → "Die KI ist gerade nicht erreichbar (kein API-Schlüssel …)"). Değerlendirme bitince `erledigt`/`verspaetet` + KI puanı. Öğrencide başarısız değerlendirme "offen" listesinde, yapılacak şey yazılı. Ayrıntıda hata kutusu + "Erneut versuchen" yönlendirmesi.
- **Test kaydı:**
  - *Claude, otomatik:* `tests/test_hausaufgaben_ki.py` (6): arayüzdeki sırayla (deneme → /submit → gönderim) yazma ödevi → `in_bewertung` → worker (sahte LLM) → `erledigt` + KI puanı + ayrıntıda metin ve geri bildirim; anahtarsız (`LLM_UNAVAILABLE`) → `bewertung_fehler` + kod (öğretmen ve öğrenci); geç teslim → `verspaetet`; **konuşma** ödevi ses yükleme → sahte STT + sahte LLM → transkript, ölçüler, KI puanı, ses diskten silindi; eski tamamlanmış ödev yeni teslimi sahiplenmiyor. `kopieren.test.ts` (4). Playwright: `http://192.0.2.2:3000` (güvenli olmayan bağlam, `navigator.clipboard` yok) → "Kopiert" (execCommand yedeği); `execCommand` de başarısızken mesaj + link seçili (0–51); localhost'ta panoya doğru link yazıldı; ödev sayfasında "Hausaufgaben-Link"; **gerçek arayüzle** Deniz yeni Schreiben ödevine 104 kelime yazdı → öğretmen ve Deniz "In Bewertung" → worker gerçek gateway ile **anahtarsız** çalıştı (`LLM_UNAVAILABLE`, 98 ms) → öğretmende "Bewertung fehlgeschlagen" + açıklama, Deniz'de "Die KI-Einschätzung ist fehlgeschlagen …".
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* **gerçek anahtarlarla** (Groq) yazma ve konuşma ödevi uçtan uca (worker konteyneri açık): beklenen "In Bewertung" → birkaç saniye sonra "Erledigt" + n/5 + KI-Einschätzung; gerçek mikrofonla konuşma; telefonda LAN adresinden kopyalama.

### 2026-12-13 (öğleden sonra) · yigithan · Eren'in listesinden bulutta test edilebilenler + bir düzeltme

- **Test edildi (Claude, otomatik, Playwright + Chrome, bulut):** *Prüfungsmodus ödevi* (öğrencide `/aufgabe/…?modus=pruefung` açılıyor, teslimden sonra "Erledigt", öğretmende "1/1 erledigt"); *Prüfungssimulation ödevi* (`/pruefung` → "Simulation starten" → 2 görev → "Prüfung abgeben" → öğrencide "Erledigt", öğretmen ayrıntısında iki görev); *Abgabefrist* alanı **Chrome'da** (`datetime-local` → "bis 15.12.2026, 18:00").
- **Bulunan ve düzeltilen kusur:** öğretmenin sonuç ayrıntısında cevap ve çözüm ham veri olarak görünüyordu (`{"g1":"a",…}`, `["zukunft","helfer",…]`) ve "Schwierigste Fragen"de boşluk yer tutucuları (`{{g1}}`) çıkıyordu. Yeni `api/app/classes/anzeige.py` kimlikleri görev metnine çeviriyor: tek seçim → seçenek metni, boşluk doldurma → "(1) weil · (2) Bevor", eşleştirme/gruplama → "sol → sağ", sıralama → "1. … · 2. …", kelime seçme → kelimeler. Ayrıntı uç noktası artık `anzeige` (soru/cevap/çözüm) ve `titel` (görev başlığı) alanlarını da veriyor; ekranda soru metni, cevap, çözüm ve 1 puandan büyük sorularda "n/m Punkte" görünüyor. Test: `tests/test_anzeige.py` (4) + `test_hausaufgaben.py`'de ek kontrol.
- **Hâlâ Eren'de:** Firefox/Safari'de tarih alanı (bulutta bu tarayıcılar indirilemiyor), LLM'li yazma ödevi, Docker.

### 2026-12-13 · yigithan · P08-T05 bitti (sonuç tablosu) + T03 düzeltmesi

- **T03 düzeltmesi (önemli):** Yazma/konuşma görevlerinde deneme hiç `submitted` olmuyor; teslim `submissions` kaydı. İlk sürüm bu ödevleri hiç "erledigt" saymıyordu. Artık ilk gönderim de teslim sayılıyor; puan en son tamamlanan gönderimin `feedback.score`'u (0–5, KI). Test: `test_writing_submission_completes_assignment_with_ki_score`.
- **API:** `GET /api/lehrkraft/hausaufgaben/{id}/ergebnisse` → ödev özeti, satırlar (öğrenci, durum, `raw_score/max_score` veya `ki_score`, `percent`, teslim), `average_percent` (yüzdesi olanların ortalaması; KI puanı ×20), `hardest_items` (ödeve bağlı denemelerde otomatik puanlanan item'lar, doğru oranı en düşük 3; %100 olanlar gösterilmez). `GET …/ergebnisse/{user_id}` → salt okunur ayrıntı: `attempts` (`attempts.router._result`, çözümlerle) ve/veya `submission` (`submissions.router._out`, KI geri bildirimi). Başka sınıfın öğrencisi 404, başka öğretmen 403.
- **Web:** `/lehrkraft/hausaufgaben/[id]` (sınıf sayfasındaki ödev satırında "Ergebnisse"): "Erledigt n/m", "Durchschnitt der Klasse", "Schwierigste Fragen", tablo (Name, Status, Ergebnis, Abgegeben); isme tıklayınca cevaplar (doğru/yanlış, cevap, çözüm) ya da metin + "KI-Einschätzung" n/5 + özet. Tablo dar ekranda kendi içinde kayar.
- **Not:** `attempts.router._result` ve `submissions.router._out` başka modüllerin iç fonksiyonları; yalnızca içe aktarılıyor, değiştirilmedi. İmzaları değişirse bu sayfa etkilenir.
- **Test kaydı:**
  - *Claude, otomatik:* `test_hausaufgaben.py` (19 → T05 için 3 yeni: 3 öğrencili sınıfta tablo/ortalama/en zor item'lar, salt okunur ayrıntı + erişim, yazmada KI puanı), pytest tamamı 481 geçti + ruff, web lint/tsc/`npm test`. Playwright 1280/360 px: sınıf → Ergebnisse → özet + tablo → satır ayrıntısı; taşma yok, konsol temiz → geçti.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* Gerçek bir yazma/konuşma gönderimiyle (worker + LLM) sonuç tablosunda KI puanı ve ayrıntıda geri bildirim; sınav seti ödevinin ayrıntısı (birden çok görev); 8 öğrencili sınıfta tablonun görünümü (P24 demo verisiyle bakılacak).


### 2026-12-13 · yigithan · P08-T04 bitti (ödev arayüzü)

- **Öğretmen:** Sınıf sayfasında (`/lehrkraft/klassen/[id]`) "Hausaufgaben" bölümü: Art (Aufgabe / Prüfungssimulation) → listeden seçim (`/api/tasks`, `/api/exam-sets`), Modus (Übung/Prüfung), Abgabefrist (isteğe bağlı, geçmiş tarih engellenir), Titel (isteğe bağlı). Liste: "n/m erledigt", iki adımlı "Löschen". Katalog sayfalarına (`/ueben`) düğme eklenmedi (A4 klasörü değil).
- **Öğrenci:** `/klassen` "Meine Hausaufgaben" (açık/gecikmiş önce, sonra tamamlananlar; durum rozetleri Offen / Überfällig / Erledigt / Verspätet abgegeben; "Starten" görevi doğru modda açar: `/aufgabe/<id>` veya `?modus=pruefung`, sınav seti → `/pruefung`). Sınıfı olmayan öğrenciye "Klasse beitreten". Menü: sınıf üyesi öğrencide "Hausaufgaben" bağlantısı (aynı `LehrkraftNavLink` bileşeni; sınıfı yoksa görünmez).
- **Panel kartı hazır ama panele eklenmedi:** `MeineHausaufgabenKarte` (`web/src/app/(app)/lehrkraft/_components/meine-hausaufgaben.tsx`, açık ödev yoksa hiçbir şey çizmez). `/dashboard` A4'ün değil ve "Heute" (A5) orayı değiştiriyor; eren/mert uygun görürse tek satırla eklenir.
- **Durum yenilemesi:** Öğrenci görevi bitirip `/klassen`'e dönünce durum sunucudan yeniden hesaplanır (`refetchOnWindowFocus`).
- **Test kaydı:**
  - *Claude, otomatik:* pytest tamamı + ruff, web lint/tsc/`npm test`. Playwright: öğretmen (1280 px) sınıf açar, `ex-single-choice`'u ödev verir ("0/0 erledigt") → öğrenci (360 px) bağlantıyla katılır → menüde "Hausaufgaben" → `/klassen`'de "Offen" → "Starten" → görevi çözer, "Ihr Ergebnis" → `/klassen`'de "Erledigt" → öğretmen "1/1 erledigt"; taşma yok, konsol temiz → geçti.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* Prüfungsmodus ödevi tarayıcıda (`?modus=pruefung` ile açılıp teslim edilince "Erledigt"), sınav seti ödevi (`/pruefung` → simülasyonu bitirince "Erledigt"), Abgabefrist alanı Safari/Firefox'ta (`datetime-local`, tarayıcı diline göre biçim), son tarihten sonra teslim → "Verspätet abgegeben" (yalnızca API testinde denendi).


### 2026-12-13 · yigithan · P08-T03 bitti (ödev backend)

- **Veri:** `assignments` (sınıf, başlık, `task_id` **veya** `exam_set_id` — CHECK ile tam biri, `mode` practice/exam, `starts_at`, `due_at`). Migrasyon `0010_a4_assignments.py` (`down_revision = "0010_a4_classes"`; akışın ikinci migrasyonu) + `attempts.assignment_id` için indeks.
- **Denemeyi ödeve bağlama (attempts modülüne dokunmadan):** Görev ödevi → öğrencinin o görevde `starts_at`'ten sonra teslim ettiği ilk deneme (sınav modundaki ödevde yalnızca sınav denemeleri; başka ödeve bağlı deneme sayılmaz). Sınav seti → başlangıçtan sonra bitirilen ilk oturum, oturumun denemeleri bağlanır. Bağ, durum ilk sorgulandığında `attempts.assignment_id`'ye yazılır (`api/app/classes/assignments.py`). Görev sayfası ödevden habersiz; P04/P06 akışları değişmedi.
- **Durum:** `offen`, `ueberfaellig` (son tarih geçti, teslim yok), `erledigt`, `verspaetet` (son tarihten sonra teslim).
- **API:** Öğretmen `GET/POST /api/lehrkraft/klassen/{id}/hausaufgaben` (liste: `done_count/member_count`), `DELETE /api/lehrkraft/hausaufgaben/{id}` (bağlı denemeler silinmez, bağ kalkar). Öğrenci `GET /api/hausaufgaben` (yalnızca üyesi olduğu sınıflar). Sınav seti ödevi her zaman `exam` modunda; geçmiş son tarih 422 `DUE_IN_PAST`.
- **Test kaydı:**
  - *Claude, otomatik:* `api/tests/test_hausaufgaben.py` (15): varsayılanlar, geçersiz hedef/son tarih, sınav seti → exam, yalnızca kendi sınıfı, gerçek deneme teslimiyle `erledigt` + bağ (ödevden önceki deneme sayılmaz), `ueberfaellig` → `verspaetet`, sınav modu ödevi pratik denemeyle tamamlanmaz, bir deneme tek ödeve sayılır, bitmiş sınav oturumu, erişim (403), silmede denemeler korunur → geçti.
  - *Yiğithan, gözle:* yok (yalnızca API).
  - *Hiç test edilmedi → Eren:* Docker'da `alembic upgrade head` (iki 0010 migrasyonu art arda).


### 2026-12-13 · yigithan · P08-T02 bitti

- **Veri:** `classes` (öğretmen, ad, 6 karakterlik benzersiz `join_code`) ve `class_members` (sınıf + kullanıcı birincil anahtar). Migrasyon `0010_a4_classes.py` (`down_revision = "0009_user_goals"`). Modeller `api/app/classes/models.py`, `app/models.py`'ye tek satır eklendi.
- **Kod:** Karıştırılan karakterler yok (`0/O`, `1/I/L`), alfabe `ABCDEFGHJKMNPQRSTUVWXYZ23456789`. Girişte büyük/küçük harf, boşluk ve tire önemsiz. Yeni kod eskisini hemen geçersiz kılar, üyeler kalır.
- **Öğretmen API'si** (`/api/lehrkraft/klassen…`): listele, oluştur, ayrıntı (üyelerle), yeniden adlandır (PATCH), yeni kod (`POST …/code`), üye çıkar (`DELETE …/mitglieder/{user_id}`), sınıfı sil. Başka öğretmenin sınıfı 403, olmayan sınıf 404.
- **Öğrenci API'si** (`/api/klassen`): kendi sınıfları (kod gösterilmez), `POST /api/klassen/beitreten {code}`. Hatalar: `CLASS_CODE_INVALID` (404), `ALREADY_MEMBER` (409), `OWN_CLASS` (409).
- **Web:** `/lehrkraft` sınıf listesi + "Neue Klasse" formu; `/lehrkraft/klassen/[id]` büyük katılım kodu, "Link kopieren", "Neuen Code erzeugen", üye listesi (iki adımlı "Entfernen"). Öğrenci: `/klassen/beitreten` (`?code=` ile kod hazır gelir; öğretmen bağlantıyı paylaşır). Metinler `de.json` › `lehrkraft` (`klassen`, `klasse`, `beitreten`).
- **Eren'e sorulacak:** Öğrenci sayfası için yeni bir klasör açıldı: `web/src/app/(app)/klassen/beitreten/` (yalnızca `page.tsx`, bileşen `lehrkraft/_components/`). P23 listemde yok ama kimseyle çakışmıyor. Öğrencinin bu sayfaya menüden girişi yok; öğretmenin paylaştığı bağlantıyla açılıyor (T04'te "Meine Hausaufgaben" ile birlikte düşünülecek).
- **Ortak teste dokunuldu:** `api/tests/test_demo_reset.py` sürümü `0009` diye sabit bekliyordu; her 0010 migrasyonu onu kırıyordu. Artık "en son migrasyon"u bekliyor (Alembic head). P24 bende olduğu için düzelttim.
- **Test kaydı:**
  - *Claude, otomatik:* `api/tests/test_klassen.py` (12: geçersiz kod, ikinci katılım, başka öğretmenin sınıfı 403, öğrenci → öğretmen uç noktası 403, yeni kod eskisini geçersiz kılar, ad/üye/silme), pytest tamamı + ruff, web lint/tsc/`npm test`. Playwright: öğretmen sınıf açar → öğrenci (360 px) bağlantıyla katılır → ikinci katılım ve geçersiz kod hata mesajı → öğretmen üyeyi görür → yeni kod → üye çıkarılır → öğrenci sınıf sayfasında "Kein Zugriff"; konsol temiz → geçti.
  - *Yiğithan, gözle:* yapılmadı.
  - *Hiç test edilmedi → Eren:* Docker'da `alembic upgrade head` (0010), `next build` (bulutta Google Fonts engelli, derleme CI'da), gerçek tarayıcıda "Link kopieren" (pano izni; localhost dışında HTTPS gerekir), Safari/Firefox.


### 2026-12-13 · yigithan · P08-T01 bitti

- **Rol:** `users.role` (`lernende`/`lehrkraft`/`admin`) ve `require_role` zaten vardı; migrasyon gerekmedi. Öğretmen erişimi `api/app/classes/deps.py` › `require_lehrkraft` (lehrkraft + admin). Kayıt formu her zaman `lernende` açar (formdaki `role` yok sayılır, test var).
- **API:** `GET /api/lehrkraft/me` (öğretmen 200, öğrenci 403 `FORBIDDEN`, oturumsuz 401). Router `api/app/classes/router.py`, `main.py`'de tek `include_router` satırı.
- **Öğretmen açma:** `docker compose exec api python -m app.classes.create_teacher --email frau.weber@example.de --name "Frau Weber"` (şifre gizli sorulur; etkileşimsiz: `--password-env DEGISKEN`). Var olan hesap yalnızca öğretmen yapılır; `--demote` geri alır. `tools/` A1'in klasörü olduğu için betik `api/app/classes/` altında (faz metnindeki `tools/create_teacher.py` yerine).
- **Web:** `/lehrkraft` ("Meine Klassen": başlık + boş durum; öğrenciye "Kein Zugriff"), menü bağlantısı yalnızca öğretmende (`web/src/app/(app)/lehrkraft/_components/lehrkraft-nav-link.tsx`). `app-header.tsx`'te `ActiveNavLinks` bir fragment'e alındı (≈8 satır). Metinler `de.json` › `lehrkraft`.
- **Testler:** `api/tests/test_lehrkraft.py` (10). Not: Next.js önceki sayfaları gizli olarak DOM'da tutuyor; Playwright ile `h1` sayarken yalnızca görünür olanlar sayılmalı.
- **Test kaydı:**
  - *Claude, otomatik (bulut, Docker'sız, yerel Postgres):* pytest tamamı + ruff, web lint/tsc/`npm test`, Playwright ile öğretmen ve öğrenci hesabı, 1280 px ve 360 px (menü, `/lehrkraft`, "Kein Zugriff", taşma, konsol) → geçti.
  - *Yiğithan, gözle:* ekran görüntüleri gönderildi, açık bir onay verilmedi ("hızlı ilerle" kararı).
  - *Hiç test edilmedi → Eren:* Docker'da `create_teacher` (etkileşimli şifre sorusu, `docker compose exec -it api …`), `next build`.

