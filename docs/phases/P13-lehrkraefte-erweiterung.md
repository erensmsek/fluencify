# P13 – Öğretmen Modülü (Genişletilmiş)

**Durum:** Demodan sonra · **Ön koşul:** P08

## Amaç

Öğretmenlerin platformu derste ve ders dışında asıl araç olarak kullanabilmesini sağlamak: kendi materyalini oluşturma, tahtaya yansıtma, yapay zekâ değerlendirmesini denetleme ve not takibi.

## Kapsam

F-73…F-77.

> **2026-12-08 · kullanıcı isteği (eren):** Öğretmen hesaplarında **alıştırma ve sınav ekleme yerleri** olacak: öğretmen kendi alıştırma görevini (T01–T03) ve kendi sınavını/testini (T08) oluşturup sınıfına atayabilmeli. Zamanlama ekipçe netleşecek; demo sonrası planlanıyor, P08 erken biterse temel bir sürümü öne çekilebilir.

## Görevler

- [ ] **P13-T01 – Görev editörü (F-74).** Ortak şemaya göre form tabanlı editör: görev tipi seçilir, form o tipin alanlarını (stimulus, item'lar, seçenekler, cevaplar, süre) gösterir. Canlı önizleme, kaydetmeden önce `validate_content` kurallarıyla doğrulama. Görünürlük: yalnızca ben / sınıflarım / herkes (admin onayıyla). **Kabul:** Bir öğretmen 10 dakikada bir LES-3 benzeri görev oluşturup sınıfına atayabiliyor.
- [ ] **P13-T02 – KI destekli taslak.** Öğretmen konu, seviye ve görev tipini seçer, isterse kendi metnini yapıştırır. LLM editöre taslak doldurur. Taslak otomatik kontrollerden (LanguageTool, çözüm testi) geçer, öğretmen düzenler. **Kabul:** Taslak şemaya uygun ve uyarılar editörde görünüyor.
- [ ] **P13-T03 – Medya yükleme.** Öğretmen kendi ses, görsel ve PDF'ini yükler (boyut ve tür sınırları, virüs taraması P14'te). İsterse metni Piper ile seslendirir. **Kabul:** Yüklenen medya görevde kullanılabiliyor.
- [x] **P13-T04 – Sunum modu (F-75).** Herhangi bir görev veya ders "Präsentieren" ile tam ekranda açılır: büyük yazı, adım adım gösterim (önce metin, sonra sorular), ses kontrolü, çözümü sonradan açma, kalem ve işaretleme aracı (opsiyonel), canlı quize tek tıkla dönüştürme. **Kabul:** Projeksiyonda okunaklı, klavye kısayollarıyla yönetiliyor.
- [ ] **P13-T05 – KI puanını onaylama ve düzeltme (F-73).** Öğretmen bir yazma veya konuşma gönderiminde KI puanını onaylar veya değiştirir, yorum ekler. Öğrenci düzeltilmiş puanı ve öğretmen yorumunu görür. Düzeltmeler (`feedback_overrides`) KI kalibrasyonu için anonim veri setine eklenebilir. **Kabul:** Düzeltme akışı ve öğrenci görünümü çalışıyor.
- [ ] **P13-T06 – Not defteri ve dışa aktarma (F-76).** Sınıf × ödev matrisi, beceri bazında ortalamalar, gelişim grafiği, CSV/XLSX dışa aktarma. **Kabul:** Dışa aktarılan dosya Excel'de doğru açılıyor.
- [ ] **P13-T08 – Sınav / test oluşturucu (F-77).** Öğretmen menüsünde "Prüfung erstellen": katalogdaki görevlerden ve kendi görevlerinden seçerek bir `exam_set` kurar (bölüm adları, sıra, bölüm veya görev süresi, dijital/kâğıt sürüm kuralları, sonuçların ne zaman gösterileceği). Taslak olarak kaydeder, önizler ve P08'deki ödev akışıyla sınıfa atar. Şema 02 §8'deki ExamSet ile aynıdır; veritabanında `owner_id` ve görünürlük (yalnızca ben / sınıflarım) alanları eklenir. **Kabul:** Bir öğretmen 5 dakikada 3 görevden oluşan süreli bir test kurup sınıfına atayabiliyor; öğrenci bunu sınav modunda (P06) çözüyor.
- [ ] **P13-T07 – Sınıf içi analiz.** Sınıfın en zayıf görev tipleri ve hata kategorileri, buna göre önerilen ödevler. **Kabul:** Öneriler sınıf verisine göre değişiyor.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-14 · ali · P13-T04 sunum modu (demo vitrini, görev [x])

- Görev sayfasında "Präsentieren" (yalnızca Lehrkraft/Admin, `web/src/components/present/present-button.tsx`) → `/praesentieren/[id]` (`(exam)` düzeni, menüsüz). Ekran `present/presentation-view.tsx`: büyütülmüş görünüm, önce metin sonra sorular tek tek, "Lösung zeigen", tam ekran, kısayollar (→/Boşluk, ←, L, F, Home/End), "Als Live-Quiz starten" (P12 `POST /api/lehrkraft/quiz`, seçmeli sorular). Saf yardımcılar + testler `present-core.ts`.
- Çözümler yalnızca öğretmene: `GET /api/praesentation/{task_id}` (`api/app/praesentation/`, `require_lehrkraft`), testler `api/tests/test_praesentation.py`. `main.py`'de router satırı.
- Yapılmadı: kalem/işaretleme aracı (opsiyonel). Arayüz otomatik testlerle denendi, tarayıcıda gözle kontrol henüz yapılmadı (öğretmen hesabı gerekiyor: `python -m app.classes.create_teacher`).
- Sonraki: P24-T02 kendi modülünün `seed_demo`'su · 15.12 18:30 ara PR.
