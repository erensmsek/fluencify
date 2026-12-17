# P24 – Demo hesaplarına sahte veri

> 2026-12-13'te eklendi (Eren Şimşek). P15 UI cilasından sonra, 17.12 12:00 kod dondurmadan önce. Sorumlu: yigithan (akış A4, bkz. [P23](P23-demo-sprinti.md)).

## Amaç

Demoda her ekran dolu ve gerçekçi görünsün. P07-T02 yalnızca alıştırma geçmişi kuruyor; P23'te eklenen modüllerin (öğretmen, quiz, kartlar, seviye testi, anlatımlar, kâğıt sınav, Heute) ekranları demo hesaplarında boş açılmamalı.

## Ön koşullar

- P07-T02 (`app.demo.reset`), P23 akışlarının `main`'de olması.

## Görevler

- [x] **P24-T01 – Demo hikâyesi.** *(17.12: bütün modüllerin verisi birlikte kuruluyor; örnek görevler kapalıyken gerçek görevlerle — Devir notları 17.12.)* Hesaplar ve her ekranda ne görüneceği: öğrenci "Lena" (`demo.lernende`, boş: seviye testi teklifi ve ilk adımlar), öğrenci "Deniz" (`demo.fortgeschritten`, dolu), öğretmen "Frau Weber" (`demo.lehrkraft`, şifre `.env`'de `DEMO_LEHRKRAFT_PASSWORD`): "TestDaF-Kurs B2" sınıfı, 8 kurgusal öğrenci. Bütün adlar kurgusal, e-postalar `example.de`.
- [x] **P24-T02 – Modül başına veri üreticileri.** *(17.12: cards, classes, erklaerungen, papier, placement, quiz + Deniz'in ilerleme verisi; `app.demo.reset` FEHLER'siz.)* Her akış kendi modülünde `api/app/<modül>/demo_data.py` → `seed_demo(db, users)` yazar: sınıf, ödev, sonuçlar (P08); geçmiş bir quiz oturumu ve sıralaması (P12); kart tekrarları ve seri (P11); seviye testi sonucu (P18); okunmuş anlatımlar ve mini kontroller (P22); kâğıt LV sonucu (P16). Sahte yazma/konuşma gönderimleri kayıtlı geri bildirimle gelir (LLM çağrılmaz), arayüzde yine "KI-Einschätzung".
- [x] **P24-T03 – Sıfırlamaya bağlama.** `app.demo.reset` bütün `seed_demo` fonksiyonlarını çağırır. Aynı veri (sabit tohum), tekrar çalıştırılabilir, ≤ 10 sn.
- [~] **P24-T04 – Kontrol.** *(17.12: bulutta üç hesapla sayfa turu yapıldı; Docker'da ve demo bilgisayarında `warm_cache` gerçek anahtarlarla açık → Eren.)* `app.demo.warm_cache`, E2E testleri, her demo hesabıyla bütün sayfalar gözden geçirilir: istenmeyen boş ekran yok.

## Fazın kabul kriterleri

- `docker compose exec api python -m app.demo.reset --yes` tek komutla üç demo hesabını dolu kurar; demo senaryosundaki her ekran veriyle açılır.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-17 · yigithan · P24-T01/T02 bitti, T04 kontrolü (örnek görevler kapalıyken)

**Bulunan sorun:** `app.demo.reset` örnek görevleri (`content/_examples`, `ex-…`, "(Beispiel)") `.env`'den bağımsız **her zaman** yüklüyordu; `CONTENT_INCLUDE_EXAMPLES=false` sıfırlamadan sonra işe yaramıyordu. Deniz'in ilerleme verisi, sınıfın ödevleri ve demo düğmeleri de bu örnek görevlere bağlıydı.

**Ne değişti (yalnızca demo dosyaları):**
- `app/demo/reset.py`: içerik artık `CONTENT_INCLUDE_EXAMPLES`'a uyar. `false` → katalogda ve `/pruefung`'da "(Beispiel)" yok. `true` → eskisi gibi.
- Yeni `app/demo/aufgaben.py`: örnek görev yüklü değilse aynı tipteki gerçek **B2** görevi (`ex-les1` → `les1-0002`, `ex-kurz-sim`/`ex-lesen-sim` → `lesen-sim-01`).
- `app/progress/demo_data.py` (Deniz): alıştırma sonuçları gerçek görevlerle. **İki Lesen simülasyonu artık görev ayrıntılı** (`lesen-sim-01`, 7 görev, her görev için puanlanmış cevaplı sınav denemesi): sonuç sayfasında "Ergebnis nach Aufgabentyp" dolu, LES-3/LES-5 "Hier lohnt sich Üben", "Lösungen ansehen" puanla tutarlı. 20 gün önce 12/35 → 6 gün önce 22/35 (gelişme görünür). `add_demo_data` simülasyon denemelerini de sayar (reset çıktısında Ergebnis sayısı yükseldi).
- `app/classes/demo_data.py` (Frau Weber): ödevler gerçek görevlerle, başlıklar görevin kendi başlığından ("Lesen: Lieber schlafen als die ganze Nacht lernen", "Schreiben: Lehrveranstaltungen im Netz", "Sprechen: Bachelorarbeit: Firma oder Uni?", "Hören: Ein Garten auf dem Campus", "Prüfungssimulation: Lesen – Simulation 1"). `sch2-0002` ve `spr2-0002` için konuya uyan **özgün** örnek metinler ve transkriptler eklendi (KI-Einschätzung kayıtlı, LLM çağrılmaz).
- **Demo düğmeleri (P07-T01 güvenlik ağı):** `content/demo/answers.yaml`'a `sch2-0002` (yazı, `content/demo/sch2-0002.txt`, 121 kelime, bilerek 2 hata: „das“, „den höchste Wert“) ve `spr2-0002` (ses, Piper ile `content/media/audio/demo-spr2-0002-antwort.mp3`, 40 sn, kaynak `content/media/_sources/demo-spr2-0002-antwort.yaml`) eklendi. Örnek görevler kapalıyken "Demo-Text einfügen" / "Demo-Aufnahme senden" bu iki gerçek görevde görünür. `ex-sch2`/`ex-spr2` girişleri yerinde.
- `app/demo/warm_cache.py`: yüklü olmayan görevin hazır cevabı atlanır ("übersprungen"); önceden yabancı anahtar hatasıyla bütün komut düşerdi.

**Demo bilgisayarında (Eren):** `.env`'de `DEMO_MODE=true`, `CONTENT_INCLUDE_EXAMPLES=false`, üç `DEMO_*_PASSWORD` (≥ 8 karakter) → `docker compose exec api python -m app.demo.reset --yes` → `docker compose exec api python -m app.demo.warm_cache` (önbelleği `sch2-0002` ve `spr2-0002` için ısıtır; `ex-…` satırları "übersprungen" yazar, bu normal). Demo senaryosunda Schreiben için **„Lehrveranstaltungen im Netz“**, Sprechen için **„Bachelorarbeit: Firma oder Uni?“** açılmalı (docs/06 §4'teki `ex-sch2`/`ex-spr2` yerine).

**Bilinen, dokunulmayanlar (başka akış):** `.env.example`'da `DEMO_LEHRKRAFT_PASSWORD=` satırı yok (öğretmen hesabı için elle eklenmeli). Öğretmenin `/dashboard`'unda öğrenci metni "Sie haben noch keine Aufgabe abgegeben." görünüyor (ortak dashboard).

- **Test kaydı:**
  - *Claude, otomatik:* API 597 geçti / 4 atlandı (`DEMO_MODE=false`), ruff temiz, içerik doğrulama 0 hata. Yeni testler: `test_reset_without_examples_uses_real_tasks` (örnek görev yok, ödevler ve denemeler gerçek görevlerde, 2 simülasyon × 7 görev ayrıntılı, cevaplar dolu, gelişme var), `test_warm_skips_answers_for_missing_tasks`, hazır cevap dosyası testi genişletildi. Demo reset `CONTENT_INCLUDE_EXAMPLES=false` ve `true` ile FEHLER'siz (~3 sn).
  - *Claude, Playwright (bulut, örnek görevler kapalı, DEMO_MODE açık):* Lena, Deniz, Frau Weber ile `/dashboard`, `/ueben`, `/pruefung`, `/fortschritt`, `/karteikarten`, `/erklaerungen`, `/einstufung`, `/klassen`, `/profil`, `/quiz`, `/lehrkraft`, sınıf, 5 ödev sonucu, 2 quiz gezildi: hata ekranı yok, "(Beispiel)" yok; Lena'nın boş ekranları tasarım gereği (yeni hesap). Simülasyon sonucu ekran görüntüsüyle kontrol edildi. `sch2-0002`'de "Demo-Text einfügen" metni yapıştırıyor, `spr2-0002`'de "Demo-Aufnahme senden" görünüyor.
  - *Yiğithan, gözle:* yok (yerelde Docker/Node yok).
  - *Hiç test edilmedi → Eren:* Docker'da reset + `warm_cache` gerçek anahtarlarla; demo bilgisayarında Schreiben/Sprechen demo düğmesiyle KI geri bildiriminin internetsiz gelmesi; Piper sesinin dinlenmesi.

### 2026-12-14 · yigithan · P24: A6 demo verisi artık kuruluyor

- `app.demo.reset` çıktısında `placement` ve `erklaerungen` için `FEHLER: 'DemoUsers' object has no attribute 'get'` görünüyordu: bu iki modül `users` parametresini sözlük gibi okuyor (`users.get("fortgeschritten")`). `DemoUsers`'a `get()` eklendi, A6 dosyaları değişmedi. Şimdi: `placement: {'placement_attempts': 1, 'level': 'B2'}`, `erklaerungen: {'erklaerung_views': 3}`.
- `tests/test_demo_reset.py::test_full_reset_creates_clean_demo_state` artık hiçbir modülün `FEHLER` döndürmediğini de kontrol ediyor (bir sonraki uyumsuzluk CI'da kırmızı olur).
- **Test kaydı:** *Claude, otomatik:* demo reset (dev DB) 5 modül hatasız; API tam test 578 geçti. *Yiğithan, gözle:* yok. *Hiç test edilmedi → Eren:* Docker'da `docker compose exec api python -m app.demo.reset --yes` çıktısında `FEHLER` olmamalı.

### 2026-12-13 (gece) · yigithan · Sprechen demo verisi eklendi (Eren bulgusu 5)

- **Migrasyon sırası (main birleştirmesi, 13.12 gece):** main'de A5'in `0010_a5_cards`'ı `0009`'dan çıkıyordu; A4 zinciri onun arkasına alındı: `0009 → 0010_a5_cards → 0010_a4_classes → 0010_a4_assignments → 0010_a4_quiz` (tek head). **PR #22'yi daha önce yerelde denediyseniz** veritabanı eski zincirle `0010_a4_quiz`'de kalmıştır ve `decks` tablosu oluşmaz: `docker compose exec api python -m app.demo.reset --yes` (şemayı sıfırlayıp baştan kurar). Bulutta test veritabanında aynısı görüldü, sıfırlayınca 532 test geçti. Sıfırlama Mert'in `app/cards/demo_data.seed_demo`'sunu da kendiliğinden çalıştırır.

- Demo sınıfına 5. ödev: **"Sprechen: Wohnheim oder WG?"** (`ex-spr2`, 2 gün sonra). 5 öğrenci (Deniz dahil) için kayıtlı teslim: deneme (arayüzdeki gibi kapalı) + özgün transkript + gerçek `compute_metrics` ile hesaplanmış konuşma ölçüleri + KI-Einschätzung (3–5, kriter yorumları). Ses dosyası yok, LLM/STT çağrılmaz: anahtarsız demoda da sonuç tablosu ve ayrıntı (transkript, puan, özet) tam görünür.
- Yazma demo denemeleri de arayüzdeki gibi `submitted` (önceden `started` idi; yeni bir yazma ödevinin teslimini eski ödevin sahiplenmesine yol açıyordu, P08 notu).
- Deniz'in ödevleri artık: Lesen erledigt, Schreiben erledigt, **Sprechen erledigt**, Hören offen, Prüfungssimulation offen.
- **Test kaydı:** *Claude, otomatik:* `test_demo_a4.py` (5 ödev; Sprechen'de 5 teslim, hepsi KI puanlı, ayrıntıda transkript ve ölçüler; Deniz'de "erledigt"). Bulut dev veritabanında gerçek `reset --yes` (2,2 sn) + Playwright: Sprechen sonuç tablosu ve Deniz'in transkripti görüldü. *Hiç test edilmedi → Eren:* Docker'da `reset --yes`.

### 2026-12-13 · yigithan · P24-T03 bitti, T01/T02'nin A4 kısmı bitti

**Sonraki pencerede (yigithan):** önce `git status` ve PR #22 yorumları (`gh api repos/erensmsek/fluencify/issues/22/comments` ve `.../pulls/22/comments`) → Eren'in bulgularını düzelt. Sonra P21 dönüşümü (`content-inbox/<kişi>/` → YAML, docs/02 şeması, `review_status: auto_checked`) — Eren teslimleri `content-inbox/`'a koyunca. Açık iş yok, yarım kalan kod yok.

**Diğer akışlar için sözleşme (önemli):** kendi modülünüzde `api/app/<modül>/demo_data.py` dosyasına şu fonksiyonu yazın. `reset.py`'ye satır eklemeyin; sıfırlama onu kendisi bulur (`app/demo/seed.py`, paket adı sırasıyla).

```python
from app.demo.seed import DemoUsers

def seed_demo(db: Session, users: DemoUsers) -> dict | None:
    # users.lernende ("Lena", boş), users.fortgeschritten ("Deniz", dolu),
    # users.lehrkraft ("Frau Weber" veya None), users.now (bütün tarihleri buna göre hesaplayın)
    rng = random.Random(<sabit sayı>)   # her sıfırlamada aynı veri
    ...
    return {"özet": ...}                  # reset çıktısında bir satır olarak görünür
```
- `commit` gerekmez (sıfırlama her modülden sonra yapar). Modül hata verirse yalnızca onun değişiklikleri geri alınır, hata yazılır, demo kurulmaya devam eder.
- LLM/STT çağırmayın: yazma/konuşma geri bildirimini `Submission` + `Feedback(provider="demo")` olarak kaydedin (örnek: `app/classes/demo_data.py` › `_writing`).
- Otomatik puanlanan görevlerde gerçek puanlayıcıyı kullanın: `grade_attempt(attempt, task, cevaplar)` (örnek: `_auto_attempt`), böylece sonuç sayfaları ve "en zor sorular" gerçek veriyle çalışır.

**A4'ün demo verisi:**
- **Hesap:** `DEMO_LEHRKRAFT_PASSWORD` (.env, en az 8 karakter) → `demo.lehrkraft@example.de`, "Frau Weber", rol Lehrkraft. **Boşsa** öğretmen, sınıf ve quiz atlanır, çıktıda uyarı yazılır (diğerlerinin sıfırlaması bozulmasın diye zorunlu yapılmadı). `.env.example` ve `config.py`'ye 2'şer satır eklendi.
- **Sınıf** "TestDaF-Kurs B2", **katılım kodu sabit `B2KURS`**: 8 kurgusal öğrenci (Mira Hoffmann, Can Demir, Elif Yıldız, Jonas Becker, Selin Arslan, Paul Wagner, Zeynep Aydın, Noah Schulz; `ad.soyad@example.de`, giriş yapamazlar) + Deniz. **Lena üye değil:** demoda kodu girerek canlı katılabilir.
- **Ödevler:** (1) Lesen "Lernen in der Gruppe" (`ex-les1`), süresi 7 gün önce doldu: 7 erledigt, 1 verspätet, 1 überfällig, en zor sorular dolu; (2) Schreiben "Jobben neben dem Studium" (`ex-sch2`), 6 gönderim, KI-Einschätzung 3–5, özgün öğrenci metinleri ve kısa geri bildirimle; (3) Hören "Lernen im Schlaf?" (`ex-hoe6`), 4 gün sonra, 5/9, Deniz'de "Offen"; (4) Prüfungssimulation `ex-kurz-sim`, 10 gün sonra, 0/9.
- **Quiz:** "Konnektoren – Wiederholung" (6 boşluk sorusu, 3 gün önce 9 kişiyle oynanmış → önizlemede yeni **"Letzte Runden"** bölümü: sıralama + soru başına doğru oranı) ve "Wortschatz B2" (6 soru, oynanmamış). Görevler/sorular yoksa ilk uygun adaylarla tamamlanır.
- **Yeni ekran parçası:** quiz önizlemesinde "Letzte Runden" (`GET /api/lehrkraft/quiz/{id}` artık son 5 oturumu `runs` alanında veriyor). Gerçek canlı oturumlar da burada görünür.
- **Süre:** bulutta tüm sıfırlama 2,4 sn, modül verisi < 1 sn.
- **Test kaydı:**
  - *Claude, otomatik:* `api/tests/test_demo_a4.py` (3: modüller bulunuyor; sıfırlamadan sonra API üzerinden sınıf, 4 ödev, durumlar, en zor sorular, KI puanları, öğrenci ayrıntısı, quizler ve geçmiş oturum, Deniz'in ödev listesi, Lena'nın `b2kurs` ile katılması; aynı komut aynı veriyi üretiyor; modül süresi < 10 sn; öğretmen şifresi yoksa atlanıyor). Tüm API testleri (506) + ruff, web lint/tsc/67 test. Bulut dev veritabanında gerçek `python -m app.demo.reset --yes` + Playwright: öğretmenle `/lehrkraft`, sınıf, sonuç sayfaları (Lesen, Schreiben, Hören), quiz listesi, "Letzte Runden"; Deniz'le 360 px `/klassen`. Konsol temiz.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* Docker'da `docker compose exec api python -m app.demo.reset --yes` (önce `.env`'e `DEMO_LEHRKRAFT_PASSWORD=` ekle) ve üç hesapla giriş; `app.demo.warm_cache` ile birlikte çalışma (öğretmen verisi LLM çağırmıyor, önbelleğe ihtiyaç yok); P24-T04'ün genel ekran turu (diğer akışların verisi geldikten sonra).
