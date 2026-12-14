# Kâğıt Tabanlı TestDaF (papierbasierter TestDaF) – Sınav Analizi

> Kapsam: Hâlâ uygulanan **kâğıt tabanlı TestDaF**. Dijital sürüm için bkz. [01-testdaf-sinav-analizi.md](01-testdaf-sinav-analizi.md).
> Durum: 2026-12-07 itibarıyla resmi siteden derlendi. 2026-12-13'te (P16-T01) "Aufbau des papierbasierten TestDaF" sayfasından yeniden teyit edildi: bölüm süreleri, item sayıları, dinleme sayıları ve 10 dakikalık aktarma süreleri doğru. Kalan "⚠️" işaretleri resmi HTML sayfalarında yazmıyor; Modelltest PDF'leri (testdaf.de → Modelltests) otomatik okunamadı. Neden kaldıkları ve şimdilik hangi değerin kullanıldığı her işaretin yanında yazıyor.

## 1. Neden ikisi birden?

- Kâğıt tabanlı TestDaF hâlâ yılda birkaç kez yapılıyor. Örnek: 2026'da 10.02, 19.05, 09.07 ve 15.10 tarihlerinde. Sonraki tarih 02.02.2027, kayıtlar 13.12.2026'ya kadar açık. Yurt dışındaki birçok test merkezi (ör. Goethe-Enstitüleri) yalnızca kâğıt sürümü sunuyor.
- Resmi sayfalarda kâğıt sürümün kaldırılacağına dair bir ifade yok.
- İki sürümün **puan mantığı aynı** (bölüm başına TDN 3/4/5). **Görev formatları farklı.** Öğrenci hangi sürüme gireceğini kendisi seçer, platform ikisine de hazırlamalı.

## 2. Genel yapı

| Bölüm | Kod | Metin/görev | Item | Süre | Not |
|---|---|---|---|---|---|
| Leseverstehen | LV-1…3 | 3 metin | 30 | 60 dk | 50 dk çözme + 10 dk cevap kâğıdına aktarma |
| Hörverstehen | HV-1…3 | 3 kayıt | 25 | ~40 dk | HV-1 ve HV-2 bir kez, HV-3 **iki kez** dinlenir; sonunda 10 dk aktarma |
| Schriftlicher Ausdruck | SA-1 | 1 görev | – | 60 dk | **El yazısıyla**, grafik betimleme + argümantasyon |
| Mündlicher Ausdruck | MA-1…7 | 7 görev | – | ~35 dk | Bilgisayarda, kulaklıkla; cevaplar kaydedilir (canlı sınav yapan yok) |

Toplam saf sınav süresi 3 sa 15 dk. Bölümler her zaman bu sırayla yapılır, aralarda mola verilir.

### Dijital sürümden temel farklar (platform için önemli olanlar)

| Konu | Dijital | Kâğıt tabanlı |
|---|---|---|
| Zaman | Görev başına süre, geri dönülemez | **Bölüm başına** süre, bölüm içinde metinler arasında serbestçe gezinilir |
| Cevaplar | Ekranda | Önce soru kitapçığına, sonra **cevap kâğıdına aktarılır** (10 dk). Yalnızca cevap kâğıdı puanlanır |
| Dinleme | Hep bir kez | HV-3 iki kez |
| Yazma | 2 görev (SCH-1, SCH-2), klavyeyle | 1 görev (SA-1), **el yazısıyla** |
| Konuşma | 7 görev (SPR-1…7) | 7 görev (MA-1…7), farklı görev tipleri |
| Görev sayısı | 23 görev tipi | 3 + 3 + 1 + 7 = 14 görev |

## 3. Leseverstehen (LV)

| Kod | Metin türü | Item tipi | Item | Platformdaki item tipi |
|---|---|---|---|---|
| LV-1 | Kısa metinler (ör. ilanlar, kurs/kişi tanımları) | Eşleştirme (Zuordnung) | 10 | `match` |
| LV-2 | Gazete/dergi metni | Multiple-Choice | 10 | `single_choice` (3 seçenek ⚠️) |
| LV-3 | Bilimsel/akademik dergi metni | Ja / Nein / Text sagt dazu nichts | 10 | `single_choice` (3 sabit seçenek) |

- Teyit edildi (2026-12-13, resmi "Aufbau" sayfası): 3 metin (Kurztexte · journalistischer Text · Text aus einer Fachzeitschrift), 30 item (10 Zuordnung, 10 Multiple-Choice, 10 ja/nein/Text sagt dazu nichts), 60 dk. Cevaplar önce kitapçığa yazılır; **50. dakikadan sonra 10 dk** içinde Antwortbogen'a aktarılır, yalnızca Antwortbogen puanlanır.
- ⚠️ Hâlâ açık: Metin–item tipi eşlemesi sayfada sırayla verilmiyor ama metin türleri ve item tipleri aynı sırada sayılıyor; yukarıdaki eşleme buna ve Modelltest'lerdeki alışılmış sıraya göredir. LV-2'deki seçenek sayısı (kuralda **3**) ve LV-1'de "uygun metin yok" seçeneğinin olup olmadığı (kuralda seçenek sayısı serbest) yalnızca Modelltest PDF'lerinde görülebilir. Bir ekip üyesi PDF'e bakıp `api/app/content/task_type_rules.py` dosyasındaki değeri düzeltebilir.

## 4. Hörverstehen (HV)

| Kod | Kayıt türü | Item tipi | Item | Dinleme | Platformdaki item tipi |
|---|---|---|---|---|---|
| HV-1 | Diyalog (günlük üniversite hayatı) | Kısa cevap / not alma | 8 | 1× | `short_answer` |
| HV-2 | Röportaj / tartışma | Richtig / Falsch | 10 | 1× | `single_choice` (2 seçenek) |
| HV-3 | Ders veya röportaj kesiti | Kısa cevap | 7 | **2×** | `short_answer` |

- Teyit edildi (2026-12-13): 3 metin (Dialog · Interview · Vortrag/Interview), 25 item, 40 dk. Metin 1 ve 2 bir kez, Metin 3 **iki kez** çalınır. Metin 3'ün sonunda **10 dk** aktarma süresi.
- Kurallar (`task_type_rules.py`): HV-1 ve HV-2 `listen_count: 1`, HV-3 `listen_count: 2` zorunlu; HV-2 seçenekleri sırayla "Richtig / Falsch", LV-3 seçenekleri "Ja / Nein / Text sagt dazu nichts".
- Kısa cevaplar eğitimli değerlendiriciler tarafından okunur. Platform için [02 §5.1](../02-icerik-modeli-ve-mufredat.md#51-kısa-cevap-puanlaması-hoe-125) kısa cevap kuralları aynen kullanılabilir.

## 5. Schriftlicher Ausdruck (SA-1)

- Toplumla ilgili bir konu veya soru hakkında **tek, yapılandırılmış bir metin**: önce bir grafiğin betimlenmesi, sonra kısa bir argümantasyon (gerekçeli görüş). Kısa bir giriş metni ve grafik verilir.
- Resmi bir **kelime sınırı belirtilmemiş**.
- Gerçek sınavda metin resmi yazma kâğıdına **el yazısıyla** yazılır. Taslak kâğıdı kullanılabilir, ama yalnızca yazma kâğıdındaki metin puanlanır.
- Değerlendirme ölçütleri (özet): metnin okunurluğu ve yapısı (genel izlenim); görevin eksiksiz yerine getirilmesi (grafik doğru betimlenmiş mi, argüman gerekçeli mi); dil (bağlaçlar ve bağlam, cümle çeşitliliği, kelime dağarcığı, hatalar).
- Platform için sonuç: SCH-1 ve SCH-2'nin KI geri bildirim altyapısı (P04) kullanılabilir. Yalnızca SA-1'e özel bir rubrik ve 60 dakikalık süre gerekir. El yazısı pratiği için yazdırılabilir yazma kâğıdı sunulabilir. Fotoğraftan el yazısı okuma (OCR) şimdilik kapsam dışı.

## 6. Mündlicher Ausdruck (MA-1…7)

- Bilgisayarda yapılır: görev kulaklıktan dinlenir ve ekranda okunur, belirli bir hazırlık süresinden sonra konuşulur, cevap kaydedilir. Muhatap kurgusaldır. **Dijital sürümdeki SOPI akışıyla aynı mantık**, bu yüzden P05'in kayıt ve geri bildirim altyapısı kullanılabilir.
- 7 görev üniversite hayatındaki durumlarda geçer (idari işler, çalışma grubu, seminer vb.). Resmi sayfanın saydığı görev türleri:
  - bilgi edinme, aktarma, gerekçelendirme
  - fikir toplama ve bir açıklamayı planlama
  - görüş bildirme, artıları ve eksileri tartma
  - grafik verilerini ve etkilerini betimleme, hipotez kurma ve sunma
- Teyit edildi (2026-12-13): 7 görev, toplam **35 dk**, canlı değerlendirici yok.
- ⚠️ Hâlâ açık: Görev görev durumlar, **hazırlık ve konuşma süreleri** resmi HTML sayfalarında yok; Modelltest'in "Mündlicher Ausdruck – Aufgaben / Masterbandmanuskript" PDF'lerinde var ama otomatik okunamadı. MA-1…7 kuralında süre tanımlanmadı (P16-T06 demo kapsamı dışında). T06 başlamadan önce PDF'ten elle bakılıp `timing.prep_seconds` / `answer_seconds` alanlarına yazılmalı.
- Değerlendirme: Her görev ayrı ayrı TDN 3, 4 veya 5 olarak değerlendirilir. Ölçütler: genel izlenim (akıcılık, anlaşılırlık), görevin yerine getirilmesi (duruma ve göreve uygunluk), dilsel araçlar (üslup, kelime, sözdizimi, anlamayı engelleyen hatalar).

## 7. Puanlama

- **LV ve HV:** Her doğru item 1 puan. Toplam puan TDN 3/4/5'e çevrilir. Eşik değerler her test setinde istatistiksel olarak yeniden belirlenir. **Sabit bir puan–TDN tablosu yayınlanmıyor.**
- **SA ve MA:** Eğitimli değerlendiriciler ölçütlere göre TDN 3/4/5 verir. Sayısal puan yok.
- Platformdaki karşılığı: LV/HV için şeffaf bir oran → TDN tahmini (`papier_linear_v1`, bkz. 02 §9). SA/MA için KI rubriği → TDN tahmini. Hepsi "Schätzung – kein offizielles TestDaF-Ergebnis" etiketiyle gösterilir.

## 8. Kaynaklar

- TestDaF-Institut, *Aufbau des papierbasierten TestDaF*: https://www.testdaf.de/de/teilnehmende/der-papierbasierte-testdaf/aufbau-des-papierbasierten-testdaf/
- TestDaF-Institut, *Auswertung des papierbasierten TestDaF*: https://www.testdaf.de/de/teilnehmende/der-papierbasierte-testdaf/auswertung-des-papierbasierten-testdaf/
- TestDaF-Institut, *Der papierbasierte TestDaF – Überblick*: https://www.testdaf.de/de/teilnehmende/der-papierbasierte-testdaf-ueberblick/
- TestDaF-Institut, *Vorbereitung auf den papierbasierten TestDaF* (Modelltest'ler): https://www.testdaf.de/de/teilnehmende/der-papierbasierte-testdaf/vorbereitung-auf-den-papierbasierten-testdaf/
- Sınav tarihleri: https://www.gast.de/portal/center-search/center-search/exams/worldwide ve https://www.dkfa.de/de/testdaf-termine

> Resmi Modelltest'ler yalnızca **formatı incelemek** için kullanılır. Metinleri, ses kayıtları ve görevleri platforma **kopyalanmaz** (bkz. CLAUDE.md §3).
