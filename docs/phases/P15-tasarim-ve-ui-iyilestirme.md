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

### 2026-12-16 · eren · P15-T02 cila (panel, katalog, simülasyon sonucu)

- **Üst menü:** 9 öğe 1024 px'e sığmıyordu, logo „Üben"in üstüne biniyordu (her sayfada). Logo `shrink-0`, bağlantılar `xl:px-2.5`, tam menü artık `xl`'den (≥ 1280 px), başlık şeridi orada `max-w-6xl`; altında hamburger menü. 1280 ve 1100 px'te kontrol edildi.
- **Katalog (`/ueben`):** `PapierVersionHint` sunucuda boş, tarayıcıda dolu çiziliyordu → hydration hatası ve dev modunda sol altta „1 Issue" rozeti. İpucu artık yalnızca tarayıcıda çiziliyor. Sekme satırındaki dikey kaydırma çubuğu gizlendi; mobilde sağ kenarda solma (kaydırılabildiği belli).
- **Simülasyon sonucu:** ayrıntısız oturumlarda (demo verisi) „Ergebnis nach Aufgabentyp" ve „Lösungen ansehen" boş başlık olarak görünüyordu; liste boşsa bölüm çizilmiyor.
- Panel: menü dışında sorun görülmedi (Willkommen bandı dolu hesapta yok). Schreiben geri bildirimi: demo hesabında hazır geri bildirim yok, canlı gönderimde bakılacak (test günü).
- Kontrol: eslint + `tsc` temiz, web `npm test` 105/105.

### 2026-12-16 · eren · P15 erenbag'dan eren'e devredildi

- Ekip kararı (16.12 akşam): P15 cilasını eren yapıyor, erenbag'ın 14.12 ekran listesi esas. Schreiben mobil kısmı (madde 1) PR #31 ile `main`'de.
- Kalan sırası: 2 panel (`/dashboard`), 3 katalog (`/ueben`), 4 simülasyon sonucu ve geri bildirim boşluk ritmi. Yalnızca stil, mantık değişmez.

### 2026-12-14 · erenbag · P15-T02 (1/4): Schreiben ekranı cilası

- `writing-task.tsx`: kaynaklı görevlerde (SCH-1/SCH-2) mobilde kaynağın üstünde "Zum Schreibfeld springen ↓" bağlantısı (`schreiben.zumSchreibfeld`, yalnızca yazarken, `lg:hidden`); masaüstünde yapışkan kaynak sütunu `max-h` `100vh-6rem` (önceki `100vh-2rem` + `top-20` sütunu ekranın altına 3rem taşırıyordu). Mantık değişmedi.
- Listedeki "durum adımları" maddesi gereksizmiş: `SubmissionStatus` zaten etkin/biten adımı gösteriyor.
- Kontrol: 375 px'te bağlantı editöre kaydırıyor; 1024×768'de sütun 672 px (ekrana sığıyor). Web birim + E2E yeşil.
- **Sonraki pencerede (16.12 ~20:00, güncel main):** liste maddeleri 2 (panel), 3 (katalog), 4 (simülasyon sonucu) ve geri bildirim görünümünün boşluk ritmi. Bu commit henüz push edilmedi; cila PR'ı ile (17.12 10:00) gidecek.

### 2026-12-14 · erenbag · Cila ekran listesi (P23 A3, yalnızca liste, kod yok)

Demo senaryosuna (06 §4) göre en çok gösterilen ekranlar, öncelik sırasıyla. Zaman yetmezse yalnızca 1 ve 2 yapılır. Bulgular 14.12 gecesi `main` + erenbag üzerinde, 1280 px ve 375 px'te bakılarak çıkarıldı; 16.12 akşamı güncel `main`'de yeniden bakılacak (Heute, kartlar ve öğretmen ekranları o zamana kadar değişiyor).

1. **Schreiben görev ekranı + geri bildirim** (`/aufgabe/sch2-…`, `components/writing/`; demoda 2 dk, kendi akışım)
   - Mobilde SCH-2'de metin + grafik + editör alt alta: editöre ulaşmak için çok kaydırma. Kaynağa "Text und Grafik" açılır/kapanır başlık veya editöre atlama bağlantısı (yalnızca görünüm).
   - Gönderim sonrası "Text wird abgegeben … geprüft … Feedback wird erstellt" üç satır aynı anda görünüyor; etkin adım vurgusu ve bitenlerde onay işareti tutarlı olsun.
   - Geri bildirim: puan kartı, kriter çubukları ve işaretli metin arasında boşluk ritmi (24/32 px), `KiTag` konumu başlıkla hizalı.
   - Grafik altında "Daten als Tabelle anzeigen" düğmesi diğer ikincil düğmelerle aynı stil (`ghost`/`link`).
2. **Panel** (`/dashboard`; açılış ekranı)
   - İki güçlü çağrı yan yana: "Heute" listesindeki birincil "Starten" ve "Willkommen" bandındaki sarı "Zu den Übungen". Ekranda tek birincil eylem kuralı (tasarım sistemi §6.3) → bant boş-panel durumunda kalsın ama düğmesi ikincil, ya da Heute varken bant küçülsün. **Mantığa dokunulmaz, yalnızca stil.** (Heute: mert'in akışı, değişiklik öncesi eren'e sorulur.)
   - "Heute für Sie" başlığı ile "Ihr Ziel" / "Zuletzt geübt" kart başlıklarının yazı boyutu ve ağırlığı tutarlı değil (`text-h3` ortak).
   - Mobilde Heute kartında süre + düğme satırı sağa yaslı, başlık metni ile hizası kayık.
3. **Görev kataloğu** (`/ueben`)
   - Beceri sekmeleri satırında masaüstünde de dikey kaydırma oku görünüyor; mobilde "Sprechen" yarım kesik ve kaydırılabileceği belli değil (kenarda solma/gölge).
   - "Niveau" seçimi dar, "33 Aufgaben" sayacı ile aynı satırda; filtreler masaüstünde tek satırda hizalı olsun.
   - Kart etiket sırası tutarsız (TaskType, seviye, "digital", "Beispiel"); sabit sıra ve aynı yükseklik.
   - Demo bilgisayarında `CONTENT_INCLUDE_EXAMPLES` kapalı olmalı (örnek görevler katalogun başında "Beispiel" etiketiyle görünüyor). Bu ayar P24'ün işi, yigithan'a not.
4. **Simülasyon sonucu** (`/pruefung/…/ergebnis`; demoda 1 dk) — 16.12 akşamı bakılacak (bugün test hesabında sonuç yok).

Genel: her ekranda boş, yükleniyor ve hata durumu `StatusPanel`/`Loading` ile; renkler yalnızca tasarım sistemi sınıfları (`grep -rn "emerald\|amber\|sky-\|red-[0-9]" web/src` boş).
