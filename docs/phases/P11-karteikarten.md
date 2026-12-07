# P11 – Kelime Kartları (Quizlet Benzeri)

**Durum:** Demodan sonra · **Ön koşul:** P02 (öğretmen paylaşımı için P08)

## Amaç

Kelime öğrenimini aralıklı tekrar (SRS) ve oyun modlarıyla desteklemek. Desteler öğrenme yolundan (P10), TestDaF görevlerinden ve öğretmenlerden gelebilir.

## Kapsam

F-60…F-63.

## Görevler

- [ ] **P11-T01 – Veri modeli.** `decks` (sahip: sistem/öğretmen/öğrenci, görünürlük), `cards` (kelime, artikel, çoğul, tür, anlam açıklaması [Almanca tanım veya görsel], örnek cümle, ses, seviye, etiketler), `card_reviews` (kullanıcı, kart, SRS durumu). Kart içeriği YAML'dan yüklenebilir (`content/decks/`). **Kabul:** Migrasyon ve seed çalışıyor.
- [ ] **P11-T02 – SRS algoritması.** FSRS (veya basit başlangıç için SM-2). Değerlendirme: "Nochmal / Schwer / Gut / Leicht". Günlük tekrar kuyruğu. **Kabul:** Algoritma birim testli. Panelde "Heute fällig: 23 Karten".
- [ ] **P11-T03 – Çalışma modları.**
  - **Lernen:** kartı çevirme.
  - **Schreiben:** anlamı görüp kelimeyi artikeliyle yazma; artikel hatası ayrı gösterilir.
  - **Zuordnen:** süreli eşleştirme oyunu.
  - **Test:** karışık soru tipleri, item motorunu kullanır.

  **Kabul:** Dört mod mobilde ve masaüstünde çalışıyor.
- [ ] **P11-T04 – Ses ve örnek cümleler.** Piper ile kelime ve cümle sesleri (çevrimdışı toplu üretim). Örnek cümleler Tatoeba'dan (CC BY, atıfla), yoksa LLM + LanguageTool ile üretilir. **Kabul:** Hazır destelerdeki kartların hepsinde ses var.
- [ ] **P11-T05 – Otomatik desteler (F-63).** Bir görevin metnindeki önemli kelimelerden (seviyenin üstündeki kelimeler, frekans listesine göre) "Wortschatz aus dieser Aufgabe" destesi önerilir. **Kabul:** Görev sonuç ekranında "Wörter lernen" düğmesi.
- [ ] **P11-T06 – Kendi destesini oluşturma ve paylaşma.** Öğrenci ve öğretmen deste oluşturur, CSV içe aktarır. Öğretmen desteyi sınıfıyla paylaşır veya ödev olarak atar. **Kabul:** Paylaşılan deste sınıftaki öğrencilerde görünüyor.
- [ ] **P11-T07 – Hazır desteler.** A1–B2 tema desteleri (P10 üniteleriyle eşleşik) ve "TestDaF-Wortschatz" (akademik kelimeler, Redemittel). **Kabul:** En az 1.500 kart, `approved`.

## Devir notları

<!-- En yeni en üstte -->
