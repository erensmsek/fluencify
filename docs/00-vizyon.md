# 00 – Vizyon

## Tek cümlede

**Fluencify**, hiç Almanca bilmeyen bir öğrencinin bile yalnızca bu platformla A1'den başlayıp TestDaF'ta (dijital veya kâğıt tabanlı sürümde) hedeflediği seviyeye (TDN 4–5) ulaşabildiği, öğretmenlerin de derslerinde kullanabildiği, Almanca arayüzlü bir web platformudur.

## Problem

- Almanya'da üniversite için genelde **dört bölümün hepsinde TDN 4** gerekir. Öğrenciler en çok **üretken becerilerde** (Yazma, Konuşma) zorlanır, ama bu becerilerde geri bildirim almak pahalı ve yavaştır.
- TestDaF'ın iki sürümü vardır ve ikisinin de kendine özgü bir formatı vardır. **Dijital** sürümde görev başına süre, geri dönememe, tek dinleme, bilgisayara konuşma ve Almanca klavye; **kâğıt tabanlı** sürümde bölüm süresi, cevap kâğıdına aktarma ve el yazısıyla yazma. Formatı bilmemek tek başına puan kaybettirir. Platform iki sürüme de hazırlar (kâğıt sürüm: P16).
- Mevcut dil uygulamaları B1'e kadar kelime ve dilbilgisinde iyidir, ama akademik Almancayı ve TestDaF'ın 23 görev tipini sistematik olarak çalıştırmaz.
- Öğretmenler her öğrencinin metnini ve konuşmasını hızla değerlendiremez.

## Hedef kitle ve kişiler (personas)

| Kişi | Durum | Platformdan beklentisi |
|---|---|---|
| **Ayşe, 18, lise son sınıf** | A1, Almanya'da mühendislik okumak istiyor | Sıfırdan yapılandırılmış bir yol, motivasyon, ne kadar ilerlediğini görmek |
| **Mert, 21, TAU öğrencisi** | B2, TestDaF'a 2 ay var, Yazma ve Konuşmada TDN 3 alıyor | Gerçek formatta deneme, Yazma/Konuşma için hızlı geri bildirim, zayıf görev tiplerini görmek |
| **Frau Demir, DaF öğretmeni** | Hazırlık sınıfında 25 öğrenci | Tahtaya yansıtılabilir materyal, ödev atama, sonuçları tek ekranda görme, sınıf içi oyun |

## Ürün ilkeleri

1. **Formata sadakat:** TestDaF görevleri süre, sıra, gezinme ve puanlama mantığıyla gerçeğe olabildiğince yakın simüle edilir.
2. **Kendi kendine yeterlilik:** Platform öğretmene bağımlı değildir. Öğrenci yalnız başına seviye tespitinden sınava kadar ilerleyebilir. Öğretmen modülü bir ektir, ön koşul değildir.
3. **Geri bildirim puandan önce gelir:** Her üretken görevde neyin neden yanlış olduğu ve nasıl düzeltileceği gösterilir.
4. **Dürüst yapay zekâ:** Yapay zekâ puanları "KI-Einschätzung" olarak etiketlenir ve sınırları açıkça söylenir. Kurala dayalı kontroller (LanguageTool) LLM'in hata uydurmasını sınırlar.
5. **Tek içerik, çok kullanım:** Her görev ve soru alıştırmada, sınavda, ödevde, canlı quizde ve kartlarda yeniden kullanılır.
6. **Dil öğreten arayüz:** Arayüz Almancadır, alt seviyeler için sade dil ve ikonlarla tasarlanır.
7. **Sıfır maliyet:** Yalnızca ücretsiz, açık kaynak / açık ağırlıklı araç ve modeller kullanılır.

## Başarı ölçütleri

**Demo (18.12.2026):**
- Bir öğrenci kayıt olur ve Lesen, Hören, Schreiben, Sprechen görevlerini çözer.
- Yazma ve konuşma için 60 saniye içinde yapılandırılmış geri bildirim alır.
- Zaman sınırlı bir Lesen simülasyonunu bitirip tahmini 0–20 puanını ve TDN'sini görür.

**Ürün (uzun vadeli):**
- 23 TestDaF görev tipinin hepsi var ve en az 2 tam deneme sınavı bulunuyor.
- A1–C1 öğrenme yolu var.
- Öğretmenler sınıf yönetebiliyor; canlı quiz ve kelime kartları çalışıyor.
- Bir okul pilotunda öğretmen ve öğrenci memnuniyeti ölçülüyor.

## Kapsam dışı (şimdilik)

- İngilizce ve diğer diller, diğer sınavlar (IELTS, Goethe, telc).
- Resmi bir sertifika veya puan vaadi. Platform bir hazırlık aracıdır.
- Ücretli model API'leri ve ödeme sistemleri.
- Mobil uygulama (web arayüzü mobil uyumlu olacak).
- Fonem düzeyinde ayrıntılı telaffuz analizi. Yalnızca akıcılık ve anlaşılırlık için tahmini metrikler verilir.
