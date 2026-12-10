# P06 – Sınav Simülasyonu ve İlerleme Paneli

**Durum:** Bekliyor · **Hedef:** Demo · **Önerilen pencere:** 15–16.12

## Amaç

Dijital TestDaF'ın sınav koşullarını (sabit sıra, görev başına süre, geri dönememe, otomatik geçiş, tek dinleme) uygulayan bir **sınav motoru** kurmak. Bununla tam bir Lesen simülasyonu sunmak. Sonuçta tahmini 0–20 puanı ve TDN'yi, panelde de öğrencinin gelişimini göstermek.

> Kâğıt tabanlı TestDaF'ın sınav modu (bölüm süresi, serbest gezinme, cevap kâğıdına aktarma) P16-T04'te bu motorun üzerine eklenir. Motor tasarlanırken `ExamSet.rules.timing_scope` alanı göz önünde tutulmalı.

## Ön koşullar

P03 (Lesen görevleri ve içerik, ses oynatıcının exam modu), P04 (yazma ekranının sınav modu, opsiyonel), P02-T05.

## Kapsam / Kapsam dışı

- **Kapsam:** F-04, F-40…F-43. Sınav motoru (bölüm bağımsız), Lesen simülasyonu, sonuç ekranı, ilerleme paneli, profil (hedef TDN).
- **Kapsam dışı:** 4 bölümlük tam deneme (P09), kişisel çalışma planı (P10), Einstreuaufgaben (deneme görevleri) taklidi.

## Görevler

- [ ] **P06-T01 – Sınav oturumu (backend)**
  - **Ne:** `exam_sessions` tablosu. `exams/` modülü:
    - `POST /api/exam-sessions` (exam_set_id).
    - `GET .../current`: geçerli görev, `current_deadline`, sıra numarası.
    - `POST .../answer`: geçerli görevin cevaplarını ara kaydeder.
    - `POST .../next`: görevi kapatır, puanlar, ilerler.
    - `GET .../result`.

    Kurallar sunucu tarafında uygulanır: geri gitmek yok, süresi geçen görev (5 sn tolerans) otomatik kapanır ve ilerler, oturum yarıda kalırsa kaldığı görevden devam eder. Görev süresi `timing.work_seconds` (Hören'de preview + ses süresi + review) alanından hesaplanır.
  - **Kabul:** Testler: önceki göreve cevap gönderme → 409; süre aşımı → otomatik ilerleme; yarıda bırakılan oturum geri gelince aynı görev ve kalan süre doğru.

- [ ] **P06-T02 – Sınav kabuğu (frontend `ExamShell`)**
  - **Ne:** `/pruefung/[sessionId]`: tam ekran sade düzen (menü gizli), üstte bölüm adı, görev sırası (ör. "Aufgabe 3 von 7") ve kalan süre (son 60 sn'de vurgulu). "Weiter" düğmesi onay ister ("Sie können nicht zurückkehren."). Süre bitince otomatik geçiş. Görev bileşenleri P02/P03'teki düzenleri `mode="exam"` ile kullanır (çözüm yok, strateji paneli yok). Sayfadan ayrılırken uyarı verilir.
  - **Kabul:** Lesen setiyle uçtan uca çalışıyor. Sayfa yenilenince kaldığı görevden ve doğru sürede devam ediyor.

- [ ] **P06-T03 – Lesen simülasyonu**
  - **Ne:** `lesen-sim-01` setinin (P03-T07) motorla çalıştırılması. Başlangıç ekranı: bölüm tanıtımı, süre (~53 dk), kurallar, "Simulation starten". Demo için yönetici ayarı: `?speed=10` (yalnızca `DEMO_MODE` veya geliştirme ortamında süreleri 10 kat hızlandırır).
  - **Kabul:** 7 görev sırayla ve resmi sürelerle (4/5/15/6/9/7/7 dk) çözülüyor. Hızlandırma bayrağı üretimde kapalı.

- [ ] **P06-T04 – Tahmini puan ve sonuç ekranı**
  - **Ne:** `exams/score_estimate.py`: `linear_v1` ([02 §9](../02-icerik-modeli-ve-mufredat.md#9-tahmini-puan-020-ve-tdn)), Schreiben ve Sprechen dönüşümleri, TDN bantları. Sonuç ekranında şunlar gösterilir:
    - Ham puan (x/34)
    - Tahmini skala puanı (0–20) ve TDN bandı (renkli)
    - Görev tipi bazında doğru oranı (en zayıf 2 görev tipi vurgulanır)
    - "Schätzung – kein offizielles TestDaF-Ergebnis" notu
    - Çözümleri inceleme (alıştırma modundaki gibi açıklamalarla)
    - Önerilen sonraki alıştırmalar
  - **Kabul:** Bant sınırları birim testli (4/5, 9/10, 15/16 geçişleri). Sonuç ekranından zayıf görev tipinin alıştırmasına tek tıkla gidiliyor.

- [ ] **P06-T05 – İlerleme API'si**
  - **Ne:** `GET /api/progress/summary`:
    - Beceri başına son 30 gündeki ortalama doğru oranı veya KI puanı
    - Zaman serisi
    - Görev tipi bazında başarı (en zayıf 3)
    - Schreiben/Sprechen'deki en sık 3 hata kategorisi
    - Simülasyon geçmişi (tarih, skala puanı, TDN)
    - Toplam çalışma süresi
  - **Kabul:** Sabit test verisiyle doğru toplamlar. Yeni kullanıcıda boş ama geçerli yanıt.

- [ ] **P06-T06 – İlerleme paneli (`/fortschritt`)**
  - **Karar (2026-12-10, Eren):** Grafikler ve ilerleme paneli `/fortschritt` sayfasına konur. `/dashboard` (Übersicht) sade kalır: karşılama, "Weiter, wo Sie aufgehört haben", hızlı bağlantılar ve en fazla 4 beceri özeti (her biri `/fortschritt`'e bağlantı). P20 daha sonra `/dashboard`'ı "Heute" ana sayfasına çevirir; böylece grafikleri tekrar taşımak gerekmez.
  - **Ne:**
    - Beceri kartları (Lesen/Hören/Schreiben/Sprechen: son tahmini 0–20 veya ortalama, eğilim oku).
    - Zaman çizgisi grafiği (Recharts).
    - "Deine Schwerpunkte": en zayıf görev tipleri + doğrudan alıştırma linki.
    - Sık hata kategorileri.
    - Simülasyon geçmişi.
    - Boş durum: "Starten Sie mit einer Lesen-Übung" + kısa tur.
  - **Kabul:** 10+ denemesi olan demo hesabıyla `/fortschritt`'te anlamlı bir panel. Boş hesapta yönlendirici boş durum. `/dashboard`'daki beceri özetleri `/fortschritt`'e götürüyor.

- [ ] **P06-T07 – Profil ve hedef**
  - **Ne:** `/profil`: görünen ad, hedef TDN (3/4/5, bölüm bazında opsiyonel), sınav tarihi, öz değerlendirme seviyesi. Panelde hedefe göre durum ("Ziel TDN 4 – Schreiben liegt noch darunter") ve sınava kalan gün sayısı.
  - **Kabul:** Profil kaydedilir ve panel hedefe göre mesaj gösterir.

## Fazın kabul kriterleri

- Lesen simülasyonu gerçek sınav kurallarıyla, sunucu tarafında zorlanan sürelerle çalışır. Sonunda tahmini puan ve TDN gösterilir.
- Panel, öğrencinin hangi beceri ve görev tipinde çalışması gerektiğini gösterir.

## Devir notları

<!-- En yeni en üstte -->
