# P13 – Öğretmen Modülü (Genişletilmiş)

**Durum:** Demodan sonra · **Ön koşul:** P08

## Amaç

Öğretmenlerin platformu derste ve ders dışında asıl araç olarak kullanabilmesini sağlamak: kendi materyalini oluşturma, tahtaya yansıtma, yapay zekâ değerlendirmesini denetleme ve not takibi.

## Kapsam

F-73…F-76.

## Görevler

- [ ] **P13-T01 – Görev editörü (F-74).** Ortak şemaya göre form tabanlı editör: görev tipi seçilir, form o tipin alanlarını (stimulus, item'lar, seçenekler, cevaplar, süre) gösterir. Canlı önizleme, kaydetmeden önce `validate_content` kurallarıyla doğrulama. Görünürlük: yalnızca ben / sınıflarım / herkes (admin onayıyla). **Kabul:** Bir öğretmen 10 dakikada bir LES-3 benzeri görev oluşturup sınıfına atayabiliyor.
- [ ] **P13-T02 – KI destekli taslak.** Öğretmen konu, seviye ve görev tipini seçer, isterse kendi metnini yapıştırır. LLM editöre taslak doldurur. Taslak otomatik kontrollerden (LanguageTool, çözüm testi) geçer, öğretmen düzenler. **Kabul:** Taslak şemaya uygun ve uyarılar editörde görünüyor.
- [ ] **P13-T03 – Medya yükleme.** Öğretmen kendi ses, görsel ve PDF'ini yükler (boyut ve tür sınırları, virüs taraması P14'te). İsterse metni Piper ile seslendirir. **Kabul:** Yüklenen medya görevde kullanılabiliyor.
- [ ] **P13-T04 – Sunum modu (F-75).** Herhangi bir görev veya ders "Präsentieren" ile tam ekranda açılır: büyük yazı, adım adım gösterim (önce metin, sonra sorular), ses kontrolü, çözümü sonradan açma, kalem ve işaretleme aracı (opsiyonel), canlı quize tek tıkla dönüştürme. **Kabul:** Projeksiyonda okunaklı, klavye kısayollarıyla yönetiliyor.
- [ ] **P13-T05 – KI puanını onaylama ve düzeltme (F-73).** Öğretmen bir yazma veya konuşma gönderiminde KI puanını onaylar veya değiştirir, yorum ekler. Öğrenci düzeltilmiş puanı ve öğretmen yorumunu görür. Düzeltmeler (`feedback_overrides`) KI kalibrasyonu için anonim veri setine eklenebilir. **Kabul:** Düzeltme akışı ve öğrenci görünümü çalışıyor.
- [ ] **P13-T06 – Not defteri ve dışa aktarma (F-76).** Sınıf × ödev matrisi, beceri bazında ortalamalar, gelişim grafiği, CSV/XLSX dışa aktarma. **Kabul:** Dışa aktarılan dosya Excel'de doğru açılıyor.
- [ ] **P13-T07 – Sınıf içi analiz.** Sınıfın en zayıf görev tipleri ve hata kategorileri, buna göre önerilen ödevler. **Kabul:** Öneriler sınıf verisine göre değişiyor.

## Devir notları

<!-- En yeni en üstte -->
