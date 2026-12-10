# Fluencify – Planlama Dokümanları

> Bu klasör projenin tek doğru kaynağıdır. Kod bu dokümanlara göre yazılır. Bir karar değişirse önce doküman güncellenir.

## 1. Doküman haritası

| Dosya | İçerik |
|---|---|
| [STATUS.md](STATUS.md) | **Canlı ilerleme takibi**: fazların ve görevlerin durumu, kimin neyle meşgul olduğu, alınan kararlar |
| [00-vizyon.md](00-vizyon.md) | Ürün vizyonu, hedef kitle, ilkeler, kapsam dışı konular |
| [01-urun-kapsami.md](01-urun-kapsami.md) | Özellik kataloğu (MoSCoW önceliği + hangi fazda yapılacağı) |
| [02-icerik-modeli-ve-mufredat.md](02-icerik-modeli-ve-mufredat.md) | Ortak içerik/görev şeması, 23 TestDaF görev tipinin kodları, A1–C1 müfredat yapısı |
| [03-mimari.md](03-mimari.md) | Teknoloji yığını, bileşenler, veri modeli, API, depo yapısı, kodlama kuralları |
| [04-yapay-zeka-stratejisi.md](04-yapay-zeka-stratejisi.md) | Ücretsiz açık modeller, sağlayıcı zinciri, puanlama rubrikleri, güvenilirlik |
| [05-icerik-uretim-sureci.md](05-icerik-uretim-sureci.md) | Yapay zekâ taslağı, otomatik kontroller ve insan incelemesiyle içerik üretimi; telif kuralları; ses üretimi |
| [06-demo-plani.md](06-demo-plani.md) | 18.12.2026 demosu: kapsam, takvim, demo senaryosu, kesme listesi |
| [research/01-testdaf-sinav-analizi.md](research/01-testdaf-sinav-analizi.md) | Dijital TestDaF'ın görev görev ayrıntılı analizi (kaynaklı) |
| [research/02-papierbasierter-testdaf-analizi.md](research/02-papierbasierter-testdaf-analizi.md) | Kâğıt tabanlı TestDaF'ın analizi ve dijital sürümle farkları (kaynaklı) |
| [phases/](phases/) | Faz dosyaları (P00–P22) |
| [ders/](ders/) | Ders teslim dokümanları (MS2 PDF'i; teorik ödev) |

## 2. Faz haritası

| Faz | Ad | Bağımlılık | Hedef |
|---|---|---|---|
| [P00](phases/P00-planlama.md) | Planlama ve dokümantasyon | – | Demo öncesi |
| [P01](phases/P01-temel-altyapi.md) | Temel altyapı (repo, Docker, auth, i18n, CI) | P00 | **Demo** |
| [P02](phases/P02-icerik-modeli-ve-alistirma-motoru.md) | İçerik modeli ve alıştırma motoru | P01 | **Demo** |
| [P03](phases/P03-lesen-hoeren.md) | Lesen ve Hören (TestDaF görevleri) | P02 | **Demo** |
| [P04](phases/P04-ki-gateway-ve-schreiben.md) | KI-Gateway ve Schreiben | P01 (+ P02-T01) | **Demo** |
| [P05](phases/P05-sprechen.md) | Sprechen (kayıt, STT, geri bildirim) | P04-T01..T03 | **Demo** |
| [P06](phases/P06-pruefungssimulation-ve-fortschritt.md) | Sınav simülasyonu (`/pruefung`) ve ilerleme paneli (`/fortschritt`) | P03, P04 | **Demo** |
| [P07](phases/P07-demo-hazirligi.md) | Demo hazırlığı ve sağlamlaştırma | P03–P06 | **Demo (18.12)** |
| [P08](phases/P08-lehrkraefte-basis.md) | Öğretmen modülü (temel) | P02 | Demo, zaman kalırsa |
| [P09](phases/P09-testdaf-komplett.md) | TestDaF'ın tamamı (23 görev, tam sınav setleri) | P07 | Demodan sonra |
| [P10](phases/P10-lernpfad-a1-c1.md) | Öğrenme yolu A1–C1 (seviye tespit testi P18'e taşındı) | P07, P22 | Demodan sonra |
| [P11](phases/P11-karteikarten.md) | Kelime kartları (Quizlet benzeri) | P02 | Demodan sonra |
| [P12](phases/P12-live-quiz-ve-gamification.md) | Canlı quiz (Kahoot benzeri) ve oyunlaştırma | P02, P08 | Demodan sonra |
| [P13](phases/P13-lehrkraefte-erweiterung.md) | Öğretmen modülü (genişletilmiş): materyal editörü, sunum modu | P08 | Demodan sonra |
| [P14](phases/P14-schulpilot-ve-betrieb.md) | Okul pilotu ve işletme (KVKK, admin, izleme) | P09–P13 | Demodan sonra |
| [P15](phases/P15-tasarim-ve-ui-iyilestirme.md) | Tasarım ve UI iyileştirme | P06 | Zaman kalırsa demodan önce, yoksa sonra |
| [P16](phases/P16-papierbasierter-testdaf.md) | Kâğıt tabanlı TestDaF (LV, HV, SA, MA, kâğıt sınav modu) | P02–P06 | Demodan sonra (T01–T03 zaman kalırsa önce) |
| [P17](phases/P17-tasarim-dili-entegrasyonu.md) | Tasarım dili entegrasyonu (Figma: logo, renk, yazı, ekranlar) | P01, P02, P04-T06/T07 | **Demo**, P03/P05/P06 ekranlarından önce |
| [P18](phases/P18-einstufungstest.md) | Seviye tespit testi (Einstufungstest) | P02, P17 (Hören için P03) | **Demo**, zaman kalırsa (P03'ten sonra); yoksa demodan sonraki ilk iş |
| [P19](phases/P19-lernplan-algoritmasi.md) | Kişisel çalışma planı (plan algoritması) | P18, P06 | Demodan sonra |
| [P20](phases/P20-heute-startseite.md) | Ana sayfa "Heute": yapılacaklar listesi | P19, P18, P06-T06, P17 | Demodan sonra (sade sürüm zaman kalırsa demoya) |
| [P21](phases/P21-icerik-ekibi-aktarimi.md) | İçerik ekibinin hazırladığı soru/materyallerin platforma aktarılması | P02, P03-T05/T06 (kart: P11, seviye testi: P18) | P03–P06'dan sonra (en erken 17.12); demoya yetişmeyen kısmı demodan sonra |
| [P22](phases/P22-konu-anlatimlari.md) | Konu anlatımları (dilbilgisi, akademik dil, sınav bilgisi) + mini kontrol | P02, P17, P21 (bağlantılar: P03, P06-T04) | Demodan sonra, P21'den sonra ve P10'dan önce |

### Bağımlılık grafiği (demo bölümü)

```
P00 ─► P01 ─┬─► P02 ─┬─► P03 ─────────┐
            │        └─► P08 (opsiyonel)│
            └─► P04 ─┬─► P05           ├─► P06 ─┬─► P15 (opsiyonel) ─┐
                     └─────────────────┘        └────────────────────┴─► P07 ─► DEMO 18.12
```

P17 (tasarım dili) P03, P05 ve P06'nın ekranlarından önce yapılır; böylece yeni ekranlar baştan Figma'daki dille yazılır. P15 demodan önceki son cila olarak kalır. P18 (seviye tespit testi) önceden P10-T05 idi; öğrenme yolunu beklemeden değer ürettiği için ayrı faza alındı. P19 (çalışma planı algoritması, önceden P10-T08) P20'deki ana sayfanın yapılacaklar listesini besler: P18 → P19 → P20. İlerleme grafikleri P06'da baştan `/fortschritt`'e konur, `/dashboard` sade kalır ve P20'de ana sayfa olur (karar 2026-12-10). P22 (konu anlatımları) P10'dan önce yapılır; P10'un dersleri bu anlatımları kullanır.

P02 ile P04 aynı anda yürütülebilir. P04 yalnızca P02'nin ilk görevi olan **içerik şemasını** bekler. P03'ün içerik yazımı (JSON ve ses dosyaları), şema sabitlenir sabitlenmez kodla paralel başlayabilir.

## 3. Görev biçimi

Her faz dosyasında aynı bölümler vardır:

- **Amaç**: fazın neden var olduğu.
- **Ön koşullar**: hangi faz veya görevlerin bitmiş olması gerektiği.
- **Kapsam / Kapsam dışı**.
- **Görevler**: her görev `Pxx-Tyy` kimliği taşır ve şunları içerir:
  - **Ne**: yapılacak iş.
  - **Dosyalar**: dokunulacak dosya ve klasörler.
  - **Kabul**: bitti sayılmak için gereken ölçülebilir koşullar.
  - **Bağımlılık**: varsa.
- **Fazın kabul kriterleri**: fazın bütünü için.
- **Devir notları**: bir sonraki kişi için not alanı (zorunlu).

## 4. Bitti tanımı (Definition of Done)

Bir görev ancak şu koşulların hepsi sağlanınca bitmiş sayılır:

1. Görevin "Kabul" maddelerinin hepsi sağlanmış olmalı.
2. Backend mantığının testi (pytest) veya kritik arayüz akışının testi yazılmış ve CI'da geçiyor olmalı.
3. `docker compose up` ile bütün sistem hâlâ ayağa kalkıyor olmalı.
4. Yeni arayüz metinleri `de.json` dosyasında olmalı. Yeni içerikler `validate_content.py` kontrolünden geçmeli.
5. STATUS.md ve faz dosyasındaki Devir notları güncellenmiş olmalı.

## 5. Devam etme protokolü

"Şu fazdan devam et" veya "kaldığın yerden devam et" denildiğinde:

1. **Oku:** `CLAUDE.md` → bu dosya → `STATUS.md` → ilgili faz dosyası (özellikle son **Devir notları**).
2. **Seç:** Bağımlılıkları bitmiş fazlar içinden, durumu `[ ]` olan ve bağımlılığı karşılanmış ilk görevi seç.
3. **Üstüne al:** STATUS.md'deki "Şu an üzerinde çalışılan" tablosuna görev kimliği, isim ve tarih ekle. Faz dosyasında görevi `[~]` yap. Böylece iki kişi aynı işi yapmaz.
4. **Kendi dalında çalış:** Herkes yalnızca kendi isminde bir dalda çalışır (`eren`, `mert` …). Başlamadan önce `main` dalındaki yenilikler kendi dala alınır. `main` dalına doğrudan commit yapılmaz. Değişiklikler çalıştığı doğrulanınca PR ile `main` dalına alınır. Ayrıntılar ve yeni başlayanlar için rehber: [CLAUDE.md §1](../CLAUDE.md#1-git-kuralı-herkes-kendi-dalında-çalışır-en-önemli-kural). Commit ve PR başlığında görev kimliği yer alır (`P03-T04: …`).
5. **Bitir:** DoD'yi kontrol et, görevi `[x]` yap, STATUS.md'den kaydını kaldır ve "Son tamamlananlar" kısmına ekle. Devir notlarına 1–3 satır yaz: ne yapıldı, nerede, neye dikkat edilmeli.
6. **Karar alındıysa:** STATUS.md'deki "Kararlar" tablosuna tarih ve gerekçeyle ekle. Etkilediği dokümanı da güncelle.
7. **Takıldıysan:** görevi `[!]` yap ve Devir notlarına engeli yaz.
8. **Bırakırken / devrederken:** Claude, sonraki kişiye gönderilecek bir devir mesajını hazır prompt'la birlikte sohbette yazar ([CLAUDE.md §6](../CLAUDE.md#6-oturumu-bırakırken-devir-paslama-mesajı-zorunlu)).

Durum işaretleri: `[ ]` açık · `[~]` üzerinde çalışılıyor · `[x]` bitti · `[!]` engellendi · `[-]` iptal / kapsam dışı bırakıldı.

## 6. Terim sözlüğü (arayüz Almanca, doküman Türkçe)

| Almanca (arayüzde) | Türkçe | Not |
|---|---|---|
| Lernende / Lehrkraft | Öğrenci / Öğretmen | Roller |
| Lesen / Hören / Schreiben / Sprechen | Okuma / Dinleme / Yazma / Konuşma | 4 beceri (Fertigkeiten) |
| Aufgabe / Aufgabentyp / Item | Görev / görev tipi / madde (soru) | |
| Übungsmodus / Prüfungsmodus | Alıştırma modu / sınav modu | |
| Prüfungssimulation / Modelltest | Sınav simülasyonu / deneme sınavı | |
| Lernpfad / Lektion / Einheit | Öğrenme yolu / ders / ünite | |
| Karteikarten / Stapel | Kelime kartları / deste | Quizlet benzeri |
| Live-Quiz | Canlı quiz | Kahoot benzeri |
| Klasse / Hausaufgabe | Sınıf / ödev | |
| KI-Einschätzung / Rückmeldung | Yapay zekâ tahmini / geri bildirim | |
| Redemittel | Kalıp ifadeler | |
| TDN (TestDaF-Niveau) | TestDaF seviyesi 3/4/5 | |
