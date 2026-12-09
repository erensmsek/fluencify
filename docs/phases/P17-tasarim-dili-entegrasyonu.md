# P17 – Tasarım Dili Entegrasyonu (Figma)

**Durum:** Tamamlandı (kod, T01–T06) · Açık: yeni ekranların Figma'ya eklenmesi, palet kontrastı kararı · **Hedef:** Demodan önce, P03/P05/P06 ekranlarından **önce** (yeni ekranlar baştan bu dille yazılsın diye)

## Amaç

Figma'daki tasarım dili önerisini ("Die Stimme" logosu, Tinte + Papier + Textmarker paleti, Bricolage Grotesque / Geist / Literata) uygulamaya taşımak. Bugünkü ekranlar shadcn'in gri varsayılanlarını kullanıyor; P03, P05 ve P06'nın yeni ekranları da aynı varsayılanlarla yazılırsa sonradan hepsini tek tek elden geçirmek gerekir. Bu faz önce **tasarım temelini** (renk, yazı, boşluk, logo) kurar, sonra mevcut ekranları Figma'daki tasarımlara göre günceller ve Figma'da olmayan ekranları aynı dille tasarlar.

**Figma dosyası:** https://www.figma.com/design/hQHEpurq6jLMAbHUcY1Q3x ("Development" takımı). Sayfalar: 03 · Logo, 04 · Renk & Tipografi, 05 · Bileşenler, 06 · Ekranlar · Web.

## Ön koşullar

P01, P02, P04-T06/T07 (mevcut ekranlar). Figma dosyasındaki öneri ekipçe henüz resmen onaylanmadı (2026-12-08); bu faz öneriyi uygular, ekip itiraz ederse değişkenler tek yerden (`globals.css`) değiştirilebilir.

## Kapsam / Kapsam dışı

- **Kapsam:** renk/yazı/boşluk/köşe değişkenleri (Figma değişkenleriyle birebir), fontlar, logo ve favicon, mevcut ekranların Figma'daki tasarımlara göre güncellenmesi, Figma'da olmayan ekranların (yazma ekranı, geri bildirim, yükleniyor/hata/404) aynı dille tasarlanması.
- **Kapsam dışı:** yeni özellik veya akış değişikliği, backend. Figma'daki "Mit Google anmelden" butonu bir **özellik** olduğu için bu fazda yok (OAuth gerektirir; ayrı görev). Karanlık mod değişkenleri tanımlanır ama tema düğmesi bu fazda yok. Sınav ekranı sade kalır.

## Görevler

- [x] **P17-T01 – Tasarım temeli.** `globals.css`'te Figma değişkenleri: Primitives (tinte, papier, graphit, nacht, marker, skill, status) ve Semantic (bg, border, text, action, accent, tdn, feedback; Light + Dark). shadcn değişkenleri (`--primary`, `--background` …) bunlara bağlanır, böylece mevcut bileşenler otomatik yeni renge geçer. Fontlar: Bricolage Grotesque (başlık), Geist (gövde), Literata (okuma metni). Köşe ölçüleri (8/12/16/24). Kısa `docs/tasarim-sistemi.md`. **Kabul:** Bileşenlerde gömülü renk yok, beceri ve durum renkleri değişkenden geliyor.
- [x] **P17-T02 – Logo ve favicon.** Üst menü ve giriş kartında "fluencify" yazılı logo; başlangıç sayfasında "Die Stimme" işareti (SVG, Figma'dan); favicon yazının "f" harfi (Textmarker, Tinte 600 zemin). **Kabul:** Logo tek mavi (Tinte 600). **Karar (2026-12-10, eren):** "Die Stimme" ikonu yazıyla birlikte (yatay kilit) her yerde kullanılır: üst menü, giriş/kayıt, başlangıç sayfası. Figma'daki "küçükte yalnızca yazı" kuralının yerine geçer; `<Logo mark={false}>` gerekirse yalnızca yazıyı gösterir.
- [x] **P17-T03 – Figma'daki ekranlar.** Startseite, Anmelden, Registrieren, Übersicht, Üben (sekmeler beceri renginde), Aufgabe (uyaran metni Literata), Aufgabe · Ergebnis, Strategie-Sheet, Profil (baş harfli avatar), Prüfung/Fortschritt (yakında), mobil menü. **Kabul:** Her ekran Figma'daki tasarımla karşılaştırıldı; ekran görüntüleri Devir notlarında.
- [x] **P17-T04 – Figma'da olmayan ekranlar.** Yazma ekranı ve geri bildirim görünümü (P04-T06/T07), yükleniyor, hata ve 404 sayfaları aynı dille. Yeni tasarımlar Figma'ya da eklenir (06 · Ekranlar · Web; **açık**, bkz. devir notları). **Kabul:** Bütün sayfalar aynı değişkenleri ve bileşenleri kullanıyor.
- [x] **P17-T05 – Kontrol.** Masaüstü ve mobil (375 px) görünüm, odak halkaları, kontrast (metin ≥ 4.5:1), testler/lint/build yeşil, hiçbir akış bozulmadı. **Kabul:** Kontrol listesi Devir notlarında.

- [x] **P17-T06 – Favicon düzeltmesi.** Sorun: P01'den kalan Next.js'in varsayılan `favicon.ico` dosyası yeni `icon.svg`'nin yanında duruyordu; tarayıcılar `/favicon.ico`'yu istediği için sekmede eski ikon görünebiliyordu. **Yapılan (2026-12-10):** Figma'daki "Favicon · f" setinden (node 41:18; 16 ve 32 px için ayrı inceltilmiş çizimler) şeffaf köşeli yeni `web/src/app/favicon.ico` (16/32/48 px) ve iPhone/Safari için köşesiz `web/src/app/apple-icon.png` (180 px) üretildi; `icon.svg` (64 px) zaten Figma ile birebir aynı. Next.js üç dosyayı otomatik bağlıyor (`<link rel="icon">` ×2 + `apple-touch-icon`), tarayıcıda doğrulandı. **Kabul:** Sekmede yeni ikon görünüyor (eski ikon önbellekte kalırsa Cmd+Shift+R).

## Fazın kabul kriterleri

- Uygulamanın her sayfası Figma'daki tasarım diliyle (renk, yazı, logo, bileşen biçimi) tutarlı. Hiçbir işlev bozulmadı (testler ve elle kontrol).
- P03, P05, P06'nın yeni ekranları bu değişkenleri ve bileşenleri kullanarak yazılabiliyor.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-10 · eren (Claude) – P17 kodu tamamlandı

**Yapılanlar (commit'ler `eren` dalına gidecek, PR #6'ya eklenir):**
- T01: `globals.css`'te Figma değişkenleri (Primitives + Semantic, Light/Dark), shadcn değişkenleri bunlara bağlı; fontlar Bricolage Grotesque / Geist / Literata; özel yazı boyutu sınıfları (`text-h1`, `text-reading` …) `cn()` içinde tanıtıldı (`@/lib/utils`). Kurallar ve bileşen listesi: [docs/tasarim-sistemi.md](../tasarim-sistemi.md).
- T02: Logo = "Die Stimme" ikonu + "fluencify" yazısı her yerde (karar yukarıda), favicon `app/icon.svg`.
- T03: Figma'daki ekranlar karşılaştırılarak uygulandı (tarayıcıda 1440 px ve 375 px): Startseite (24:2), Anmelden (24:85), Übersicht (25:42), Üben (25:166, mobil 31:199), Aufgabe (27:87), Ergebnis (30:96), Strategie-Sheet (30:368), Profil (31:111), Prüfung/Fortschritt "bald verfügbar" (31:160), mobil menü (31:320).
- T04: Figma'da olmayan ekranlar aynı dille: yazma ekranı (Exam Timer 7:147, Text Area), KI geri bildirimi (KiTag, `CriterionRow`, `TdnBadge`, 3 px alt çizgili işaretler), `Loading`, `StatusPanel` (boş durum / 404 / hata / görev bulunamadı), `app/not-found.tsx`, `app/error.tsx`. Kodda gömülü renk kalmadı (`grep` boş).
- T05: tsc, eslint, web testleri, `next build` yeşil. Masaüstü + mobil tarayıcı kontrolü yapıldı; gerçek bir KI değerlendirmesiyle geri bildirim ekranı denendi.

**Açık kalanlar / dikkat:**
- **Figma'ya ekleme:** T04 ekranları (yazma, geri bildirim, 404/hata) henüz Figma'nın "06 · Ekranlar · Web" sayfasına çizilmedi.
- **Kontrast (Figma paletinden gelen sınırda değerler):** küçük yazıda `text-muted-foreground` + `bg-subtle` 4.38:1, beceri rozetleri (Lesen/Schreiben/Sprechen yazısı kendi açık zemininde) 4.41–4.48:1, uyarı/hata rengi metin olarak 3.1–3.9:1. Kod tarafında uyarı/hata metinleri koyu yazılıp renk ikona taşındı. Paletin kendisinde (ör. `graphit-500` ve beceri renklerini bir ton koyulaştırmak) ekip kararı gerekiyor; değişiklik yalnızca `globals.css`'te yapılır.
- `app/error.tsx` elle tetiklenmedi (yalnızca derleme ve tip kontrolü); 404 ve "görev bulunamadı" tarayıcıda denendi.
- Karanlık mod değişkenleri tanımlı ama tema düğmesi yok (kapsam dışı).
