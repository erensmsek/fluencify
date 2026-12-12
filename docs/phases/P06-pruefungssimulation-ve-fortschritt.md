# P06 – Sınav Simülasyonu ve İlerleme Paneli

**Durum:** Devam ediyor · **Hedef:** Demo · **Önerilen pencere:** 15–16.12

## Amaç

Dijital TestDaF'ın sınav koşullarını (sabit sıra, görev başına süre, geri dönememe, otomatik geçiş, tek dinleme) uygulayan bir **sınav motoru** kurmak. Bununla tam bir Lesen simülasyonu sunmak. Sonuçta tahmini 0–20 puanı ve TDN'yi, panelde de öğrencinin gelişimini göstermek.

> Kâğıt tabanlı TestDaF'ın sınav modu (bölüm süresi, serbest gezinme, cevap kâğıdına aktarma) P16-T04'te bu motorun üzerine eklenir. Motor tasarlanırken `ExamSet.rules.timing_scope` alanı göz önünde tutulmalı.

## Ön koşullar

P03 (Lesen görevleri ve içerik, ses oynatıcının exam modu), P04 (yazma ekranının sınav modu, opsiyonel), P02-T05.

## Kapsam / Kapsam dışı

- **Kapsam:** F-04, F-40…F-43. Sınav motoru (bölüm bağımsız), Lesen simülasyonu, sonuç ekranı, ilerleme paneli, profil (hedef TDN).
- **Kapsam dışı:** 4 bölümlük tam deneme (P09), kişisel çalışma planı (P10), Einstreuaufgaben (deneme görevleri) taklidi.

## Görevler

- [x] **P06-T01 – Sınav oturumu (backend)**
  - **Ne:** `exam_sessions` tablosu. `exams/` modülü:
    - `POST /api/exam-sessions` (exam_set_id).
    - `GET .../current`: geçerli görev, `current_deadline`, sıra numarası.
    - `POST .../answer`: geçerli görevin cevaplarını ara kaydeder.
    - `POST .../next`: görevi kapatır, puanlar, ilerler.
    - `GET .../result`.

    Kurallar sunucu tarafında uygulanır: geri gitmek yok, süresi geçen görev (5 sn tolerans) otomatik kapanır ve ilerler, oturum yarıda kalırsa kaldığı görevden devam eder. Görev süresi `timing.work_seconds` (Hören'de preview + ses süresi + review) alanından hesaplanır.
  - **Kabul:** Testler: önceki göreve cevap gönderme → 409; süre aşımı → otomatik ilerleme; yarıda bırakılan oturum geri gelince aynı görev ve kalan süre doğru.

- [x] **P06-T02 – Sınav kabuğu (frontend `ExamShell`)**
  - **Ne:** `/pruefung/[sessionId]`: tam ekran sade düzen (menü gizli), üstte bölüm adı, görev sırası (ör. "Aufgabe 3 von 7") ve kalan süre (son 60 sn'de vurgulu). "Weiter" düğmesi onay ister ("Sie können nicht zurückkehren."). Süre bitince otomatik geçiş. Görev bileşenleri P02/P03'teki düzenleri `mode="exam"` ile kullanır (çözüm yok, strateji paneli yok). Sayfadan ayrılırken uyarı verilir.
  - **Kabul:** Lesen setiyle uçtan uca çalışıyor. Sayfa yenilenince kaldığı görevden ve doğru sürede devam ediyor.

- [x] **P06-T03 – Lesen simülasyonu** (kod; set şimdilik `ex-lesen-sim`, `lesen-sim-01` P03-T07 ile gelecek)
  - **Ne:** `lesen-sim-01` setinin (P03-T07) motorla çalıştırılması. Başlangıç ekranı: bölüm tanıtımı, süre (~53 dk), kurallar, "Simulation starten". Demo için yönetici ayarı: `?speed=10` (yalnızca `DEMO_MODE` veya geliştirme ortamında süreleri 10 kat hızlandırır).
  - **Kabul:** 7 görev sırayla ve resmi sürelerle (4/5/15/6/9/7/7 dk) çözülüyor. Hızlandırma bayrağı üretimde kapalı.

- [x] **P06-T04 – Tahmini puan ve sonuç ekranı**
  - **Ne:** `exams/score_estimate.py`: `linear_v1` ([02 §9](../02-icerik-modeli-ve-mufredat.md#9-tahmini-puan-020-ve-tdn)), Schreiben ve Sprechen dönüşümleri, TDN bantları. Sonuç ekranında şunlar gösterilir:
    - Ham puan (x/34)
    - Tahmini skala puanı (0–20) ve TDN bandı (renkli)
    - Görev tipi bazında doğru oranı (en zayıf 2 görev tipi vurgulanır)
    - "Schätzung – kein offizielles TestDaF-Ergebnis" notu
    - Çözümleri inceleme (alıştırma modundaki gibi açıklamalarla)
    - Önerilen sonraki alıştırmalar
  - **Kabul:** Bant sınırları birim testli (4/5, 9/10, 15/16 geçişleri). Sonuç ekranından zayıf görev tipinin alıştırmasına tek tıkla gidiliyor.

- [x] **P06-T05 – İlerleme API'si**
  - **Ne:** `GET /api/progress/summary`:
    - Beceri başına son 30 gündeki ortalama doğru oranı veya KI puanı
    - Zaman serisi
    - Görev tipi bazında başarı (en zayıf 3)
    - Schreiben/Sprechen'deki en sık 3 hata kategorisi
    - Simülasyon geçmişi (tarih, skala puanı, TDN)
    - Toplam çalışma süresi
  - **Kabul:** Sabit test verisiyle doğru toplamlar. Yeni kullanıcıda boş ama geçerli yanıt.

- [x] **P06-T06 – İlerleme paneli (`/fortschritt`)**
  - **Karar (2026-12-10, Eren):** Grafikler ve ilerleme paneli `/fortschritt` sayfasına konur. `/dashboard` (Übersicht) sade kalır: karşılama, "Weiter, wo Sie aufgehört haben", hızlı bağlantılar ve en fazla 4 beceri özeti (her biri `/fortschritt`'e bağlantı). P20 daha sonra `/dashboard`'ı "Heute" ana sayfasına çevirir; böylece grafikleri tekrar taşımak gerekmez.
  - **Ne:**
    - Beceri kartları (Lesen/Hören/Schreiben/Sprechen: son tahmini 0–20 veya ortalama, eğilim oku).
    - Zaman çizgisi grafiği (Recharts).
    - "Deine Schwerpunkte": en zayıf görev tipleri + doğrudan alıştırma linki.
    - Sık hata kategorileri.
    - Simülasyon geçmişi.
    - Boş durum: "Starten Sie mit einer Lesen-Übung" + kısa tur.
  - **Kabul:** 10+ denemesi olan demo hesabıyla `/fortschritt`'te anlamlı bir panel. Boş hesapta yönlendirici boş durum. `/dashboard`'daki beceri özetleri `/fortschritt`'e götürüyor.

- [x] **P06-T07 – Profil ve hedef**
  - **Ne:** `/profil`: görünen ad, hedef TDN (3/4/5, bölüm bazında opsiyonel), sınav tarihi, öz değerlendirme seviyesi. Panelde hedefe göre durum ("Ziel TDN 4 – Schreiben liegt noch darunter") ve sınava kalan gün sayısı.
  - **Kabul:** Profil kaydedilir ve panel hedefe göre mesaj gösterir.

## Fazın kabul kriterleri

- Lesen simülasyonu gerçek sınav kurallarıyla, sunucu tarafında zorlanan sürelerle çalışır. Sonunda tahmini puan ve TDN gösterilir.
- Panel, öğrencinin hangi beceri ve görev tipinde çalışması gerektiğini gösterir.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-12 · erenbag · P06-T07: profil ve hedef

- **API:** `PATCH /api/auth/me` (`ProfileUpdate`): `display_name`, `target_tdn` (3/4/5 ya da null), `target_tdn_by_skill` (`{"schreiben": 5}`; boş sözlük → null), `exam_date` (bugünden önce ya da 3 yıldan sonra → 422), `self_level` (A1–C1). Yalnızca gönderilen alanlar değişir; `email`/`role` gibi alanlar 422 (`extra="forbid"`). Migration `0009_user_goals`: `users.target_tdn_by_skill` (JSONB), `users.self_level`. `UserOut` iki yeni alanı döner. Testler `tests/test_auth.py` (4 yeni).
- **Web:** `/profil` › "Ziele und Prüfung" formu (`components/profile/goals-form.tsx`; ortak `components/ui/native-select.tsx`). `GoalPanel` (`components/progress/goal-panel.tsx`) `/dashboard`'da "Ihr Stand" altında (veri yokken de görünür) ve `/fortschritt`'te başlığın altında: "Ziel TDN 4 – Schreiben liegt noch darunter.", karışık hedeflerde "… liegt noch unter Ihrem Ziel.", hepsi hedefteyse "Alle Prüfungsteile mit Ergebnissen erreichen Ihr Ziel.", hedef yoksa "Ziel festlegen" bağlantısı; bölüm satırları (altında kalan turuncu) ve "Noch 34 Tage bis zur Prüfung" / "Heute …" / "… vorbei". Hesap `lib/goal-core.ts` (bölüm hedefi > genel hedef, TDN sıralaması, yerel takvimle gün farkı; 8 test). Metinler `de.json` › `profil.ziele`, `ziel`.
- **Deneme (12.12, tarayıcı):** demo verili geçici hesap (hepsi TDN 4): hedef yok → "Ziel festlegen"; genel 4 + Schreiben 5 → "Schreiben liegt noch unter Ihrem Ziel", Schreiben satırı turuncu; genel 5 → "Ziel TDN 5 – Lesen, Hören, Schreiben und Sprechen liegen noch darunter."; sınav 15.01.2027 → "Noch 34 Tage". 375 px'te taşma yok, konsol temiz. Hesap sonra silindi.
- **Not:** Öz değerlendirme seviyesi şimdilik yalnızca kaydediliyor; P18 (seviye testi) ve P19 (çalışma planı) kullanabilir.

### 2026-12-12 · eren → erenbag devri

- T01–T06 PR #12 ile `main`'e alındı. Kalan tek görev **T07 (profil ve hedef)**. Hazır olanlar: `users.target_tdn` sütunu (P01) ve `/profil` sayfası (`components/profile/profile-view.tsx`); ilerleme verisi `GET /api/progress/summary` (`skills[].tdn`, `scaled`) ve `lib/progress.ts`. Panel mesajı ("Ziel TDN 4 – Schreiben liegt noch darunter") `/dashboard`'daki "Ihr Stand" bölümüne ve `/fortschritt`'e eklenebilir; sınav tarihi ve bölüm bazında hedef için yeni sütunlar + migration 0009 gerekir.
- **Yerel kurulum:** API imajı yeniden kurulmalı (ffmpeg, python-multipart): `docker compose build api`. Web'de yeni bağımlılık `recharts`: `cd web && npm ci`. Sınav hızlandırma (`?speed=10`) ve demo verisi komutu yalnızca `.env`'de `DEMO_MODE=true` iken çalışır.
- **Demo verisi:** `docker compose exec api python -m app.progress.demo_data <email>` kayıtlı hesaba 30 günlük geçmiş ekler. P07-T02'deki `demo.fortgeschritten` hesabı bununla doldurulabilir.
- **Bilinen sınırlamalar:** Sınav kabuğu yalnızca otomatik puanlanan görevleri (Lesen/Hören) destekler; Schreiben/Sprechen oturumda P09'da. Gerçek simülasyon seti `lesen-sim-01` P03-T07 içeriğini bekliyor (şimdilik `ex-lesen-sim`).


### 2026-12-12 · eren · P06-T06: ilerleme paneli

- **`/fortschritt`** (`components/progress/`): `progress-view.tsx` (sayfa), `skill-cards.tsx`, `progress-chart.tsx`. Veri: `lib/progress.ts` (`useProgress`, `hasProgress`), saf yardımcılar `lib/progress-core.ts` (testli).
  - Beceri kartları: x/20, TDN rozeti, % doğru ya da Ø KI puanı, eğilim oku ve metni, Schreiben/Sprechen'de "KI-Einschätzung". Kart, o becerinin alıştırma listesine gider.
  - Grafik: **Recharts** (yeni bağımlılık, MIT). Günlük tahmini 0–20 puan, zaman ekseni gerçek tarihe göre ölçekli (boş günler görünür), düz çizgi (yumuşatma yanıltıcı tepe çiziyordu). Y ekseni çizgileri TDN sınırlarında (5/10/16). Renkler beceri renkleri (`--skill-*`), beceriye bağlı. İpucu kutusu, ikonlu lejant ve "Als Tabelle anzeigen" var: renk tek başına anlam taşımıyor. Not: Lesen rengi (#0b7c7e) palet doğrulayıcısında doygunluk alt sınırının biraz altında; bu yüzden lejant ve tablo zorunlu tutuldu.
  - "Deine Schwerpunkte" (en zayıf 3 tip, tek tıkla alıştırma), "Häufige Fehler" (Schreiben/Sprechen, KI), "Simulationen" (tablo, sonuç ekranına bağlantı), son 30 günün çalışma süresi.
  - Boş durum: "Starten Sie mit einer Lesen-Übung", 3 adımlık kısa tur ve "Lesen üben" düğmesi.
- **`/dashboard`:** veri varsa boş durum bloğunun yerine "Ihr Stand (letzte 30 Tage)": 4 kısa beceri kartı (`compact`, mobilde 2 sütun), hepsi `/fortschritt`'e gider. Veri yoksa eski boş durum kalır.
- **Demo verisi:** `python -m app.progress.demo_data <email>` (yalnızca `DEMO_MODE=true`). Kayıtlı bir hesaba 30 güne yayılmış ~30 sonuç, KI gönderimleri, hata kategorileri ve 2 simülasyon ekler; hesap ya da şifre oluşturmaz. Sabit tohumlu, puanlar zamanla yükselir. Testi `test_progress.py` içinde.
- **Deneme (12.12, tarayıcı):** yeni hesapta boş durum; demo verisi (29 sonuç) sonrası kartlar, grafik (ipucu "17,1 / 20"), zayıf tipler, hata kategorileri, simülasyon tablosu. `/dashboard`'da kısa kartlar, 5 bağlantı `/fortschritt`'e. 375 px'te taşma yok, konsol temiz.
- **Dikkat:** Projede ortak prettier ayarı yok, mevcut dosyalar ~120 karakter genişliğinde. `npx prettier --write` bir klasöre verilirse başkalarının dosyalarını 80 karaktere göre yeniden yazar; yalnızca kendi dosyalarınıza ve `--print-width 120` ile kullanın.


### 2026-12-12 · eren · P06-T05: ilerleme API'si

- **`GET /api/progress/summary?days=30`** (7–365), modül `api/app/progress/` (`router.py` sorgular, `summary.py` saf hesaplar, `schemas.py`). Alanlar:
  - `skills`: her zaman Lesen/Hören/Schreiben/Sprechen (veri yoksa `count: 0`, diğerleri `null`). `avg_ratio` (0–1), Schreiben/Sprechen için `avg_ki_score` (0–5), `scaled` (0–20), `tdn`, `trend` (son en çok 5 deneme − önceki aynı sayıda, 0–20 ölçeğinde), `last_at`.
  - `series`: gün × beceri ortalaması (0–20) ve sayısı. T06'daki grafik için.
  - `task_types` ve `weak_task_types` (en zayıf 3; tam başarı hariç, eşitlikte çok deneme öne).
  - `error_categories`: Schreiben ve Sprechen için ayrı ayrı en sık 3 hata kategorisi.
  - `simulations`: biten sınav oturumları (son 20; tahmini puan ve TDN T04'teki `score_estimate` ile).
  - `study_seconds_total` / `study_seconds_window`: deneme başına başlangıç → gönderim (Schreiben/Sprechen'de son gönderim) süresi, deneme başına en çok 1 saat.
- **Veri kaynakları:** Lesen/Hören = gönderilmiş denemeler (`raw_score/max_score`); Schreiben/Sprechen = biten gönderimlerin KI puanı (`feedback.score`). Puansız gönderimler (SPR-1) yalnızca çalışma süresine sayılır. Alıştırma ve sınav denemeleri birlikte sayılır.
- `score_estimate._round` → `round_half_up` (genel kullanım).
- **Testler** (`tests/test_progress.py`): boş kullanıcı geçerli boş yanıt; sabit test verisiyle ortalama, 0–20, TDN, eğilim, zayıf 3 tip, hata kategorileri, simülasyon, zaman serisi ve çalışma süresi; pencere dışı veri, başka kullanıcının verisi, `days` sınırları, oturumsuz 401.


### 2026-12-12 · eren · P06-T04: tahmini puan ve sonuç ekranı

- **`api/app/exams/score_estimate.py`:** `linear_v1` (round(20 × oran), 0,5 yukarı yuvarlanır; Python'un `round`'u banker yuvarlaması yaptığı için `Decimal` kullanıldı), `papier_linear_v1` (yalnızca TDN, %40/60/80 eşikleri), `writing_scaled` (2 × 0–5 → ×2), `speaking_scaled` (ortalama/5 × 20), `tdn_for_scaled`. Testler: `tests/test_score_estimate.py` (4/5, 9/10, 15/16 sınırları dahil). Schreiben/Sprechen dönüşümleri hazır ama oturumda henüz kullanılmıyor (P09 tam sınav).
- **Sonuç API'si** (`GET /api/exam-sessions/{id}/result`): `estimate {method, scaled, tdn}`, `by_type` (görev tipi bazında ham/maks/oran, `weak`: en düşük oranlı 2 tip; tam puan alınanlar hariç, eşitlikte daha çok puan kaybedilen öne geçer), görevlerde `skill`.
- **Çözümler:** `GET /api/attempts/{id}` artık bitmiş bir sınav oturumuna ait denemede çözüm ve açıklamaları gösteriyor (`show_solutions: after_finish`). Oturum sürerken kapalı kalır (testli). Tek başına sınav modu denemeleri (P03-T03) değişmedi.
- **Sonuç ekranı** (`components/exam/exam-result.tsx`): ham puan, tahmini x/20, renkli TDN rozeti, "Schätzung – kein offizielles TestDaF-Ergebnis" notu; görev tipi çubukları (zayıflar turuncu, "… üben" bağlantısı `/ueben?fertigkeit=…&typ=…`); "Empfohlene nächste Übungen"; görev görev açılır "Lösungen ansehen" (alıştırma düzeni salt okunur, sonuçlar ve açıklamalarla).
- **Deneme (12.12, tarayıcı):** 1/35 → 1/20, unter TDN 3; zayıf tipler LES-3 ve LES-5; LES-1 çözümü doğru/yanlış renkleriyle açıldı; "Multiple-Choice üben" → `/ueben?fertigkeit=lesen&typ=LES-3`. 375 px'te taşma yok.
- **Açık:** "Önerilen sonraki alıştırmalar" şimdilik zayıf görev tiplerinin listesine bağlantı; kişisel öneri motoru P10/P12'de.


### 2026-12-12 · eren · P06-T02/T03: sınav kabuğu ve Lesen simülasyonu

- **Rota:** `/pruefung/[sessionId]` yeni route group `src/app/(exam)/` altında: menü ve alt bilgi yok (`(exam)/layout.tsx`). `/pruefung` (normal düzen) başlangıç ekranı: `GET /api/exam-sets` listesi, süre (~53 dk), kurallar, görev sırası ve süreleri, "Simulation starten". `?speed=10` başlatma isteğine gider; sunucu yalnızca `DEMO_MODE`'da kabul eder (aksi hâlde ekranda Almanca uyarı).
- **ExamShell (`components/exam/exam-shell.tsx`):** yapışkan üst şerit (bölüm, "Aufgabe x von n", görev ilerleme çubuğu, kalan süre; son 60 sn kırmızı, demo hızında uyarı satırı). Görev, P02/P03 düzenleriyle `exam` olarak çizilir; `TaskHeader inExam` geri bağlantısını ve strateji panelini gizler. Kalan süre sunucunun `deadline` ve `server_time` değerlerinden hesaplanır (istemci saati yanlış olsa da doğru; `lib/exam-core.ts`, testli). Süre bitince istemci `next` çağırır (sunucu da kapatır; 409 gelirse güncel durum çekilir). Cevaplar değişince 1,5 sn sonra `answer` ile ara kaydedilir; yenilemede `draft`'tan geri gelir. "Weiter" / son görevde "Prüfung abgeben" onay ister ("Sie können nicht zurückkehren."). `beforeunload` uyarısı. Hören sesleri oturum denemesinin `audio_played_at` bilgisiyle tek dinleme kuralında çalar.
- **Sonuç:** şimdilik sade tablo (`exam-result.tsx`: toplam ve görev başına puan). Tahmini 0–20, TDN, çözümler ve öneriler T04'te.
- **Kısıt:** kabuk otomatik puanlanan düzenler içindir (Lesen/Hören). Schreiben/Sprechen görevleri oturum içinde henüz desteklenmiyor (P09 tam sınav).
- **Deneme (12.12, tarayıcı, DEMO_MODE açık geçici API):** hız 20: 7 görev süre dolunca art arda geçti, sayfa yenilemede aynı görev ve kalan süre (0:05 → 0:02), sonunda sonuç ekranı otomatik. Hız 4: cevap seçildi → yenileme → cevap geri geldi; Weiter → onay → 2. görev; önceki göreve cevap isteği 409 `TASK_CLOSED`. 375 px'te taşma yok, konsol temiz.


### 2026-12-12 · eren · P06-T01: sınav oturumu (backend)

- **Tablo:** `exam_sessions` (migration 0008): görev sırası oturum başında sabitlenir (`task_ids`), `current_index`, `current_attempt_id`, `current_deadline`, ara cevaplar `draft`, `speed`, sonuç `raw_score`/`max_score`. Her görev için `mode=exam`, `exam_session_id` dolu bir `Attempt` açılır (Hören'in tek dinleme kaydı `audio/{id}/played` bu denemeyle çalışır).
- **API (`app/exams/router.py`):** `GET /api/exam-sets/{id}` (başlangıç ekranı: görevler, süreler, toplam), `POST /api/exam-sessions` (açık oturum varsa onu döndürür: 200), `GET …/current`, `POST …/answer` ve `POST …/next` (`task_index` zorunlu; geçerli görev değilse **409 TASK_CLOSED**), `GET …/result` (bitmeden 409).
- **Süre kuralı:** zamanlayıcı yok; her istekte `deadline + 5 sn` geçmişse görev `draft` ile puanlanıp kapanır, sıradaki görevin süresi **öncekinin bitişinden** başlar (uzun süre uzak kalan kullanıcıda zincirleme kapanır). Görev süresi `app/exams/timing.py`: Lesen/Schreiben `work_seconds`; Hören preview + ses süresi (ffprobe, önbellekli) × dinleme sayısı + review; Sprechen okuma + muhatap sesi + hazırlık + konuşma + 30 sn yükleme payı.
- **Demo hızlandırma:** `speed` (1–60) yalnızca `DEMO_MODE=true` iken; aksi hâlde 403 `SPEED_NOT_ALLOWED`.
- **Puanlama:** alıştırmadaki kod `attempts.router.grade_attempt`'e taşındı, iki yer aynı kodu kullanıyor.
- **Örnek set:** `content/_examples/exam_sets/ex-lesen-sim.yaml` (ex-les1…7, 53 dk). `lesen-sim-01` (P03-T07) gelince T03 onu kullanır.
- **Testler:** `api/tests/test_exam_sessions.py` (sahte saat): 409 önceki/ileri görev, tolerans içi/dışı süre aşımı ve draft puanlama, sürdürme ve kalan süre, uzun yokluk → tümü kapanır, tam doğru çözüm → tam puan, başka kullanıcı 404, hız bayrağı, Hören/Sprechen süre hesabı.

