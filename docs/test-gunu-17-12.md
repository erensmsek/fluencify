# Test günü · 17.12.2026 · 13:00–18:00

Kod dondurmadan (12:00) sonra platformun **tamamı** baştan sona test edilir. Herkes **başkasının yaptığı** modülleri test eder. eren sunumu hazırlıyor, yigithan hata düzeltmeye hazır bekliyor; ikisi test etmez.

## 1. Hazırlık (13:00'e kadar, herkes)

1. Kendi bilgisayarında güncel `main`'i al ve uygulamayı aç:
   ```bash
   git checkout main && git pull
   docker compose up -d --build
   docker compose exec api python -m app.demo.reset --yes
   ```
   Son satırda `FEHLER` yazmamalı. Yazıyorsa ekran görüntüsünü gruba at.
2. `.env`'de kendi ücretsiz anahtarların (LLM, STT) dolu olmalı. Schreiben ve Sprechen geri bildirimi bunlar olmadan gelmez (P23 §5).
3. **Hesaplar** (şifreler eren'den, grupta özel mesajla):
   - `demo.lernende@example.de`: boş öğrenci hesabı
   - `demo.fortgeschritten@example.de`: dolu öğrenci hesabı ("Deniz", sonuçlar ve simülasyonlar var)
   - `demo.lehrkraft@example.de`: öğretmen ("TestDaF-Kurs B2", katılım kodu `B2KURS`)
   - Gerekirse kendin yeni bir hesap aç (`/register`).
4. Masaüstünde Chrome kullan. Her bölümün sonunda aynı sayfalara telefondan da bak: tarayıcıyı daralt (375 px) veya gerçek telefon kullan.

## 2. Kim neyi test ediyor

| Kişi | Test ettiği alan | Kimin işi | Gerekenler |
|---|---|---|---|
| **kayra** | Schreiben · Kâğıt TestDaF · Sunum modu | erenbag, ali | LLM anahtarı |
| **erenbag** | Sıfırdan kurulum · Öğretmen modülü · Canlı quiz | eren, yigithan | 2–3 telefon, aynı Wi-Fi |
| **mert** | Kayıt, giriş, profil · Seviye testi · Konu anlatımları | eren, emir | Yeni hesap, telefon |
| **emir** | Kelime kartları · "Heute" · Hören · Sprechen | mert, kayra | Kulaklık, mikrofon, STT anahtarı; Chrome + Firefox |
| **ali** | Üben (Lesen, Wortschatz, Grammatik) · Prüfungssimulation · Fortschritt · Genel görünüm | eren | Masaüstü + telefon |

## 3. Kontrol listeleri

Her maddede **ne yapacağın** ve **ne görmen gerektiği** yazıyor. Beklenenden farklı bir şey görürsen §4'e göre not et.

### kayra: Schreiben, Kâğıt TestDaF, Sunum modu

**Schreiben** (`demo.fortgeschritten`)
- [ ] Üben → Schreiben → bir SCH-1 görevi aç. Görev metni ve yazma alanı görünüyor, kelime sayacı yazdıkça artıyor.
- [ ] Bir SCH-2 görevi aç. Metin ve grafik görünüyor, "Daten als Tabelle anzeigen" tabloyu açıyor.
- [ ] 150+ kelimelik bir metin yaz ve gönder. "Text wird abgegeben → geprüft → Feedback wird erstellt" adımları sırayla ilerliyor, en fazla ~1 dakikada geri bildirim geliyor.
- [ ] Geri bildirim ekranı: işaretli hatalar metnin içinde, kriter puanları, tahmini TDN ve **"KI-Einschätzung"** etiketi görünüyor. Bir hataya tıklayınca açıklama açılıyor.
- [ ] "Feedback melden" ile bir bildirim gönder, onay mesajı çıkıyor.
- [ ] Telefonda (375 px) SCH-2'de "Zum Schreibfeld springen ↓" bağlantısı yazma alanına kaydırıyor.

**Kâğıt TestDaF** (`demo.fortgeschritten`)
- [ ] Profil → hazırlanılan sürümü "Papierbasierter TestDaF" yap. Üben ve Prüfung sayfalarında "Sie sehen Aufgaben für: Papierbasierter TestDaF" yazıyor, liste değişiyor (LV/HV görevleri).
- [ ] Prüfung → kâğıt sınavını başlat. Bölüm süresi sayıyor, sorular arasında ileri geri gidilebiliyor, sonda "Übertragen" (cevap aktarma) adımı var.
- [ ] Sınavı bitir, sonuç sayfası açılıyor.
- [ ] Profilden tekrar "Digitaler TestDaF"e dön (diğerlerini etkilemesin).

**Sunum modu** (`demo.lehrkraft`)
- [ ] Bir görevde "Präsentieren"e bas. Tam ekran, büyük yazı; önce metin, sonra sorular adım adım geliyor.
- [ ] Klavye kısayolları (ok tuşları, çözümü gösterme) çalışıyor, çözüm ancak istenince açılıyor.
- [ ] Hören görevinde sesi başlatıp durdurabiliyorsun.

### erenbag: Sıfırdan kurulum, Öğretmen modülü, Canlı quiz

**Sıfırdan kurulum** (demo bilgisayarı provası)
- [ ] Repoyu boş bir klasöre yeniden klonla, `.env.example`'dan `.env` oluştur (anahtarlar ve `DEMO_*` şifreleri), `docker compose up -d --build`.
- [ ] `docker compose exec api alembic upgrade head` hatasız, `python -m app.demo.reset --yes` çıktısında `FEHLER` yok.
- [ ] `CONTENT_INCLUDE_EXAMPLES=false` iken katalogda ve Prüfung'da "(Beispiel)" görev yok.
- [ ] Kurulumda takıldığın her adımı not et (sunum günü eren aynısını yapacak).

**Öğretmen modülü** (`demo.lehrkraft`)
- [ ] Menüde "Meine Klassen" var. "TestDaF-Kurs B2"de 9 öğrenci ve katılım kodu görünüyor.
- [ ] Yeni bir sınıf oluştur, kod üretiliyor. Başka bir tarayıcıda/gizli pencerede `demo.lernende` ile `/klassen/beitreten`'den bu kodla katıl. Öğretmen ekranında öğrenci listesinde görünüyor.
- [ ] Yeni sınıfa bir ödev (Hausaufgabe) ata. Öğrenci tarafında "Hausaufgaben"de görünüyor, çözünce öğretmenin sonuç tablosuna düşüyor.
- [ ] Sonuç tablosu: öğrenci × ödev, puanlar ve boş hücreler doğru.

**Canlı quiz** (`demo.lehrkraft` + telefonlar)
- [ ] Bilgisayarda uygulamayı **IP adresiyle** aç (`http://<IP>:3000`, `.env`'de `ALLOWED_DEV_ORIGINS=<IP>`). Live-Quiz → "Wortschatz B2" → "Live starten".
- [ ] Tahtada PIN ve QR var. 2–3 telefonla QR'ı okut: doğrudan "Spielname" ekranı açılıyor. (iPhone varsa Safari ile de dene.)
- [ ] Katılanlar tahtada görünüyor. "Quiz starten" → telefonlarda soru ve 4 renkli düğme, geri sayım.
- [ ] Cevap ver: telefonda anında "Richtig!/Falsch", puan ve sıra. Tahtada sıralama tablosu.
- [ ] 6 sorunun hepsini bitir, sonda kazanan ekranı. "Quiz beenden" çalışıyor.
- [ ] Sınıf üyesi öğrenci (`demo.fortgeschritten`) panelde "Live-Quiz beitreten" kartından PIN'siz katılabiliyor.
- [ ] Yeni bir quiz oluştur (başlık, süre, soru seçimi), listede çıkıyor.

### mert: Kayıt ve profil, Seviye testi, Konu anlatımları

**Kayıt, giriş, profil** (yeni hesap)
- [ ] `/register` ile yeni hesap aç. Panelde "Hallo, <adın>!" görünüyor, seviye testi öneriliyor (zorunlu değil, "Später machen" var).
- [ ] Boş panel: yönlendirme metinleri var, boş/kırık kutu yok.
- [ ] "Abmelden" → `/login`'e dönüyor. Yanlış şifreyle giriş: Almanca, anlaşılır hata mesajı. Doğru şifreyle giriş: panel.
- [ ] Profil: hedef TDN ve sınav tarihi kaydediliyor, sayfayı yenileyince duruyor. Panelde "Ihr Ziel" ve "Noch … Tage bis zur Prüfung" güncelleniyor.

**Seviye testi (Einstufungstest)** (yeni hesap)
- [ ] Menü → Einstufungstest → başlat. İlerleme çubuğu var, test sırasında doğru/yanlış gösterilmiyor.
- [ ] Testi bitir: tahmini seviye (A1–C1) ve kısa açıklama. Profilde sonuç ve tarih görünüyor, panelde "Einstufungstest machen" kartı artık yok.
- [ ] Testi yarıda bırakıp sayfayı yenile: kaldığın yerden devam ediyor ya da anlaşılır bir mesaj var.

**Konu anlatımları (Erklärungen)**
- [ ] Menü → Erklärungen: liste, arama ("Konnektoren" gibi) çalışıyor, sonuç yoksa "keine Ergebnisse" türü bir mesaj.
- [ ] Bir anlatımı aç: bloklar, örnekler okunaklı. Sondaki mini kontrolü çöz; yanlışta ilgili bloğa dönüş bağlantısı var.
- [ ] "Jetzt üben" ilgili alıştırmayı açıyor. Üben → Grammatik'ten anlatıma bağlantı çalışıyor.
- [ ] Hepsini telefonda (375 px) da kontrol et.

### emir: Kelime kartları, "Heute", Hören, Sprechen

**Kelime kartları** (`demo.fortgeschritten` ve yeni hesap)
- [ ] Menü → Karteikarten: 6 deste, "neu" ve "fällig" sayıları görünüyor.
- [ ] Bir destede "Wiederholen": kartı çevir (Boşluk), "Gewusst"/"Nochmal" (1/2). "Nochmal" kartı sıraya geri dönüyor, bitince özet.
- [ ] "Lernen": kart çevirme, ←/→ ile gezinme.
- [ ] Telefonda (375 px) taşma yok, düğmeler parmakla rahat basılıyor.

**"Heute für Sie"** (yeni hesap ve `demo.fortgeschritten`)
- [ ] Yeni hesapta panelde 2 öneri: ilk kelime kartları ve ilk okuma görevi; "Starten" doğru sayfayı açıyor.
- [ ] Dolu hesapta öneriler farklı (fällig kartlar, zayıf beceri). Seri rozeti ("… Tage in Folge") görünüyor.

**Hören** (`demo.fortgeschritten`, kulaklık)
- [ ] Üben → Hören → HOE-1, HOE-4, HOE-6, HOE-7'den birer görev çöz. Ses çalıyor, sorular sesle eşleşiyor, cevaptan sonra çözüm ve transkript görünüyor.
- [ ] Prüfung/tek dinleme modunda ses yalnızca bir kez çalınabiliyor, soruları önceden okuma süresi var.

**Sprechen** (`demo.fortgeschritten`, mikrofon, **Chrome ve Firefox**)
- [ ] SPR-1, SPR-2, SPR-3'ten birer görev. Hazırlık geri sayımı (SPR-2'de 45 sn) → kayıt otomatik başlıyor → süre dolunca duruyor.
- [ ] Mikrofon iznini reddet: Almanca, tarayıcıya göre yol gösteren uyarı çıkıyor.
- [ ] Gönderimden sonra transkript, akıcılık bilgileri, rubrik puanları ve **"KI-Einschätzung"** etiketi görünüyor.

### ali: Üben, Prüfungssimulation, Fortschritt, genel görünüm

**Üben** (`demo.fortgeschritten`)
- [ ] Katalog: Lesen, Hören, Schreiben, Sprechen, Wortschatz, Grammatik sekmeleri; Aufgabentyp ve Niveau filtreleri listeyi değiştiriyor, görev sayısı güncelleniyor.
- [ ] Lesen: LES-1'den LES-7'ye kadar her tipten bir görev çöz. Cevaptan sonra doğru/yanlış, çözüm ve açıklama; strateji kartı açılıyor. LES-7'de grafik okunaklı.
- [ ] Wortschatz (GEN-MATCH eşleştirme) ve Grammatik alıştırmalarından birer tane.
- [ ] Sol altta kırmızı "Issue" uyarısı hiçbir sayfada çıkmıyor.

**Prüfungssimulation**
- [ ] Prüfung → "Lesen – Simulation" başlat. Süre sayacı, sabit sıra, geri dönülemiyor; görev süresi dolunca otomatik geçiyor.
- [ ] Sayfadan çıkıp geri gel: süre devam etmiş, kaldığın yerden sürüyor.
- [ ] Bitir: ham puan, 0–20 tahmini puan, TDN bandı, görev tipine göre sonuç ve çözümler.

**Fortschritt**
- [ ] Menü → Fortschritt: beceri grafikleri, en zayıf görev tipleri, son sonuçlar. Yeni simülasyonun sonucu burada da görünüyor.

**Genel görünüm** (eren'in UI cilası)
- [ ] Geniş ekranda (≥ 1280 px) üst menü tek satırda, logo ile "Üben" üst üste binmiyor. Daha dar pencerede ☰ menü açılıp kapanıyor.
- [ ] Bütün menü sayfalarında başlık, boşluklar ve düğme stilleri tutarlı; İngilizce veya Türkçe kalmış metin yok.
- [ ] Telefonda (375 px) panel, katalog, görev ve sonuç sayfalarında yatay taşma yok.

## 4. Hata bildirme

- Her hatayı **[P07 Devir notları](phases/P07-demo-hazirligi.md)** bölümüne şu biçimde yaz: `17.12 · <adın> · <sayfa> · <ne yaptın> → <ne oldu> (beklenen: …) · önem: kritik / orta / küçük`. Ekran görüntüsünü gruba at.
- **Kritik** = demoyu bozuyor (sayfa açılmıyor, düğme çalışmıyor, yanlış sonuç, demo verisi eksik). Bunlar hemen gruba yazılır.
- Kod 12:00'de dondu: **yalnızca kritik hatalar** düzeltilir. Düzeltmeyi modülün sahibi yapar (öğretmen modülü, quiz ve demo verisi: yigithan), eren birleştirir. Orta ve küçük hatalar demodan sonraya kalır.
- 18:00'de herkes kendi listesinin sonuna "Bitti: x/y madde, z hata" yazar.
