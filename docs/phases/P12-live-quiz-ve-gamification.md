# P12 – Canlı Quiz (Kahoot Benzeri) ve Oyunlaştırma

**Durum:** Vitrin sürümü bitti (T01–T04, A4, 13.12) — T05+ demodan sonra · önceki plan: demodan sonra · **Ön koşul:** P02, P08 (sınıflar)

## Amaç

Sınıf içinde etkileşimi artırmak ve öğrencinin düzenli çalışma motivasyonunu güçlendirmek. Canlı quiz soruları mevcut soru bankasından gelir. Yeni içerik formatı gerekmez.

## Kapsam

F-80, F-81, F-82.

## Görevler

- [x] **P12-T01 – Quiz tanımı.** Öğretmen soru bankasından (seçmeli item tipleri: `single_choice`, `gap_select`, `category`) veya kart destesinden quiz oluşturur: soru listesi, soru başına süre (10–60 sn), puanlama (doğruluk + hız). **Kabul:** Quiz kaydediliyor ve önizleniyor.
- [x] **P12-T02 – Canlı oturum altyapısı.** FastAPI WebSocket. Oturum durumları: `lobby → question → reveal → leaderboard → … → podium`. 6 haneli PIN. Durum sunucuda tutulur (tek süreçte bellek içinde; ölçek gerekirse Redis pub/sub). Bağlantı koparsa yeniden katılım. **Kabul:** 30 sanal istemciyle yük testi; gecikme < 300 ms.
- [x] **P12-T03 – Öğretmen ekranı (tahta).** Büyük yazılı soru ve medya, geri sayım, cevap dağılımı grafiği, sıralama, sonraki soruya geçiş. Sunum modu düzeni (P13 ile ortak). **Kabul:** Projeksiyonda (1920×1080) okunaklı.
- [x] **P12-T04 – Öğrenci ekranı (telefon).** PIN + takma ad ile katılım (sınıf üyesiyse hesapla). Büyük cevap düğmeleri, anlık geri bildirim, kendi sırası. **Kabul:** 360 px telefonda rahat kullanım.
- [ ] **P12-T05 – Quiz raporu.** Oturum sonunda öğretmene item bazında doğru oranı ve en zor sorular. Sonuçlar isteğe bağlı olarak sınıf sonuçlarına eklenir. **Kabul:** Rapor ekranı ve CSV dışa aktarma.
- [ ] **P12-T06 – Tek kişilik quiz (F-81).** Öğrenci istediği konu veya görev tipinden 10 soruluk süreli quiz çözer. Kendi rekorunu kırmaya çalışır. **Kabul:** Panelden başlatılabiliyor.
- [ ] **P12-T07 – XP, seri ve rozetler (F-82).** `xp_events` (alıştırma, simülasyon, kart tekrarı), günlük seri (streak), rozetler (ör. "Erste Simulation", "7 Tage in Folge", "TDN 4 im Lesen"). Paneldeki gösterim sade tutulur, dikkat dağıtmaz. **Kabul:** Kurallar yapılandırma dosyasında ve birim testli.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-16 · eren · P12-T04 telefon testi (yigithan'dan devralındı)

- Docker'da güncel `main` + PR #41, `app.demo.reset`, web `ALLOWED_DEV_ORIGINS=<Mac IP>` ile. Tahta `localhost`'ta demo.lehrkraft ile („Wortschatz B2" → Live starten → PIN, QR, „Auf dem Handy nicht erreichbar" uyarısı doğru). Öğrenci ayrı origin'den (`http://<IP>:3000/quiz?pin=…`, 360 × 740): PIN hazır gelir, takma adla katılım, tahtada sayı artar, soru + 4 büyük renkli düğme + geri sayım, cevapta anlık „Richtig! +873", „Platz 1 von 1". Hata yok.
- **Açık (gerçek cihaz, test günü):** projeksiyondaki QR'ı telefon kamerasıyla okutma (tahta IP adresiyle açılmalı), iPhone Safari, 2–3 telefon aynı anda.
- Not: öğrenci ekranı „du" ile hitap ediyor (oyun bağlamı), paneldeki quiz kartı „Sie". Bilinçli bırakıldı.

### 2026-12-14 · yigithan · P12: panelde "Live-Quiz beitreten" kartı + ikinci oturum engeli

- **Panel kartı (Eren onayladı):** öğrenci panelinde, Mert'in "Heute für Sie" kutusunun hemen altında `/klassen`'deki kartın aynısı (`LiveQuizKarte`, endpoint `GET /api/klassen/live-quiz`, yeni metin yok: `lehrkraft.meine.liveQuiz`). Sınıfında açık oturum varsa "Jetzt läuft ein Quiz – beitreten" + PIN düğmesi (`/quiz?pin=…`), yoksa sade kart → `/quiz`. Öğretmen/yönetici hesabında kart çizilmez ve sorgu atılmaz (`LiveQuizKarteFuerLernende`).
- **`web/src/components/dashboard/dashboard-view.tsx`'te dokunulan satırlar (yalnızca eklendi, mevcut satır değişmedi):** satır 7 `import { LiveQuizKarteFuerLernende } from "@/app/(app)/lehrkraft/_components/live-quiz-karte";` ve satır 31 `<LiveQuizKarteFuerLernende />` (satır 30 `<HeuteListe />`'nin hemen altı). `heute-liste.tsx`'e dokunulmadı.
- **Görünme kuralı tek yerde:** `lehrkraft/_lib/live-quiz-anzeige.ts` (`liveQuizKartenModus`: öğretmen → `versteckt`, açık oturum → `laeuft`, yoksa `sade`; `offeneSitzungFuer`). `LEHRKRAFT_ROLES` artık oradan geliyor (`lehrkraft.ts` aynı adla dışa vermeye devam ediyor). `useOffeneQuizze(enabled = true)`.
- **Önizleme düzeltmesi:** `quiz-vorschau` sayfasında bu quiz için açık oturum varken "Live starten" kutusu gizli (oturum listesi yüklenirken de); yerinde "Laufendes Quiz" şeridi (Zur Tafel / Sitzung beenden). Oturum bitince düğme geri gelir. API değişmedi (aynı quiz için ikinci oturum API'de hâlâ açılabilir; yalnızca arayüz engeli).
- **P24 yan düzeltme:** demo kurulumunda A6'nın `placement` ve `erklaerungen` demo verisi `'DemoUsers' object has no attribute 'get'` hatasıyla atlanıyordu (sessizce). `DemoUsers.get("fortgeschritten")` eklendi (A6 dosyalarına dokunulmadı); `test_full_reset_creates_clean_demo_state` artık hiçbir modülün `FEHLER` vermediğini de kontrol ediyor.
- **Test kaydı:**
  - *Claude, otomatik:* web `live-quiz-anzeige.test.ts` (3: öğretmen/yönetici gizli, öğrenci laeuft/sade, açık oturum eşleşmesi); web lint/tsc/test 98/98; API tam test 578 geçti (4 atlandı, `DEMO_MODE=false`), ruff temiz. Playwright (dev, demo verisi): Deniz panelinde sade kart → öğretmen önizlemeden Live starten → önizlemede düğme kayboldu, şerit göründü → Deniz panelinde "Jetzt läuft ein Quiz – beitreten" + PIN linki `/quiz?pin=…` → Lena (sınıfsız) sade kart → öğretmen panelinde kart yok → Sitzung beenden sonrası "Live starten" geri geldi. Telefon genişliği (390 px, Playwright mobil): kart taşmıyor, PIN düğmesi tam genişlikte, basınca `/quiz?pin=…` açılıyor.
  - *Yiğithan, gözle:* yok (Yiğithan'da Docker/Node yok; bütün kontroller bulut çalışma alanında yapıldı).
  - *Hiç test edilmedi → Eren:* Docker'da aynı akış (`docker compose up` ile).

### 2026-12-13 (gece) · yigithan · Eren'in gerçek cihaz bulguları 1–3 düzeltildi (QR, öğrenci girişi, tahtaya dönüş)

- **1) QR kod (tahta lobisi):** PIN'in yanında beyaz zeminde siyah QR (en az 240 px, ekranla büyür, `qrcode.react` 4.2.0, istemci tarafı, sunucuya istek yok), altında "Mit dem Handy scannen". İçerik `<window.location.origin>/quiz?pin=<PIN>`: telefon PIN sormadan "Spielname" adımına gelir. Tahta localhost ile açıldıysa QR'ın altında "Auf dem Handy nicht erreichbar" uyarısı. Saf fonksiyonlar `web/src/app/quiz/_lib/adresse.ts` (+ test). **Telefondan kullanım:** tahta bilgisayarın IP adresiyle açılır (`http://<IP>:3000/...`); Next dev bunun için `.env`'de `ALLOWED_DEV_ORIGINS=<IP>` ister (eren'in main düzeltmesi; kodda IP tutulmaz). Ara sürümde eklenen `NEXT_PUBLIC_QUIZ_BASE_URL` geri alındı, ortak dosyalara (docker-compose, .env.example) dokunulmadı.
- **2) Öğrenci girişi:** `/klassen`'de "Live-Quiz beitreten" kartı. Sınıfında açık oturum varsa "Jetzt läuft ein Quiz – beitreten" + PIN düğmesi (`/quiz?pin=…`), yoksa sade kart (`/quiz`). Girişli öğrenciye görünen adı oyun adı olarak önerilir; misafir katılımı aynen sürer. Yeni uç nokta `GET /api/klassen/live-quiz`: yalnızca öğrencinin üye olduğu sınıflara bağlı, podyuma gelmemiş oturumlar. **Panel (dashboard) ortak dosya olduğu için eklenmedi:** eren onaylarsa tek satır: `import { LiveQuizKarte } from "@/app/(app)/lehrkraft/_components/live-quiz-karte"` + `<LiveQuizKarte />`. Not: sınıfı olmayan öğrencide menüde "Hausaufgaben" (`/klassen`) görünmez; o öğrenci PIN veya QR ile katılır.
- **Oturum sınıfa bağlanır:** önizlemede "Für Klasse" seçimi (varsayılan ilk sınıf, "Ohne Klasse (nur PIN)" da var). `POST /api/lehrkraft/quiz/{id}/live` isteğe bağlı `{"class_id": …}` alır (başka öğretmenin sınıfı → 403).
- **3) Tahtaya dönüş:** `GET /api/lehrkraft/quiz-live` (öğretmenin kendi açık oturumları) ve `DELETE /api/lehrkraft/quiz-live/{pin}` (başkasınınki 403; tahtadaki "Quiz beenden" ile aynı yol: herkese `ended` + 4410). "Laufendes Quiz: … · PIN · n Personen · Klasse – Zur Tafel" şeridi: öğretmen paneli (hepsi), sınıf detayı (o sınıfınkiler), quiz önizlemesi (o quiz'inkiler + "Sitzung beenden"). Tahtada sol üstte soluk "← Übersicht" bağlantısı (klavyeyle 1. odak; dev'de Next göstergesi önce gelir), quiz sayfasına döner; tahta `quiz_id`'yi `state` mesajında alır. Yol `/api/lehrkraft/quiz-live` (bilinçli olarak `/quiz/live` değil: `/quiz/{id}` ile çakışır).
- **Test kaydı:**
  - *Claude, otomatik:* `test_quiz_live.py` +3 (öğretmen yalnızca kendi oturumlarını görür ve bitirebilir; başka öğretmenin sınıfıyla başlatılamaz; öğrenci yalnızca kendi sınıfının açık oturumunu görür, podyumdan sonra görmez; paneldeki "bitir" iki istemciyi de 4410 ile kapatır). `adresse.test.ts` (4). Playwright (Chrome, Next dev + gerçek API, demo verisi): tahta 1920×1080'de QR 324 px, ekrandan OpenCV ile okununca `http://localhost:3000/quiz?pin=…`; telefon bu adresi açınca PIN alanı yok, isim adımı; localhost uyarısı QR'ın altında görünür; Deniz `/klassen`'de "Jetzt läuft ein Quiz" kartı → PIN dolu, ad "Deniz" önerili; tahta kapatıldı → panelden "Zur Tafel" → aynı PIN, soru sürüyor; sınıf detayında şerit; tahtadan "Übersicht" → quiz sayfası; "Sitzung beenden" → iki telefon "Das Quiz ist beendet.", şerit kalktı, `/klassen` sade karta döndü. Konsolda yalnızca hesapsız telefonun `/api/auth/me` 401'i.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* gerçek telefonun kamerasıyla QR okutma (projektörden), tahta Docker'da IP adresiyle açılınca (`ALLOWED_DEV_ORIGINS`) QR'ın o adresi taşıması, iPhone Safari.

### 2026-12-13 (öğleden sonra) · yigithan · Yeniden bağlanma sağlamlaştırıldı

- **Sorun:** Telefon ekranı kilitlenince veya ağ değişince WebSocket bazen kapanmadan "ölü" kalabilir; istemci bunu uzun süre fark etmez. Chrome'un çevrimdışı benzetiminde de açık bağlantı hemen düşmüyor (uyarı çıkmıyordu).
- **Düzeltme (`web/src/app/quiz/_lib/live.ts`):** sayfa en az 3 sn gizli kalıp tekrar görünür olunca veya tarayıcı "online" olayı verince hemen temiz bir bağlantı kurulur; telefon token ile aynı oyuncu olarak döner (puan, cevap korunur). Kısa gizlenmede (< 3 sn) yeniden bağlanılmaz. Tahta da aynı kancayı kullanıyor.
- **Test kaydı (Claude, otomatik, Playwright):** 2 telefon + tahta; Lena cevap verir → ağ 6 sn kapalı → bu sırada tahtada "Auflösen" → ağ açılınca Lena'da "Richtig! +999", "Platz 1 von 2", puan korunmuş; sayfa 3,5 sn gizli → görünür: yeni bağlantı, durum doğru; 1 sn gizli: yeni bağlantı yok; sonraki adım ("Zur Rangliste") telefona ulaşıyor; bitirince "Das Quiz ist beendet.". Not: geliştirme modunda ilk açılışta iki bağlantı görünür (React StrictMode), üretimde bir.
- **Hâlâ Eren'de:** gerçek iPhone/Android'de ekran kilidi ve Wi‑Fi ↔ mobil veri geçişi.

### 2026-12-13 · yigithan · P12-T03 + T04 bitti (tahta ve telefon ekranları)

- **Akış:** `/lehrkraft/quiz/[id]` → "Live starten" → `/quiz/tafel/<PIN>` (tahta, menüsüz tam ekran). Öğrenciler telefonda `/quiz` adresine girer (PIN + takma ad; `/quiz?pin=123456` ile PIN hazır gelir). Hesap gerekmez; girişli öğrenciye adının ilk kelimesi önerilir.
- **Tahta (`web/src/app/quiz/_components/tafel.tsx`):** lobide büyük PIN + katılma adresi + katılanlar; soruda büyük metin, geri sayım (son 5 sn kırmızı), cevaplayan sayısı; çözümde cevap dağılımı çubukları + doğru şık işaretli; sıralama (ilk 5); podyum (ilk 3). Yazı boyutları ekran genişliğine göre ölçeklenir (`clamp`/`vw`). **Tuşlar:** Boşluk / → / PageDown = sonraki adım (sunum kumandası çalışır). "Vollbild" düğmesi, "Quiz beenden" (onaylı). Girişsiz açılırsa `/login?next=…`, başka öğretmen veya bitmiş PIN için açıklama.
- **Telefon (`web/src/app/quiz/_components/spiel.tsx`):** 64 px yüksekliğinde renkli + harfli (A–D, renk körlüğü için) cevap düğmeleri; cevaptan sonra "Antwort gesendet"; çözümde "Richtig! +puan" / "Leider falsch" + doğru cevap / "Keine Antwort", kendi sırası ve toplam puan; sonda "Dein Endstand" + ilk 3. Bağlantı koparsa kendiliğinden yeniden bağlanır; sayfa yenilenirse tarayıcıda saklanan token ile aynı oyuncu olarak döner (puan korunur).
- **Sunucuda iki küçük değişiklik:** (1) Soru açıkken telefona o sorunun puanı ve buna göre sıra gönderilmez, aksi halde başlıktaki puan artışı çözümden önce doğru/yanlışı ele veriyordu. (2) Öğretmen bitirince herkese `ended` gider ve bağlantılar `4410` koduyla kapanır, istemciler yeniden bağlanmayı denemez.
- **Ortak istemci:** `web/src/app/quiz/_lib/live.ts` (yeniden bağlanan WebSocket kancası, geri sayım, şık renkleri). Metinler `de.json` › `quiz.live`, `quiz.tafel`, `quiz.spiel` (+ `quiz.vorschau.liveStarten…`).
- **Test kaydı:**
  - *Claude, otomatik:* API `test_quiz_live.py` 12 test (yeni: puan çözüme kadar gizli; bitirince 4410) + tüm API testleri + ruff; web lint, tsc, 67 birim testi. Playwright, Next dev + gerçek API: **tahta 1920×1080** (lobi → 4 sanal oyuncu → soru → çözüm → sıralama → podyum → bitir; ekran görüntüleriyle okunaklılık kontrolü; anonim → login) ve **telefon 360×740** (yanlış PIN uyarısı, aynı ad uyarısı, cevap, çözüm, cevap vermeyen telefonda "Keine Antwort", sayfa yenileme sonrası puan korunuyor, yatay taşma yok, bitince "Das Quiz ist beendet."). Konsolda yalnızca beklenen 404 (yanlış PIN) ve 401 (hesapsız telefonda `/api/auth/me`). Hidrasyon hatası yok.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* **gerçek telefonlar** (iOS Safari, Android Chrome) aynı Wi‑Fi'da, bilgisayarın IP'siyle (`http://<IP>:3000/quiz`); **gerçek projektör** ve sunum kumandası; tahtadaki tam ekran düğmesi; telefon ekranı kilitlenip açılınca yeniden bağlanma; Docker içinde WebSocket'in Next yönlendirmesinden geçmesi.
- **Bilinen sınırlar:** QR kod yok (adres + PIN tahtada yazıyor). Soru metninde medya (görsel/ses) yok; mevcut soru kaynağı yalnızca metin. Tahta açık yöntemle (Next dev) test edildi; üretim derlemesi (`next build`) bu ortamda Google Fonts engeli yüzünden çalışmıyor, CI'da kontrol edilir.

### 2026-12-13 · yigithan · P12-T02 bitti (canlı oturum sunucusu)

- **Dosyalar:** `api/app/quiz/live.py` (oturum durumu, puan, zamanlayıcı, PIN kaydı), `api/app/quiz/live_router.py` (uç noktalar), `api/app/main.py`'de 2 router satırı.
- **Uç noktalar:** `POST /api/lehrkraft/quiz/{id}/live` → `{pin, title, state, players}` (yalnızca quiz'in öğretmeni). `GET /api/quiz/live/{pin}` → PIN geçerli mi (herkese açık, yoksa 404 `QUIZ_PIN_INVALID`). `WS /api/quiz/live/{pin}/host` (oturum çereziyle; giriş yok 4401, başka kullanıcı 4403, PIN yok 4404). `WS /api/quiz/live/{pin}/play` (hesapsız, takma adla).
- **Protokol (T03/T04 bunu kullanır):**
  - Tahta → sunucu: `{"type": "start" | "next" | "end"}`. `next` her basışta bir adım: `lobby → question → reveal → leaderboard → (sonraki question) … → podium`.
  - Telefon → sunucu: önce `{"type": "join", "nickname", "token"?}`, sonra `{"type": "answer", "option_id"}`.
  - Sunucu → herkes: her değişiklikte `{"type": "state", …}` (tahta: oyuncular, soru, cevaplayan sayısı, reveal'da dağılım, sıralama ilk 5, podyum ilk 3; telefon: kendi puanı, sırası, cevapladı mı, reveal'da doğru/yanlış ve puan). Soru sırasında telefona doğru cevap **gönderilmez**. Ayrıca `joined` (token), `error` (`NICK_TAKEN`, `NICK_REQUIRED`, `SESSION_FULL`, `QUIZ_OVER`, `NOT_OPEN`, `ALREADY_ANSWERED`, `BAD_OPTION`, `NO_PLAYERS`, `ALREADY_STARTED`), `ended` (öğretmen bitirdi).
- **Kurallar:** süre dolunca veya herkes cevaplayınca otomatik `reveal`. Puan: doğru cevap 500 + kalan süre oranı × 500. En çok 60 oyuncu. Telefon `token` saklar; bağlantı koparsa aynı token'la yeniden katılınca puan ve cevap korunur. Oturum bellekte tutulur (tek API süreci; 3 saat sonra silinir). Podyuma gelince sonuç `quiz_runs` tablosuna yazılır (sıralama + soru başına doğru oranı).
- **Sınır (bilinçli):** API birden fazla süreçle (`--workers` > 1) çalışırsa oturumlar paylaşılmaz. Demo tek süreç, sorun yok. Ölçek gerekirse Redis pub/sub (faz planında yazıyor).
- **Test kaydı:**
  - *Claude, otomatik:* `api/tests/test_quiz_live.py` (11). Gerçek uvicorn sunucusu + gerçek WebSocket istemcileriyle: tam oyun (2 oyuncu, puan sırası, `quiz_runs` kaydı), takma ad çakışması ve token'la yeniden katılım, yetki (anonim 4401, öğrenci/başka öğretmen 4403), geçersiz PIN 4404, oyuncusuz başlatma hatası, süre dolunca otomatik reveal, öğretmen bitirince `ended`. **Yük testi:** 30 sanal istemci, p95 gecikme başlatma ≈ 12 ms, reveal ≈ 150 ms (< 300 ms, kabul ✓; bulut çalışma alanı, 2 çekirdek). Tüm API testleri + ruff geçti.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* Docker'da (Next yönlendirmesi + gerçek telefonlar aynı Wi‑Fi'da) bağlantı; Docker'daki API'nin tek süreçle çalıştığı (`--workers` yok) kontrolü.

### 2026-12-13 · yigithan · P12-T01 bitti (quiz tanımı, vitrin)

- **Soru kaynağı (yeni içerik formatı yok):** `single_choice` item'ları ve `gap_select` item'larının her boşluğu (boşluğun geçtiği cümle, boşluk `____`, diğer boşluklar doğru cevaplarla dolu). `category` ve kart destesi bu vitrinde yok. Anahtar `task_id:item_id[:gap_id]` (`api/app/quiz/questions.py`). Not: mevcut bankada tek başına anlamlı soru az (LES-3 soruları metne bağlı); P21'de gelecek dilbilgisi/kelime içeriği aday listesini zenginleştirir.
- **Veri:** `quizzes` (öğretmen, başlık, soru süresi 10–60 sn, `questions` JSONB: oluşturma anındaki soru kopyaları — içerik değişse de quiz aynı kalır) ve `quiz_runs` (biten canlı oturumun sıralaması + soru istatistikleri; T02'de yazılır, P24 demo verisi için). Migrasyon `0010_a4_quiz.py` (`down_revision = "0010_a4_assignments"`).
- **API:** `GET /api/lehrkraft/quiz/fragen?skill=&level=` (adaylar), `GET/POST /api/lehrkraft/quiz`, `GET/DELETE /api/lehrkraft/quiz/{id}` (önizleme doğru cevaplarla; başka öğretmen 403). 1–20 soru (arayüz 5–10 önerir), yinelenen soru 422, bilinmeyen anahtar 422 `QUESTION_NOT_FOUND`.
- **Web:** `/lehrkraft` sayfasında "Live-Quiz" kartı → `/lehrkraft/quiz` (liste + "Neues Quiz": başlık, süre, fertigkeit filtresi, görev başına gruplu soru seçimi) → `/lehrkraft/quiz/[id]` önizleme (doğru cevap yeşil, silme). Metinler `de.json` › `quiz` (+ `lehrkraft.quizKarte`).
- **Puanlama (T02'de uygulanacak):** doğruluk + hız; doğru cevap 500 + kalan sürenin oranı × 500 (en çok 1000).
- **Test kaydı:**
  - *Claude, otomatik:* `api/tests/test_quiz.py` (10: adaylar seçmeli + boşluk, boşluk cümlesi, oluştur/önizle/listele/sil, geçersiz girdiler, erişim) + ruff; web lint/tsc. Playwright 1280 px: `/lehrkraft` → Live-Quiz → 5 soru seç → Quiz anlegen → önizlemede 5 soru; konsol temiz → geçti.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* Docker'da `0010_a4_quiz` migrasyonu; telefonda quiz oluşturma formu (öğretmen için masaüstü düşünüldü).
- **WebSocket notu (T02 için doğrulandı):** `ws://localhost:3000/api/...` Next.js yönlendirmesi üzerinden FastAPI'ye ulaşıyor ve oturum çerezi iletiliyor (Next dev, 13.12). Ek port/ayar gerekmez.

