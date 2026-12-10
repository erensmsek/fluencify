# Fluencify İçerik Ekibi Rehberi

Bu rehber, kod yazmadan Fluencify'a alıştırma hazırlayan arkadaşlar için. Baştan sona bir kez okuman yeterli, sonra yalnızca "Hazır promptlar" bölümüne bakarsın.

## 1. Ne yapıyoruz?

Fluencify, TestDaF'a hazırlanan öğrenciler için bir web sitesi. Site hazır, ama içinde alıştırma az. Senin hazırlayacağın alıştırmalar sitede doğrudan öğrencinin önüne çıkacak.

Senin işin kısaca şu:

- Yapay zekâ (ChatGPT, Gemini, Claude gibi ücretsiz bir sohbet asistanı) ile alıştırma taslağı üretirsin.
- Taslağı kontrol eder, düzeltir ve ortak tabloya yapıştırırsın.
- Kod ekibi tabloyu tek komutla siteye aktarır. Senin hiçbir koda dokunman gerekmez.

**Teslim tarihi: 15 Aralık akşamı.** Demo 18 Aralık'ta.

## 2. Kim ne yapıyor?

| Kişi | Alan | Hangi sekmeler | Hedef (15.12'ye kadar) |
|---|---|---|---|
| Mert | Kelime (Wortschatz), kelime kartları, Redemittel | Kelime kartları, Eşleştirme, Tablo, Redemittel | ~150 kart, 8–10 alıştırma, 40+ Redemittel |
| Kayra | Dilbilgisi (Grammatik) A1–B1, seviye testi | Çoktan seçmeli, Boşluk doldurma, Sıralama, Seviye testi | 10–12 alıştırma, 50–60 seviye testi sorusu |
| Ali Eren | Okuma (Lesen) ve Yazma (Schreiben) | Çoktan seçmeli, Kısa cevap, Metinde işaretleme, Yazma | 8 okuma alıştırması, 4–6 yazma görevi |
| Emir | Dinleme (Hören) senaryoları ve Konuşma (Sprechen) | Hören senaryo, Çoktan seçmeli, Kısa cevap, Konuşma | 8 dinleme senaryosu (soruları ile), 4–6 konuşma görevi |

Herkes kendi alanı için 1–2 **strateji kartı** da yazar ("Strateji kartları" sekmesi). Strateji kartı, öğrenciye bu tür soruyu nasıl çözeceğini anlatır.

**Çapraz kontrol eşleri:** Mert ↔ Kayra, Ali Eren ↔ Emir. Arkadaşının satırlarını kontrol edersin, o da seninkileri. TestDaF formatına uygunluğa Eren bakar.

> Bilgi: Kelime kartları ve seviye testi siteye demodan sonra eklenecek. Yine de şimdi hazırla: ekran hazır olduğunda doğrudan yüklenecek.

## 3. Altın kurallar

1. **Kopyalama yok.** Resmi TestDaF, Goethe, telc sınavlarından veya ders kitaplarından metin, soru ya da ses kopyalanmaz. Çevrilmez ve "biraz değiştirip" de kullanılmaz. Her şey özgün olmalı. Yapay zekâya da bunu söyle (hazır promptlarda yazıyor).
2. **Tek doğru cevap.** Her sorunun yalnızca bir doğru cevabı olmalı. Yanlış seçenekler mantıklı görünmeli ama kesin yanlış olmalı.
3. **Seviyeye uygun dil.** A1 sorusunda B2 kelime olmaz. Emin değilsen daha basit yaz.
4. **Öğrencinin gördüğü her şey Almanca.** Soru, seçenek, talimat ve metin Almanca olur. "Açıklama" ve "Not" sütunları basit Türkçe olabilir.
5. **Yapay zekâya körü körüne güvenme.** Her satırı oku. Cevap gerçekten doğru mu, Almanca doğru mu? Şüpheliysen [languagetool.org](https://languagetool.org) sitesine yapıştırıp kontrol et (ücretsiz).
6. **Tablonun yapısını bozma.** Sekme adını değiştirme, sütun ekleme/silme, başlık satırını değiştirme. Kod bu adları okuyor.

## 4. Adım adım iş akışı

1. **Tabloyu aç.** Drive klasöründeki "Fluencify İçerik Tablosu" dosyası. Önce "Başla" sekmesini oku.
2. **Kendi sekmeni seç.** Gri satırlar örnektir, onlara dokunma. Kendi satırlarını onların altına, ilk boş satıra yazarsın.
3. **Başlık satırını kopyala.** Sekmenin 1. satırındaki başlıkları seç (A1'den son dolu başlığa kadar) ve kopyala.
4. **Yapay zekâya promptu ver.** Aşağıdan kendi promptunu kopyala, köşeli parantezli yerleri doldur. Kopyaladığın başlık satırını da promptta belirtilen yere yapıştır.
5. **Cevabı kontrol et.** Yapay zekâ her alıştırma için satırlar verecek. Oku, yanlışları düzelttir ("3. sorunun cevabı yanlış, düzelt" gibi).
6. **Tabloya yapıştır.** Yapay zekânın verdiği kod kutusundaki satırları kopyala. Tabloda kendi sekmende ilk boş satırın **A sütununa** tıklayıp yapıştır. Sütunlar kendiliğinden yerine oturur.
7. **Kontrol et.** Her değer doğru sütunda mı? Açılır listeli sütunlarda kırmızı uyarı üçgeni varsa değeri listeden seç.
8. **Durum: taslak** kalsın. Arkadaşına "MM-001 ile MM-005 arası hazır" diye yaz.
9. **Çapraz kontrol.** Arkadaşın satırları kontrol eder, gerekirse düzeltir. "Kontrol eden" sütununa adını yazar ve Durum'u **kontrol edildi** yapar.
10. **Format onayı.** TestDaF formatlı görevlere (LES-, HOE-, SCH-, SPR-) Eren bakıp **onaylandı** yapar. Serbest alıştırmalarda (GEN-) "kontrol edildi" yeterli.
11. **Aktarım.** Kod ekibi (Yiğithan) tabloyu siteye aktarır. Hatalı satır olursa satır numarasıyla sana yazar.

### Durum sütunu

| Durum | Anlamı | Siteye gider mi? |
|---|---|---|
| taslak | Yeni yazıldı, kontrol edilmedi | Hayır |
| kontrol edildi | Çapraz kontrolden geçti | Evet |
| format onaylı | Eren formatı kontrol etti | Evet |
| onaylandı | Son onay verildi | Evet |

## 5. Tablo nasıl doldurulur?

**Görev ID:** Bir alıştırmanın kimliğidir. Baş harflerin ve 3 haneli bir numaradan oluşur: Mert Mirzaoğlu → `MM-001`, Kayra Görgeç → `KG-001`, Ali Eren Yaşa → `AY-001`, Emir Tuna → `ET-001`. Numaralar her sekmede değil, kişi başına artar: MM-001, MM-002 … Aynı alıştırmanın bütün satırlarına aynı ID yazılır.

**Bir alıştırma = birkaç satır.** Örneğin 5 soruluk bir çoktan seçmeli alıştırma 5 satırdır. Seviye, Konu, Başlık, Talimat, Metin ve Durum gibi alıştırma bilgileri **yalnızca ilk satıra** yazılır. Diğer satırlarda bunlar boş kalabilir.

**Açıklamalar:** Başlık hücrelerinin sağ üst köşesindeki küçük üçgenin üstüne gelince her sütunun açıklaması çıkar.

Sekme sekme:

- **Çoktan seçmeli:** Her satır bir sorudur. A–D seçenekler, "Doğru" sütununa doğru seçeneğin harfi yazılır. Okuma alıştırmasında metni ilk satırdaki "Metin" sütununa yaz.
- **Boşluk doldurma:** Metni ilk satıra yaz ve boşlukları `[1]`, `[2]` … diye işaretle. Her boşluk ayrı bir satırdır. "Boşluk no" sütununa numarasını, sonra seçenekleri yaz.
- **Eşleştirme:** Her satır bir çifttir (Sol taraf → Doğru eşi). Fazladan yanlış seçenek eklemek için "Sol taraf" boş, yalnız "Doğru eşi" dolu bir satır yaz.
- **Tablo:** İfadeleri kategorilere ayırma (ör. der/die/das). Kategorileri yalnızca ilk satıra `der; die; das` gibi yaz.
- **Sıralama:** Parçaları **doğru sırayla** alt alta yaz, site karıştırır. Bir alıştırmada birden fazla cümle varsa "Soru no" ile ayır.
- **Metinde işaretleme:** Metni parçalara böl, her parça bir satır. Öğrencinin bulması gereken parçaya (ör. hatalı yer) "Evet" yaz.
- **Kısa cevap:** Soru ve doğru sayılacak bütün yazımlar `um 9 Uhr; 9 Uhr` gibi `;` ile ayrılmış olarak yazılır.
- **Yazma / Konuşma:** Her görev tek satırdır. Bunlara yapay zekâ puan verecek (sitede "KI-Einschätzung" olarak görünür).
- **Hören senaryo:** Dinleme metni. Her konuşma satırı bir satırdır. Sorular "Çoktan seçmeli" veya "Kısa cevap" sekmesinde **aynı Görev ID ile** ve Görev tipi `GEN-LISTEN` olarak yazılır. Ses kayıtları daha sonra kod ekibi tarafından yapay sesle üretilir.
- **Kelime kartları:** Her satır bir karttır. Aynı destedeki kartlara aynı "Deste" adı yazılır.
- **Seviye testi:** Her satır bir sorudur (A1–C1 karışık). Kayra hazırlar.
- **Strateji kartları:** Her satır bir görev tipinin kartıdır. Adımları ` | ` ile ayır.
- **Redemittel:** Her satır bir kalıp ifadedir (ör. "Meiner Meinung nach …").

### Görev tipleri

| Kod | Ne? |
|---|---|
| GEN-MC | Çoktan seçmeli dilbilgisi |
| GEN-GAP | Boşluk doldurma |
| GEN-ORDER | Sıralama (cümle kurma) |
| GEN-MATCH | Kelime eşleştirme / tablo |
| GEN-READ | Okuma alıştırması |
| GEN-LISTEN | Dinleme alıştırması |
| GEN-WRITE | Yazma görevi |
| GEN-SPEAK | Konuşma görevi |

LES-, HOE-, SCH-, SPR- ile başlayanlar gerçek TestDaF formatıdır. Bu formatların kesin kuralları var (soru sayısı, metin uzunluğu), o yüzden yalnızca Eren'le konuşarak kullan.

### Konular

A1–B1 için: alltag, familie, wohnen, essen, reisen, arbeit, freizeit, gesundheit, einkaufen.

B2–C1 (TestDaF) için: hochschule_alltag, bildung, gesellschaft, umwelt, technik, digitalisierung, wirtschaft, medizin, naturwiss, geistes_sozialwiss, forschung, kultur.

## 6. Hazır promptlar

Her promptta köşeli parantezli yerleri (`[ … ]`) kendine göre doldur. `[BAŞLIK SATIRI]` yerine kendi sekmenin 1. satırından kopyaladığın başlıkları yapıştır.

Her promptun sonunda aynı **çıktı kuralları** var. Bu kuralları silme: tabloya düzgün yapıştırabilmen için gerekli.

### Ortak çıktı kuralları (her promptun sonunda var)

```text
ÇIKTI KURALLARI:
- Çıktıyı tek bir kod bloğu içinde ver, başka açıklama yazma.
- Her satır tabloya bir satırdır. Hücreleri TAB karakteriyle ayır. Başlık satırını tekrar yazma.
- Sütun sırası tam olarak şu başlıklar gibi olmalı: [BAŞLIK SATIRI]
- Boş kalacak hücreyi de TAB ile atla, sütun sayısı her satırda aynı olsun.
- Hücre içinde satır sonu kullanma. Liste gerekiyorsa öğeleri " | " ile ayır.
- Düz tırnak (") kullanma, Almanca tırnak („…“) kullan.
- Görev bilgileri (Görev tipi, Seviye, Konu, Başlık, Talimat, Metin) yalnızca alıştırmanın ilk satırında olsun.
- "Hazırlayan" = [ADIN], "Durum" = taslak. "Kontrol eden" ve "Not" boş kalsın.
- Bütün metinler özgün olsun. TestDaF, Goethe, telc veya ders kitaplarından alıntı, çeviri ya da uyarlama yapma.
```

### Mert: kelime kartları

```text
Sen Almanca öğretmenisin. TestDaF'a hazırlanan Türk öğrenciler için [SEVİYE, ör. A2] seviyesinde, "[KONU, ör. wohnen]" konusunda [SAYI, ör. 30] kelime kartı hazırla. Deste adı: "[DESTE ADI, ör. Wohnen A2]".
- Sık kullanılan, seviyeye uygun kelimeler seç. Aynı kelimeyi iki kez yazma.
- İsimlerde Artikel ve Plural doldur, diğer türlerde boş bırak.
- Wortart şunlardan biri olsun: Nomen, Verb, Adjektiv, Adverb, Präposition, Konjunktion, Ausdruck.
- Definition: seviyeye uygun basit Almanca tanım (Türkçe değil). Beispielsatz: kısa, doğal bir cümle. Türkçe: Türkçe karşılık.
[ORTAK ÇIKTI KURALLARINI BURAYA YAPIŞTIR]
```

Eşleştirme ve tablo alıştırmaları için ilk cümleyi değiştir, gerisi aynı: "… [SEVİYE] seviyesinde, '[KONU]' konusunda [SAYI] eşleştirme alıştırması hazırla. Her alıştırmada 6 çift ve 2 yanlış seçenek olsun. Görev ID'leri MM-[NUMARA]'dan başlasın. Görev tipi GEN-MATCH."

Redemittel için: "Yazma ve konuşma görevlerinde kullanılacak, [SEVİYE] seviyesinde 20 Redemittel yaz. Kategoriler: Meinung äußern, Argumentieren, Vor- und Nachteile, Beispiele geben, Zusammenfassen, Grafik beschreiben."

### Kayra: dilbilgisi alıştırması

```text
Sen Almanca öğretmenisin. TestDaF'a hazırlanan Türk öğrenciler için [SEVİYE] seviyesinde "[DİLBİLGİSİ KONUSU, ör. Perfekt mit haben/sein]" konusunda [SAYI, ör. 3] alıştırma hazırla.
- Görev tipi: [GEN-MC / GEN-GAP / GEN-ORDER]. Konu sütunu: [KONU, ör. alltag].
- Görev ID'leri KG-[NUMARA, ör. 004]'ten başlasın. Her alıştırmada 6–8 soru (boşluk doldurmada 5–6 boşluk) olsun.
- Çoktan seçmelide 4 seçenek (A–D), tek doğru cevap. Doğru cevap harfleri karışık dağılsın.
- Boşluk doldurmada metni ilk satırdaki "Metin" sütununa yaz, boşlukları [1], [2] diye işaretle. Her boşluk ayrı satır.
- Sıralamada parçaları doğru sırayla alt alta yaz ("Soru no" ile her cümleyi ayır).
- "Açıklama" sütununa doğru cevabın kuralını kısa Türkçe yaz.
[ORTAK ÇIKTI KURALLARINI BURAYA YAPIŞTIR]
```

Seviye testi için: "A1'den C1'e kadar her seviyeden [SAYI] soru olacak şekilde seviye testi soruları hazırla. Soru ID'leri A1-001, A2-001 … biçiminde olsun. Beceri: Grammatik veya Wortschatz. Her soruda 4 seçenek, tek doğru cevap."

### Ali Eren: okuma ve yazma

```text
Sen TestDaF'a hazırlayan bir Almanca öğretmenisin. [SEVİYE] seviyesinde, "[KONU, ör. hochschule_alltag]" konusunda [SAYI, ör. 2] okuma alıştırması hazırla.
- Görev tipi GEN-READ. Görev ID'leri AY-[NUMARA]'dan başlasın.
- Her alıştırmada [UZUNLUK, ör. 150–200] kelimelik özgün bir metin yaz (ör. bir üniversite duyurusu, blog yazısı, e-posta). Metni ilk satırdaki "Metin" sütununa koy.
- Metinle ilgili 5 soru yaz. Cevap metinde açıkça bulunmalı ama kelimesi kelimesine aynı olmamalı.
- Çoktan seçmelide 4 seçenek, tek doğru cevap. "Açıklama" sütununa cevabın metinde nerede olduğunu kısa yaz.
[ORTAK ÇIKTI KURALLARINI BURAYA YAPIŞTIR]
```

Kısa cevap sekmesi için: "… soruları kısa cevaplı olsun. 'Kabul edilen cevaplar' sütununa doğru sayılacak bütün yazımları ; ile yaz (ör. um 9 Uhr; 9 Uhr)."

Yazma görevi için: "[SEVİYE] seviyesinde [SAYI] yazma görevi hazırla (Görev tipi GEN-WRITE). Görev metni öğrenciye ne yazacağını ve hangi 3 noktaya değinmesi gerektiğini söylesin. En az/en çok kelime ve süre (dk) yaz. B2–C1'de görüş bildirme ve grafik yorumlama görevleri de olsun. Grafik varsa verisini 'Grafik verisi' sütununa '2020: 35; 2024: 52' biçiminde yaz."

### Emir: dinleme ve konuşma

Dinleme alıştırması iki sekmeye yazılır: diyalog "Hören senaryo" sekmesine, sorular "Çoktan seçmeli" (veya "Kısa cevap") sekmesine. Bu yüzden promptu iki kez kullanırsın. İlk seferde Hören senaryo başlıklarını, ikinci seferde soru sekmesinin başlıklarını verirsin.

```text
Sen Almanca öğretmenisin. [SEVİYE] seviyesinde, "[KONU, ör. alltag]" konusunda [SAYI, ör. 2] dinleme alıştırması hazırla. Görev ID'leri ET-[NUMARA]'dan başlasın.
1) Önce her alıştırma için 2 kişilik, [UZUNLUK, ör. 10–14] repliklik doğal ve özgün bir diyalog yaz. Konuşmacılara Almanca isim ver, Cinsiyet sütununa K veya E yaz. Bu çıktı "Hören senaryo" sekmesine gidecek. Sütunlar: [HÖREN SENARYO BAŞLIK SATIRI]
2) Ben "devam" dediğimde aynı ID'lerle her diyalog için 5 soru yaz. Görev tipi GEN-LISTEN, 4 seçenek, tek doğru cevap. Cevap diyalogda duyulmalı. Bu çıktı "Çoktan seçmeli" sekmesine gidecek. Sütunlar: [ÇOKTAN SEÇMELİ BAŞLIK SATIRI]
[ORTAK ÇIKTI KURALLARINI BURAYA YAPIŞTIR — "Sütun sırası" satırını sil, yukarıda verdik]
```

Konuşma görevi için: "[SEVİYE] seviyesinde [SAYI] konuşma görevi hazırla (Görev tipi GEN-SPEAK). Görev metni öğrenciye ne anlatacağını söylesin. Hazırlık ve konuşma süresini saniye olarak yaz (A2: 30/60, B2: 60/90 gibi). 'Beklenen içerik' sütununa iyi bir cevapta olması gerekenleri yaz."

## 7. Teslimden önce kontrol listesi

- [ ] Her alıştırmanın ilk satırında Görev tipi, Seviye, Konu, Başlık dolu.
- [ ] Aynı alıştırmanın bütün satırlarında aynı Görev ID var.
- [ ] Her sorunun tek doğru cevabı var ve "Doğru" sütunu doğru.
- [ ] Almanca LanguageTool'dan geçti.
- [ ] Hiçbir metin bir sınavdan veya kitaptan alınmadı.
- [ ] Açılır listeli sütunlarda kırmızı üçgen yok.
- [ ] Durum "taslak" ve arkadaşına kontrol için haber verdin.

## 8. Takıldığında

- Tabloda bir şey bozulduysa: Dosya → Sürüm geçmişi menüsünden eski hali geri yüklenebilir. Panik yok.
- Yapay zekâ sütunları kaydırdıysa, ona "sütun sayısı her satırda [N] olmalı, tekrar ver" de.
- Format ve TestDaF soruları için Eren'e, tablo ve aktarım sorunları için Yiğithan'a yaz.

---

Kod ekibi için not: Tablo yapısı `api/app/content/sheet_import.py` dosyasındaki `TABS` listesinden gelir. Şablon `python tools/make_content_template.py` ile üretilir. Aktarım komutu `python tools/sheet_to_yaml.py --sheet <ID>` (veya `--xlsx dosya.xlsx`), ardından `python tools/validate_content.py` çalıştırılır.
