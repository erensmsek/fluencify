# P08 – Öğretmen Modülü (Temel)

**Durum:** Bekliyor (opsiyonel) · **Hedef:** Demo, yalnızca [06 §5](../06-demo-plani.md#5-karar-noktası-p08-1512-sabahı) karar noktası olumluysa; değilse demodan sonra

## Amaç

Okul işbirliğinin temelini atmak. Öğretmen sınıf oluşturur, öğrenciler katılım koduyla katılır, öğretmen mevcut görevleri veya simülasyonları ödev olarak atar ve sonuçları tek ekranda görür.

## Ön koşullar

P02 (görevler ve denemeler). Öğrenci ekranları için P03 ve P04'ün çalışır olması.

## Kapsam / Kapsam dışı

- **Kapsam:** F-70, F-71, F-72. Rol: `lehrkraft`.
- **Kapsam dışı:** kendi görevini ve kendi sınavını oluşturma (P13-T01, P13-T08), sunum modu, KI puanını düzeltme, not defteri dışa aktarma (P13). Okul ve kurum yönetimi (P14).

## Görevler

- [ ] **P08-T01 – Lehrkraft rolü ve kayıt**
  - **Ne:** Öğretmen hesabı oluşturma. Demo ve pilot için admin script'i veya davet kodu kullanılır (`tools/create_teacher.py`). Herkes kendini öğretmen olarak kaydedemez. Öğretmen menüsü: "Meine Klassen".
  - **Kabul:** Öğretmen hesabı ayrı bir menü görür. Öğrenci öğretmen uç noktalarına erişince 403 alır.

- [ ] **P08-T02 – Sınıflar ve katılım**
  - **Ne:** `classes`, `class_members` tabloları. Öğretmen: sınıf oluştur, adlandır, 6 karakterlik katılım kodu üret ve yenile, üyeleri listele ve çıkar. Öğrenci: "Klasse beitreten" → kod gir.
  - **Kabul:** Testler: geçersiz kod, aynı sınıfa ikinci katılım, başka öğretmenin sınıfına erişim (403).

- [ ] **P08-T03 – Ödev atama (backend)**
  - **Ne:** `assignments` tablosu (sınıf, başlık, hedef: `task_id` veya `exam_set_id`, mod: practice/exam, başlangıç, son tarih). Ödev üzerinden yapılan denemeler `attempts.assignment_id` alanıyla bağlanır. Uç noktalar: oluştur, listele (öğretmen ve öğrenci görünümleri), sil.
  - **Kabul:** Öğrenci yalnızca kendi sınıflarının ödevlerini görüyor. Son tarih geçince yeni deneme "verspätet" (gecikmiş) işaretleniyor.

- [ ] **P08-T04 – Ödev arayüzü**
  - **Ne:**
    - Öğretmen: katalogdan görev veya sınav seti seçip "Als Hausaufgabe zuweisen" ile tarih belirler.
    - Öğrenci: panelde "Meine Hausaufgaben" kartı (açık, tamamlanan, gecikmiş). Tıklayınca görev doğru modda açılır.
  - **Kabul:** Atama → öğrenci panelinde görünme → çözme → durum "erledigt" akışı uçtan uca çalışıyor.

- [ ] **P08-T05 – Sonuç tablosu**
  - **Ne:** Ödev başına tablo: öğrenci, durum, puan veya KI puanı, teslim tarihi. Bir satıra tıklayınca öğrencinin cevapları ve KI geri bildirimi (salt okunur) görünür. Sınıf ortalaması ve en zor item'lar gösterilir.
  - **Kabul:** 3 öğrencili demo sınıfıyla doğru tablo. Başka sınıfın verisine erişim yok.

- [ ] **P08-T06 – Demo verisi**
  - **Ne:** `demo_reset` aracına öğretmen hesabı, 1 sınıf, 3 öğrenci ve 2 ödev (biri tamamlanmış) eklenir.
  - **Kabul:** Demo senaryosuna 1 dakikalık "Lehrkraft-Sicht" adımı eklenebilir.

## Fazın kabul kriterleri

- Öğretmen sınıf kurar, ödev atar ve sonuçları görür. Öğrenci ödevi panelinden çözer.

## Devir notları

<!-- En yeni en üstte -->
