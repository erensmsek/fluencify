# P22 – Konu Anlatımları (Grammatik- und Themenerklärungen)

**Durum:** Vitrin sürümü (demo sprinti, A6) · **Hedef:** Demodan sonra, P21'den sonraki ilk içerik fazı. P10'dan (öğrenme yolu) önce yapılır: P10'un dersleri bu anlatımları kullanır.

## Amaç

Öğrencinin bir konuyu alıştırma yapmadan önce veya hata yaptıktan sonra **okuyup öğrenebileceği** bir konu anlatımı kütüphanesi kurmak. Örnek konular:

- dilbilgisi: Perfekt, Dativ, Konnektoren, Passiv, Nominalstil
- akademik dil: grafik betimleme, Redemittel
- sınav bilgisi: "TestDaF'ta Lesen nasıl puanlanır?"

Her anlatım kısa ve görseldir: kural, tablo, vurgulu örnekler, "Merke" kutusu, sık hatalar ve sonunda 3–5 soruluk mini kontrol. Alıştırmalardan, sonuç ekranından ve strateji panelinden ilgili anlatıma tek tıkla gidilir.

## Ön koşullar

- P02 (içerik şeması, doğrulayıcı, seed, item motoru: mini kontrol buradan gelir).
- P17 (tasarım dili).
- P06-T04 (sonuç ekranı) ve P03 strateji paneli: bağlantılar için. Hazır değilse T05'in o kısmı sonraya kalır.
- P21: içerik ekibinin teslim–aktarım akışı burada da kullanılır.

## Kapsam / Kapsam dışı

- **Kapsam:**
  - konu listesi
  - anlatım içerik modeli ve doğrulama
  - API
  - liste ve detay ekranı (`/erklaerungen`, menüde "Grammatik")
  - alıştırmalardan bağlantılar
  - mini kontrol
  - ilk içerik paketi
- **Kapsam dışı:**
  - sıralı ders akışı ve kilit açma (P10)
  - video anlatımlar
  - öğretmenin kendi anlatımını yazması (P13)

## Görevler

- [ ] **P22-T01 – Konu listesi.** `content/erklaerungen/_index.yaml`: anlatımların listesi.
  - Her anlatımın alanları:
    - `id`
    - başlık
    - seviye (A1–C1)
    - kategori: `grammatik`, `wortschatz`, `akademisch` (Nominalstil, Konnektoren, Grafikbeschreibung) veya `pruefung` (TestDaF bölümleri, puanlama, TDN)
    - ilgili `topics`
  - P10-T01 müfredatıyla uyumlu olur. Bir dilbilgisi konusu tek yerde anlatılır.
  - **Kabul:** A1–B1 için en az 25, B2–C1 için en az 12 konu. Ekip listeyi onaylamış.
- [~] **P22-T02 – İçerik modeli.** `content/erklaerungen/<id>.yaml`.
  - Başlık alanları: `id`, `title`, `level`, `category`, `summary` (1–2 cümle).
  - `blocks` listesi (Markdown destekli), türleri:
    - `text`
    - `table` (ör. çekim tabloları)
    - `example` (cümle + vurgulanacak kısım + isteğe bağlı ses)
    - `merke` (akılda tutulacak kural)
    - `fehler` (yanlış → doğru)
  - Diğer alanlar:
    - `check`: mini kontrol, mevcut 9 item tipiyle
    - `related`: ilgili görev tipleri ve anlatımlar
    - `meta`: görev şemasındaki gibi (yazar, inceleme durumu, kaynak)
  - Yazım kuralları:
    - Anlatım dili sade Almancadır. A1–A2'de isteğe bağlı kısa Türkçe ipucu (`hinweis_tr`) eklenebilir; gösterilip gösterilmeyeceği profil ayarıdır.
    - Arayüzün sabit metinleri `de.json`'dan gelir.
  - Pydantic şeması, `validate_content` kontrolü ve seed yazılır.
  - Görev şemasına isteğe bağlı `erklaerung_ids` alanı eklenir.
  - **Kabul:** Örnek iki anlatım (`_examples`) doğrulamadan geçiyor ve seed ediliyor. Hatalı blok satır numarasıyla raporlanıyor.
- [x] **P22-T03 – API.**
  - `GET /api/erklaerungen`: seviye, kategori ve arama filtresiyle.
  - `GET /api/erklaerungen/{id}`
  - Okundu bilgisi (`erklaerung_views`) P19/P20'nin önerileri için tutulur.
  - **Kabul:** Filtre ve arama testli. Okundu bilgisi kullanıcıya özel.
- [~] **P22-T04 – Ekranlar.**
  - `/erklaerungen`: seviye ve kategori sekmeleri, arama, kart listesi.
  - `/erklaerungen/[id]`: bloklar, ilgili alıştırmalar ve mini kontrol.
  - Tasarım ilkeleri:
    - Tablolar mobilde kaydırılabilir.
    - Örnek cümlelerde vurgulanan kısım `docs/tasarim-sistemi.md`'deki vurgu kurallarına göre gösterilir.
    - "Merke" kutusu ayrı bir bileşendir.
  - Menüye "Grammatik" (veya ekip kararıyla "Wissen") eklenir.
  - **Kabul:** 1280 px ve 375 px'te okunaklı. Klavye ve ekran okuyucuyla gezilebilir. Figma'ya ekran eklendi.
- [~] **P22-T05 – Bağlantılar.**
  - Alıştırmada yanlış cevaptan sonra açıklamanın altında "Zum Thema: Perfekt →" bağlantısı (`erklaerung_ids` veya `topics` eşleşmesi).
  - Strateji panelinde ilgili akademik dil anlatımları.
  - Sonuç ekranında (P06-T04) zayıf görev tipine uygun anlatım önerisi.
  - Anlatımın altında "Jetzt üben": aynı konudaki alıştırmalar.
  - **Kabul:** Bağlantılar örnek içerikle uçtan uca çalışıyor. Bağlantısı olmayan görevde hiçbir şey gösterilmiyor.
- [~] **P22-T06 – Mini kontrol.** Anlatım sonundaki 3–5 soru mevcut alıştırma motoruyla çözülür, sonuç kaydedilir. Yanlışta ilgili bloğa geri dönme bağlantısı çıkar.
  - **Kabul:** Mini kontrol sonucu ilerleme API'sinde (P06-T05) ayrı bir kalem olarak görünüyor.
- [~] **P22-T07 – İçerik üretimi.** İlk paket:
  - A1–B1'den 25 dilbilgisi konusu
  - B2–C1'den 12 akademik dil ve sınav konusu
  - İş akışı:
    1. İçerik ekibi anlatımları [rehber](../icerik-ekibi-rehberi.md) mantığıyla belge olarak hazırlar (rehbere "Konu anlatımı" bölümü eklenir).
    2. Kod ekibi P21'deki gibi YAML'a dönüştürür.
    3. Eren format ve doğruluk incelemesi yapar.
  - Resmi kaynaklardan kopyalama yok. Örnek cümleler özgün olur.
  - **Kabul:** 37 anlatım `format_reviewed`. Her birinin mini kontrolü var.
- [~] **P22-T08 – Kontrol.** Uçtan uca akış: alıştırmada hata → anlatım → mini kontrol → "Jetzt üben". Mobil, erişilebilirlik ve boş durumlar (aramada sonuç yok) kontrol edilir.
  - **Kabul:** E2E testi yeşil, ekran görüntüleri Devir notlarında.

## Fazın kabul kriterleri

- Öğrenci bir dilbilgisi konusunu seviye ve kategoriye göre bulup okuyabiliyor ve mini kontrolle kendini sınayabiliyor.
- Alıştırmalardan ve sonuç ekranından ilgili anlatıma tek tıkla gidiliyor.
- P10'un dersleri bu anlatımları yeniden yazmadan kullanabiliyor.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-14 · emir · P22-T08 uçtan uca kontrol

- **E2E testi:** `web/e2e/erklaerungen.spec.ts` (2 test). (1) Liste → aramada sonuç yok ("Keine Erklärung gefunden", "Filter zurücksetzen") → "Konnektoren" arama → anlatım → mini kontrol (tümü cevaplanmadan düğme kapalı; 1 bilerek yanlış → "7 von 8 richtig", "Leider falsch", "Diesen Teil noch einmal lesen" → `#block-3`) → yenileyince "Ihr letztes Ergebnis" → "Jetzt üben / Aufgabe 1" → `/aufgabe/ex-gap-select` → listede "Kontrolle: 7/8". (2) 375 px: yatay kaydırma yok, tablolar klavyeyle odaklanan kendi içinde kayan bölge. `E2E_SCREENSHOTS=<klasör>` verilirse ekran görüntüsü alır.
- **Elle kontrol (14.12, uygulama içi tarayıcı):** yukarıdaki adımların hepsi aynı sonuçla geçti; mobilde `scrollWidth = 375`.
- **Açık:** Playwright tarayıcısı (chromium) bu makinede kurulu değil, bu yüzden spec henüz Playwright ile koşulmadı ve ekran görüntüleri eklenmedi. "Alıştırmada hata → anlatım" bağlantısı Üben/Aufgabe ekranına (başka akışın dosyası) dokunduğu için yapılmadı; eren'e soruldu/sorulacak.

### 2026-12-13 · emir · P22-T07: Emir'in Dilbilgisi A1/A2/B1 belgeleri aktarıldı

- **Kaynak:** `content-inbox/emir/Emir - Dilbilgisi - A1_3/A2_3/B1_3.docx` (24 alıştırma, her birinde Türkçe "Konu anlatımı" ve 6–7 madde). Her alıştırma bir anlatım oldu: A1 8, A2 8, B1 8 (toplam 25 anlatım, B2'de `grafik-beschreiben`). `meta.source` hangi alıştırmadan geldiğini gösterir.
- **Dönüştürme kuralı:** Türkçe konu anlatımı aynen yeni `hinweis_tr` bloğunda ("Kurz erklärt auf Türkisch" kutusu). Maddelerin ilk yarısı doğru cevabı vurgulanmış örnek (Türkçe açıklama not olarak), ikinci yarısı mini kontrol (cevaplar sayfada önceden görünmesin diye). Hata bulma → `fehler` blokları ve "Welcher Teil ist falsch?"; sıralama → "Welcher Satz hat die richtige Wortstellung?" (yanlış şıklar parçaların yer değiştirmesiyle üretildi); gruplama → tablo ve "Wohin gehört …?".
- **Birleştirilenler:** Alıştırma 18 (Passiv) ve 22 (Konnektoren) aynı konudaki elle yazılmış `passiv` ve `konnektoren` anlatımlarına eklendi (bir konu tek yerde). Mini kontrol en fazla 8 soru.
- **Kendim yazdıklarım (Emir'in onayı gerekli):** her anlatımın Almanca başlığı ve 1–2 cümlelik Almanca özeti, sıralama sorularının yanlış şıkları. Almanca kural metni yok; anlatım Türkçe kutu + örneklerden oluşuyor (T02'deki "sade Almanca" hedefi için sonra eklenebilir).
- **Dönüştürme betiği** repoya eklenmedi (tek seferlik, `tools/` eren'in klasörü). Belge değişirse YAML'lar elle güncellenir.

### 2026-12-13 · emir · P22 vitrin: model, API, ekranlar, 3 anlatım, mini kontrol

- **İçerik:** `content/erklaerungen/<id>.yaml` – `konnektoren` (B1, akademisch), `passiv` (B1, grammatik), `grafik-beschreiben` (B2, akademisch). Özgün Almanca, "Sie", `review_status: draft` (eren'in format/doğruluk incelemesi bekleniyor). Konu listesi (`_index.yaml`, T01) yazılmadı; liste dosyalardan üretiliyor.
- **Şema:** `api/app/erklaerungen/content.py` (Pydantic; bloklar `text`, `table`, `example` + `highlight`, `merke`, `fehler`; `check` 3–5 tek seçimli soru, yanlışta dönülecek `block`; `related_tasks`). Dosyadan okunur, DB'ye seed edilmez. İçerik yükleyicisi `erklaerungen/`'i atlar (`api/app/content/loader.py`, `SKIP_DIRS` tek satır). `hinweis_tr` ve görev şemasına `erklaerung_ids` eklenmedi.
- **API:** `GET /api/erklaerungen?level=&category=&q=`, `GET /api/erklaerungen/{id}` (okundu kaydı, mini kontrol cevapsız), `POST /api/erklaerungen/{id}/check` (puan + açıklama + blok, son sonuç kaydedilir). Tablo `erklaerung_views` (`0010_a6_erklaerungen`, `down_revision = "0010_a6_placement"`: aynı akışın ikinci migrasyonu, zinciri eren sıraya koyar). Testler `tests/test_erklaerungen.py`.
- **Ekranlar:** `web/src/app/(app)/erklaerungen/` (liste: seviye/kategori sekmeleri, arama, boş durum; detay: bloklar, mobilde kaydırılan tablolar, "Merke" kutusu, "Jetzt üben" → ilgili görevler, mini kontrol). Metinler `de.json` → `erklaerungen`. 1280 ve 375 px'te tarayıcıda denendi. Seviye testi sonuç ekranında "Grammatik wiederholen" → `/erklaerungen`.
- **Yapılmadı:** menüde "Grammatik" bağlantısı (`app-header.tsx` + `de.json` → `nav`, eren'e sorulacak; şimdilik yalnızca adresle ve seviye testi sonucundan ulaşılıyor), Figma, alıştırma/sonuç ekranından bağlantılar (T05'in büyük kısmı), mini kontrolün ilerleme API'sinde görünmesi (T06), 34 anlatım daha (T07), E2E testi (T08).
- **Demo verisi (P24-T02):** `api/app/erklaerungen/demo_data.py` → `seed_demo(db, users)`; Deniz üç anlatımı okumuş, Konnektoren 4/4 ve Passiv 3/4 çözmüş olur. `app.demo.reset`'e bağlanmadı (P24-T03).

### 2026-12-10 · eren · Faz açıldı

- İstek: Uygulamaya konu anlatımları eklenmesi. P10'daki ders akışından bağımsız, her yerden erişilen bir kütüphane olarak planlandı. P10-T02/T04, açıklama bloklarını bu fazın içerik modelinden alır.
- Anlatımların dili sade Almanca. A1–A2 için Türkçe ipucu isteğe bağlı; bu karar T02'de ekiple netleştirilir.
