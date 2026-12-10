# P10 – Öğrenme Yolu A1–C1 ve Seviye Tespiti

**Durum:** Demodan sonra · **Ön koşul:** P07 (P11 kartlarıyla birlikte daha güçlü)

## Amaç

"Sıfırdan" hedefini gerçekleştirmek: hiç Almanca bilmeyen bir öğrencinin A1'den başlayıp B2'ye ulaşacağı ve oradan TestDaF-Training'e geçeceği yapılandırılmış bir yol kurmak.

## Kapsam

F-45, F-50…F-53. Müfredat yapısı ([02 §10](../02-icerik-modeli-ve-mufredat.md#10-müfredat-iskeleti-a1c1-p10da-ayrıntılandırılacak)), GEN-* görev tipleri, dilbilgisi dersleri, seviye tespit testi, kişisel çalışma planı.

## Görevler

- [ ] **P10-T01 – Müfredat haritası.** `content/lernpfad/curriculum.yaml`: seviye → ünite → ders listesi, her ders için can-do hedefi, dilbilgisi konusu, kelime alanı. A1–B2 için ünite başlıkları tamamlanır. **Kabul:** Ekip incelemesi, A1'den B2'ye kesintisiz bir ilerleyiş.
- [ ] **P10-T02 – Veri modeli ve API.** `units`, `lessons`, `lesson_progress` tabloları. Ders içeriği (açıklama blokları + görev referansları) YAML'dan yüklenir. Açıklama blokları [P22](P22-konu-anlatimlari.md)'nin konu anlatımlarına referans verir, aynı konu yeniden yazılmaz. **Kabul:** Dersler ve ilerleme API'den okunuyor.
- [ ] **P10-T03 – GEN-* görev tipleri.** [02 §6](../02-icerik-modeli-ve-mufredat.md#6-genel-görev-tipleri-a1b1-ve-alıştırmalar-p10) listesi. Mevcut item bileşenleri yeniden kullanılır. GEN-WRITE ve GEN-SPEAK için seviyeye göre (A1–B1) rubrikler. Dikte için `short_answer` çok satırlı mod. **Kabul:** Her GEN tipi için örnek görev uçtan uca çalışıyor.
- [ ] **P10-T04 – Ders ekranı.** Açıklama → örnekler (sesli) → alıştırmalar → özet. İlerleme çubuğu, "Lektion abgeschlossen". A1 için sade dil ve ikonlarla anlaşılır arayüz; gerekirse resimli kelime ipuçları. **Kabul:** Bir A1 dersi, Almanca bilmeyen bir test kullanıcısı tarafından tamamlanabiliyor (gözlem notu).
- [x] **P10-T05 – Seviye tespit testi (Einstufungstest).** → **[P18](P18-einstufungstest.md)'e taşındı** (2026-12-10). P10'da kalan iş: P18'in sonucuna (`users.level`) göre uygun üniteyi açmak (P10-T02/T04 ile birlikte).
- [ ] **P10-T06 – Seviye geçiş testleri.** Ünite sonu mini-testleri ve seviye sonu testi (≥ %70 → sonraki seviye). **Kabul:** Kilit açma mantığı test edildi.
- [ ] **P10-T07 – Akademik Almanca modülü (B2–C1).** Nominal üslup, Konnektoren, grafik betimleme, Redemittel (SCH/SPR görev tiplerine bağlı). **Kabul:** Modül, TestDaF-Training'deki ilgili görev tiplerinden linkleniyor.
- [x] **P10-T08 – Kişisel çalışma planı (F-45).** → **[P19](P19-lernplan-algoritmasi.md)'a taşındı** (2026-12-10); "Heute" ana sayfası [P20](P20-heute-startseite.md). P10'da kalan iş: dersleri (P10-T02/T04) plana öğe olarak eklemek.
- [ ] **P10-T09 – İçerik üretimi A1–B1.** [05](../05-icerik-uretim-sureci.md) süreciyle. Seviye uygunluğu için ek kontrol: kelime frekansı ve cümle uzunluğu sınırları. **Kabul:** Ünite başına en az 3 ders, `approved`.

## Devir notları

<!-- En yeni en üstte -->
