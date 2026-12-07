# P15 – Tasarım ve UI İyileştirme

**Durum:** Bekliyor (opsiyonel) · **Hedef:** Zaman kalırsa demodan önce (en geç 17.12 12:00 kod dondurmasına kadar), kalmazsa demodan sonra

## Amaç

Çalışan özellikleri değiştirmeden arayüzü daha tutarlı, daha okunaklı ve daha "ürün gibi" hale getirmek. İlk izlenim demoda belirleyici olduğu için, P03–P06'nın olmazsa olmaz görevleri bittikten sonra kalan zaman öncelikle buraya harcanabilir.

## Ön koşullar

En az P06'nın ekranları (panel, sınav kabuğu) mevcut olmalı. Demodan önce yapılacaksa P07-T05'ten (hata temizliği) önce bitmeli. İki faz aynı dosyalara dokunduğu için STATUS.md'de dosya çakışmasına dikkat edilmeli.

## Kapsam / Kapsam dışı

- **Kapsam:** tasarım sistemi (renk, tipografi, boşluk, bileşen varyantları), ana ekranların görsel cilası, boş/yükleniyor/hata durumları, mikro animasyonlar, erişilebilirlik, mobil görünüm, logo ve favicon.
- **Kapsam dışı:** yeni özellik, akış değişikliği, backend değişikliği. Sınav ekranı **sade kalır**: gerçek TestDaF arayüzüne benzerlik süslemeden önemlidir.

## Görevler

- [ ] **P15-T01 – Tasarım sistemi.** Renk paleti (beceri renkleri: Lesen/Hören/Schreiben/Sprechen; TDN bant renkleri; yeterli kontrast), tipografi ölçeği (uzun Almanca metinler için okunaklı satır uzunluğu ve satır aralığı), boşluk ve köşe yuvarlaklığı kuralları, shadcn bileşen varyantları. Hepsi Tailwind tema değişkenleri olarak tanımlanır. Kısa bir `docs/tasarim-sistemi.md` dosyası yazılır. **Kabul:** Bütün sayfalar aynı değişkenleri kullanıyor; kodda gömülü renk yok.
- [ ] **P15-T02 – Ana ekranların cilası.** Panel, görev kataloğu, görev çözme ekranı, sonuç ekranı ve giriş/kayıt ekranı: hiyerarşi, hizalama, ikonlar, kart düzenleri. İsteğe bağlı olarak Figma veya örnek ekranlardan (Mobbin vb.) ilham alınır. **Kabul:** Önce/sonra ekran görüntüleri Devir notlarında.
- [ ] **P15-T03 – Geri bildirim ekranlarının görselleştirilmesi.** Yazma ve konuşma geri bildiriminde hata işaretlerinin renk ve etkileşimi, kriter puanları için küçük çubuklar veya radar grafik, TDN bandı göstergesi. **Kabul:** Bir kullanıcı testinde geri bildirimin "ilk bakışta anlaşıldığı" gözlemi (2–3 kişi).
- [ ] **P15-T04 – Durum ekranları ve mikro etkileşimler.** Tutarlı boş durum, yükleniyor (iskelet), hata ve başarı bileşenleri. Geri bildirim beklerken anlamlı ilerleme metinleri. Sade geçiş animasyonları (`prefers-reduced-motion` dikkate alınır). **Kabul:** Bütün asenkron ekranlar bu bileşenleri kullanıyor.
- [ ] **P15-T05 – Erişilebilirlik ve mobil.** Klavye gezinmesi, odak halkaları, ekran okuyucu etiketleri, renk körlüğü için yalnız renge dayanmayan işaretler, 360 px'te bütün akışların kontrolü. **Kabul:** Lighthouse Accessibility ≥ 90 (ana sayfalar), mobil kontrol listesi Devir notlarında.
- [ ] **P15-T06 – Marka.** Logo (basit, SVG), favicon, giriş sayfası için kısa bir tanıtım bölümü (Almanca), sunum slaytlarıyla uyumlu görsel dil. **Kabul:** Logo ve favicon uygulamada ve slaytlarda kullanılıyor.

## Fazın kabul kriterleri

- Arayüz tutarlı bir tasarım sistemine dayanır. Ana ekranlar cilalanmıştır ve hiçbir işlev bozulmamıştır (P07-T03 e2e testleri yeşil).

## Devir notları

<!-- En yeni en üstte -->
