# P19 – Kişisel Çalışma Planı (Lernplan-Algorithmus)

**Durum:** Bekliyor · **Hedef:** Demodan sonra (P18 ve P06'dan sonra)

## Amaç

Her öğrenci için **haftalık bir çalışma planı** üreten bir algoritma kurmak: hangi gün hangi beceride hangi görev tipinden kaç dakika çalışmalı, ve neden. Plan; seviyeye (P18), sınav tarihine ve hedef TDN'ye (P06-T07), haftada ayırabildiği süreye ve şimdiye kadarki sonuçlara (P06-T05) göre hesaplanır, öğrenci çalıştıkça kendini günceller. Bu planı öğrenciye gösteren ana sayfa **P20**'dir.

Bu görev önce P10-T08 olarak planlanmıştı (F-45). 2026-12-10'da ayrı faza alındı (kullanıcı kararı), çünkü ana sayfanın (P20) temelini oluşturuyor ve öğrenme yolunun tamamını beklemesi gerekmiyor.

## Ön koşullar

- P18 (`users.level`: öğrencinin seviyesi).
- P06-T05 (ilerleme verisi: beceri ortalamaları, en zayıf görev tipleri) ve P06-T07 (hedef TDN, sınav tarihi).
- Yeterli görev kataloğu (P03, P04, P05). Katalog küçükken algoritma aynı görevi tekrar önerebilir; bu bilinçli olarak ele alınır (T01).
- İsteğe bağlı: P11 (kelime kartları) gelince "Heute fällig: N Karten" plana eklenir; P10 gelince dersler plana girer.

## Kapsam / Kapsam dışı

- **Kapsam:** plan ayarları (sınav tarihi, hedef TDN, günlük süre, çalışma günleri), plan üretme algoritması, plan verisi ve API, plana uyulmadığında ya da sonuçlar değiştiğinde yeniden planlama, öğrenciye her önerinin kısa gerekçesi.
- **Kapsam dışı:** ana sayfa ekranı (P20), öğretmenin plan ataması (P13), takvim uygulamalarına aktarma, bildirim/e-posta hatırlatmaları (P14).
- **Kural:** Algoritma **kural tabanlı ve açıklanabilir**dir; yapay zekâ kullanılmaz. Aynı girdi her zaman aynı planı verir (birim test edilebilir).

## Algoritmanın taslağı (T01'de kesinleşir)

1. **Zaman bütçesi:** haftalık dakika = günlük süre × çalışma günü sayısı.
2. **Evre:** sınava kalan süreye göre. > 8 hafta "Aufbau" (temel, seviye ±1 görevleri). 8–3 hafta "Training" (TestDaF görev tipleri). Son 3 hafta "Simulation" (tam bölüm simülasyonları, P06). Sınav tarihi yoksa hep "Training".
3. **Öncelik puanı** (beceri ve görev tipi başına):
   - Hedefe uzaklık (hedef TDN − tahmini düzey), ağırlıklı en büyük etken.
   - Son çalışmadan beri geçen gün (unutma etkisi).
   - Hiç denenmemiş görev tipi bonusu.
   - Sınavdaki ağırlık (dört beceri eşit, görev tipleri süreleriyle orantılı).
4. **Dağıtım:** bütçe önceliğe orantılı bölünür. Kurallar:
   - Her beceri haftada en az bir kez.
   - Bir günde en fazla 3 görev ve en fazla 2 beceri.
   - Aynı görev 7 gün içinde tekrar önerilmez (katalog yetmezse aynı tipten başka seviye).
   - Schreiben/Sprechen günleri arka arkaya gelmez (yorucu ve KI kotası).
5. **Gerekçe kodu:** her plan öğesi bir sebep taşır (`below_target`, `not_practiced`, `long_ago`, `exam_soon`, `new_type`). Arayüz bunu Almanca cümleye çevirir.
6. **Yeniden planlama:** her gönderimden sonra öğe "erledigt" olur. Kaçırılan öğeler sonraki boş güne kayar (en fazla 1 kez, sonra düşer). Haftalık tam yeniden hesaplama worker'da.

## Görevler

- [ ] **P19-T01 – Algoritma tasarımı.** Yukarıdaki taslağı netleştir: ağırlıklar, eşikler, evre sınırları, katalog küçükken davranış. 5 örnek profil (ör. A2 / 6 ay sonra sınav / günde 20 dk; B2 / 3 hafta sonra / hedef TDN 4 / Schreiben zayıf; C1 / tarih yok …) için elle beklenen haftalık plan. Not: `docs/research/` altında. **Kabul:** Ekip ve en az bir öğretmen tasarımı okudu ve onayladı.
- [ ] **P19-T02 – Veri modeli ve API.** `study_preferences` (sınav tarihi, hedef TDN, günlük dakika, çalışma günleri; P06-T07'nin alanlarıyla ortak), `study_plans` (hafta, evre, oluşturulma), `plan_items` (tarih, görev veya görev tipi, beceri, dakika, gerekçe kodu, durum: offen/erledigt/übersprungen/verschoben). Uçlar: `GET /api/plan/today`, `GET /api/plan/week`, `POST /api/plan/regenerate`, `PATCH /api/plan/items/{id}` (überspringen). Alembic migration. **Kabul:** API testleri. Yeni kullanıcıda boş ama geçerli yanıt.
- [ ] **P19-T03 – Algoritmanın uygulanması.** `api/app/planning/` altında saf fonksiyon (girdi: tercih + seviye + ilerleme özeti + katalog + tarih → plan). Veritabanına dokunmaz; servis katmanı çağırır. **Kabul:** T01'deki 5 profil birim test olarak geçiyor. Kurallar (her beceri haftada bir, tekrar yok, bütçe aşılmıyor) özellik testleriyle (property-based) doğrulandı.
- [ ] **P19-T04 – Güncelleme ve yeniden planlama.** Gönderim (attempt) olunca ilgili öğe otomatik "erledigt". Kaçırılan öğeleri kaydırma. Pazartesi gece worker ile haftalık yeniden hesaplama. Ayar değişince plan hemen yeniden hesaplanır. **Kabul:** Senaryo testleri: 3 gün hiç çalışmayan öğrenci, hep fazla çalışan öğrenci, sınav tarihi değişen öğrenci.
- [ ] **P19-T05 – Plan ayarları ekranı.** P18 sonucundan sonra kısa kurulum: "Wann ist Ihre Prüfung?", "Welches Ziel?" (TDN 3/4/5), "Wie viel Zeit pro Tag?" (10/20/30/45 dk), çalışma günleri. Hepsi atlanabilir (varsayılan: tarih yok, TDN 4, 20 dk, 5 gün). Profilde sonradan düzenlenebilir. P17 tasarım dili, metinler `de.json`. **Kabul:** Masaüstü ve mobilde tamamlanabiliyor.
- [ ] **P19-T06 – Doğrulama.** Ekipten 5 kişi bir hafta planı kullanır. "Bu öneri mantıklı mıydı?" geri bildirimi (öğe başına 👍/👎) toplanır, ağırlıklar ayarlanır. **Kabul:** Önerilerin ≥ %70'i "mantıklı" bulundu. Sonuçlar Devir notlarında.

## Fazın kabul kriterleri

- Her öğrenci için bugün ve bu hafta ne yapacağını söyleyen, gerekçeli bir plan var.
- Plan öğrencinin sonuçlarına ve zamanına göre kendini güncelliyor.
- Algoritma deterministik ve birim testli; yapay zekâ kullanmıyor.

## Devir notları

<!-- En yeni en üstte -->
