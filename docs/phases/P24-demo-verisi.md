# P24 – Demo hesaplarına sahte veri

> 2026-12-13'te eklendi (Eren Şimşek). P15 UI cilasından sonra, 17.12 12:00 kod dondurmadan önce. Sorumlu: yigithan (akış A4, bkz. [P23](P23-demo-sprinti.md)).

## Amaç

Demoda her ekran dolu ve gerçekçi görünsün. P07-T02 yalnızca alıştırma geçmişi kuruyor; P23'te eklenen modüllerin (öğretmen, quiz, kartlar, seviye testi, anlatımlar, kâğıt sınav, Heute) ekranları demo hesaplarında boş açılmamalı.

## Ön koşullar

- P07-T02 (`app.demo.reset`), P23 akışlarının `main`'de olması.

## Görevler

- [~] **P24-T01 – Demo hikâyesi.** *(A4 kısmı yazıldı: öğretmen, sınıf, ödevler, quiz — aşağıda; diğer modüllerin ekranları kendi akışlarında.)* Hesaplar ve her ekranda ne görüneceği: öğrenci "Lena" (`demo.lernende`, boş: seviye testi teklifi ve ilk adımlar), öğrenci "Deniz" (`demo.fortgeschritten`, dolu), öğretmen "Frau Weber" (`demo.lehrkraft`, şifre `.env`'de `DEMO_LEHRKRAFT_PASSWORD`): "TestDaF-Kurs B2" sınıfı, 8 kurgusal öğrenci. Bütün adlar kurgusal, e-postalar `example.de`.
- [~] **P24-T02 – Modül başına veri üreticileri.** *(P08 ve P12 bitti; P11, P18, P22, P16, P20 kendi akışlarında.)* Her akış kendi modülünde `api/app/<modül>/demo_data.py` → `seed_demo(db, users)` yazar: sınıf, ödev, sonuçlar (P08); geçmiş bir quiz oturumu ve sıralaması (P12); kart tekrarları ve seri (P11); seviye testi sonucu (P18); okunmuş anlatımlar ve mini kontroller (P22); kâğıt LV sonucu (P16). Sahte yazma/konuşma gönderimleri kayıtlı geri bildirimle gelir (LLM çağrılmaz), arayüzde yine "KI-Einschätzung".
- [x] **P24-T03 – Sıfırlamaya bağlama.** `app.demo.reset` bütün `seed_demo` fonksiyonlarını çağırır. Aynı veri (sabit tohum), tekrar çalıştırılabilir, ≤ 10 sn.
- [ ] **P24-T04 – Kontrol.** `app.demo.warm_cache`, E2E testleri, her demo hesabıyla bütün sayfalar gözden geçirilir: istenmeyen boş ekran yok.

## Fazın kabul kriterleri

- `docker compose exec api python -m app.demo.reset --yes` tek komutla üç demo hesabını dolu kurar; demo senaryosundaki her ekran veriyle açılır.

## Devir notları

<!-- En yeni en üstte -->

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
