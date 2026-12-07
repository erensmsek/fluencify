# 06 – Demo Planı (18.12.2026)

## 1. Demo hedefi

Bir öğrencinin Fluencify ile TestDaF'ın **dört bölümünü gerçekçi formatta** çalıştığını, Yazma ve Konuşma için **yapay zekâ geri bildirimi** aldığını ve **zaman sınırlı bir Lesen simülasyonu** sonunda tahmini puanını ve TDN'sini gördüğünü canlı göstermek. Öğretmen modülü yalnızca zaman kalırsa eklenir.

## 2. Kapsam (özet)

- **Olmazsa olmaz (M):**
  - P01 temel altyapı
  - P02 alıştırma motoru
  - P03 Lesen (LES-1…4) ve Hören (HOE-1, HOE-6, HOE-7)
  - P04 Schreiben (SCH-1, SCH-2) + KI geri bildirimi
  - P05 Sprechen (SPR-1…3) + KI geri bildirimi
  - P06 Lesen simülasyonu + tahmini puan + ilerleme paneli
  - P07 demo güvencesi
- **Olmalı (S):** LES-5…7, HOE-4, strateji kartları, profil (hedef TDN).
- **Zaman kalırsa (C):** P15 tasarım ve UI iyileştirme, P08 öğretmen modülü, SPR-5, Hören simülasyonu, basit kelime kartları. P15 ile P08 arasında seçim gerekirse demo izlenimi için P15 öne alınabilir. Karar 15.12 karar noktasında verilir (§5).
- **Demodan sonra (planlı):** P16 kâğıt tabanlı TestDaF. Zaman kalırsa P16-T01–T03 (LV/HV alıştırmaları) demoya eklenebilir; şema hazır olduğu için düşük risklidir.

Ayrıntı: [01-urun-kapsami.md](01-urun-kapsami.md).

## 3. Takvim

8–17 Aralık arası 8 iş günü ve bir hafta sonu var. Kişi ataması yapılmamıştır. Herkes STATUS.md'den sıradaki açık görevi alır (README §5). Aşağıdaki pencereler **önerilen** zamanlardır. Paralel çalışılabilecek işler aynı satırda verilmiştir.

| Tarih | Odak | Paralel yürüyebilecekler |
|---|---|---|
| Pzt 08.12 | **P01** T01–T04: repo, Docker, backend ve frontend iskeleti | P02-T01 içerik şeması (taslak); 05'teki brief listesi |
| Sal 09.12 | **P01** T05–T08: auth, i18n, CI · **P02** T01 şemayı sabitle | P04-T01 sağlayıcı hesapları ve gateway; içerik yazarları LES/HOE taslaklarına başlar |
| Çar 10.12 | **P02** T02–T05: seed, katalog API, deneme ve puanlama | P04-T02 kalibrasyon seti; P03-T05 TTS hattı |
| Per 11.12 | **P02** T06–T09: item bileşenleri, alıştırma ekranı | P04-T03…T05 LanguageTool + Schreiben akışı |
| Cum 12.12 | **P03** T01–T04: Lesen görevleri ve Hören oynatıcısı | P04-T06…T07 yazma arayüzü; P05-T01…T02 kayıt bileşeni |
| Hafta sonu 13–14.12 | Tampon / içerik incelemesi | Format incelemesi (TestDaF deneyimli üyeler) |
| Pzt 15.12 | **P03** T06–T09 · **P05** T03–T06 | **P06** T01–T02 sınav motoru · Karar noktası: P08 açılsın mı? (§5) |
| Sal 16.12 | **P06** T03–T07: Lesen simülasyonu, sonuç, panel | P05-T07…T08; P04-T08…T09 |
| Çar 17.12 | **P07**: kod dondurma (12:00), hata temizliği, önbellek ısıtma, prova | P07-T06 demo senaryosu provası (2 kez) |
| Per 18.12 | **DEMO** | |

**Kritik yol:** P01 → P02 → P03 → P06 → P07. Bu zincirde gecikme olursa önce "S" ve "C" maddeleri kesilir (§6).

## 4. Demo senaryosu (taslak, ~10 dakika)

| Dk | Adım | Gösterilen |
|---|---|---|
| 0:00 | Problem ve fikir (1 slayt) | TDN 4 şartı, üretken becerilerde geri bildirim eksikliği |
| 1:00 | Kayıt → panel | Almanca arayüz, boş panelde yönlendirme |
| 2:00 | Lesen alıştırması (LES-3) | Alıştırma modu: cevap → çözüm ve açıklama, strateji kartı |
| 3:00 | Hören (HOE-6) | Tek dinleme modu, soruları önceden okuma süresi |
| 4:00 | Schreiben (SCH-2) | Metin + grafik, editör, kelime sayacı → KI geri bildirimi: işaretli hatalar, kriter puanları, Redemittel |
| 6:00 | Sprechen (SPR-2) | Hazırlık geri sayımı → kayıt → transkript, akıcılık metrikleri, rubrik geri bildirimi |
| 8:00 | Lesen simülasyonu (kısaltılmış: önceden başlatılmış bir oturum) | Süre sayacı, geri dönememe, sonuç: 0–20 tahmini ve TDN bandı |
| 9:00 | İlerleme paneli | Beceri grafiği, en zayıf görev tipleri |
| 9:30 | Yol haritası (1 slayt) | P08–P14: öğretmen modülü, canlı quiz, kartlar, A1–C1 |

## 5. Karar noktası: P08 (15.12 sabahı)

Aşağıdakilerin hepsi doğruysa P08 açılır, değilse P08 demodan sonraya kalır:
- P03 ve P04'ün tüm "M" görevleri `[x]`.
- P05-T03 (STT akışı) uçtan uca çalışıyor.
- P06-T01 başlamış.

## 6. Kesme listesi (gecikme durumunda bu sırayla kesilir)

1. P08 öğretmen modülü (zaten opsiyonel)
2. İçerik adedi: tip başına 3–4 görev yerine 2 görev (tip sayısı ve seviye çeşitliliği korunur; bkz. 05 §7)
3. SPR-5, Hören simülasyonu, kelime kartları
4. LES-5…7 (simülasyon LES-1…4 ile kısaltılır; "Mini-Simulation" olarak sunulur)
5. HOE-4
6. Profil ve hedef TDN (panel genel kalır)
7. HOE-7 (Hören'de yalnızca HOE-1 ve HOE-6 kalır)

**Asla kesilmeyecekler:** Schreiben + KI geri bildirimi, Sprechen + KI geri bildirimi, en az 4 görevli zaman sınırlı simülasyon. Bunlar projenin özüdür.

## 7. Demo riskleri

| Risk | Önlem |
|---|---|
| Sunum sırasında internet veya ücretsiz kota sorunu | `DEMO_MODE=true` + demo görevleri için önceden ısıtılmış önbellek + yedek ekran kaydı videosu |
| Mikrofon izni veya tarayıcı sorunu | Demo Chrome'da yapılır, mikrofon önceden test edilir, yedek ses dosyası yüklenebilir |
| Canlıda uzun bekleme | Geri bildirim beklerken yükleniyor animasyonu ve durum metni; önbellekli yanıt |
| Veritabanı veya seed sorunu | `make demo-reset` (veya script): DB sıfırla + seed + demo hesapları |
