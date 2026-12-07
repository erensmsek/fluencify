# P01 – Temel Altyapı

**Durum:** Bekliyor · **Hedef:** Demo · **Önerilen pencere:** 08–09.12

## Amaç

Herkesin üzerine özellik ekleyebileceği, `docker compose up` ile ayağa kalkan, kullanıcı girişi olan, Almanca arayüzlü ve CI'ı çalışan bir iskelet kurmak.

## Ön koşullar

P00. GitHub reposu açılmış olmalı.

## Kapsam / Kapsam dışı

- **Kapsam:** monorepo, Docker Compose (web, api, worker, db, languagetool), FastAPI ve Next.js iskeletleri, veritabanı ve migrasyon, kayıt/giriş (F-01, F-02), i18n (F-03), temel düzen, CI.
- **Kapsam dışı:** şifre sıfırlama, e-posta doğrulama, OAuth, admin arayüzü.

## Görevler

- [x] **P01-T01 – Repo iskeleti ve Docker Compose**
  - **Ne:** [03-mimari.md §3](../03-mimari.md#3-depo-yapısı) klasör yapısını oluştur. `docker-compose.yml` dosyasına `db` (postgres:16), `api`, `worker`, `web`, `languagetool` servislerini ekle. `.env.example`, `.gitignore` ve kök `README` (çalıştırma talimatı) dosyalarını yaz.
  - **Dosyalar:** `docker-compose.yml`, `.env.example`, `.gitignore`, `README.md` (kök)
  - **Kabul:** Temiz bir klonda `cp .env.example .env && docker compose up` ile 5 servis sağlıklı ayağa kalkar. LanguageTool `http://localhost:8010/v2/check` adresine cevap verir.

- [x] **P01-T02 – FastAPI iskeleti**
  - **Ne:** `api/pyproject.toml` (fastapi, uvicorn, sqlalchemy 2, psycopg 3, alembic, pydantic-settings, passlib[bcrypt], pyjwt, httpx, pytest, ruff). `app/main.py` dosyasında `/api/health` uç noktası, `core/config.py` (pydantic-settings), `core/db.py` (session), standart hata biçimi `{error: {code, message}}`. `app/worker.py` iskeleti (döngü + 2 sn uyku, henüz iş yok).
  - **Dosyalar:** `api/**`
  - **Kabul:** `GET /api/health` → `{"status":"ok","db":"ok"}`. `/docs` açılır. Worker konteyneri log basarak çalışır.

- [x] **P01-T03 – Veritabanı ve Alembic**
  - **Ne:** Alembic kurulumu. İlk migrasyonda yalnızca `users` tablosu oluşturulur (alanlar 03 §4'te). Sonraki tablolar kendi fazlarında eklenir.
  - **Kabul:** `alembic upgrade head` boş veritabanında çalışır. `alembic downgrade -1` geri alır.

- [x] **P01-T04 – Next.js iskeleti ve tasarım temeli**
  - **Ne:** Next.js (App Router, TS strict), Tailwind, shadcn/ui kurulumu. `/api/*` isteklerini `api:8000`'e yönlendiren `rewrites`. Temel düzen: üst menü (Logo, Üben, Prüfung, Fortschritt, Profil), içerik alanı, alt bilgi. Renk ve tipografi değişkenleri (sakin, okunaklı, sınav ekranına benzer sade bir tema).
  - **Dosyalar:** `web/**`
  - **Kabul:** `localhost:3000` açılır, düzen mobilde (360 px) ve masaüstünde düzgün görünür. `npm run lint` ve `tsc` hatasız çalışır.

- [x] **P01-T05 – Kayıt, giriş ve roller (backend)**
  - **Ne:** `auth/` modülü: `register`, `login`, `logout`, `me`. bcrypt (12 tur), JWT 60 dk, httpOnly + SameSite=Lax cookie, 5 hatalı denemede 5 dk kilit. `role` alanı (varsayılan `lernende`). `get_current_user` ve `require_role(...)` bağımlılıkları.
  - **Kabul:** pytest testleri geçer: başarılı kayıt, tekrar e-posta → 409, yanlış şifre → 401, 5 hata → 423, süresi dolmuş token → 401, `require_role` → 403.

- [x] **P01-T06 – Kayıt ve giriş ekranları (frontend)**
  - **Ne:** `/login`, `/register` sayfaları, form doğrulama (e-posta, şifre ≥ 8 karakter), hata mesajları. Giriş gerektiren sayfalar için koruma (middleware). Girişten sonra `/dashboard` (şimdilik boş durum: "Willkommen! Starten Sie Ihre erste Übung.").
  - **Kabul:** Kayıt → otomatik giriş → panel. Çıkış → login. Korumalı sayfaya girişsiz erişim → login'e yönlendirme.

- [x] **P01-T07 – i18n (Almanca arayüz)**
  - **Ne:** next-intl kurulumu, `de` varsayılan ve tek dil. `web/messages/de.json` dosyası. P01'deki tüm metinler bu dosyadan gelir. Anahtar biçimi: `bereich.komponente.text`. Basit bir kontrol scripti: kodda gömülü Almanca metin bulursa uyarır (opsiyonel).
  - **Kabul:** Arayüzde gömülü metin yok. Yeni dil eklemek yalnızca yeni bir JSON dosyası gerektirir.

- [x] **P01-T08 – CI (GitHub Actions)**
  - **Ne:** Kişisel dallara push'ta ve `main` dalına açılan PR'larda çalışan iş akışı: `ruff check`, `ruff format --check`, `pytest` (postgres servis konteyneriyle), `npm ci && npm run lint && tsc --noEmit`. `validate_content` P02'de eklenecek. GitHub'da `main` için dal koruması açılır: doğrudan push kapalı, PR zorunlu, CI yeşil olmalı, en az 1 onay gerekli (bkz. [CLAUDE.md §1](../../CLAUDE.md)).
  - **Kabul:** Örnek bir PR'da tüm adımlar yeşil. Kırık bir test PR'ı kırmızıya çevirir. `main` dalına doğrudan push reddediliyor.

## Fazın kabul kriterleri

- Temiz klonda tek komutla bütün sistem ayağa kalkar, kayıt olup giriş yapılabilir.
- CI çalışıyor, arayüz Almanca ve metinler `de.json` dosyasından geliyor.

## Devir notları

<!-- Her görev sonunda 1–3 satır: ne yapıldı, nerede, neye dikkat edilmeli. En yeni en üstte. -->

**2026-12-07 · eren (Claude ile) · ek düzeltmeler**

- Web konteyneri artık kendi build klasörünü (`.next-docker`) kullanıyor. Yerelde `npm run build` çalıştırmak veya `web/.next` klasörünü silmek konteyneri bozuyordu.
- Mac'te (Colima) Docker içindeki Next.js dosya değişikliklerini **fark etmiyor**. Colima'nın `mountInotify` ayarı da işe yaramadı. Arayüzde çalışırken web'i bilgisayarda `npm run dev` ile çalıştırın (README → "Arayüz üzerinde kod yazarken"). Claude masaüstü uygulaması için `.claude/launch.json` → `web`.

**2026-12-07 · eren (Claude ile) · P01 tamamı**

- **T08 CI:** `.github/workflows/ci.yml` iki iş çalıştırır: `api` (ruff + pytest, postgres servis konteyneriyle) ve `web` (lint + tsc + build). `main` dışındaki her push'ta ve `main`'e açılan PR'larda çalışır. **Dal koruması açılmadı**: ekip kararıyla atlandı (ücretsiz private repoda zaten yok). Kural [CLAUDE.md](../../CLAUDE.md) ile korunuyor.
- **T07 i18n:** next-intl **dil yönlendirmesi olmadan** kuruldu (`app/[locale]` yok, URL'ler `/dashboard` gibi sade). Dil `web/src/i18n/request.ts` içinde sabit `de`. Sayfa başlıkları dahil tüm metinler `web/messages/de.json` içinde (başlıklar için `lib/metadata.ts` → `titleMetadata("key")`). Gömülü metin kontrol scripti (opsiyonel) yazılmadı.
- **T06 Giriş ekranları:** Korumalı yollar `web/src/proxy.ts` içinde (Next 16'da `middleware` → `proxy` oldu). Proxy yalnızca çerezin varlığına bakar; asıl doğrulama API'de. `AuthGuard` bileşeni `/api/auth/me` 401 dönerse login'e yollar. Yeni korumalı sayfa eklerken `proxy.ts` içindeki `PROTECTED` listesine ekleyin. Pydantic'in İngilizce alan hataları arayüzde `auth.feldfehler.*` ile Almanca gösterilir.
- **T05 Auth:** `api/app/auth/` (models, schemas, service, router, deps). passlib yerine doğrudan `bcrypt` kullanıldı (passlib bakımsız). Token çerezi `fluencify_token`. Swagger/araçlar için `Authorization: Bearer` da kabul ediliyor. Kayıt sonrası otomatik giriş var. 16 test: `api/tests/test_auth.py`, `test_health.py`.
- **T04 Next.js:** **Next 16.5** (React 19.3, Tailwind 4, Turbopack, Cache Components açık). `web/AGENTS.md` uyarısı ciddi: API'ler eğitim verisinden farklı olabilir, kod yazmadan önce `web/node_modules/next/dist/docs/` okunmalı. shadcn/ui `base-nova` stili (Radix değil **Base UI** tabanlı, `cn` paketi shadcn'in kendi paketi). Sayfalar `(auth)` ve `(app)` route group'larında. **Dikkat:** `(app)` altındaki sayfalar için Next dev modunda nedeni bulunamayan bir "instant-unrendered-segment" uyarısı çıkıyordu (layout boşken bile). `next.config.ts` → `experimental.instantInsights.validationLevel: "manual-warning"` ile susturuldu; P15'te tekrar bakılabilir. `LayoutProps` gibi üretilen tipler yerine açık tipler kullanıldı (CI'da `tsc` typegen olmadan çalışsın diye).
- **T01–T03 Altyapı:** `docker compose up --build` 5 servisi açar. API açılırken `alembic upgrade head` otomatik çalışır. Test veritabanı `fluencify_test`, `infra/db/init/01-test-db.sql` ile **yalnızca ilk açılışta** oluşur. Yoksa `docker compose down -v` (veriler silinir!). Testler `docker compose exec api pytest` ile çalışır. Web'in `node_modules` ve `.next` klasörleri ayrı Docker volume'larında durur. `package-lock.json` değişince `web/docker-entrypoint.sh` paketleri yeniden kurar.
