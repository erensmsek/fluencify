# Fluencify · Sunum rehberi (18.12.2026)

Sunumda hangi hesabın ne için kullanıldığını, hesap bilgilerinin nerede durduğunu ve sunum bilgisayarının nasıl hazırlanacağını anlatır. Ayrıntılı demo planı: [docs/06-demo-plani.md](docs/06-demo-plani.md). 17.12 test günü: [docs/test-gunu-17-12.md](docs/test-gunu-17-12.md).

## 1. Demo hesapları

Bütün kişiler ve e-postalar kurgusaldır (`example.de`). Hesaplar ve verileri her `app.demo.reset` çalıştırıldığında aynı şekilde yeniden kurulur (sabit tohum).

| Hesap | E-posta | Kim | İçinde ne var | Sunumda nerede |
|---|---|---|---|---|
| **Lena** | `demo.lernende@example.de` | Yeni öğrenci | Boş hesap: geçmiş yok, panel yönlendirme metinleriyle, seviye testi önerisi, "Heute für Sie"da ilk adımlar | Açılış: "yeni gelen öğrenci ne görür?" (kayıt → panel, Einstufungstest önerisi) |
| **Deniz** | `demo.fortgeschritten@example.de` | İlerlemiş öğrenci (B2, hedef TDN 4, sınav tarihi var) | 30 günlük alıştırma geçmişi, KI-Einschätzung'lu Schreiben/Sprechen sonuçları, **2 Lesen simülasyonu** (12/35 → 22/35, görev tipine göre sonuç, LES-3/LES-5 "Hier lohnt sich Üben"), kelime kartı tekrarları ve seri, seviye testi sonucu, okunmuş konu anlatımları, kâğıt TestDaF sonucu, "TestDaF-Kurs B2" sınıfı üyeliği ve ödevleri | Sunumun ana hesabı: Lesen, Hören, Schreiben, Sprechen, simülasyon sonucu, Fortschritt, Karteikarten, Heute |
| **Frau Weber** | `demo.lehrkraft@example.de` | Öğretmen | "TestDaF-Kurs B2" sınıfı (katılım kodu **`B2KURS`**), 8 kurgusal öğrenci + Deniz, 5 ödev (Lesen süresi geçmiş, Schreiben, Hören açık, Sprechen, yeni Prüfungssimulation) ve sonuçları, 2 canlı quiz ("Konnektoren – Wiederholung", "Wortschatz B2") | Öğretmen modülü, canlı quiz, sunum modu ("Präsentieren") |

Sınıftaki 8 öğrencinin (Mira Hoffmann, Can Demir, Elif Yıldız …) **şifresi yoktur**, onlarla giriş yapılamaz; yalnızca öğretmen ekranında sonuçlarıyla görünürler.

### Şifreler nerede?

- Şifreler **koda yazılı değildir**. Sunum bilgisayarındaki `.env` dosyasında durur:
  ```
  DEMO_LERNENDE_PASSWORD=...
  DEMO_FORTGESCHRITTEN_PASSWORD=...
  DEMO_LEHRKRAFT_PASSWORD=...
  ```
  En az 8 karakter. Şifreleri **eren** belirler ve ekibe grupta **özel mesajla** iletir. `.env` asla commit edilmez.
- `DEMO_LEHRKRAFT_PASSWORD` boşsa öğretmen hesabı **hiç oluşturulmaz** (sınıf, ödevler ve quiz de gelmez). Satır `.env.example`'da var, değeri doldurulmalı.
- E-postalar isteğe bağlı olarak `DEMO_*_EMAIL` ile değiştirilebilir; varsayılanlar yukarıdaki tablodadır.
- Şifre `.env`'de değiştirilirse `app.demo.reset` yeniden çalıştırılmalıdır.

## 2. Sunum bilgisayarının hazırlığı

> **Bir gün önceden dene.** Boş bir bilgisayarda ilk `docker compose up -d --build` paketleri indirir ve önbellekli kurulumdan (≈1 dk) çok daha uzun sürer; sunum sabahına bırakma. Fluencify bilgisayarda başka bir klasörde de çalışıyorsa önce orada `docker compose down` çalıştır, yoksa 3000/8000 portları çakışır. (Test günü sıfırdan kurulum notları: P07 Devir notları, 17.12 erenbag.)

1. Güncel `main`:
   ```bash
   git checkout main && git pull
   ```
2. `.env`'de şunlar olmalı:
   ```
   DEMO_MODE=true
   CONTENT_INCLUDE_EXAMPLES=false
   AI_CACHE_ENABLED=true
   DEMO_LERNENDE_PASSWORD=...
   DEMO_FORTGESCHRITTEN_PASSWORD=...
   DEMO_LEHRKRAFT_PASSWORD=...
   ```
   Ayrıca kendi ücretsiz LLM ve STT anahtarların dolu olmalı (P23 §5). `CONTENT_INCLUDE_EXAMPLES=false` iken katalogda "(Beispiel)" görev görünmez.
3. Uygulamayı başlat ve demo verisini kur (çıktıda `FEHLER` olmamalı):
   ```bash
   docker compose up -d --build
   ```
   ```bash
   docker compose exec api python -m app.demo.reset --yes
   ```
4. Yapay zekâ önbelleğini ısıt (demo düğmelerinin cevapları internetsiz de gelsin; `ex-…` satırlarının "übersprungen" yazması normal):
   ```bash
   docker compose exec api python -m app.demo.warm_cache
   ```
5. Canlı quiz telefonla gösterilecekse uygulamayı IP adresiyle aç (`http://<IP>:3000`) ve `.env`'de `ALLOWED_DEV_ORIGINS=<IP>` yaz. Bilgisayar ve telefonlar aynı Wi-Fi'da olmalı.
6. Chrome kullan, mikrofon iznini önceden ver, yedek ekran kaydı videosunu hazır tut.

## 3. Sunum akışı (~10 dk)

| Dk | Adım | Hesap | Nerede / ne gösterilir |
|---|---|---|---|
| 0:00 | Problem ve fikir | — | 1 slayt: TDN 4 şartı, üretken becerilerde geri bildirim eksikliği |
| 1:00 | İlk giriş | Lena | Panel: Almanca arayüz, boş panelde yönlendirme, Einstufungstest önerisi |
| 2:00 | Lesen alıştırması | Deniz | Üben → Lesen → LES-3: cevap → çözüm ve açıklama, strateji kartı |
| 3:00 | Hören | Deniz | Üben → Hören → HOE-6: tek dinleme, soruları önceden okuma süresi |
| 4:00 | Schreiben | Deniz | Üben → Schreiben → **"Lehrveranstaltungen im Netz"** (`sch2-0002`) → "Demo-Text einfügen" → KI-Einschätzung: işaretli hatalar, kriter puanları |
| 6:00 | Sprechen | Deniz | Üben → Sprechen → **"Bachelorarbeit: Firma oder Uni?"** (`spr2-0002`) → hazırlık → "Demo-Aufnahme senden" (yedek) → transkript, akıcılık, rubrik |
| 8:00 | Simülasyon sonucu | Deniz | Prüfung / Fortschritt → "Lesen – Simulation 1": 0–20 tahmini puan, TDN bandı, görev tipine göre sonuç, "Lösungen ansehen" |
| 9:00 | İlerleme | Deniz | Fortschritt: beceri grafiği, en zayıf görev tipleri, iki simülasyon arasındaki gelişme |
| 9:30 | Öğretmen (zaman kalırsa) | Frau Weber | Meine Klassen → TestDaF-Kurs B2 → ödev sonuç tablosu; Live-Quiz "Wortschatz B2" telefonlarla |
| — | Yol haritası | — | 1 slayt |

Notlar:
- Schreiben ve Sprechen için demo düğmeleri yalnızca `DEMO_MODE=true` iken görünür ve önbellekten cevap verir. Canlı kayıt riskliyse "Demo-Aufnahme senden" kullan.
- Bütün yapay zekâ puanları ekranda "KI-Einschätzung" olarak görünür; sunumda da öyle anlat.
- Frau Weber'in `/dashboard` sayfasında öğrenciye yönelik "Sie haben noch keine Aufgabe abgegeben." metni çıkabilir (bilinen sorun). Öğretmen bölümüne doğrudan **Meine Klassen**'den gir.
- Sunumdan hemen önce `app.demo.reset` tekrar çalıştırılabilir (~3 sn); prova sırasında oluşan veriler silinir, önbellek korunur.

## 4. 17.12 test günü (13:00–18:00)

eren sunumu hazırlar, yigithan kritik hataları düzeltmeye hazır bekler; ikisi test etmez. Test eden 5 kişi ve alanları (ayrıntılı kontrol listeleri: [docs/test-gunu-17-12.md](docs/test-gunu-17-12.md) §3):

| Kişi | Test ettiği alan | Kullandığı hesap |
|---|---|---|
| **kayra** | Schreiben · Kâğıt TestDaF · Sunum modu | Deniz, Frau Weber |
| **erenbag** | Sıfırdan kurulum · Öğretmen modülü · Canlı quiz | Frau Weber, Lena, Deniz + 2–3 telefon |
| **mert** | Kayıt, giriş, profil · Seviye testi · Konu anlatımları | Yeni hesap (`/register`) |
| **emir** | Kelime kartları · "Heute" · Hören · Sprechen | Deniz, yeni hesap |
| **ali** | Üben · Prüfungssimulation · Fortschritt · Genel görünüm | Deniz |

Herkes önce kendi bilgisayarında §2'deki 1–4. adımları yapar (şifreler eren'den özel mesajla). Hatalar [P07 Devir notları](docs/phases/P07-demo-hazirligi.md)'na yazılır; kod 12:00'de dondu, yalnızca **kritik** hatalar düzeltilir.

**Dikkat:** Simülasyon veya kâğıt sınav gibi testler Deniz'in verisini değiştirir. Testten sonra ve sunumdan önce `app.demo.reset` mutlaka yeniden çalıştırılmalıdır.
