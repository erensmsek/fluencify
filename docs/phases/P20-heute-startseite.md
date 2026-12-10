# P20 – Ana Sayfa: "Heute" (Yapılacaklar Listesi)

**Durum:** Bekliyor · **Hedef:** Demodan sonra (P19'dan sonra). Plansız sade sürüm (T02'nin kural tabanlı 3 önerisi) zaman kalırsa demoya.

## Amaç

Giriş yapan öğrencinin ilk gördüğü sayfayı (`/dashboard`, "Übersicht") bir **ana sayfaya** dönüştürmek. Ana sayfa öğrenciye bugün ne yapması gerektiğini kısa bir yapılacaklar listesiyle söyler: "Heute für Sie: 1. LES-3 (12 Min.) – weil Lesen noch unter Ihrem Ziel liegt …". Liste P19'un çalışma planından gelir. İşaretlemek, başlamak ve atlamak tek tıkla yapılır. Ayrıntılı grafikler ve geçmiş `/fortschritt` sayfasında kalır.

## Ön koşullar

- P19 (çalışma planı ve API).
- P18 (seviye testi; yapılmadıysa ana sayfa önce onu önerir).
- P06-T06 (ilerleme paneli). **Koordinasyon:** P06-T06 bugün paneli `/dashboard`'a koyuyor. Bu faz grafikleri `/fortschritt`'e taşımayı ve `/dashboard`'ı ana sayfa yapmayı öneriyor. P06'yı üstlenen kişiyle konuşulmadan uygulanmaz.
- P17 (tasarım dili).

## Kapsam / Kapsam dışı

- **Kapsam:** "Heute" yapılacaklar listesi, haftalık şerit (7 gün, tamamlanan/toplam), sınava kalan gün ve hedef, ilk kullanım durumları (seviye testi yok, plan ayarı yok, bugünkü her şey bitti), kısa "Weiter, wo Sie aufgehört haben" kartı.
- **Kapsam dışı:** plan algoritması (P19), puan/rozet/seri gibi oyunlaştırma (P12), bildirimler (P14), öğretmen görünümü (P13).

## Görevler

- [ ] **P20-T01 – Tasarım.** Ana sayfanın masaüstü ve mobil tasarımı P17 diliyle, Figma'ya ("06 · Ekranlar · Web") eklenir. Durumlar: normal gün, ilk kullanım, her şey bitti, plan yok. Tek ana eylem kuralı: ilk açık öğenin "Starten" butonu Primary, diğerleri Secondary. **Kabul:** Ekip tasarımı onayladı.
- [ ] **P20-T02 – "Heute für Sie" listesi.** `GET /api/plan/today`'den gelen öğeler sıralı liste olarak gösterilir. Her öğede beceri ikonu, görev tipi ve başlık, dakika, gerekçe cümlesi (gerekçe kodu → `de.json`), "Starten" ve "Überspringen" var. Gönderimden sonra öğe otomatik işaretlenir (P19-T04). Plan yoksa yedek: kural tabanlı 3 öneri (seviyeye uygun, en az çalışılan beceri, hiç denenmemiş tip). **Kabul:** Görevi bitirip ana sayfaya dönen öğrenci öğeyi "erledigt" görüyor.
- [ ] **P20-T03 – Hafta ve hedef.** 7 günlük şerit (her gün: tamamlanan/planlanan, bugün vurgulu), sınava kalan gün sayısı, hedef TDN ve "Ziel TDN 4 – Schreiben liegt noch darunter" türünden tek cümlelik durum (P06-T07). **Kabul:** Sabit test verisiyle doğru sayılar.
- [ ] **P20-T04 – İlk kullanım ve boş durumlar.** Seviye testi yapılmadıysa "Einstufungstest machen" kartı (P18-T05). Plan ayarları yoksa "Lernplan erstellen" kartı (P19-T05). Bugünkü öğeler bittiyse "Alles erledigt für heute" mesajı ve isteğe bağlı ek alıştırma önerisi (Marker butonu yalnızca burada, motivasyon anı). **Kabul:** Dört durum da elle ve testle kontrol edildi.
- [ ] **P20-T05 – Sayfa düzeni ve yönlendirme.** `/dashboard` ana sayfa olur, ilerleme grafikleri `/fortschritt`'e taşınır (P06 ile koordinasyon). Menüde "Übersicht" adı gerekirse "Heute" olur (ekip kararı). Girişten sonra yönlendirme ana sayfaya. **Kabul:** Eski bağlantılar bozulmuyor, menü doğru sayfayı işaretliyor.
- [ ] **P20-T06 – Kontrol.** Uçtan uca: kayıt → seviye testi → plan ayarı → ana sayfa → görev → ana sayfada işaretli öğe. Mobil (375 px), klavye, ekran okuyucu etiketleri. **Kabul:** E2E testi yeşil. Ekran görüntüleri Devir notlarında.

## Fazın kabul kriterleri

- Öğrenci giriş yaptığında bugün ne yapacağını ve nedenini tek bakışta görüyor ve tek tıkla başlayabiliyor.
- Liste öğrencinin çalışmasıyla anında güncelleniyor. Plan veya seviye testi yoksa sayfa öğrenciyi bir sonraki adıma yönlendiriyor.

## Devir notları

<!-- En yeni en üstte -->
