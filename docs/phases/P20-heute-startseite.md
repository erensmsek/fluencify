# P20 – Ana Sayfa: "Heute" (Yapılacaklar Listesi)

**Durum:** Bekliyor · **Hedef:** Demodan sonra (P19'dan sonra). Plansız sade sürüm (T02'nin kural tabanlı 3 önerisi) zaman kalırsa demoya.

## Amaç

Giriş yapan öğrencinin ilk gördüğü sayfayı (`/dashboard`, "Übersicht") bir **ana sayfaya** dönüştürmek. Ana sayfa öğrenciye bugün ne yapması gerektiğini kısa bir yapılacaklar listesiyle söyler: "Heute für Sie: 1. LES-3 (12 Min.) – weil Lesen noch unter Ihrem Ziel liegt …". Liste P19'un çalışma planından gelir. İşaretlemek, başlamak ve atlamak tek tıkla yapılır. Ayrıntılı grafikler ve geçmiş `/fortschritt` sayfasında kalır.

## Ön koşullar

- P19 (çalışma planı ve API).
- P18 (seviye testi; yapılmadıysa ana sayfa önce onu önerir).
- P06-T06 (ilerleme paneli). Karar (2026-12-10): ilerleme grafikleri P06'da baştan `/fortschritt`'e konuyor; `/dashboard` sade kalıyor. Bu faz `/dashboard`'ı ana sayfaya çevirir, grafik taşıma gerekmez.
- P17 (tasarım dili).

## Kapsam / Kapsam dışı

- **Kapsam:** "Heute" yapılacaklar listesi, haftalık şerit (7 gün, tamamlanan/toplam), sınava kalan gün ve hedef, ilk kullanım durumları (seviye testi yok, plan ayarı yok, bugünkü her şey bitti), kısa "Weiter, wo Sie aufgehört haben" kartı.
- **Kapsam dışı:** plan algoritması (P19), puan/rozet/seri gibi oyunlaştırma (P12), bildirimler (P14), öğretmen görünümü (P13).

## Görevler

- [ ] **P20-T01 – Tasarım.** Ana sayfanın masaüstü ve mobil tasarımı P17 diliyle, Figma'ya ("06 · Ekranlar · Web") eklenir. Durumlar: normal gün, ilk kullanım, her şey bitti, plan yok. Tek ana eylem kuralı: ilk açık öğenin "Starten" butonu Primary, diğerleri Secondary. **Kabul:** Ekip tasarımı onayladı.
- [~] **P20-T02 – "Heute für Sie" listesi.** *(Demo vitrini bitti, 13.12: P19 olmadan basit kurallarla, aşağıdaki Devir notları.)* `GET /api/plan/today`'den gelen öğeler sıralı liste olarak gösterilir. Her öğede beceri ikonu, görev tipi ve başlık, dakika, gerekçe cümlesi (gerekçe kodu → `de.json`), "Starten" ve "Überspringen" var. Gönderimden sonra öğe otomatik işaretlenir (P19-T04). Plan yoksa yedek: kural tabanlı 3 öneri (seviyeye uygun, en az çalışılan beceri, hiç denenmemiş tip). **Kabul:** Görevi bitirip ana sayfaya dönen öğrenci öğeyi "erledigt" görüyor.
- [ ] **P20-T03 – Hafta ve hedef.** 7 günlük şerit (her gün: tamamlanan/planlanan, bugün vurgulu), sınava kalan gün sayısı, hedef TDN ve "Ziel TDN 4 – Schreiben liegt noch darunter" türünden tek cümlelik durum (P06-T07). **Kabul:** Sabit test verisiyle doğru sayılar.
- [ ] **P20-T04 – İlk kullanım ve boş durumlar.** Seviye testi yapılmadıysa "Einstufungstest machen" kartı (P18-T05). Plan ayarları yoksa "Lernplan erstellen" kartı (P19-T05). Bugünkü öğeler bittiyse "Alles erledigt für heute" mesajı ve isteğe bağlı ek alıştırma önerisi (Marker butonu yalnızca burada, motivasyon anı). **Kabul:** Dört durum da elle ve testle kontrol edildi.
- [ ] **P20-T05 – Sayfa düzeni ve yönlendirme.** `/dashboard` ana sayfa olur (grafikler P06'dan beri `/fortschritt`'te). Menüde "Übersicht" adı gerekirse "Heute" olur (ekip kararı). Girişten sonra yönlendirme ana sayfaya. **Kabul:** Eski bağlantılar bozulmuyor, menü doğru sayfayı işaretliyor.
- [ ] **P20-T06 – Kontrol.** Uçtan uca: kayıt → seviye testi → plan ayarı → ana sayfa → görev → ana sayfada işaretli öğe. Mobil (375 px), klavye, ekran okuyucu etiketleri. **Kabul:** E2E testi yeşil. Ekran görüntüleri Devir notlarında.

## Fazın kabul kriterleri

- Öğrenci giriş yaptığında bugün ne yapacağını ve nedenini tek bakışta görüyor ve tek tıkla başlayabiliyor.
- Liste öğrencinin çalışmasıyla anında güncelleniyor. Plan veya seviye testi yoksa sayfa öğrenciyi bir sonraki adıma yönlendiriyor.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-13 · mert (Claude) · Vitrin: "Heute für Sie" (dal `mert`)

- `/dashboard`'ın en üstünde `HeuteListe` (`web/src/components/heute/`; `dashboard-view.tsx`'e tek satır). Plan API'si (P19) yok; kurallar `heute-core.ts`'te, en fazla 3 öğe:
  1. **Karteikarten:** önerilen destede fällig kart varsa "wiederholen"; yoksa bugün tekrar yapıldıysa "erledigt" (sona); yoksa "Neue Wörter lernen" (10 kart).
  2. **Alıştırma:** ilerleme özetindeki en zayıf görev tipi (`/ueben?fertigkeit=…&typ=…`); hiç veri yoksa ilk Lesen görevi; yoksa hiç denenmemiş beceri.
  3. **Simülasyon:** sınav tarihi varsa ve son 7 günde simülasyon yoksa.
- Tek ana eylem: ilk açık öğenin "Starten"i Primary, diğerleri Secondary. Kart serisi varsa başlıkta "N Tage in Folge".
- Metinler `de.json` › `heute`. Test: `heute-core.test.ts`.
- Sprint dışı kalanlar: T01 Figma, T03 haftalık şerit, T04 seviye testi/plan kartları (P18/P19'a bağlı), "Überspringen", otomatik işaretleme (P19-T04).
- **Son kontrol (16.12, main `a111212` üzerinde):** Yeni hesapla `/dashboard`'da "Heute für Sie" 2 öğe gösteriyor ("Neue Wörter lernen: Essen und Einkaufen" → `/karteikarten/a1-essen-einkaufen/wiederholen`, "Erste Leseaufgabe machen" → `/ueben?fertigkeit=lesen`); bağlantılar doğru sayfayı açıyor, `heute-core.test.ts` yeşil. Bilinen sınır: seviye testi sonucu henüz listeye yansımıyor (T04, P18/P19'a bağlı, sprint dışı).
