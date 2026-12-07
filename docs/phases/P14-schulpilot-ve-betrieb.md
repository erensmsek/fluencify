# P14 – Okul Pilotu ve İşletme

**Durum:** Demodan sonra · **Ön koşul:** P09–P13 (en az P08 ve P09)

## Amaç

Platformu gerçek bir okulda, gerçek öğretmen ve öğrencilerle güvenli, yasal ve sürdürülebilir şekilde kullanılabilir hale getirmek.

## Kapsam

F-05, F-90, F-92, F-93. Yayın, güvenlik, KVKK, yönetim, izleme, pilot.

## Görevler

- [ ] **P14-T01 – KVKK değerlendirmesi ve uyum.**
  - Aydınlatma metni ve açık rıza (özellikle ses kaydı ve yapay zekâ işlemesi için).
  - 18 yaş altı öğrenciler için veli ve okul onayı süreci.
  - Ücretsiz katman sağlayıcılarına veri aktarımının değerlendirilmesi (gerekirse kendi barındırdığımız açık modele geçiş planı).
  - Veri saklama süreleri.

  **Kabul:** Okulun onayladığı yazılı dokümanlar ve arayüzde rıza akışı.
- [ ] **P14-T02 – Hesap ve veri silme (F-05).** Şifre onayıyla hesabı ve tüm verileri tek işlemde (transaction) silme. Verileri JSON olarak dışa aktarma. **Kabul:** Silinen kullanıcının hiçbir kaydı kalmıyor (test).
- [ ] **P14-T03 – Admin paneli (F-90).** Kullanıcı ve rol yönetimi, öğretmen davetleri, içerik inceleme kuyruğu (`draft → approved`, öğretmenlerin "herkes" görünürlüklü görevleri), "Feedback melden" bildirimleri, sağlayıcı kullanım istatistikleri. **Kabul:** Admin rolü dışında erişilemiyor.
- [ ] **P14-T04 – Yayın.** Sunucu veya okulun altyapısı, Docker Compose, Caddy/nginx ile HTTPS, ortam ayrımı (staging/production), CI'dan otomatik imaj derleme, migrasyonların güvenli uygulanması. **Kabul:** Staging'e tek komutla yayın. Production yalnızca etiketli sürümle.
- [ ] **P14-T05 – Güvenlik.** OWASP ZAP temel taraması, rate limiting (giriş ve KI uç noktaları), yükleme güvenliği (tür, boyut, tarama), bağımlılık taraması (Dependabot), gizli anahtar yönetimi. **Kabul:** Kritik bulgu yok, rapor `docs/final/` altında.
- [ ] **P14-T06 – İzleme, log ve yedekleme (F-93).** Hata takibi (açık kaynak, ör. GlitchTip), metrikler (istek süresi, kuyruk uzunluğu, sağlayıcı hata oranı), günlük veritabanı yedeği ve geri yükleme provası. **Kabul:** Geri yükleme provası başarılı, uyarılar tanımlı.
- [ ] **P14-T07 – Performans ve ölçek.** Bir sınıf (30 öğrenci) aynı anda yazma gönderdiğinde kuyruk ve sağlayıcı limitleri yönetilir: öğrenci başına günlük KI kotası, kuyruk tahmini bekleme süresi gösterimi. Ücretsiz kotalar yetmezse kendi barındırılan açık model seçeneği değerlendirilir (okul veya üniversite GPU'su). **Kabul:** 30 eşzamanlı gönderimle yük testi raporu.
- [ ] **P14-T08 – Pilot.** Bir sınıfla 4 haftalık pilot: başlangıç ve bitişte seviye ölçümü, haftalık kullanım verileri, öğretmen ve öğrenci anketleri (SUS kullanılabilirlik ölçeği dahil), bulguların değerlendirilmesi ve yol haritası güncellemesi. **Kabul:** Pilot raporu ve STATUS.md'de yeni kararlar.

## Devir notları

<!-- En yeni en üstte -->
