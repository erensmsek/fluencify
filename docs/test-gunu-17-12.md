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
2. `.env`'de kendi ücretsiz anahtarların (LLM, STT) dolu olmalı. Ayrıca `DEMO_LERNENDE_PASSWORD`, `DEMO_FORTGESCHRITTEN_PASSWORD` ve `DEMO_LEHRKRAFT_PASSWORD` satırları eren'in verdiği şifrelerle dolu olmalı (`DEMO_LEHRKRAFT_PASSWORD` `.env.example`'da yok, elle ekle; boşsa öğretmen hesabı, sınıf ve quiz oluşmaz). `CONTENT_INCLUDE_EXAMPLES=false` yap. Schreiben ve Sprechen geri bildirimi bunlar olmadan gelmez (P23 §5).
3. **Hesaplar** (şifreler eren'den, grupta özel mesajla):
   - `demo.lernende@example.de`: boş öğrenci hesabı
   - `demo.fortgeschritten@example.de`: dolu öğrenci hesabı ("Deniz", sonuçlar ve simülasyonlar var)
   - `demo.lehrkraft@example.de`: öğretmen ("TestDaF-Kurs B2", katılım kodu `B2KURS`)
   - Gerekirse kendin yeni bir hesap aç (`/register`).
4. Masaüstünde Chrome kullan. Her bölümün sonunda aynı sayfalara telefondan da bak: tarayıcıyı daralt (375 px) veya gerçek telefon kullan.

## 2. Kim neyi test ediyor

| Kişi | Test ettiği alan | Kimin işi | Gerekenler |
|---|---|---|---|
| **kayra** | Schreiben · Kâğıt TestDaF · Sunum modu · **Demo modu ve sunum provası** | erenbag, ali, eren | LLM anahtarı, `DEMO_MODE=true` |
| **erenbag** | Sıfırdan kurulum · Öğretmen modülü · Canlı quiz · **Frau Weber'in demo verisi** | eren, yigithan | 2–3 telefon, aynı Wi-Fi |
| **mert** | Giriş sayfası, kayıt, giriş, profil · **Erişim ve hata sayfaları** · Seviye testi · Konu anlatımları · **GEN alıştırmaları (A1–C1)** · **Lena** | eren, emir | Yeni hesap, telefon |
| **emir** | Kelime kartları · "Heute" · Hören · Sprechen · **Farklı tarayıcılar** | mert, kayra | Kulaklık, mikrofon, STT anahtarı; Chrome + Firefox (+ varsa Safari) |
| **ali** | Üben (Lesen, Wortschatz, Grammatik) · Prüfungssimulation · Fortschritt · **Deniz'in demo verisi** · Genel görünüm | eren, yigithan | Masaüstü + telefon |

Kalın yazılanlar 17.12 11:00'de eklendi (PR #43 sonrası, test edilmemiş alan kalmasın diye). Bütün sayfaların kime düştüğü: §5.

## 3. Kontrol listeleri

Her maddede **ne yapacağın** ve **ne görmen gerektiği** yazıyor. Beklenenden farklı bir şey görürsen §4'e göre not et.

### kayra: Schreiben, Kâğıt TestDaF, Sunum modu, Demo modu ve prova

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
- [ ] Bir Schreiben ve bir Sprechen görevinde de "Präsentieren": görev metni/grafik okunaklı, kırık ekran yok.

**Demo modu** (`.env`'de `DEMO_MODE=true`, `CONTENT_INCLUDE_EXAMPLES=false`, reset + `warm_cache` yapılmış; `demo.fortgeschritten`)
- [ ] Katalogda ve Prüfung'da hiçbir yerde "(Beispiel)" yok.
- [ ] Schreiben "Lehrveranstaltungen im Netz" (`sch2-0002`): "Demo-Text einfügen" metni yapıştırıyor, gönderince KI-Einschätzung geliyor.
- [ ] Sprechen "Bachelorarbeit: Firma oder Uni?" (`spr2-0002`): "Demo-Aufnahme senden" ile ses gönderiliyor, transkript ve KI-Einschätzung geliyor. Sesi bir kez dinle: anlaşılır mı?
- [ ] **Wi-Fi'ı kapat**, aynı iki görevi demo düğmeleriyle tekrar gönder: geri bildirim yine geliyor (önbellekten). Sonra Wi-Fi'ı aç.
- [ ] `DEMO_MODE=false` iken (api'yi yeniden başlat) demo düğmeleri görünmüyor.

**Sunum provası** ([SUNUM.md](../SUNUM.md) §3, saat tut)
- [ ] Akışı baştan sona bir kez oyna: Lena paneli → LES-3 → HOE-6 → Schreiben → Sprechen → simülasyon sonucu → Fortschritt → Frau Weber sınıfı. Her adımın süresini yaz, 10 dakikayı aşan yer var mı?
- [ ] Takıldığın, yavaş açılan veya sunumda tuhaf duracak her ekranı not et.

### erenbag: Sıfırdan kurulum, Öğretmen modülü, Canlı quiz, Frau Weber'in verisi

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
- [ ] Bir telefonla QR yerine `/quiz` sayfasından PIN'i elle gir. Yanlış PIN: anlaşılır hata. Quiz başladıktan sonra katılmaya çalış: ne oluyor?
- [ ] Quiz sırasında tahta sayfasını yenile: quiz kaldığı yerden sürüyor mu?

**Frau Weber'in demo verisi** (`demo.lehrkraft`, reset'ten hemen sonra)
- [ ] `/dashboard`: öğretmene uygun bir panel mi? (Bilinen: "Sie haben noch keine Aufgabe abgegeben." çıkabilir; görürsen ekran görüntüsü.)
- [ ] `/lehrkraft` genel bakış sayfası: sınıf ve quiz kutuları dolu.
- [ ] "TestDaF-Kurs B2"deki 5 ödevin her birini aç: Lesen (süresi geçmiş, bir "überfällig", bir geç teslim), Schreiben (6 sonuç), Hören (açık, Deniz yapmamış), Sprechen (5 sonuç), Prüfungssimulation (yeni, kimse başlamamış). Başlıklarda "(Beispiel)" yok.
- [ ] Schreiben ve Sprechen sonuçlarında bir öğrencinin metnini/transkriptini aç: KI-Einschätzung, puan ve yorum görünüyor.
- [ ] Geçmiş 2 quiz ("Konnektoren – Wiederholung", "Wortschatz B2") listede; geçmiş oturumun sıralaması açılıyor.

### mert: Giriş sayfası, Kayıt ve profil, Erişim, Seviye testi, Konu anlatımları, GEN, Lena

**Giriş sayfası** (çıkış yapmışken)
- [ ] `http://localhost:3000/`: başlık, tanıtım metni, "Registrieren" ve "Anmelden" düğmeleri doğru sayfaya gidiyor; alt bilgi (footer) görünüyor.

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

**Erişim ve hata sayfaları**
- [ ] Çıkış yapmışken `/dashboard`, `/ueben`, `/lehrkraft` adreslerini yaz: hepsi `/login`'e yönlendiriyor.
- [ ] Öğrenci hesabıyla (`demo.fortgeschritten`) `/lehrkraft` ve `/lehrkraft/quiz` adreslerini yaz: öğretmen sayfası açılmıyor, anlaşılır bir mesaj veya yönlendirme var.
- [ ] Var olmayan bir adres (`/abc`) ve var olmayan bir görev (`/aufgabe/yok-123`): Almanca "nicht gefunden" sayfası, menüye dönüş bağlantısı.
- [ ] `/dev/items` açılmıyor (yalnızca geliştirme ortamında).
- [ ] Aynı hesapla iki sekme aç, birinde çıkış yap, diğerinde bir sayfaya tıkla: `/login`'e düşüyor, hata ekranı yok.

**GEN alıştırmaları (A1–C1)** (yeni hesap)
- [ ] Üben'de Niveau filtresiyle A1, A2, B1, B2, C1'i tek tek seç: her seviyede görev var mı? Sayıyı not et.
- [ ] Şu tiplerden birer görev çöz: GEN-READ, GEN-LISTEN (ses), GEN-GAP (boşluk), GEN-ORDER (sıralama), GEN-WRITE (yazma → KI-Einschätzung), GEN-SPEAK (konuşma → KI-Einschätzung). Her biri açılıyor, cevap kaydediliyor.

**Lena** (`demo.lernende`, reset'ten hemen sonra)
- [ ] Panel boş ama yönlendirmeli: Einstufungstest önerisi, "Heute für Sie"da ilk adımlar. Fortschritt ve Karteikarten'ta boş durum metinleri var, kırık kutu yok.
- [ ] Lena hiçbir sınıfta değil, "Hausaufgaben" boş durum metni gösteriyor.

### emir: Kelime kartları, "Heute", Hören, Sprechen, Tarayıcılar

**Kelime kartları** (`demo.fortgeschritten` ve yeni hesap)
- [x] Menü → Karteikarten: 6 deste, "neu" ve "fällig" sayıları görünüyor.
- [x] Bir destede "Wiederholen": kartı çevir (Boşluk), "Gewusst"/"Nochmal" (1/2). "Nochmal" kartı sıraya geri dönüyor, bitince özet.
- [x] "Lernen": kart çevirme, ←/→ ile gezinme.
- [x] Telefonda (375 px) taşma yok, düğmeler parmakla rahat basılıyor.

**"Heute für Sie"** (yeni hesap ve `demo.fortgeschritten`)
- [x] Yeni hesapta panelde 2 öneri: ilk kelime kartları ve ilk okuma görevi; "Starten" doğru sayfayı açıyor.
- [x] Dolu hesapta öneriler farklı (fällig kartlar, zayıf beceri). Seri rozeti ("… Tage in Folge") görünüyor.

**Hören** (`demo.fortgeschritten`, kulaklık)
- [x] Üben → Hören → HOE-1, HOE-4, HOE-6, HOE-7'den birer görev çöz. Ses çalıyor, sorular sesle eşleşiyor, cevaptan sonra çözüm ve transkript görünüyor.
- [x] Prüfung/tek dinleme modunda ses yalnızca bir kez çalınabiliyor, soruları önceden okuma süresi var.

**Sprechen** (`demo.fortgeschritten`, mikrofon, **Chrome ve Firefox**)
- [ ] SPR-1, SPR-2, SPR-3'ten birer görev. Hazırlık geri sayımı (SPR-2'de 45 sn) → kayıt otomatik başlıyor → süre dolunca duruyor.
- [x] Mikrofon iznini reddet: Almanca, tarayıcıya göre yol gösteren uyarı çıkıyor.
- [ ] Gönderimden sonra transkript, akıcılık bilgileri, rubrik puanları ve **"KI-Einschätzung"** etiketi görünüyor.
- [ ] Kayıt yerine ses dosyası yükleme seçeneği varsa ("Datei hochladen") bir mp3/webm yükle: aynı geri bildirim geliyor.
- [ ] Kaydı yarıda durdur / sayfayı yenile: anlaşılır durum, takılı kalan ekran yok.

**Farklı tarayıcılar** (Firefox, varsa Safari/iPhone)
- [ ] Firefox'ta giriş → panel → bir Lesen, bir Hören, bir Sprechen görevi → Karteikarten: hepsi Chrome'daki gibi çalışıyor.
- [ ] Safari (Mac veya iPhone) varsa aynı turu yap; özellikle ses çalma ve mikrofon.

Bitti: 9/15 madde, 0 hata. Açık kalanlar: Sprechen geri bildirimi ve dosya yükleme sonucu (GROQ_API_KEY boş, "Spracherkennung nicht erreichbar" mesajı doğru çıkıyor), mikrofonla gerçek kayıt, kaydı yarıda bırakma, Firefox ve Safari turu. Ayrıntı: P07 Devir notları 17.12 · emir.

### ali: Üben, Prüfungssimulation, Fortschritt, Deniz'in verisi, genel görünüm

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

**Deniz'in demo verisi** (`demo.fortgeschritten`, reset'ten hemen sonra, kendi testlerinden **önce**)
- [ ] Fortschritt'te 2 Lesen simülasyonu var: ~20 gün önce 12/35, ~6 gün önce 22/35. Gelişme grafikte görünüyor.
- [ ] Her iki simülasyonun sonuç sayfası: "Ergebnis nach Aufgabentyp" dolu, LES-3 ve LES-5'te "Hier lohnt sich Üben", "Lösungen ansehen" açılıyor ve verilen cevaplar puanla tutarlı.
- [ ] Panel: hedef TDN 4, sınav tarihi geri sayımı, seri, "Heute für Sie" dolu.
- [ ] Hausaufgaben: Frau Weber'in ödevleri görünüyor (Hören ödevi "offen").
- [ ] Hiçbir sayfada "(Beispiel)" yok.

**Genel görünüm** (eren'in UI cilası)
- [ ] Geniş ekranda (≥ 1280 px) üst menü tek satırda, logo ile "Üben" üst üste binmiyor. Daha dar pencerede ☰ menü açılıp kapanıyor.
- [ ] Bütün menü sayfalarında başlık, boşluklar ve düğme stilleri tutarlı; İngilizce veya Türkçe kalmış metin yok.
- [ ] Telefonda (375 px) panel, katalog, görev ve sonuç sayfalarında yatay taşma yok.

## 4. Hata bildirme

- Her hatayı **[P07 Devir notları](phases/P07-demo-hazirligi.md)** bölümüne şu biçimde yaz: `17.12 · <adın> · <sayfa> · <ne yaptın> → <ne oldu> (beklenen: …) · önem: kritik / orta / küçük`. Ekran görüntüsünü gruba at.
- **Kritik** = demoyu bozuyor (sayfa açılmıyor, düğme çalışmıyor, yanlış sonuç, demo verisi eksik). Bunlar hemen gruba yazılır.
- Kod 12:00'de dondu: **yalnızca kritik hatalar** düzeltilir. Düzeltmeyi modülün sahibi yapar (öğretmen modülü, quiz ve demo verisi: yigithan), eren birleştirir. Orta ve küçük hatalar demodan sonraya kalır.
- 18:00'de herkes kendi listesinin sonuna "Bitti: x/y madde, z hata" yazar.

## 5. Kapsam: her sayfa kime düşüyor

Platformdaki bütün sayfalar (`web/src/app`) ve test eden kişi. Boş hücre yok: her sayfa en az bir kişinin listesinde.

| Sayfa | Ne | Test eden |
|---|---|---|
| `/` | Giriş sayfası | mert |
| `/register`, `/login` | Kayıt, giriş, çıkış | mert |
| `/dashboard` | Öğrenci paneli, Heute, seri, hedef | mert (boş), emir (Heute), ali (Deniz) |
| `/dashboard` (öğretmen) | Öğretmen paneli | erenbag |
| `/profil` | Hedef TDN, sınav tarihi, TestDaF sürümü | mert, kayra (sürüm değiştirme) |
| `/ueben`, `/aufgabe/[id]` | Katalog, filtreler, alıştırma | ali (LES, Wortschatz, Grammatik), emir (HOE, SPR), kayra (SCH, LV), mert (GEN, A1–C1) |
| `/pruefung`, `/pruefung/[sessionId]` | Dijital ve kâğıt simülasyon | ali (`lesen-sim-01`), kayra (`papier-lesen-kurz`) |
| `/fortschritt` | İlerleme | ali, mert (boş durum) |
| `/einstufung` | Seviye testi | mert |
| `/erklaerungen`, `/erklaerungen/[id]` | Konu anlatımları | mert |
| `/karteikarten/…` (liste, lernen, wiederholen) | Kelime kartları | emir |
| `/klassen`, `/klassen/beitreten` | Öğrencinin sınıfı ve ödevleri | erenbag, ali (Deniz), mert (Lena) |
| `/lehrkraft`, `/lehrkraft/klassen/[id]`, `/lehrkraft/hausaufgaben/[id]` | Öğretmen modülü | erenbag |
| `/lehrkraft/quiz`, `/lehrkraft/quiz/[id]` | Quiz listesi, oluşturma | erenbag |
| `/quiz`, `/quiz/tafel/[pin]` | Canlı quiz (telefon, tahta) | erenbag |
| `/praesentieren/[id]` | Sunum modu | kayra |
| Demo düğmeleri, internetsiz KI | `DEMO_MODE=true` | kayra |
| 404, rol koruması, `/dev/items` | Hata ve erişim | mert |
| Firefox, Safari | Tarayıcı uyumu | emir (Sprechen ve tur), erenbag (iPhone quiz) |
| Telefon (375 px) | Mobil görünüm | herkes kendi sayfalarında, ali genel |
| Kurulum, reset, warm_cache | Sunum bilgisayarı provası | erenbag (sıfırdan), kayra (demo modu) |

**Görev tipleri:** LES-1…7 ali · HOE-1/4/6/7 emir · SCH-1/2 kayra · SPR-1/2/3 emir · LV-2/3 kayra · GEN-MATCH ali · GEN-READ/LISTEN/GAP/ORDER/WRITE/SPEAK mert.
