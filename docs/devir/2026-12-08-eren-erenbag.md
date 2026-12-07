# Devir: eren → erenbag (2026-12-08)

Eren Şimşek'in Claude limiti dolmak üzere; iş Eren Bağ'a devrediliyor.

## 1. Şu ana kadar ne yapıldı

- **P00 Planlama:** Tüm dokümanlar `docs/` altında (vizyon, kapsam, içerik modeli, mimari, KI stratejisi, içerik üretimi, demo planı, 17 faz dosyası P00–P16).
- **Kapsam kararları:**
  - Hem **dijital** hem **kâğıt tabanlı** TestDaF (kâğıt sürüm P16'da, demodan sonra).
  - Hedef A1 → C1.
  - Arayüz Almanca, dokümanlar Türkçe.
  - Yalnızca ücretsiz açık modeller.
  - Demo tarihi **18.12.2026**.
- **P01 Temel altyapı (bitti):**
  - Docker Compose (db, api, worker, web, languagetool).
  - Kayıt/giriş (httpOnly JWT çerezi).
  - Almanca arayüz iskeleti (next-intl).
  - CI (api: ruff + pytest, web: lint + tsc + build).
- **P02 İçerik modeli ve alıştırma motoru (bitti, 9/9):**
  - YAML içerik şeması (9 item tipi) ve doğrulama aracı (CI'da da çalışıyor).
  - Veritabanı tabloları ve otomatik seed.
  - Katalog API'si: cevap anahtarı hiçbir yanıtta yok, testli.
  - Deneme akışı ve otomatik puanlama.
  - Ekranlar:
    - `/ueben` görev kataloğu
    - `/aufgabe/[id]` görev çözme ekranı
    - `/dev/items` bileşen sayfası (yalnızca geliştirme)
    - Panelde "Zuletzt geübt"
  - `content/_examples/` altında her item tipinden bir örnek görev.
- **Bu oturumda alınan kararlar** (hepsi `docs/STATUS.md` → Kararlar tablosunda):
  - **Demo içeriği:** çok görev tipi, her tipten **3–4 görev, farklı seviyelerde** (05 §7, P03/P04/P05 güncellendi).
  - **Sıralama (`order`) görevleri cümle başına puanlanır:** 5 cümle = 5 puan; puan = ekrandaki yeşil satır sayısı. Gerçek sınav 4 geçiş puanlar; P06'da tahmini puan hesabında bu fark dikkate alınmalı.
  - **Öğretmen için alıştırma ve sınav oluşturma** P13'e not edildi (P13-T08, F-77). Zamanlama ekipte.
  - CLAUDE.md'ye iki kural eklendi: her değişiklikten sonra "Şimdi kontrol et" listesi (§4) ve bu devir mesajı kuralı (§6).

## 2. Kodun durumu

- **`main`:** P01 + P02'nin tamamı. PR #1 ile birleştirildi, CI yeşil.
- **`eren` dalı:** `main`'den sonra yalnızca doküman commit'leri var: STATUS düzeltmesi, CLAUDE.md §6 ve bu devir dosyası. Bunlar PR #2 ile `main`'e gelecek. PR #2 birleşmeden önce başlarsan bu dosyayı şöyle okuyabilirsin: `git fetch && git show origin/eren:docs/devir/2026-12-08-eren-erenbag.md`
- **Testler:** 163 backend testi geçiyor. Web'de lint, tsc ve build temiz.

## 3. Yarım kalanlar ve bilinen sorunlar

- **Klavyeyle sürükleme:** Sıralama görevinde boşluk + ok tuşlarıyla sürükleme, Claude'un tarayıcısında doğrulanamadı (sekme arka plandaydı). Her satırdaki yukarı/aşağı düğmeleri doğrulandı. Bir kez elle denenmeli.
- **Deneme başlangıcı:** Alıştırmada deneme "Abgeben" anında oluşturuluyor. Bu yüzden `started_at` gönderim zamanına eşit. P06 sınav modunda süre ölçümü için deneme, görev açılırken başlatılmalı.
- **Katalog sınırı:** Katalog en fazla 100 görev çekiyor. İçerik büyüyünce sayfalama eklenmeli.
- **PR incelemesi:** PR #1 ekipten inceleme olmadan, sahibinin onayıyla birleştirildi. Bundan sonra en az bir kişi incelemeli (CLAUDE.md §1).

## 4. Sıradaki iş

Sırada **P03 (Lesen ve Hören)** ve **P04 (KI-Gateway ve Schreiben)** var. İkisi paralel yürüyebilir. Önerilen başlangıç:

- **Önerilen ilk iş: P04-T01, yani LLM gateway ve ücretsiz sağlayıcı hesapları.** Üç sebebi var:
  - Schreiben ve Sprechen yapay zekâ geri bildirimi demonun "asla kesilmeyecek" kısmı.
  - P03-T07 (yapay zekâyla içerik üretimi) bu göreve bağlı.
  - P05 (Sprechen) de bu göreve bağlı.
- **Gateway'den sonrası:** P04-T03 (LanguageTool istemcisi) → P04-T04 (gönderimler + worker) → P04-T05 (rubrikler ve değerlendirme).
- **Paralel yapılabilecekler** (başka biri üstüne alabilir):
  - P03-T01–T04 (Lesen/Hören ekran düzenleri ve ses oynatıcı); dış bağımlılığı yok.
  - P03-T05 (Piper TTS hattı).
  - P03-T09 (strateji kartları).
- **İşe başlamadan:** görevi `docs/STATUS.md` → "Şu an üzerinde çalışılan" tablosuna adınla yaz, faz dosyasında `[~]` yap.

## 5. Dikkat edilecekler

- **Dal:** Senin dalın **`erenbag`**. `eren` dalı Eren Şimşek'in. Başlarken:
  ```bash
  git checkout main && git pull && git checkout -b erenbag
  ```
- **Kurulum:** `cp .env.example .env` ve `docker compose up -d db api worker languagetool`. Arayüzü bilgisayarda `cd web && npm install && npm run dev` ile çalıştır (Node 24+). Mac'te Docker içindeki web dosya değişikliklerini fark etmiyor. Proje harici diskteyse Colima'ya o diski bağla (README → Çalıştırma).
- **Örnek görevler:** `.env` içinde `CONTENT_INCLUDE_EXAMPLES=true` olmalı. API açılırken içerik otomatik yüklenir.
- **Anahtarlar:** P04-T01 için Groq, OpenRouter ve Cloudflare (veya Gemini-Gemma) hesaplarını **kendin** açmalısın. Anahtarlar yalnızca `.env` dosyasına yazılır, asla commit edilmez. Ücretli API eklenmez.
- **Next.js 16:** Eğitim verisindeki Next'ten farklı. Kod yazmadan önce `web/node_modules/next/dist/docs/` okunmalı (`web/AGENTS.md`). Dinamik rotalarda `useParams` / `usePathname` / `useSearchParams` Suspense içinde kullanılmalı (P02 devir notları).
- **İçerik ve API kuralları:**
  - Öğrenciye giden görev alanları `api/app/content/public.py` içinde beyaz listede. Yeni alan oraya eklenmezse istemciye gitmez (bilinçli).
  - Tüm arayüz metinleri `web/messages/de.json` dosyasında.
  - Yapay zekâ puanları her zaman "KI-Einschätzung" olarak etiketlenir.
  - Resmi TestDaF materyali kopyalanmaz.
- **Testler:** `docker compose exec api pytest` ve `docker compose exec api ruff check .`. Test veritabanı yalnızca ilk açılışta oluşur (yoksa `docker compose down -v`; bu komut verileri siler).

## 6. Hazır prompt (Claude'a olduğu gibi yapıştır)

> Ben Eren Bağ, dalım `erenbag`. Fluencify projesinde Eren Şimşek'ten devraldım. Önce CLAUDE.md'deki adımları uygula: dalı ayarla (`erenbag` yoksa `main`'den oluştur) ve `main`'deki yenilikleri al. Sonra şunları sırayla oku: `docs/devir/2026-12-08-eren-erenbag.md` (main'de yoksa `git fetch && git show origin/eren:docs/devir/2026-12-08-eren-erenbag.md`), `docs/README.md`, `docs/STATUS.md`, `docs/phases/P04-ki-gateway-ve-schreiben.md`, `docs/04-yapay-zeka-stratejisi.md` ve P02'nin devir notları.
>
> Ardından P04-T01 (LLM gateway ve sağlayıcı hesapları) görevini STATUS.md'de üstüme al ve başla. Sağlayıcı hesaplarını ben açacağım; hangi anahtarların `.env` dosyasına hangi adla yazılacağını bana söyle. Ücretli API kullanma, anahtarları commit etme. Önce kısa bir plan göster. Her değişiklikten sonra "Şimdi kontrol etmen gerekenler" listesini yaz. Commit mesajları `P04-T01: …` biçiminde olsun ve yalnızca `erenbag` dalına push et.
