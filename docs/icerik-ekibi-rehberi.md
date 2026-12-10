# Fluencify İçerik Ekibi Rehberi

Bu rehber, kod yazmadan Fluencify'a alıştırma hazırlayan arkadaşlar için yazıldı. Bir kez baştan sona oku. Sonrasında çoğunlukla 6. bölüme (yapay zekâ promptları) ve 9. bölüme (şablonlar) bakman yeterli.

## 1. Ne yapıyoruz?

Fluencify, TestDaF'a hazırlanan öğrenciler için bir web sitesi. Site çalışıyor ama içinde alıştırma az. Senin hazırlayacağın alıştırmalar doğrudan öğrencinin önüne çıkacak.

İş üç adımdan oluşuyor:

1. **Yaz:** Sorularını rahatça bir Word, Google Dokümanlar ya da Markdown dosyasına yazarsın. Burada format derdi yok.
2. **Dönüştür:** Kontrol edilmiş soruları yapay zekâ ile sitenin okuduğu dosya biçimine (YAML) çevirirsin. Hazır prompt ve şablonlar bu rehberde.
3. **Teslim et:** Çıkan metni bir .txt dosyasına kaydedip Drive'daki kendi klasörüne yüklersin. Kod ekibi dosyayı tek komutla siteye ekler.

**Teslim: 15 Aralık akşamı.** Demo 18 Aralık'ta. **13 Aralık'a kadar ilk küçük teslimi** (2–3 alıştırma) yap ki biçimde bir sorun varsa erkenden görelim.

## 2. Kim ne yapıyor?

| Kişi | Alan | Hedef (15.12'ye kadar) |
|---|---|---|
| Mert | Kelime (Wortschatz): kelime kartları, eşleştirme ve tablo alıştırmaları, Redemittel | ~150 kart (5–6 deste), 8–10 alıştırma, 40+ Redemittel |
| Emir | Dilbilgisi (Grammatik) A1–B1 ve seviye testi soruları | 10–12 alıştırma, 50–60 seviye testi sorusu (A1–C1) |
| Ali Eren | Okuma (Lesen) ve yazma (Schreiben) | 8 okuma alıştırması, 4–6 yazma görevi |
| Kayra | Dinleme (Hören) ve konuşma (Sprechen) | 8 dinleme alıştırması (diyalog + sorular), 4–6 konuşma görevi |

- **Strateji kartı:** Herkes kendi alanı için 1–2 tane yazar. Strateji kartı, öğrenciye o tür soruyu nasıl çözeceğini anlatır.
- **Çapraz kontrol eşleri:** Mert ↔ Emir, Ali Eren ↔ Kayra. Arkadaşının Word dosyasını sen kontrol edersin, o da seninkini.
- **TestDaF formatı:** Uygunluğa Eren bakar.

**Görev ID'leri:** Her alıştırmanın bir kimliği olur. Kimlik baş harflerin ve 3 haneli bir numaradan oluşur, küçük harfle yazılır. Numaralar kişi başına artar: 001, 002, 003 … Aynı ID iki kez kullanılmaz.

| Kişi | ID |
|---|---|
| Mert Mirzaoğlu | `mm-001` |
| Emir Tuna | `et-001` |
| Ali Eren Yaşa | `ay-001` |
| Kayra Görgeç | `kg-001` |

> Bilgi: Kelime kartları ve seviye testi ekranları demodan sonra gelecek. Yine de şimdi hazırla, ekran hazır olunca doğrudan yüklenecek.

## 3. Platformdaki bir alıştırmada neler olmalı?

### 3.1 Her alıştırmada olması gerekenler

| Özellik | Ne demek? | Örnek |
|---|---|---|
| Başlık | Kısa, Almanca, konuyu söyler | „Perfekt mit haben oder sein" |
| Seviye | A1, A2, B1, B2 veya C1. Kelimeler ve cümle yapısı bu seviyeye uygun olur | A2 |
| Konu | Aşağıdaki listeden 1–2 konu | alltag |
| Beceri | Kelime, dilbilgisi, okuma, dinleme, yazma veya konuşma | grammatik |
| Talimat | Öğrenciye ne yapacağını söyleyen 1–2 Almanca cümle, "Sie" hitabıyla | „Wählen Sie die richtige Antwort." |
| Önerilen süre | Öğrencinin yaklaşık ne kadar sürede bitireceği | 5 dakika |
| Sorular | Kısa alıştırmada 5–8 soru. Okuma ve dinlemede bir metne 4–6 soru | |
| Tek doğru cevap | Her sorunun yalnızca bir doğru cevabı olur | |
| Mantıklı çeldiriciler | Yanlış seçenekler akla yatkın görünür ama kesin yanlıştır. "Saçma" seçenek konmaz | |
| Açıklama | Doğru cevabın neden doğru olduğunu anlatan 1 cümle. Öğrenci cevabı kontrol edince görür | „gehen → Perfekt mit sein." |
| Özgünlük | Metin, soru ve diyalog tamamen yeni olur | |

### 3.2 Seviyeye göre metin uzunluğu (okuma ve dinleme)

| Seviye | Okuma metni | Dinleme diyaloğu |
|---|---|---|
| A1 | 40–80 kelime | 6–8 replik |
| A2 | 80–150 kelime | 8–12 replik |
| B1 | 150–250 kelime | 10–14 replik |
| B2 | 250–400 kelime | 12–18 replik |
| C1 | 400–600 kelime | 15–20 replik |

### 3.3 Öğrenci sitede ne görecek?

İçeriği hazırlarken bunu bilmek işine yarar:

- **Alıştırma modu:** Öğrenci soruları cevaplar ve "Kontrol et"e basar. Doğrular yeşil, yanlışlar kırmızı görünür. Her sorunun altında senin yazdığın açıklama çıkar ve puan gösterilir. Öğrenci isterse tekrar dener. **Bu yüzden açıklama çok önemli:** öğrencinin hatasından öğrendiği tek yer orası.
- **Strateji paneli:** Görev ekranında "Strategie" düğmesi var. Senin yazdığın strateji kartı orada açılır.
- **Okuma:** Metin solda, sorular sağda durur. Okuma metni tek parça, paragraflı olmalı.
- **Dinleme:** Öğrenci sesi dinler. Alıştırmada tekrar dinleyebilir, sınav modunda yalnızca bir kez. Cevapladıktan sonra diyaloğun yazılı hali (transkript) gösterilir. Sesi yapay ses üretir. Bu yüzden diyalogda her replik **kimin konuştuğu ve cinsiyeti** ile yazılır.
- **Yazma:** Öğrenci metnini editöre yazar. Kelime sayacı ve umlaut düğmeleri (ä, ö, ü, ß) var. Gönderince yapay zekâ metni değerlendirir ve hataları işaretler. Bu puan sitede "KI-Einschätzung" (yapay zekâ tahmini) olarak gösterilir. Görev metni öğrenciye **neyi, kime, hangi noktalara değinerek** yazacağını açıkça söylemeli.
- **Konuşma:** Önce hazırlık süresi, sonra konuşma süresi başlar. Öğrenci mikrofonla kaydeder, yapay zekâ geri bildirim verir. Görevde neyi anlatacağı ve iyi bir cevapta olması gerekenler ("beklenen içerik") yazılmalı.
- **Kelime kartları (sonra gelecek):** Kartın ön yüzünde kelime, arka yüzünde artikel, çoğul, Almanca tanım, örnek cümle ve Türkçe karşılık olur.

### 3.4 Alıştırma türleri

| Tür | Öğrenci ne yapar? | Senin hazırlaman gereken |
|---|---|---|
| Çoktan seçmeli | 3–4 seçenekten birini seçer | Soru, 4 seçenek (A1–A2'de 3 de olur), doğru cevap, açıklama |
| Boşluk doldurma | Metindeki her boşluk için açılır listeden seçer | Kısa metin, her boşluk için 4 seçenek, doğru cevaplar |
| Sıralama | Cümle parçalarını sürükleyip doğru sıraya koyar | Parçalar (doğru sırayla yazılır, site karıştırır) |
| Eşleştirme | Soldaki ifadeleri sağdakilerle eşler | 4–8 çift ve 1–2 fazla (yanlış) seçenek |
| Tablo / kategori | İfadeleri gruplara ayırır (ör. der/die/das) | 2–4 kategori, 6–10 ifade |
| Kısa cevap | 1–5 kelimelik cevap yazar | Soru ve doğru sayılacak bütün yazımlar (um 9 Uhr / 9 Uhr) |
| Metinde işaretleme | Metinde doğru yeri tıklar (ör. hatalı kısım) | Parçalara bölünmüş metin, işaretlenecek parçalar |
| Okuma | Metni okur, sorulara cevap verir | Metin ve yukarıdaki türlerden sorular |
| Dinleme | Sesi dinler, sorulara cevap verir | Diyalog (konuşmacı + cinsiyet) ve sorular |
| Yazma | Metin yazar | Görev metni, en az/en çok kelime, süre |
| Konuşma | Konuşur, kaydeder | Görev metni, hazırlık/konuşma süresi, beklenen içerik |

### 3.5 Konular

- **A1–B1:** alltag, familie, wohnen, essen, reisen, arbeit, freizeit, gesundheit, einkaufen
- **B2–C1 (TestDaF):** hochschule_alltag, bildung, gesellschaft, umwelt, technik, digitalisierung, wirtschaft, medizin, naturwiss, geistes_sozialwiss, forschung, kultur

## 4. Altın kurallar

1. **Kopyalama yok.** Resmi TestDaF, Goethe veya telc sınavlarından ya da ders kitaplarından metin, soru veya ses alınmaz, çevrilmez, değiştirilip kullanılmaz. Yapay zekâya da bunu söyle (promptlarda yazıyor).
2. **Tek doğru cevap.** Şüpheli soruyu at ya da değiştir.
3. **Seviyeye uygun dil.** Emin değilsen daha basit yaz.
4. **Öğrencinin gördüğü her şey Almanca.** Talimat, soru, seçenek ve metin Almanca olur. Açıklama Almanca ya da çok basit Türkçe olabilir.
5. **Yapay zekâya körü körüne güvenme.** Her soruyu kendin oku. Almancadan emin değilsen [languagetool.org](https://languagetool.org) ile kontrol et (ücretsiz).
6. **Dosyadaki biçimi bozma.** Yapay zekânın verdiği dosya metnini elle düzenleme. Bir şey değişecekse yapay zekâdan tekrar iste. Girintiler (boşluklar) önemli.

## 5. Adım adım iş akışı

1. **Soru dosyanı aç.** Word, Google Dokümanlar veya bir Markdown dosyası olabilir. Adı: `mert-sorular.docx` gibi.
2. **Soruları yaz.** İstersen yapay zekâya taslak ürettir (6.1'deki "taslak promptu"), istersen kendin yaz. Her alıştırma için başlık, seviye, konu ve talimatı yaz. Sonra soruları, seçenekleri, doğru cevabı ve açıklamayı ekle. Düzen için 7. bölümdeki örneğe bak.
3. **Kendi kontrolünü yap.** 8. bölümdeki kontrol listesinden geç.
4. **Çapraz kontrol.** Dosyanı eşine gönder. O düzeltmeleri dosyada yorum olarak yazar, sen düzeltirsin. Alıştırmanın başına "✔ kontrol edildi – (eşinin adı)" yazılır. TestDaF tarzı (B2–C1) alıştırmalara ayrıca Eren bakar.
5. **Dönüştür.** Kontrol edilen alıştırmaları yapay zekâya ver, 6.2'deki "dönüştürme promptu" ile dosya biçimine çevirt. Promptun sonuna 9. bölümdeki ilgili şablonu da yapıştır.
6. **Yapay zekâya kontrol ettir.** 6.3'teki "kontrol promptu"nu kullan.
7. **Teslim dosyasını kaydet.**
   - Windows'ta Not Defteri'ni aç. Mac'te TextEdit'i aç, sonra Biçim → Düz Metin Yap.
   - Yapay zekânın verdiği kod kutularını (```yaml … ```) **olduğu gibi** alt alta yapıştır.
   - `isim-teslim-1.txt` adıyla kaydet (ör. `mert-teslim-1.txt`). Word'e ya da Google Dokümanlar'a yapıştırma: tırnak işaretlerini değiştirip dosyayı bozuyorlar.
8. **Yükle.** Drive'da **Fluencify İçerik → Teslim → kendi adın** klasörüne `.txt` dosyasını ve soru dosyanı (Word) yükle. Grupta "mert-teslim-1 yüklendi" diye haber ver.
9. **Geri bildirim.** Kod ekibi (Yiğithan) dosyayı siteye ekler. Hata çıkarsa hangi alıştırmada olduğunu sana yazar: sen yapay zekâ ile düzeltip `isim-teslim-2.txt` olarak yüklersin.

## 6. Hazır yapay zekâ promptları

ChatGPT, Gemini, Claude veya Le Chat gibi ücretsiz bir sohbet asistanı kullanabilirsin. Köşeli parantezli yerleri (`[ … ]`) kendine göre doldur.

### 6.1 Taslak promptu (soru üretmek için, isteğe bağlı)

```text
Sen deneyimli bir Almanca öğretmenisin. TestDaF'a hazırlanan Türk üniversite öğrencileri için [SEVİYE] seviyesinde, "[KONU]" konusunda [SAYI] adet [ALIŞTIRMA TÜRÜ, ör. çoktan seçmeli dilbilgisi alıştırması / okuma alıştırması / dinleme diyaloğu ve soruları] hazırla.
Odak: [ör. Perfekt mit haben/sein / Wohnungssuche / Präpositionen mit Dativ].
Kurallar:
- Her alıştırma: Almanca başlık, Almanca talimat ("Sie" hitabı), [5–8] soru.
- Her sorunun tek doğru cevabı olsun; yanlış seçenekler mantıklı ama kesin yanlış olsun. Doğru cevaplar A/B/C/D arasında karışık dağılsın.
- Her soruya doğru cevabın nedenini anlatan 1 cümlelik açıklama ekle.
- Kelimeler ve cümleler [SEVİYE] seviyesine uygun olsun.
- Okuma metni / diyalog uzunluğu: [rehberdeki tabloya göre, ör. 150–250 kelime].
- Dinleme diyaloğunda her repliği "İsim (K/E): metin" biçiminde yaz.
- Bütün metinler özgün olsun: TestDaF, Goethe, telc veya ders kitaplarından alıntı, çeviri ya da uyarlama yapma.
Sade, okunaklı bir biçimde yaz (numaralı sorular, seçenekler a) b) c) d), altında "Doğru: …" ve "Açıklama: …").
```

### 6.2 Dönüştürme promptu (Word'deki soruları dosya biçimine çevirmek için)

Bu promptu kopyala. `[ŞABLON]` yerine 9. bölümden alıştırma türüne uyan şablonu (kod kutusunun içini), `[SORULAR]` yerine Word dosyandan kontrol edilmiş alıştırmaları yapıştır.

```text
Aşağıdaki Almanca alıştırmaları Fluencify platformunun YAML biçimine çevir.

KURALLAR:
- Biçim, aşağıdaki ŞABLON ile birebir aynı olsun: aynı alan adları, aynı girinti (2 boşluk), aynı yapı. Alan ekleme, alan adını değiştirme.
- Her alıştırma ayrı bir ```yaml kod kutusunda olsun. Kod kutuları dışında hiçbir şey yazma.
- id: [ID ÖN EKİN, ör. mm]-[NUMARA, ör. 004]'ten başlayarak sırayla artsın (küçük harf).
- authors: ["[ADIN]"], review_status: draft, origin: ai_draft, license: internal, created_at: [BUGÜNÜN TARİHİ, YYYY-AA-GG].
- level: A1/A2/B1/B2/C1. topics: şu listeden: alltag, familie, wohnen, essen, reisen, arbeit, freizeit, gesundheit, einkaufen, hochschule_alltag, bildung, gesellschaft, umwelt, technik, digitalisierung, wirtschaft, medizin, naturwiss, geistes_sozialwiss, forschung, kultur.
- Seçenek id'leri a, b, c, d; boşluk id'leri g1, g2…; parça id'leri p1, p2…; eşleştirmede hedefler t1…, seçenekler o1…; kategoriler k1…, ifadeler s1…; işaretleme parçaları z1…; soru id'leri i1, i2…
- Metindeki boşluklar {{g1}}, {{g2}} biçiminde yazılır.
- Sıralamada parçalar doğru sırayla yazılır, answer da o sıradır.
- Metin içinde çift tırnak gerekiyorsa Almanca tırnak („…") kullan; değerleri yine "…" içine al.
- İçeriği (soru, seçenek, doğru cevap, açıklama) DEĞİŞTİRME, yalnızca biçimi çevir. Bir sorun görürsen kod kutularından sonra tek satırda "NOT:" diye yaz.

ŞABLON:
[ŞABLON]

SORULAR:
[SORULAR]
```

### 6.3 Kontrol promptu (dönüştürmeden hemen sonra, aynı sohbette)

```text
Şimdi ürettiğin YAML'ları şablona göre kontrol et:
1) Her alanın adı ve girintisi şablondakiyle aynı mı?
2) Her "answer" gerçekten var olan bir seçenek id'sini mi gösteriyor? Doğru cevap Word'deki ile aynı mı?
3) Her sorunun tek doğru cevabı var mı? Almanca hatası var mı?
4) id'ler sırayla ve tekrarsız mı?
Hata varsa düzeltilmiş halini aynı biçimde (yalnızca ```yaml kod kutuları) tekrar ver. Hata yoksa sadece "Kontrol tamam" yaz.
```

### 6.4 Kişiye özel ipuçları

- **Mert:** Kelime kartlarında bir deste = bir dosya (`wohnen-a1` gibi), destede 20–30 kart olur. İsimlerde artikel ve çoğul zorunludur. Tanım basit Almanca olur, Türkçe yalnızca `tr` alanına yazılır. Redemittel'i strateji kartlarının `redemittel` alanına ya da yazma/konuşma alıştırmalarının açıklamasına koy. Tamamen ayrı bir liste istersen Word'de "Redemittel" başlığı altında topla, Yiğithan ekler.
- **Emir:** Dilbilgisi alıştırmalarını tek bir konuya odakla (ör. sadece Dativ-Präpositionen). Seviye testinde A1'den C1'e her seviyeden 10–12 soru olsun. Kolaydan zora sırala. Her sorunun `level` alanı doğru olsun.
- **Ali Eren:** Okuma metinleri gerçek hayattan görünsün: duyuru, e-posta, blog, kısa haber. Sorular metnin farklı yerlerinden gelsin, cevap kelimesi kelimesine metinde olmasın. Yazma görevlerinde öğrencinin değineceği 3 nokta açıkça yazılsın.
- **Kayra:** Dinleme diyaloğunu yüksek sesle okuyunca doğal duyulmalı. 2 konuşmacı (biri K, biri E) en iyisi. Sorular diyalogdaki sırayla gitsin. Ses dosyasını kod ekibi üretecek, sen yalnızca `transcript` alanını eksiksiz yaz. Konuşma görevlerinde süreleri seviyeye göre ver (A2: 30 sn hazırlık / 60 sn konuşma, B2: 60 / 90).

## 7. Word dosyası için örnek düzen

Format serbest, ama böyle yazarsan hem eşin hem yapay zekâ kolay anlar:

```text
mm-004 · Eşleştirme · A1 · wohnen
Başlık: In der Wohnung
Talimat: Ordnen Sie zu. Nicht alle Sätze passen.
1. die Küche → Hier kocht man.
2. das Bad → Hier duscht man.
3. das Schlafzimmer → Hier schläft man.
Fazla seçenek: Hier parkt man das Auto.
✔ kontrol edildi – Emir
```

```text
et-002 · Çoktan seçmeli · A2 · alltag
Başlık: Perfekt mit haben oder sein
Talimat: Wählen Sie die richtige Antwort.
1. Gestern ___ ich ins Kino gegangen.
   a) habe  b) bin  c) hat  d) ist
   Doğru: b · Açıklama: gehen = Bewegung → sein
```

## 8. Teslimden önce kontrol listesi

- [ ] Her alıştırmanın ID'si, başlığı, seviyesi, konusu ve talimatı var.
- [ ] Her sorunun tek doğru cevabı ve kısa bir açıklaması var.
- [ ] Almanca LanguageTool'dan geçti.
- [ ] Hiçbir metin bir sınavdan veya kitaptan alınmadı.
- [ ] Eşin kontrol etti ("✔ kontrol edildi").
- [ ] Teslim dosyası `.txt` biçiminde ve kod kutuları olduğu gibi duruyor.
- [ ] ID'ler tekrar etmiyor (son kullandığın numarayı not al).

## 9. Şablonlar

Dönüştürme promptuna, alıştırma türüne uyan şablonu yapıştır. Şablonlardaki içerik yalnızca örnektir.

### Çoktan seçmeli (GEN-MC)
```yaml
id: et-001
schema_version: 1
task_type: GEN-MC
exam_format: null
skill: grammatik
level: A2
topics: [alltag]
title: "Perfekt mit haben oder sein"
instructions: "Wählen Sie die richtige Antwort."
timing: {work_seconds: 300}
items:
  - id: i1
    type: single_choice
    prompt: "Gestern ___ ich ins Kino gegangen."
    options:
      - {id: a, text: "habe"}
      - {id: b, text: "bin"}
      - {id: c, text: "hat"}
      - {id: d, text: "ist"}
    answer: b
    explanation: "gehen = Bewegung → Perfekt mit sein: ich bin gegangen."
scoring: {mode: auto}
meta:
  origin: ai_draft
  authors: ["Emir"]
  review_status: draft
  license: internal
  created_at: 2026-12-11
```

### Boşluk doldurma (GEN-GAP)
```yaml
id: et-002
schema_version: 1
task_type: GEN-GAP
exam_format: null
skill: grammatik
level: A2
topics: [reisen]
title: "Präpositionen: Mit dem Zug"
instructions: "Wählen Sie für jede Lücke das passende Wort."
items:
  - id: i1
    type: gap_select
    text: "Am Samstag fahre ich {{g1}} dem Zug {{g2}} Hamburg."
    gaps:
      - id: g1
        options: [{id: a, text: "mit"}, {id: b, text: "bei"}, {id: c, text: "von"}, {id: d, text: "zu"}]
      - id: g2
        options: [{id: a, text: "zu"}, {id: b, text: "nach"}, {id: c, text: "in"}, {id: d, text: "an"}]
    answer: {g1: a, g2: b}
    explanation: "mit + Verkehrsmittel; Städte: nach."
scoring: {mode: auto}
meta: {origin: ai_draft, authors: ["Emir"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Sıralama (GEN-ORDER)
```yaml
id: et-003
schema_version: 1
task_type: GEN-ORDER
exam_format: null
skill: grammatik
level: A2
topics: [freizeit]
title: "Satzbau: Verb an Position 2"
instructions: "Bringen Sie die Teile in die richtige Reihenfolge."
items:
  - id: i1
    type: order
    parts:
      - {id: p1, text: "Am Wochenende"}
      - {id: p2, text: "spiele"}
      - {id: p3, text: "ich"}
      - {id: p4, text: "Fußball."}
    answer: [p1, p2, p3, p4]
    explanation: "Das Verb steht immer an Position 2."
scoring: {mode: auto}
meta: {origin: ai_draft, authors: ["Emir"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Eşleştirme (GEN-MATCH, match)
```yaml
id: mm-001
schema_version: 1
task_type: GEN-MATCH
exam_format: null
skill: wortschatz
level: A1
topics: [wohnen]
title: "In der Wohnung"
instructions: "Ordnen Sie zu. Nicht alle Sätze passen."
items:
  - id: i1
    type: match
    targets:
      - {id: t1, text: "die Küche"}
      - {id: t2, text: "das Bad"}
      - {id: t3, text: "das Schlafzimmer"}
    options:
      - {id: o1, text: "Hier kocht man."}
      - {id: o2, text: "Hier duscht man."}
      - {id: o3, text: "Hier schläft man."}
      - {id: o4, text: "Hier parkt man das Auto."}
    answer: {t1: o1, t2: o2, t3: o3}
scoring: {mode: auto}
meta: {origin: ai_draft, authors: ["Mert"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Tablo / kategori (GEN-MATCH, category)
```yaml
id: mm-002
schema_version: 1
task_type: GEN-MATCH
exam_format: null
skill: wortschatz
level: A1
topics: [wohnen]
title: "der, die oder das?"
instructions: "Ordnen Sie jedes Wort dem richtigen Artikel zu."
items:
  - id: i1
    type: category
    categories:
      - {id: k1, text: "der"}
      - {id: k2, text: "die"}
      - {id: k3, text: "das"}
    statements:
      - {id: s1, text: "Tisch"}
      - {id: s2, text: "Lampe"}
      - {id: s3, text: "Sofa"}
    answer: {s1: k1, s2: k2, s3: k3}
scoring: {mode: auto}
meta: {origin: ai_draft, authors: ["Mert"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Okuma + kısa cevap (GEN-READ)
```yaml
id: ay-001
schema_version: 1
task_type: GEN-READ
exam_format: null
skill: lesen
level: A2
topics: [hochschule_alltag]
title: "Die Bibliothek"
instructions: "Lesen Sie den Text und beantworten Sie die Fragen mit wenigen Wörtern."
stimulus:
  - id: s1
    kind: text
    body: |
      Die Bibliothek ist von Montag bis Freitag von 9 bis 20 Uhr geöffnet.
      Am Wochenende bleibt sie geschlossen.
items:
  - id: i1
    type: short_answer
    prompt: "Wann schließt die Bibliothek?"
    accepted: ["um 20 Uhr", "20 Uhr", "um acht Uhr abends"]
    max_words: 5
  - id: i2
    type: single_choice
    prompt: "Ist die Bibliothek am Samstag geöffnet?"
    options: [{id: a, text: "Ja"}, {id: b, text: "Nein"}]
    answer: b
scoring: {mode: short_answer}
meta: {origin: ai_draft, authors: ["Ali Eren"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Metinde işaretleme (text_select)
```yaml
id: ay-002
schema_version: 1
task_type: GEN-READ
exam_format: null
skill: lesen
level: A2
topics: [alltag]
title: "Finden Sie den Fehler"
instructions: "Klicken Sie auf den Satzteil mit dem Fehler."
items:
  - id: i1
    type: text_select
    segments:
      - {id: z1, text: "Gestern bin ich"}
      - {id: z2, text: "nach Hause"}
      - {id: z3, text: "gegeht."}
    answer: [z3]
    explanation: "Partizip von gehen: gegangen."
scoring: {mode: auto}
meta: {origin: ai_draft, authors: ["Ali Eren"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Yazma (GEN-WRITE)
```yaml
id: ay-003
schema_version: 1
task_type: GEN-WRITE
exam_format: null
skill: schreiben
level: B1
topics: [hochschule_alltag]
title: "E-Mail an die Dozentin"
instructions: >-
  Sie sind krank und können nicht zum Seminar kommen. Schreiben Sie Ihrer Dozentin eine E-Mail:
  Entschuldigung, Grund, Frage nach den Unterlagen.
timing: {work_seconds: 1200}
items:
  - id: i1
    type: open_text
    prompt: "Ihr Text:"
    min_words: 80
    max_words: 120
scoring: {mode: rubric_ai, rubric_id: GEN-WRITE}
meta: {origin: ai_draft, authors: ["Ali Eren"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Dinleme (GEN-LISTEN)
```yaml
id: kg-001
schema_version: 1
task_type: GEN-LISTEN
exam_format: null
skill: hoeren
level: A2
topics: [alltag]
title: "Keine Zeit"
instructions: "Hören Sie das Gespräch. Wählen Sie die richtige Antwort."
stimulus:
  - id: s1
    kind: audio
    src: audio/kg-001.mp3
    transcript: |
      Lena (K): Hallo Tom, hast du heute Abend Zeit?
      Tom (E): Leider nicht, ich muss für die Prüfung lernen.
items:
  - id: i1
    type: single_choice
    prompt: "Warum hat Tom keine Zeit?"
    options:
      - {id: a, text: "Er arbeitet."}
      - {id: b, text: "Er lernt."}
      - {id: c, text: "Er ist krank."}
    answer: b
scoring: {mode: auto}
meta: {origin: ai_draft, authors: ["Kayra"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Konuşma (GEN-SPEAK)
```yaml
id: kg-002
schema_version: 1
task_type: GEN-SPEAK
exam_format: null
skill: sprechen
level: A2
topics: [freizeit]
title: "Mein Wochenende"
instructions: "Erzählen Sie: Was machen Sie am Wochenende gern? Warum?"
timing: {prep_seconds: 30, answer_seconds: 60}
items:
  - id: i1
    type: speech
    prompt: "Sprechen Sie jetzt."
    explanation: "Gute Antwort: zwei Aktivitäten, Begründung mit weil."
scoring: {mode: rubric_ai, rubric_id: GEN-SPEAK}
meta: {origin: ai_draft, authors: ["Kayra"], review_status: draft, license: internal, created_at: 2026-12-11}
```

### Strateji kartı
```yaml
id: GEN-MC
title: "So lösen Sie Multiple-Choice-Aufgaben"
ziel: "Sie wählen die grammatisch richtige Form."
schritte:
  - "Lesen Sie den ganzen Satz."
  - "Suchen Sie das Subjekt."
  - "Prüfen Sie jede Option."
typische_fehler:
  - "Nur die Lücke lesen, nicht den ganzen Satz."
zeitmanagement: "Etwa 30 Sekunden pro Frage."
redemittel: []
```

### Kelime destesi
```yaml
id: wohnen-a1
title: "Wohnen A1"
level: A1
topics: [wohnen]
authors: ["Mert"]
review_status: draft
cards:
  - wort: "Tisch"
    artikel: "der"
    plural: "die Tische"
    wortart: Nomen
    definition: "ein Möbelstück, an dem man isst oder arbeitet"
    beispiel: "Der Tisch steht in der Küche."
    tr: "masa"
```

### Seviye testi
```yaml
id: einstufung-et-1
authors: ["Emir"]
review_status: draft
questions:
  - id: a1-001
    level: A1
    skill: grammatik
    prompt: "Wie ___ du?"
    options: [{id: a, text: "heiße"}, {id: b, text: "heißt"}, {id: c, text: "heißen"}, {id: d, text: "heißt ihr"}]
    answer: b
    explanation: "du → heißt"
```

## 10. Takıldığında

- **Yapay zekâ biçimi bozarsa:** Ona "Şablondaki alan adlarını ve girintiyi birebir kullan, tekrar ver" de.
- **Format veya TestDaF sorusu:** Eren'e yaz.
- **Dosya ve yükleme sorunu:** Yiğithan'a yaz.

---

Kod ekibi için not: Teslim dosyaları `python tools/import_content_batch.py <dosya.txt …>` ile `content/` altına dağıtılır, ardından `python tools/validate_content.py` çalıştırılır. Ses dosyası olmayan dinleme görevleri `content-inbox/hoeren/` klasörüne yazılır (P03-T05 ile ses üretilince taşınır). Bu rehberdeki şablonlar `api/tests/test_content_batch.py` ile test edilir.
