# Fluencify

**TestDaF hazırlık platformu (dijital ve kâğıt tabanlı sürüm)**: Almanca öğrenenleri A1'den TestDaF'ta TDN 4–5 seviyesine taşımayı hedefleyen, Almanca arayüzlü bir web platformu. Okuma, Dinleme, Yazma ve Konuşma'yı gerçek sınav formatında çalıştırır. Yazma ve Konuşma için ücretsiz açık kaynak yapay zekâ modelleriyle geri bildirim verir. Öğretmen modülü, canlı quiz ve kelime kartları yol haritasındadır.

> Türk-Alman Üniversitesi · INF303 Software Engineering Projekt · WiSe 2026/27

## Durum

P01 (temel altyapı) ve P02 (içerik modeli ve alıştırma motoru) tamamlandı: kayıt/giriş, görev kataloğu, 9 item tipiyle alıştırma ve otomatik puanlama çalışıyor. Güncel durum: [docs/STATUS.md](docs/STATUS.md) · İlk demo: **18.12.2026**

## Nereden başlamalı?

| Kim | Ne okumalı |
|---|---|
| Ekibe yeni katılan / Claude ile çalışan | [CLAUDE.md](CLAUDE.md): çalışma ve **Git kuralları** (herkes kendi isminde dalda çalışır) |
| Projeyi anlamak isteyen | [docs/README.md](docs/README.md): doküman ve faz haritası |
| Sıradaki işi arayan | [docs/STATUS.md](docs/STATUS.md) → ilgili `docs/phases/Pxx-*.md` |

## Klasör yapısı

```
docs/
├── README.md, STATUS.md         # harita ve canlı durum
├── 00–06-*.md                   # vizyon, kapsam, içerik modeli, mimari, KI, içerik süreci, demo planı
├── phases/P00…P16-*.md          # faz dosyaları (görevler, kabul kriterleri, devir notları)
├── research/                    # TestDaF sınav analizi
└── ders/                        # ders teslim dokümanları (MS2)
```

```
api/        # FastAPI (Python 3.12): app/, alembic/, tests/
web/        # Next.js (TypeScript): src/app, src/components, messages/de.json
content/    # görev içerikleri (YAML), P02'den itibaren
tools/      # yardımcı scriptler (validate_content.py vb.)
infra/      # veritabanı başlangıç scriptleri
```

## Çalıştırma

Gerekenler: Docker (Mac'te Docker Desktop veya Colima) ve Git.

```bash
cp .env.example .env
docker compose up --build
```

| Adres | Ne |
|---|---|
| http://localhost:3000 | Web arayüzü |
| http://localhost:8000/docs | API dokümantasyonu (Swagger) |
| http://localhost:8000/api/health | Sağlık kontrolü → `{"status":"ok","db":"ok"}` |
| http://localhost:8010 | LanguageTool |

### Arayüz (web) üzerinde kod yazarken

Docker içindeki web sunucusu Mac'te dosya değişikliklerini fark etmiyor; her değişiklikten sonra yeniden başlatmak gerekiyor. Arayüzde çalışırken web'i bilgisayarda doğrudan çalıştırın, diğer servisler Docker'da kalsın:

```bash
docker compose up -d db api worker languagetool   # web hariç her şey
cd web && npm install && npm run dev               # http://localhost:3000, değişiklikler anında görünür
```

Gerekenler: Node.js 24 veya üstü. Docker'daki web açıksa önce `docker compose stop web` (ikisi aynı portu kullanır).

Sık kullanılan komutlar:

```bash
docker compose exec api pytest                 # backend testleri
docker compose exec api ruff check . && docker compose exec api ruff format --check .
docker compose exec api alembic upgrade head   # migrasyonlar (api açılırken otomatik çalışır)
docker compose exec api python -m app.content.validate /content   # content/ altındaki YAML dosyalarını doğrula
python3 tools/validate_content.py              # aynısı Docker'sız (önce: pip install pyyaml pydantic)
docker compose exec api python -m app.content.seed                # içeriği veritabanına yükle (api açılırken otomatik çalışır)
cd web && npm install && npm run lint && npx tsc --noEmit   # frontend kontrolleri (yerelde)
```

- Geliştirme ortamında `content/_examples/` altındaki örnek görevler de yüklenir (`.env` → `CONTENT_INCLUDE_EXAMPLES=true`). Tüm item bileşenlerini görmek için: http://localhost:3000/dev/items (yalnızca geliştirme).
- Biri `api/pyproject.toml` dosyasına paket eklediyse: `docker compose up --build`.
- Biri `web/package.json` dosyasına paket eklediyse web konteyneri açılışta paketleri kendisi kurar. Web'i bilgisayarda çalıştırıyorsanız `cd web && npm install`.
- Docker'daki web'de bir değişiklik görünmüyorsa: `docker compose restart web`.
- Proje harici bir diskteyse (`/Volumes/...`) ve Colima kullanıyorsanız, o diski Colima'ya bağlamanız gerekir (`~/.colima/default/colima.yaml` → `mounts`). Yoksa konteynerler klasörü boş görür.

### Demo durumunu sıfırlama (P07-T02)

Demodan önce tek komutla temiz durum (2–3 sn). **Veritabanındaki bütün hesapları ve sonuçları siler**; yapay zekâ önbelleği (`ai_cache`) korunur.

1. `.env` → `DEMO_MODE=true`, `CONTENT_INCLUDE_EXAMPLES=false`, `DEMO_LERNENDE_PASSWORD=…`, `DEMO_FORTGESCHRITTEN_PASSWORD=…`, `DEMO_LEHRKRAFT_PASSWORD=…` (şifreler en az 8 karakter; öğretmen şifresi boşsa öğretmen hesabı, sınıf ve quiz oluşmaz; e-postalar isteğe bağlı, varsayılanlar `.env.example`'da). Sonra `docker compose up -d` (yeni ayarlar okunsun).
2. Sıfırla:

```bash
docker compose exec api python -m app.demo.reset --yes                 # önbellek korunur
docker compose exec api python -m app.demo.reset --yes --clear-cache   # önbellek de silinir
```

Sonuç: `demo.lernende@example.de` (boş hesap, "Lena") `demo.fortgeschritten@example.de` ("Deniz": 30 günlük geçmiş, 2 simülasyon, hedef TDN 4 + Schreiben TDN 5, sınava 30 gün) ve `demo.lehrkraft@example.de` ("Frau Weber": "TestDaF-Kurs B2", ödevler, 2 quiz). `DEMO_MODE=false` iken ya da `--yes` olmadan hiçbir şey silinmez.

### Demo güvencesi: önbellek ve internetsiz demo (P07-T01)

İnternet ya da kota sorunu olsa da demo çalışsın diye, demodaki yazma (`ex-sch2`) ve konuşma (`ex-spr2`) cevapları önceden yapay zekâdan geçirilip önbelleğe alınır. Hazır cevaplar: `content/demo/answers.yaml`.

```bash
docker compose exec api python -m app.demo.reset --yes      # isteğe bağlı: temiz demo (önbellek korunur)
docker compose exec api python -m app.demo.warm_cache       # internet + API anahtarları gerekir, ~20 sn
docker compose exec api python -m app.demo.warm_cache       # tekrar: "neu im Cache: 0" görünmeli
```

`DEMO_MODE=true` iken yazma ekranında **"Demo-Text einfügen"**, konuşma ekranında **"Demo-Aufnahme senden"** ve **"Audiodatei hochladen"** düğmeleri görünür. Hazır cevap birebir gönderildiği için yanıt önbellekten gelir; internet gerekmez. Mikrofonla yapılan yeni bir kayıt ya da değiştirilmiş bir metin önbellekte olmaz ve internet ister.

### E2E smoke testleri (P07-T03)

Demodaki 5 kritik akışı gerçek bir tarayıcıda (Chromium) dener:
1. Kayıt, çıkış ve giriş
2. LES-3 alıştırması
3. Yazma gönderimi ve geri bildirim
4. SPR-2 konuşma (sahte mikrofon)
5. 2 görevli kısa simülasyon ve sonuç ekranı

Yapay zekâ adımları (yazma, konuşma) tarayıcıda taklit edilir. Bu yüzden testler kota harcamaz ve internet istemez. Testler çalışan yığına karşı koşar.

```bash
docker compose up -d                                                   # yığın çalışıyor olmalı
docker compose exec api python -m app.content.seed --include-examples  # örnek görevler + ex-kurz-sim
cd web
npm ci
npx playwright install chromium     # yalnızca ilk sefer (~150 MB)
npm run test:e2e                     # 5 test, ~20 sn
```

Başka bir adrese karşı çalıştırmak için `E2E_BASE_URL=http://... npm run test:e2e` kullanılır. Hata olursa ekran görüntüsü ve iz `web/test-results/` klasörüne, rapor `web/playwright-report/` klasörüne yazılır (`npx playwright show-report`). Her test `@e2e.example.com` uzantılı bir hesap açar. Bu hesapları silmek için:

```bash
docker compose exec db psql -U fluencify -d fluencify -c "DELETE FROM users WHERE email LIKE '%@e2e.example.com';"
```

## Teknoloji

Next.js · FastAPI · PostgreSQL · Docker Compose · LanguageTool · Whisper · Piper TTS · ücretsiz kotalı açık LLM'ler
