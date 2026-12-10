# Tasarım Sistemi (P17)

Fluencify'ın görsel dili Figma'daki öneriden gelir: https://www.figma.com/design/hQHEpurq6jLMAbHUcY1Q3x (sayfalar: 03 · Logo, 04 · Renk & Tipografi, 05 · Bileşenler, 06 · Ekranlar · Web). Kodda tek kaynak `web/src/app/globals.css`. Bir rengi değiştirmek gerekirse **yalnızca orada** değiştirilir.

> **Kural:** Bileşenlerde gömülü renk (`emerald-600`, `#2f3fd1`, `bg-gray-100` …) kullanılmaz. Her zaman aşağıdaki anlamsal sınıflar kullanılır. Kontrol: `grep -rn "emerald\|amber\|sky-\|red-[0-9]" web/src` boş dönmeli.

## 1. Renkler

| Ne için | Tailwind sınıfı | Not |
|---|---|---|
| Sayfa zemini | `bg-canvas` (= `bg-background`) | Papier 50 |
| Kart, kutu | `bg-surface` (= `bg-card`) | beyaz |
| Hafif zemin (talimat kutusu, çubuk izi) | `bg-subtle` | Papier 100 |
| Çerçeve | `border` / `border-border`, güçlü: `border-border-strong` | |
| Metin | `text-foreground`, ikincil: `text-muted-foreground` | |
| Ana eylem (Tinte) | `bg-primary`, `text-primary`, açık: `bg-primary-subtle` | Ekranda **tek** birincil buton |
| Textmarker (motivasyon) | `bg-marker`, açık: `bg-marker-subtle`, koyu çizgi: `border-marker-600` | Yalnızca motivasyon anlarında (`variant="marker"`) |
| Durum | `text-success` / `bg-success-subtle`, `warning`, `error` | Doğru / uyarı / hata |
| Beceriler | `lesen`, `hoeren`, `schreiben`, `sprechen` (+ `-subtle`) | Doğrudan değil, `skillStyle(skill)` ile |
| TDN bantları | `bg-tdn-unter-3`, `bg-tdn-3`, `bg-tdn-4`, `bg-tdn-5` | `TdnBadge` ile |
| Tinte skalası | `tinte-50 … tinte-900` | Seviye rozetleri, vurgular |

Karanlık mod değişkenleri `.dark` altında tanımlı, ama tema düğmesi henüz yok.

## 2. Yazı

| Kullanım | Font / sınıf |
|---|---|
| Başlıklar, logo, büyük sayılar | Bricolage Grotesque: `font-heading`, `text-display-xl`, `text-h1` … `text-h3`, `text-numeric-l` |
| Arayüz metni | Geist (varsayılan): `text-body-l/m/s`, `text-label-m/s`, `text-overline` |
| Okuma metni (uyaran, öğrencinin yazdığı metin, Redemittel) | Literata: `font-reading`, `text-reading`, `text-reading-title` |

> Özel `text-*` boyut sınıfları `cn()` (`@/lib/utils`) içinde tanıtıldı. Sınıf birleştirirken her zaman `@/lib/utils`'teki `cn` kullanılır, yoksa renk ve boyut sınıfları birbirini siler.

## 3. Köşe ve boşluk

- Köşeler: küçük öğe 8 px (`rounded-lg`), giriş/seçim/buton 10 px (`rounded-[10px]`), kart 16 px (`rounded-2xl`), büyük panel 20 px (`rounded-[20px]`).
- Kart iç boşluğu 20 px (mobil), 24–28 px (masaüstü). Sayfa içeriği `max-w-5xl`, üstte 24/40 px.

## 4. Hazır bileşenler

| Bileşen | Dosya | Ne zaman |
|---|---|---|
| `Logo`, `StimmeMark` | `components/layout/logo.tsx` | Logo her yerde ikon + yazı (karar 2026-12-10) |
| `PageTitle` | `components/layout/page-title.tsx` | Her sayfanın başlığı (eyebrow, başlık, alt metin) |
| `Button` | `components/ui/button.tsx` | `default`, `outline`, `secondary`, `ghost`, `tertiary`, `marker`, `link`; `size="lg"` = 54 px |
| `SkillChip`, `SkillIcon`, `TaskTypeBadge`, `ScoreBar`, `skillStyle()` | `components/ui/skill.tsx` | Beceri rengi gereken her yer |
| `LevelBadge` | `components/ui/level-badge.tsx` | A1–C1 (Tinte tonları) |
| `KiTag` | `components/ui/ki-tag.tsx` | Her yapay zekâ puanının yanında ("KI-Einschätzung") |
| `TdnBadge` | `components/ui/tdn-badge.tsx` | TDN tahmini |
| `CriterionRow` | `components/ui/criterion-row.tsx` | Kriter adı + "4 / 5" + 8 px çubuk + açıklama |
| `StatusPanel` | `components/common/status-panel.tsx` | Boş durum, "bald verfügbar", 404, hata, bulunamadı |
| `Loading` | `components/common/loading.tsx` | Yükleniyor |
| `SimpleShell` | `components/layout/simple-shell.tsx` | Oturum gerektirmeyen sade sayfa (404, hata) |

## 5. Geri bildirim işaretleri (Highlights)

Öğrenci metnindeki işaretler açık zemin + 3 px renkli alt çizgidir (`feedback-view.tsx` › `CATEGORY_STYLE`):
Grammatik = hata kırmızısı, Rechtschreibung = uyarı turuncusu, Zeichensetzung = Graphit, Wortschatz = Textmarker, Kohärenz = Tinte, Aufgabe = Sprechen pembesi.

## 6. Yeni ekran yazarken kontrol listesi

1. Başlık `PageTitle` ile, metinler `de.json`'dan.
2. Renkler yalnızca §1'deki sınıflar; beceri rengi `skillStyle()` ile.
3. Ekranda tek birincil buton; ikincil eylemler `outline` veya `ghost`.
4. Yapay zekâ puanı varsa `KiTag`.
5. Mobilde (375 px) ve masaüstünde (1440 px) bak; odak halkası (`focus-visible:ring`) görünüyor mu?
