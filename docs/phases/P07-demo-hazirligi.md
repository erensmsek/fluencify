# P07 – Demo Hazırlığı ve Sağlamlaştırma

**Durum:** Bekliyor · **Hedef:** Demo (18.12.2026) · **Önerilen pencere:** 16–17.12 (kod dondurma 17.12 12:00)

## Amaç

Demonun canlıda internet, kota veya hata yüzünden aksamamasını sağlamak. İçeriği ve arayüzü cilalamak. Demo senaryosunu prova etmek. Final ders dokümanı için gerekli kanıtları (test sonuçları, ekran görüntüleri) toplamak.

## Ön koşullar

P03, P04, P05, P06'nın "M" görevleri.

## Görevler

- [ ] **P07-T01 – Demo güvencesi (F-91)**
  - **Ne:**
    - `DEMO_MODE=true` davranışını doğrula: önbellekte yanıt varsa API çağrılmaz.
    - `tools/warm_cache.py`: demo senaryosundaki yazma ve konuşma görevlerinin önceden hazırlanmış cevaplarını gateway'den geçirip önbelleğe alır.
    - Demo konuşma kaydı için yedek ses dosyası yükleme seçeneği (yalnızca demo modunda).
  - **Kabul:** İnternet kapalıyken demo senaryosunun tamamı önbellekle çalışıyor.

- [x] **P07-T02 – Demo verisi ve sıfırlama**
  - **Ne:** `tools/demo_reset.py` (veya `make demo-reset`): veritabanını sıfırlar, migrasyonları uygular, içeriği yükler, demo hesaplarını oluşturur. Hesaplar: `demo.lernende` boş hesap; `demo.fortgeschritten` 2 haftalık sahte geçmişi olan ve paneli dolu hesap. Şifreler `.env` dosyasında tutulur.
  - **Kabul:** Tek komutla 2 dakikadan kısa sürede temiz demo durumu oluşuyor.

- [ ] **P07-T03 – E2E smoke testleri (Playwright)**
  - **Ne:** 5 kritik akış:
    1. Kayıt ve giriş
    2. LES-3 alıştırması
    3. SCH-1 gönderimi → geri bildirim (mock'lu gateway)
    4. SPR-2 (sahte ses dosyasıyla)
    5. 2 görevli kısa simülasyon → sonuç ekranı

    CI'da veya en azından yerelde çalıştırılır.
  - **Kabul:** 5 test yeşil, nasıl çalıştırılacağı kök README'de.

- [ ] **P07-T04 – İçerik son kontrolü**
  - **Ne:** Demoda kullanılacak tüm görevleri bir TestDaF deneyimli üye baştan sona çözer. Yazım, ses ve cevap anahtarı hatalarını düzeltir. `review_status` değerini `approved` yapar.
  - **Kabul:** Demo görevlerinin hepsi `approved`. Düzeltme listesi Devir notlarında.

- [ ] **P07-T05 – Hata temizliği ve arayüz cilası**
  - **Ne:** Herkes 30 dakika serbest test yapar. Bulunan hatalar önem sırasıyla giderilir. Kontrol listesi:
    - Yükleniyor durumları
    - Boş durumlar
    - Hata mesajlarının Almanca ve anlaşılır olması
    - Mobil görünüm
    - Tutarlı terimler (README sözlüğü)
    - Odak ve klavye erişimi
  - **Kabul:** Açık "kritik" hata yok. Kalan bilinen sorunlar Devir notlarında.

- [ ] **P07-T06 – Demo senaryosu ve prova**
  - **Ne:** [06-demo-plani.md §4](../06-demo-plani.md#4-demo-senaryosu-taslak-10-dakika) senaryosunu kesinleştir (kim konuşur, hangi hesap, hangi görev). 2 tam prova yapılır, süre tutulur. Sunum slaytları (problem, mimari, yol haritası) hazırlanır.
  - **Kabul:** 2 prova ≤ 10 dk'da hatasız tamamlandı.

- [ ] **P07-T07 – Yedek video**
  - **Ne:** Demo senaryosunun tamamının ekran kaydı (sesli anlatımla). Canlı demo aksarsa gösterilir.
  - **Kabul:** Video sunum bilgisayarında ve bulutta.

- [ ] **P07-T08 – Dokümantasyon kanıtları**
  - **Ne:** Final ders dokümanı için toplananlar:
    - Test ve coverage raporu
    - NFA ölçümleri (geri bildirim süresi, sayfa yükleme)
    - Ekran görüntüleri
    - Kalibrasyon sonuçları (P04-T02)
    - MS2'den kapsam değişikliklerinin gerekçesi ([01 sonu](../01-urun-kapsami.md#ms2-dokümanına-göre-değişenler))

    Hepsi `docs/final/` altına konur.
  - **Kabul:** Klasör dolu ve final dokümana aktarılmaya hazır.

## Fazın kabul kriterleri

- Demo, internet veya kota sorunu yaşansa bile senaryoya uygun şekilde, 10 dakikada sorunsuz gösterilebilir.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-12 · erenbag · P07-T02: demo verisi ve sıfırlama

- **Komut:** `docker compose exec api python -m app.demo.reset --yes` (kısayol `tools/demo_reset.py`). Kod `api/app/demo/reset.py`. Yalnızca `DEMO_MODE=true` ve iki demo şifresi `.env`'de varken çalışır (`DEMO_LERNENDE_PASSWORD`, `DEMO_FORTGESCHRITTEN_PASSWORD`, ≥ 8 karakter; e-postalar `DEMO_*_EMAIL`, varsayılan `demo.lernende@example.de`, `demo.fortgeschritten@example.de`). `--yes` olmadan çıkar.
- **Adımlar:** aynı veritabanındaki diğer bağlantılar kapatılır (API/worker bağlantıları `pool_pre_ping` ile kendini yeniler) → `DROP SCHEMA public CASCADE` → `alembic upgrade head` → içerik yüklenir (örnekler dahil: demo şimdilik `content/_examples` görevleriyle) → hesaplar. **`ai_cache` korunur** (P07-T01'de ısıtılan yanıtlar sıfırlamada kaybolmasın); `--clear-cache` ile o da silinir.
- **Hesaplar:** `demo.lernende` boş ("Lena"). `demo.fortgeschritten` ("Deniz"): `app.progress.demo_data` ile 30 günlük geçmiş (29 sonuç, 2 simülasyon), hedef TDN 4 + Schreiben TDN 5, sınav 30 gün sonra, öz değerlendirme B2; böylece P06-T07 hedef kutusu demoda dolu görünür. Faz dosyasındaki "2 haftalık geçmiş" yerine 30 gün: panel son 30 günü gösteriyor.
- **Ölçüm (12.12, Docker, geçici veritabanı):** 2,1–2,6 sn (komutun tamamı ~7 sn), iki kez art arda çalıştırıldı; iki hesapla API'den giriş ve ilerleme özeti doğrulandı. `DEMO_MODE=false` → çıkış kodu 2, hiçbir şey silinmedi.
- **Testler:** `api/tests/test_demo_reset.py` (7): DEMO_MODE/şifre kontrolü, `--yes` zorunlu, tam sıfırlama (eski hesap silinir, önbellek korunur, şifreler doğru, dolu/boş hesap, sürüm 0009), `--clear-cache`, sonrasında engine kullanılabilir.
- **Demo günü:** `.env`'e şifreleri yaz → `docker compose up -d` → reset → (P07-T01) önbellek ısıtma. Şifreleri sunum yapacak kişiye özelden ilet.
