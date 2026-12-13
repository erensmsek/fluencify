# P24 – Demo hesaplarına sahte veri

> 2026-12-13'te eklendi (Eren Şimşek). P15 UI cilasından sonra, 17.12 12:00 kod dondurmadan önce. Sorumlu: yigithan (akış A4, bkz. [P23](P23-demo-sprinti.md)).

## Amaç

Demoda her ekran dolu ve gerçekçi görünsün. P07-T02 yalnızca alıştırma geçmişi kuruyor; P23'te eklenen modüllerin (öğretmen, quiz, kartlar, seviye testi, anlatımlar, kâğıt sınav, Heute) ekranları demo hesaplarında boş açılmamalı.

## Ön koşullar

- P07-T02 (`app.demo.reset`), P23 akışlarının `main`'de olması.

## Görevler

- [ ] **P24-T01 – Demo hikâyesi.** Hesaplar ve her ekranda ne görüneceği: öğrenci "Lena" (`demo.lernende`, boş: seviye testi teklifi ve ilk adımlar), öğrenci "Deniz" (`demo.fortgeschritten`, dolu), öğretmen "Frau Weber" (`demo.lehrkraft`, şifre `.env`'de `DEMO_LEHRKRAFT_PASSWORD`): "TestDaF-Kurs B2" sınıfı, 8 kurgusal öğrenci. Bütün adlar kurgusal, e-postalar `example.de`.
- [ ] **P24-T02 – Modül başına veri üreticileri.** Her akış kendi modülünde `api/app/<modül>/demo_data.py` → `seed_demo(db, users)` yazar: sınıf, ödev, sonuçlar (P08); geçmiş bir quiz oturumu ve sıralaması (P12); kart tekrarları ve seri (P11); seviye testi sonucu (P18); okunmuş anlatımlar ve mini kontroller (P22); kâğıt LV sonucu (P16). Sahte yazma/konuşma gönderimleri kayıtlı geri bildirimle gelir (LLM çağrılmaz), arayüzde yine "KI-Einschätzung".
- [ ] **P24-T03 – Sıfırlamaya bağlama.** `app.demo.reset` bütün `seed_demo` fonksiyonlarını çağırır. Aynı veri (sabit tohum), tekrar çalıştırılabilir, ≤ 10 sn.
- [ ] **P24-T04 – Kontrol.** `app.demo.warm_cache`, E2E testleri, her demo hesabıyla bütün sayfalar gözden geçirilir: istenmeyen boş ekran yok.

## Fazın kabul kriterleri

- `docker compose exec api python -m app.demo.reset --yes` tek komutla üç demo hesabını dolu kurar; demo senaryosundaki her ekran veriyle açılır.

## Devir notları

<!-- En yeni en üstte -->
