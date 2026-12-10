# 01 – Ürün Kapsamı (Özellik Kataloğu)

> **Demo** sütunu 18.12.2026 demosu için MoSCoW önceliğidir: **M** = olmazsa olmaz, **S** = olmalı, **C** = zaman kalırsa, **–** = demoda yok.
> **Faz** sütunu özelliğin hangi fazda yapılacağını gösterir. Özellik kimlikleri (F-xx) faz görevlerinde referans olarak kullanılır.

## A. Hesap ve temel işlevler

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-01 | Kayıt ve giriş (e-posta + şifre, JWT, 5 hatalı denemede geçici kilit) | M | P01 |
| F-02 | Roller: `lernende`, `lehrkraft`, `admin` (demoda yalnızca lernende aktif) | M | P01 |
| F-03 | Almanca arayüz (next-intl), mobil uyumlu düzen | M | P01 |
| F-04 | Profil: hedef TDN, sınav tarihi, mevcut seviye (öz değerlendirme) | S | P06 |
| F-05 | Hesabı ve tüm verileri silme (KVKK) | C | P14 |

## B. Alıştırma motoru (ortak)

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-10 | Ortak görev/soru şeması ve JSON içerik deposu + doğrulama aracı | M | P02 |
| F-11 | Soru tipleri: tek seçim, boşluk seçme, sıralama, eşleştirme (n'den m), metinde işaretleme, kısa cevap | M | P02 |
| F-12 | Alıştırma modu: süresiz, cevaptan sonra çözüm ve açıklama | M | P02 |
| F-13 | Otomatik puanlama (seçmeli tipler) ve kısa cevaplar için esnek eşleştirme | M | P02/P03 |
| F-14 | Görev kataloğu: beceri, seviye, görev tipi ve konuya göre filtre | M | P02 |
| F-15 | Her görev tipi için strateji kartı ("So lösen Sie diese Aufgabe") | S | P03 |

## C. TestDaF bölümleri

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-20 | Lesen: LES-1 Lückentext, LES-2 Textabschnitte ordnen, LES-3 Multiple-Choice, LES-4 Sprachhandlungen zuordnen | M | P03 |
| F-21 | Lesen: LES-5, LES-6, LES-7 (grafikli özet hatası) | S | P03 |
| F-22 | Hören: tek dinleme modlu ses oynatıcı, HOE-1 Kurzantwort, HOE-6 MC, HOE-7 Laut- und Schriftbild | M | P03 |
| F-23 | Hören: HOE-4 Aussagen Personen zuordnen (demoda video yerine ses + kişi görselleri) | S | P03 |
| F-24 | Hören: HOE-2, HOE-3, HOE-5 (video/slaytlı) | – | P09 |
| F-25 | Schreiben: SCH-1 tartışmacı metin, SCH-2 metin + grafikten özet; editör, kelime sayacı, süre, ä/ö/ü/ß yardımcısı | M | P04 |
| F-26 | Schreiben: KI geri bildirimi (LanguageTool hataları + LLM rubrik puanı 0–5 + kritere göre yorum + düzeltilmiş örnek) | M | P04 |
| F-27 | Sprechen: tarayıcıda kayıt, hazırlık ve konuşma geri sayımı (SOPI akışı) | M | P05 |
| F-28 | Sprechen: SPR-1 Rat geben, SPR-2 Optionen abwägen, SPR-3 Text zusammenfassen | M | P05 |
| F-29 | Sprechen: transkript, akıcılık metrikleri (kelime/dk, duraklama, dolgu sözcükleri), LLM rubrik puanı | M | P05 |
| F-30 | Sprechen: SPR-4…SPR-7 | C (SPR-5) | P09 |
| F-31 | Klavye eğitimi: Almanca karakterler ve hızlı yazma pratiği | C | P09 |

## C2. Kâğıt tabanlı TestDaF (papierbasiert)

Format: [research/02-papierbasierter-testdaf-analizi.md](research/02-papierbasierter-testdaf-analizi.md)

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-32 | Profilde sınav sürümü seçimi (digital / papierbasiert); katalog ve panel seçime göre | C | P16 |
| F-33 | Leseverstehen LV-1…3 ve Hörverstehen HV-1…3 alıştırmaları (HV-3 iki kez dinlenir) | C | P16 |
| F-34 | Kâğıt sınav modu: bölüm başına süre, bölüm içinde serbest gezinme, cevap kâğıdına aktarma süresi | – | P16 |
| F-35 | Schriftlicher Ausdruck SA-1 (grafik + argümantasyon, 60 dk), KI geri bildirimi, yazdırılabilir yazma kâğıdı | – | P16 |
| F-36 | Mündlicher Ausdruck MA-1…7 (P05 kayıt akışıyla) | – | P16 |
| F-37 | Tam kâğıt deneme sınavı ve bölüm başına tahmini TDN | – | P16 |

## D. Sınav simülasyonu ve ilerleme

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-40 | Sınav motoru: sabit sıra, görev başına süre, geri dönememe, süre bitince otomatik geçiş | M | P06 |
| F-41 | Tam Lesen simülasyonu (7 görev, ~53 dk) | M | P06 |
| F-42 | Sonuç ekranı: ham puan → tahmini 0–20 → TDN bandı ("KI-/Schätzung" etiketiyle) | M | P06 |
| F-43 | İlerleme paneli: beceri bazında puan geçmişi, en zayıf görev tipleri, en sık hata kategorileri | M | P06 |
| F-44 | Hören ve 4 bölümlük tam deneme sınavı | C (Hören) | P09 |
| F-45 | Kişisel çalışma planı (sınav tarihi ve hedef TDN'ye göre) | – | P19 |
| F-46 | Ana sayfa "Heute": plandan gelen günlük yapılacaklar listesi, haftalık şerit, sınava kalan gün | – | P20 |

## E. Öğrenme yolu A1–C1

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-50 | Müfredat yapısı: Niveau → Einheit → Lektion (dilbilgisi, kelime, beceri alıştırması) | – | P10 |
| F-51 | Dilbilgisi dersleri (açıklama + örnek + alıştırma) | – | P10 |
| F-52 | Seviye tespit testi (Einstufungstest) | – | P18 |
| F-53 | Akademik Almanca modülü (Redemittel, nominal üslup, grafik betimleme) | C (Redemittel kartları) | P10 |

## F. Kelime kartları (Quizlet benzeri)

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-60 | Desteler ve kartlar (kelime, artikel, çoğul, örnek cümle, ses) | C | P11 |
| F-61 | Aralıklı tekrar (SRS) | – | P11 |
| F-62 | Çalışma modları: Lernen, Schreiben, Zuordnen (oyun), Test | – | P11 |
| F-63 | Görevlerin kelimelerinden otomatik deste oluşturma | – | P11 |

## G. Öğretmen modülü

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-70 | Sınıf oluşturma ve katılım kodu | C | P08 |
| F-71 | Ödev ve test atama (görev veya sınav seti + son tarih) | C | P08 |
| F-72 | Sonuç tablosu ve öğrenci cevabı + KI geri bildirimini görüntüleme | C | P08 |
| F-73 | KI puanını onaylama veya düzeltme (human-in-the-loop) | – | P13 |
| F-74 | Kendi görevini oluşturma (form tabanlı editör, aynı şema) + KI destekli taslak | – | P13 |
| F-75 | Sunum modu: görevi tahtaya yansıtma (büyük yazı, ses kontrolü, çözümü sonradan açma) | – | P13 |
| F-76 | Not defteri ve CSV dışa aktarma | – | P13 |
| F-77 | Kendi sınavını / testini oluşturma: mevcut veya kendi görevlerinden sınav seti kurma (bölümler, süreler, sıra), sınıfa atama | – | P13 |

## H. Etkileşim ve oyunlaştırma

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-80 | Canlı quiz (Kahoot benzeri): PIN, lobi, soru başına süre, anlık sıralama | C | P12 |
| F-81 | Tek kişilik hızlı quiz | – | P12 |
| F-82 | XP, çalışma serisi (streak), rozetler | – | P12 |

## I. İşletme

| ID | Özellik | Demo | Faz |
|---|---|---|---|
| F-90 | Admin paneli: kullanıcılar, içerik inceleme kuyruğu | – | P14 |
| F-91 | Demo güvencesi: KI yanıt önbelleği ve demo hesapları | M | P07 |
| F-92 | KVKK uyumu (açık rıza, reşit olmayan öğrenciler, veri silme) | – | P14 |
| F-93 | İzleme ve loglar, yedekleme | – | P14 |

## MS2 dokümanına göre değişenler

Final ders dokümanında gerekçesiyle belirtilmeli:

| MS2 | Yeni kapsam |
|---|---|
| Almanca + İngilizce, TestDaF + IELTS | Yalnızca Almanca; TestDaF'ın dijital ve kâğıt tabanlı sürümü |
| İki öğrenme yolu ("Alltag bis B1", "Akademisch ab B2") | A1–C1 öğrenme yolu + TestDaF eğitimi (23 görev tipi) |
| Yalnızca "Lernende:r" rolü | + Lehrkraft (P08/P13), + Admin (P14) |
| Telaffuz analizi kapsam dışı | Tahmini akıcılık metrikleri kapsamda, fonem analizi hâlâ kapsam dışı |
| Hugging Face Inference API (tek sağlayıcı) | Sağlayıcıdan bağımsız LLM gateway + ücretsiz kotalı sağlayıcı zinciri + LanguageTool |
| Arayüz Almanca ve İngilizce | Arayüz Almanca (i18n altyapısıyla) |
