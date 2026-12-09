# P17 – Tasarım Dili Entegrasyonu (Figma)

**Durum:** Devam ediyor · **Hedef:** Demodan önce, P03/P05/P06 ekranlarından **önce** (yeni ekranlar baştan bu dille yazılsın diye)

## Amaç

Figma'daki tasarım dili önerisini ("Die Stimme" logosu, Tinte + Papier + Textmarker paleti, Bricolage Grotesque / Geist / Literata) uygulamaya taşımak. Bugünkü ekranlar shadcn'in gri varsayılanlarını kullanıyor; P03, P05 ve P06'nın yeni ekranları da aynı varsayılanlarla yazılırsa sonradan hepsini tek tek elden geçirmek gerekir. Bu faz önce **tasarım temelini** (renk, yazı, boşluk, logo) kurar, sonra mevcut ekranları Figma'daki tasarımlara göre günceller ve Figma'da olmayan ekranları aynı dille tasarlar.

**Figma dosyası:** https://www.figma.com/design/hQHEpurq6jLMAbHUcY1Q3x ("Development" takımı). Sayfalar: 03 · Logo, 04 · Renk & Tipografi, 05 · Bileşenler, 06 · Ekranlar · Web.

## Ön koşullar

P01, P02, P04-T06/T07 (mevcut ekranlar). Figma dosyasındaki öneri ekipçe henüz resmen onaylanmadı (2026-12-08); bu faz öneriyi uygular, ekip itiraz ederse değişkenler tek yerden (`globals.css`) değiştirilebilir.

## Kapsam / Kapsam dışı

- **Kapsam:** renk/yazı/boşluk/köşe değişkenleri (Figma değişkenleriyle birebir), fontlar, logo ve favicon, mevcut ekranların Figma'daki tasarımlara göre güncellenmesi, Figma'da olmayan ekranların (yazma ekranı, geri bildirim, yükleniyor/hata/404) aynı dille tasarlanması.
- **Kapsam dışı:** yeni özellik veya akış değişikliği, backend. Figma'daki "Mit Google anmelden" butonu bir **özellik** olduğu için bu fazda yok (OAuth gerektirir; ayrı görev). Karanlık mod değişkenleri tanımlanır ama tema düğmesi bu fazda yok. Sınav ekranı sade kalır.

## Görevler

- [ ] **P17-T01 – Tasarım temeli.** `globals.css`'te Figma değişkenleri: Primitives (tinte, papier, graphit, nacht, marker, skill, status) ve Semantic (bg, border, text, action, accent, tdn, feedback; Light + Dark). shadcn değişkenleri (`--primary`, `--background` …) bunlara bağlanır, böylece mevcut bileşenler otomatik yeni renge geçer. Fontlar: Bricolage Grotesque (başlık), Geist (gövde), Literata (okuma metni). Köşe ölçüleri (8/12/16/24). Kısa `docs/tasarim-sistemi.md`. **Kabul:** Bileşenlerde gömülü renk yok, beceri ve durum renkleri değişkenden geliyor.
- [ ] **P17-T02 – Logo ve favicon.** Üst menü ve giriş kartında "fluencify" yazılı logo; başlangıç sayfasında "Die Stimme" işareti (SVG, Figma'dan); favicon yazının "f" harfi (Textmarker, Tinte 600 zemin). **Kabul:** Logo tek mavi (Tinte 600). **Karar (2026-12-10, eren):** "Die Stimme" ikonu yazıyla birlikte (yatay kilit) her yerde kullanılır: üst menü, giriş/kayıt, başlangıç sayfası. Figma'daki "küçükte yalnızca yazı" kuralının yerine geçer; `<Logo mark={false}>` gerekirse yalnızca yazıyı gösterir.
- [ ] **P17-T03 – Figma'daki ekranlar.** Startseite, Anmelden, Registrieren, Übersicht, Üben (sekmeler beceri renginde), Aufgabe (uyaran metni Literata), Aufgabe · Ergebnis, Strategie-Sheet, Profil (baş harfli avatar), Prüfung/Fortschritt (yakında), mobil menü. **Kabul:** Her ekran Figma'daki tasarımla karşılaştırıldı; ekran görüntüleri Devir notlarında.
- [ ] **P17-T04 – Figma'da olmayan ekranlar.** Yazma ekranı ve geri bildirim görünümü (P04-T06/T07), yükleniyor, hata ve 404 sayfaları aynı dille. Yeni tasarımlar Figma'ya da eklenir (06 · Ekranlar · Web). **Kabul:** Bütün sayfalar aynı değişkenleri ve bileşenleri kullanıyor.
- [ ] **P17-T05 – Kontrol.** Masaüstü ve mobil (375 px) görünüm, odak halkaları, kontrast (metin ≥ 4.5:1), testler/lint/build yeşil, hiçbir akış bozulmadı. **Kabul:** Kontrol listesi Devir notlarında.

## Fazın kabul kriterleri

- Uygulamanın her sayfası Figma'daki tasarım diliyle (renk, yazı, logo, bileşen biçimi) tutarlı. Hiçbir işlev bozulmadı (testler ve elle kontrol).
- P03, P05, P06'nın yeni ekranları bu değişkenleri ve bileşenleri kullanarak yazılabiliyor.

## Devir notları

<!-- En yeni en üstte -->
