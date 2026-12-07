# P09 – TestDaF'ın Tamamı

**Durum:** Demodan sonra · **Ön koşul:** P07

## Amaç

23 görev tipinin hepsini, video görevlerini ve dört bölümlük tam deneme sınavlarını eklemek. Böylece platform, TestDaF hazırlığı için tek başına yeterli hale gelir.

## Kapsam

F-24, F-30, F-31, F-44. LLM ile kısa cevap hakemliği. Puan tahmininin kalibrasyonu.

## Görevler

- [ ] **P09-T01 – Video stimulus hattı.** `tools/video_generate.py`: kişi görselleri veya slaytlar + TTS sesi → ffmpeg ile MP4 (altyazısız). Sınav modunda `VideoPlayer` tek oynatma kuralını uygular (`AudioPlayer` mantığıyla). **Kabul:** HOE-4 ve HOE-5 örnek videoları üretilip oynatılıyor.
- [ ] **P09-T02 – HOE-2, HOE-3, HOE-5 ve videolu HOE-4.** HOE-3'te özet, ses bittikten sonra açılır. **Kabul:** Her tip için 2 görev, alıştırma ve sınav modunda çalışıyor.
- [ ] **P09-T03 – SPR-4…SPR-7.** Grafik ve yorum girdisi (SPR-4), slayt (SPR-5), uzun seminer konuşması sesi (SPR-6), duyuru (SPR-7). Her biri için rubrik. **Kabul:** Her tip için 2 görev ve geri bildirim.
- [ ] **P09-T04 – Kısa cevaplar için LLM hakemi.** Kural tabanlı eşleşme belirsizse (`needs_review`) LLM'e "beklenen cevap / öğrenci cevabı / bağlam" verilip doğru veya yanlış kararı alınır. Kararlar önbelleğe alınır ve sonraki benzer cevaplarda kullanılır. **Kabul:** 50 örneklik test setinde insan kararlarıyla ≥ %90 uyum.
- [ ] **P09-T05 – Tam deneme sınavları.** En az 2 tam set (`full_exam`): Lesen → Hören → Schreiben → Sprechen, bölümler arası molalar. Sonuçta 4 bölümün 0–20 tahmini, TDN'si ve toplam 0–80 puan. Yazma ve konuşma sonuçları worker bitirdikçe gelir. **Kabul:** Tam deneme uçtan uca tamamlanıyor, sonuç sayfası 4 bölümü gösteriyor.
- [ ] **P09-T06 – Hören simülasyonu.** 7 görevli Hören bölüm simülasyonu. **Kabul:** Resmi süreler ve tek dinleme kuralıyla çalışıyor.
- [ ] **P09-T07 – Klavye eğitimi (F-31).** Almanca karakterler (ä ö ü ß, Shift kombinasyonları, işletim sistemine göre ipuçları) ve akademik metinlerle hızlı yazma pratiği, kelime/dk ölçümü. **Kabul:** Alıştırma modülü çalışıyor, kelime/dk geçmişi panelde.
- [ ] **P09-T08 – Puan tahmini kalibrasyonu.** Gerçek TestDaF sonucu olan ekip üyeleri ve gönüllü kullanıcılardan (izinleriyle) tahmin ile gerçek sonuç karşılaştırılır. Gerekirse `linear_v1` yerine `calibrated_v2` eşlemesi yazılır. **Kabul:** Karşılaştırma tablosu ve karar STATUS.md'de.
- [ ] **P09-T09 – İçerik genişletme.** Her görev tipi için en az 5 alıştırma görevi (toplam ≥ 115). **Kabul:** `validate_content` raporu, `approved` sayısı.

## Devir notları

<!-- En yeni en üstte -->
