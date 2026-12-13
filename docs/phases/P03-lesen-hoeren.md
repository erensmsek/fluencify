# P03 – Lesen ve Hören (TestDaF Görevleri)

**Durum:** Devam ediyor · **Hedef:** Demo · **Önerilen pencere:** 10–15.12 (içerik yazımı 09.12'den itibaren paralel)

## Amaç

Alıştırma motorunu (P02) TestDaF'ın Lesen ve Hören görev tiplerine uyarlamak. Hören için ses hattını ve tek dinleme kuralını kurmak. Demo için özgün içeriği üretmek.

## Ön koşullar

- Kod görevleri: P02 (T05, T07, T08).
- İçerik görevleri: P02-T01 (şema sabit). `generate_task.py` için P04-T01 (LLM gateway).

## Kapsam / Kapsam dışı

- **Kapsam:** F-15, F-20…F-23. LES-1…7, HOE-1, HOE-4, HOE-6, HOE-7. Ses oynatıcı, TTS hattı, grafik üretimi, içerik üretim aracı, strateji kartları.
- **Kapsam dışı:** HOE-2, HOE-3, HOE-5, video görevleri (P09), sınav modundaki süre zorlaması (P06; bu fazda yalnızca bileşenler hazırlanır).

## Görevler

- [x] **P03-T01 – Lesen düzenleri: LES-1…LES-4 (M)**
  - **Ne:** Görev tipine özgü sunumlar:
    - LES-1: boşluklar metnin içinde, seçenekler yan panelde.
    - LES-2: 5 metin parçasını sıralama; ilk parça sabit gösterilir (gerçek sınavdaki gibi). Puan parça başına (02 §5). Karar (2026-12-11): sabit metin başı görevin metin uyaranıdır (`stimulus`), sıralanan 5 parçaya dahil değildir ve puanlanmaz.
    - LES-3: uzun metin, kaydırılabilir; sorular sabit sağ panelde.
    - LES-4: işaretli metin bölümleri ↔ 8 Sprachhandlung seçeneği.

    `task_type` → düzen eşlemesi `components/tasks/registry.ts` dosyasında tutulur. Yeni görev tipi = yeni kayıt.
  - **Kabul:** `_examples` içinde her tip için bir görev uçtan uca çözülür. Düzen 1280 px ve 360 px genişlikte kullanılabilir.

- [x] **P03-T02 – Lesen düzenleri: LES-5…LES-7 (S)**
  - **Ne:**
    - LES-5: 7 ifade × 4 kategori tablosu.
    - LES-6: 4 ifade ↔ 8 seçenekli kavram çifti.
    - LES-7: metin + grafik + özet; özet cümleleri tıklanabilir (`text_select`, tam 3 işaret).
  - **Kabul:** Aynı şekilde uçtan uca çözülür. LES-7'de 3'ten fazla işaret yapılınca uyarı çıkar.

- [x] **P03-T03 – Ses oynatıcı (`AudioPlayer`)**
  - **Ne:** İki mod:
    - `practice`: oynat/durdur, ileri/geri sarma, 0,75×/1×, tekrar dinleme, dinledikten sonra transkripti göster.
    - `exam`: soruları okuma süresi (`preview_seconds`) bitince otomatik başlar; sarma ve duraklatma yok; **bir kez** çalar; ardından `review_seconds` geri sayımı.

    Durum aşamaları (`preview → listening → review → done`) bileşen dışına olay olarak verilir (P06 sınav motoru kullanacak). Medya `/media/...` üzerinden servis edilir.
  - **Kabul:** Exam modunda sayfa yenilense bile ses baştan oynamaz (dinlenme durumu deneme kaydında `audio_played_at` olarak tutulur). Practice modunda bütün kontroller çalışır.

- [x] **P03-T04 – Hören düzenleri: HOE-1, HOE-6, HOE-7 (M), HOE-4 (S)**
  - **Ne:**
    - HOE-1: "Übersicht" tablosu ve hücrelerde `short_answer` alanları.
    - HOE-6: 5 MC.
    - HOE-7: yazılı metinde kayıtta geçmeyen 4 kelimeyi tıklama.
    - HOE-4: 6 ifade × 4 kişi; demoda video yerine kişi görselleri + ses.

    Alıştırma modunda gönderimden sonra transkript ve doğru cevapların yeri vurgulanır.
  - **Kabul:** Her tip uçtan uca çözülür. Kısa cevap puanlaması P02-T05 kurallarıyla çalışır (umlaut ve yazım toleransı testleri).

- [x] **P03-T05 – TTS hattı (Piper)**
  - **Ne:** `tools/tts_generate.py`: senaryo YAML'ı ([05 §4](../05-icerik-uretim-sureci.md#4-ses-üretimi-hören)) → Piper ile satır satır sentez → duraklamalarla birleştirme → ffmpeg ile ses düzeyi normalleştirme → `content/media/audio/<id>.mp3`. Transkripti görev dosyasının `stimulus.transcript` alanına yazar. Almanca Piper seslerinden en az 2 kadın + 2 erkek ses dinlenip seçilir ve `tools/voices.yaml` dosyasına kaydedilir.
  - **Kabul:** 2 konuşmacılı örnek bir senaryo tek komutla mp3'e dönüşür. Sesler ayırt edilebilir. Script aynı girdiyle aynı çıktıyı verir.

- [x] **P03-T06 – Grafik üretimi**
  - **Ne:** `tools/chart_generate.py`: CSV/JSON veri + başlık/eksen/kaynak → sınav tarzında sade PNG (matplotlib, Almanca etiketler, ondalık virgül). Çubuk, çizgi ve pasta grafik türleri. Veri ayrıca görev YAML'ına (`stimulus.data`) yazılır (LLM değerlendirmesi için, bkz. P04).
  - **Kabul:** LES-7 ve SCH-2 örnek görevleri için grafik üretilir, `validate_content` medya kontrolünden geçer.

- [x] **P03-T07 – İçerik üretim aracı ve Lesen içeriği** (13.12, eren; format incelemesi 14.12'de bitti, GEN kısmı P21'de)
  - **Ne:** `tools/generate_task.py`: brief YAML → görev tipine özel istem şablonu (`tools/prompts/<KOD>.md`) → LLM gateway → taslak YAML (`review_status: draft`) → otomatik kontroller (validate + LanguageTool + "çözüm testi", bkz. [05 §2](../05-icerik-uretim-sureci.md#2-iş-akışı-her-görev-için)). Ardından demo içeriği üretilir ve format incelemesinden geçirilir: **LES-1…7 için 3–4'er görev (B1 · B2 · C1)** ve Wortschatz/Grammatik alıştırmaları için **GEN-MC, GEN-GAP, GEN-ORDER, GEN-MATCH, GEN-READ'den 3–4'er görev (A1 · A2 · B1)** ([05 §7](../05-icerik-uretim-sureci.md#7-demo-için-içerik-hedefi-p03p05); karar 2026-12-08: çok tip, her tipten birkaç seviye).
  - **Bağımlılık:** P04-T01 (gateway).
  - **Kabul:** Görevlerin hepsi `format_reviewed` veya üstünde. Katalogda her Lesen ve GEN tipi en az 3 görevle ve en az 2 farklı seviyede görünüyor. Bir Lesen simülasyonu için gereken 7 görev hazır (`content/exam_sets/lesen-sim-01.yaml`).

- [x] **P03-T08 – Hören içeriği** (13.12, kayra)
  - **Ne:** HOE-1, HOE-4, HOE-6, HOE-7 için **3–4'er görev (B1 · B2 · C1)**: senaryo + TTS + sorular + transkript. Konuşma hızı ve bilgi sırası kontrol edilir.
  - **Bağımlılık:** P03-T05, P03-T07.
  - **Kabul:** Görevler `format_reviewed`. Her sesi bir ekip üyesi baştan sona dinleyip sorularla eşleştiğini onaylamış.

- [x] **P03-T09 – Strateji kartları** (14.12, eren)
  - **Ne:** Demodaki tüm görev tipleri (LES-1…7, HOE-1/4/6/7, SCH-1/2, SPR-1/2/3) için `content/strategies/<KOD>.yaml`: amaç, adımlar, sık hatalar, süre yönetimi, (SCH/SPR için) Redemittel. TestDaF deneyimli üyeler yazar, sade Almanca. Görev ekranındaki "Strategie" panelinde gösterilir.
  - **Kabul:** 16 kart var (7 LES + 4 HOE + 2 SCH + 3 SPR; ilk planda "13" yazıyordu, sayım hatası), doğrulamadan geçiyor ve görev ekranında açılıyor.

## Fazın kabul kriterleri

- Demo kapsamındaki Lesen ve Hören görev tipleri alıştırma modunda çalışır, sonuç ve çözüm gösterilir.
- Exam modundaki ses oynatıcı tek dinleme kuralını uygular (P06 bunu kullanacak).
- Demo içeriği ve 1 Lesen simülasyon seti hazır.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-13 · kayra · P03-T08 bitti (Hören içeriği)

- 12 görev: HOE-1, HOE-4, HOE-6, HOE-7 × B1/B2/C1, hepsi `format_reviewed`. Son toplu `check --promote`: 12/12 temiz, çözüm testlerinin hepsi tam. Doğrulayıcı 0 hata (kalan 4 uyarı Lesen dosyalarında).
- Dinlemede bulunan hatalar düzeltildi (bkz. aşağıdaki notlar); planlanan 15.12 düzeltme adımı bu yüzden öne alındı.
- Sonraki pencerede: P05-T08 (SPR-1/2/3), aynı ses kuralı (1 kadın + 2 erkek).

### 2026-12-13 · kayra · P03-T08 (HOE-6, HOE-7 bitti)

- `content/testdaf/hoeren/HOE-6/` (radyo röportajı, 5 single_choice) ve `HOE-7/` (tek konuşmacı, 4 değiştirilmiş kelime, text_select): her tipten B1/B2/C1 (6 görev). Hepsi `check --promote` temiz (çözüm testi tam), kayra dinledi → `format_reviewed`.
- HOE-7'de kelime kimlikleri (`w1…wN`) konuşulan metnin `split()` sırasından gelir; metni değiştirirsen cevap kimliklerini de yeniden say. Çözüm testi "zwei/drei" gibi küçük sayı değişikliklerini kaçırıyordu, daha belirgin değişiklik seçildi.
- Piper "schon im Februar"ı bozuk okudu, cümle ay adı olmadan yazıldı.
- Sonraki pencerede: istenirse son düzeltmeler, sonra P05-T08 (SPR-1/2/3) aynı ses kuralıyla.

### 2026-12-13 · kayra · P03-T08 (HOE-1, HOE-4 bitti; HOE-6/7 sırada)

- `content/testdaf/hoeren/HOE-1/` ve `HOE-4/`: her tipten B1/B2/C1 (6 görev), senaryolar `content/media/_sources/hoe*.yaml`, sesler `content/media/audio/hoe*.mp3`. Hepsi `check --promote` temiz, kayra baştan sona dinledi → `format_reviewed`.
- **Ses kuralı:** yalnızca 1 kadın (kerstin-medium) + 2 erkek (thorsten-medium, pavoque-low) sesi kullanılır; ramona-low ve karlsson-low dinlemede "robotik / zor anlaşılır" bulundu. Bu yüzden HOE-4 3 konuşmacılı, 4. kategori **„Niemand“** (bir cümle kimseye ait değil). Piper tek başına "ab" kelimesini "App" gibi, "Dr." kısaltmasını harf harf okuyor: senaryoda kaçınılır ("Doktor" yazılır).
- Sonraki pencerede: HOE-6 ve HOE-7 (aynı yol: YAML + senaryo → `tts_generate.py` → `check --promote` → kayra dinler).

### 2026-12-14 · eren · P03-T09 bitti (strateji kartları)

- 16 kart `content/strategies/`: LES-1…7, HOE-1/4/6/7, SCH-1/2, SPR-1/2/3 (+ Mert'in GEN-MATCH'i). SCH ve SPR kartlarında `redemittel` var. Süreler 02 §4'teki tablodan (HOE önce/sonra süreleri, SPR hazırlık/konuşma süreleri; SPR süreleri P05-T01 teyidine kadar geçici).
- LanguageTool ile denetlendi; kalan 2 uyarı bilinçli (LES-4'te küçük harfli alıntılar, SCH-1'deki „…“ yer tutucusu).
- Doğrulayıcı: 18 strateji kartı, 0 hata. `/api/strategies/<KOD>` 9 yeni kartın hepsi için 200 dönüyor.
- **Dikkat (kayra, erenbag):** „Strategie“ düğmesi yalnızca görevde `strategy_id` varsa görünür. `generate_task.py` bunu otomatik yazar; elle yazılan HOE/SCH/SPR görevlerine `strategy_id: <KOD>` eklenmeli. `_examples` görevlerinde bu alan yok, bu yüzden şu an HOE/SCH/SPR ekranlarında düğme görünmüyor.

### 2026-12-14 · eren · P03-T07 format incelemesi bitti, P03-T09 başladı (LES-1…7)

- **Format incelemesi (docs/05 §3):** 21 Lesen görevinin hepsi `format_reviewed`. Düzeltilenler: les3-0003'te anlamı ters okunabilen cümle („Verhindern kann Mehrsprachigkeit die Krankheit selbst … nicht“); les5-0002/0003 ve les6-0001/0002/0003 açıklamalarında yanlış paragraf numarası (5 → 6); les7-0002 z1 „Die meisten …“ → „Viele …“ (metinle birebir); LES-5'te üç görevin cevap kalıbı aynıydı, 0002 ve 0003'te ifadelerin sırası değişti; les4-0001/0002'de bariz yanlış çeldiriciler metindeki işaretlenmemiş bölümlere uyan makul seçeneklerle değiştirildi. Değişen 9 görev `check --promote` ile yeniden denetlendi (çözüm testi tam puan).
- **Bilerek bırakılan:** 4 B1 metni kısa (doğrulayıcı uyarısı). Üslup notu: les3-0002'de „darin sind sich … einig“ iki kez, les7-0003'te iki kez „knapp“.
- **Strateji kartları:** `content/strategies/LES-1…7.yaml` (sade Almanca, „Sie“, süreler simülasyondakiyle aynı). Görev ekranındaki „Strategie“ panelinde açıldığı görüldü.
- **Seed kontrolü:** taslaksız seed ile katalogda 21 görev ve „Lesen – Simulation 1“ (7 B2 görev) görünüyor. Not: taslaksız seed Mert'in 12 GEN-MATCH görevini (`auto_checked`) pasif yapar. Bunlar format incelemesinden sonra yeniden görünür.
- **Worktree'den çalışma:** Yığın ana klasörden çalışırken worktree içeriğiyle araç çalıştırmak için `docker compose -p fluencify_code --project-directory <ana klasör> -f <ana klasör>/docker-compose.yml run --rm -T -v <worktree>/content:/work/content -v <worktree>/tools:/tools -e CONTENT_DIR=/work/content api python -m app.content.generate check …` (`.env` ana klasörde kalır).

### 2026-12-13 · eren · P03-T07 bitti (içerik üretim aracı + Lesen içeriği)

- **Araç:** `api/app/content/generate.py` (asıl kod, API imajında çalışır) + ana makine sarmalayıcısı `tools/generate_task.py`. Kullanım (repo kökünde, yığın çalışırken):
  - `python3 tools/generate_task.py generate tools/briefs/lesen.yaml [--only les1-0002] [--force] [--dry-run] [--keep-invalid]` → `content/testdaf/<skill>/<TYP>/<id>.yaml`
  - `python3 tools/generate_task.py check <dosyalar> [--promote]` → elle düzeltilen görevleri yeniden denetler, temizse `auto_checked` yapar.
  - Yığın başka bir proje adıyla çalışıyorsa önce `COMPOSE_PROJECT_NAME=<ad>` verin. Sarmalayıcı `content/` ve `tools/` klasörlerini konteynerde `/work/content` ve `/tools` olarak bağlar (api servisindeki `/content` salt okunur olduğu için).
- **Akış:** brief → istem (`tools/prompts/_base.md` + `<KOD>.md` + `content/_examples` örneği) → LLM gateway (taslak, 240 sn bütçe) → şema + tip kuralları + ek kontroller (LES-4 hedefleri metinden birebir alıntı, yinelenen seçenek, LES-7 grafiği) → LanguageTool (boşluklar doğru cevapla doldurularak; kısa seçenek ifadelerinde cümle başı büyük harf kuralı yok sayılır) → **çözüm testi** (başka bir sağlayıcı, sıcaklık 0, cevap anahtarı görmeden çözer). Hata veya kısa metin varsa onarım turu. Temizse `auto_checked`, değilse `draft` + işaretler.
- **Gözlem:** Groq ücretsiz kotası (~200K token/gün) 7 görevden sonra doldu (`429`); Cloudflare/Llama uzun JSON'da sık bozuluyor. Taslakların kalitesi de zayıftı (kısa metin, birden fazla doğru çeldirici). Bu yüzden LES-1/2 taslakları elle yeniden yazıldı, LES-3…7 doğrudan Claude ile yazılıp araçla denetlendi (`authors` alanında görünür). Çözüm testi gerçek sorunları yakaladı (les1-0001'de belirsiz bağlaç boşlukları, les7-0003'te belirsiz özet cümlesi), hepsi düzeltildi.
- **Sonuç:** 21 görev `content/testdaf/lesen/LES-1…7/` (her tipte B1 · B2 · C1), hepsi çözüm testinden tam puanla geçti ve `auto_checked`. LES-7 grafikleri `content/media/_sources/les7-000X.chart.yaml` → `content/media/charts/`. `chart_generate.py`'de lejant en fazla 3 sütun (4 seri taşıyordu). `content/exam_sets/lesen-sim-01.yaml`: LES-1…7'nin B2 görevleri.
- **Uzunluk:** B1 görevleri bilerek kısa (istemde ×0,75); `validate_content` bunlar için uyarı veriyor (les3-0001, les5-0001, les6-0001, les7-0001). B2/C1 görevleri aralıkta.
- **Açık:** (1) ~~Format incelemesi~~ 14.12'de bitti (yukarıdaki not). (2) ~~Strateji kartları~~ LES-1…7 14.12'de yazıldı. (3) GEN-MC/GAP/ORDER/READ alıştırmaları ekip materyallerinden P21 ile gelecek (şu an yalnızca Mert'in 12 GEN-MATCH'i var). Gerekirse aynı araçla `tools/briefs/` altına brief yazılıp üretilebilir (GEN istemleri henüz yok).
- **Testler:** `api/tests/test_generate.py` (33 test, LLM taklitli; istem dosyası testleri API konteynerinde `tools/` olmadığı için atlanır).

### 2026-12-12 · eren · P03-T06 bitti (grafik üretimi)

- **Araç:** `tools/chart_generate.py` (`*.chart.yaml` tanımı + CSV/JSON/satır listesi → `content/media/charts/<id>.png`). Türler: çubuk (gruplu), çizgi, pasta. Almanca sayı biçimi (`format_de`), birimden önce boşluk ("12 %"). Görevdeki grafik uyaranına `src`, `data` ve yoksa `alt` yazılır (ruamel, yorumlar korunur). Ayrıntı ve kullanım: `docs/05` §5.
- **Tekrarlanabilir:** PNG meta verisinde sürüm/tarih yok; aynı tanım aynı imajda aynı baytları verir (test). Repoya giren grafikler Docker `tools` imajıyla üretilir; `matplotlib` `tools/requirements-tools.txt`'e eklendi (imajı yeniden kurmak gerekir: `docker compose --profile tools build tools`).
- **Örnekler:** LES-7 grafiği artık PNG (önceki elle yazılmış tablo yerine). Yeni `ex-sch2` (SCH-2, metin + çizgi grafik, `rubric_id: SCH-2`): P04-T08'in örnek görevleri bu yolla üretilebilir.
- **Web:** Grafik görseli varsa altında "Daten als Tabelle anzeigen" (`<details>`, aynı `ChartData` tablosu). Grafik yazıları dar sütunda okunabilsin diye büyük tutuldu.
- **Testler:** `api/tests/test_chart_generate.py` (sayı biçimi, CSV, hatalar, görev yazımı, PNG; `matplotlib` yoksa çizim testleri atlanır, CI'da atlanıyor) ve repodaki tanımların görevlerle uyumu. `tts_generate.py` artık `*.chart.yaml` dosyalarını atlıyor (ikisi de `_sources/` altında).
- **P03'te kod görevleri bitti** (T01–T06). Kalanlar içerik: T07 (Lesen içeriği), T08 (Hören içeriği), T09 (strateji kartları).

### 2026-12-11 · eren · P03-T04 bitti (HOE-1/4/6/7 düzenleri)

- **Ortak iskelet:** `tasks/hoeren-parts.tsx` → `HoerenFrame`: tek sütun (ses → görevler → gönder). Alıştırma modunda gönderimden sonra `TranscriptReview` ("Transkript mit Lösungsstellen") çıkar; sınav modunda çıkmaz (`LayoutProps.exam` yeni).
- **Çözüm yerleri:** Şemaya alan eklenmedi. Item'ın `explanation` alıntıları („…“) transkriptte aranır ve soru numarasıyla işaretlenir (`web/src/lib/hoeren-layout.ts`). Alıntı önünde "3:" varsa o numara kullanılır (HOE-4: tek item, 6 ifade). **İçerik kuralı** `docs/05` §3'e eklendi; test: `test_hoeren_explanation_quotes_appear_in_transcript`. Açıklamalar görev ayrıntısında değil sonuçta geldiği için transkript ancak gönderimden sonra işaretlenebiliyor.
- **HOE-1:** "Übersicht" tablosu (`<dl>`, solda item `prompt`, sağda kısa cevap), mobilde alt alta. Puanlama P02-T05 kurallarıyla; umlaut/yazım toleransı testi `test_hoe1_short_answers_are_tolerant`.
- **HOE-4:** Kişi rozetleri (baş harf, beceri renkleri) + `CategoryCards` (LES-5'ten ayrıldı, `tasks/category-cards.tsx`). Demo için video yerine ses + rozet.
- **HOE-6:** `ItemCard`'lar. **HOE-7:** yazılı metin `text_select` (kelime başına segment); kayıtla kelime kelime aynı, yalnızca 4 kelime farklı (test: `test_hoe7_written_text_differs_from_audio_in_answer_words_only`).
- **Güvenlik:** `/media/_sources/` artık 404 (`MediaFiles`, `api/app/main.py`): senaryolar transkript içerdiği için sınav kilidi atlatılabiliyordu (PR #11 incelemesindeki bulgu). `_` veya `.` ile başlayan her yol gizli.
- **Örnekler:** `ex-hoe1/4/6/7` + senaryolar `content/media/_sources/ex-hoe*.yaml`, sesler Piper ile (Docker `tools` imajı; Docker bind mount sorunu yüzünden kod konteynere tar ile verildi). Hören sorumlusu sesleri bir kez dinlemeli.
- **Açık nokta:** Gerçek sınav modu akışı (önizleme süresi → tek dinleme → cevap süresi) P06'da; burada `?modus=pruefung` ile tek görevde çalışıyor ve transkript gösterilmiyor.

### 2026-12-11 · eren · P03-T02 bitti (LES-5…7 düzenleri)

- **Ortak iskelet:** `tasks/layout-parts.tsx` → `SplitLayout` (metin solda, görevler sağda yapışkan panelde, mobilde "Text | Aufgaben"). LES-3…7 hepsi bunu kullanıyor. Eşleştirme paneli (A–H seçenek listesi + hedef başına seçim kutusu) `tasks/match-panel.tsx` → `MatchPanel`; LES-4 ve LES-6 ortak kullanıyor. **T04 için:** HOE düzenleri de aynı parçalarla kurulabilir.
- **LES-5:** 4 sütunlu tablo 26 rem'lik panele ve telefona sığmadığından her ifade bir kart, altında 4 kategori düğmesi (`role="radio"`). Sonuçta doğru kategori yeşil ve ✓ ile gösterilir.
- **LES-6:** `MatchPanel` ("Begriffe" başlığı), hedef metni ifadenin kendisi (metinde aranmaz).
- **LES-7:** Özet sağda `TextSelect` ile. Öğrenci `select_count`'tan fazla cümle işaretleyince `TextSelect`'te uyarı çıkar (fazla işaret puan düşürür) — bu uyarı tüm `text_select` görevlerinde geçerli. Grafik verisi şimdilik mevcut `ChartData` tablosu olarak görünür; T06 gerçek grafiği getirecek.
- **Örnekler:** `ex-les5…7` (özgün, `auto_checked`), kurallara uyarı vermeden uyuyor; `test_lesen_examples_follow_task_type_rules` artık LES-1…7'yi kapsıyor.
- **Deneme:** 1280 ve 375 px'te üçü de uçtan uca çözüldü; LES-4 yeniden düzenlemeden sonra da çalışıyor.

### 2026-12-11 · eren · P03-T01 bitti (LES-1…4 düzenleri)

- **Kayıt:** `web/src/components/tasks/registry.ts` (`task_type` → düzen). Her düzen `accepts(task)` ile görevin ona uyup uymadığını söyler; uymayan veya kayıtlı olmayan görevler `DefaultLayout`'u (eski iki sütun) kullanır. `TaskSolver` (`practice/task-view.tsx`) durumu tutar ve düzene `answers`, `setAnswer`, `results`, `renderStimulus` (ses oynatıcı dahil) ve `footer` (Abgeben/Nochmal) verir. **T02/T04 için:** yeni tip = `tasks/lesX-layout.tsx` + registry'ye bir satır; ortak parçalar `tasks/layout-parts.tsx` (`ItemCard`, `ReadingCard`, `PaneSwitch`, `stickyPanel`).
- **Düzenler:** LES-1 boşluklar metin içinde numaralı düğme, seçenekler sağ panelde (mobilde ekranın altında yapışkan), seçince sıradaki boş boşluğa geçer. LES-2 tek sütun; metnin başı görevin metin uyaranı olarak sabit ("Textanfang · vorgegeben"), 5 parça puanlanır (karar yukarıda, görev metninde). LES-3 numaralı paragraflar + sağda yapışkan soru paneli. LES-4 metindeki işaretli bölümler = `match` hedefleri: **hedef metni metinde aynen geçmeli** (`markPassages`, test: `test_les4_targets_appear_in_text`); bölüme tıklayınca ilgili seçim kutusuna gidilir. LES-3/4 mobilde "Text | Aufgaben" sekmeleriyle.
- **Örnekler:** `content/_examples/ex-les1…4.yaml` (özgün, `auto_checked`), kurallara uyarı vermeden uyuyor. Doğrulayıcı artık `order` parçalarını da metin uzunluğuna sayıyor (LES-2: 100–150 kelime = metin başı + parçalar).
- **Deneme:** 1280 ve 360 px'te dördü de uçtan uca çözüldü (tarayıcıda). Saf mantık `web/src/lib/lesen-layout.ts` (+ test). Yapışkan paneller sabit üst menünün altında (`lg:top-20`); varsayılan düzen de aynı şekilde düzeltildi. Sonuç kutusu mobilde artık sıkışmıyor.
- **Not:** Docker Desktop 11.12'de yeni klasör bağlayamıyordu (`mkdir /Volumes/e-ssd: file exists`); test için kod konteynere kopyalandı. Docker Desktop yeniden başlatılınca düzelmesi bekleniyor.

### 2026-12-11 · yigithan → eren · Devir

- **Bitenler (`yigithan` dalında, CI yeşil):** T03 AudioPlayer, T05 Piper TTS. `main`'de **yok**: PR #8 incelemesiz merge edilmiş, PR #9 ile revert edilmişti. Önce `yigithan → main` PR'ı inceleyip alın; dalda revert zaten geri alındı, ek işlem gerekmez.
- **Boşta (sırayla):** T01 LES-1…4 → T02 LES-5…7 → T04 HOE-1/6/7/4 → T06 grafik. T04, T03'ün `AudioPlayer`'ını (`components/audio/audio-player.tsx`) ve `StimulusView`'daki `audio` prop'unu kullanır; Hören ekran testleri için `ex-audio` örnek görevi ve `/aufgabe/ex-audio?modus=pruefung` hazır.
- **T06 için:** `tools/Dockerfile` (compose `tools` profili) ffmpeg + Piper içeriyor. Grafik üretimi için `tools/requirements-tools.txt`'e matplotlib eklenebilir; aynı servis kullanılır.
- **Açık küçük işler:** Kayra `tools/voices.yaml`'daki seçilen sesleri bir kez dinlesin. Sınav modu Firefox/Safari'de (otomatik oynatma engeli → "Audio starten" düğmesi) elle denenmedi.
- **İçerik rehberi:** Drive'daki sürüm repodaki `docs/icerik-ekibi-rehberi.md`'den farklı (yeni hedefler §2, §9 ile çelişiyor; §5.9'daki "internetten ses kaydı" cümlesi telif kuralıyla çelişiyor). Repodaki kopya güncellenmedi; karar Eren'de. P21'de dikkate alın.

### 2026-12-11 · yigithan · PR #8 merge → PR #9 revert (inceleme bekliyor)

- `yigithan → main` PR #8 incelemesiz merge edildi, aynı gün PR #9 ile geri alındı. `main` şu an PR #8 öncesiyle aynı; T03 ve T05 yalnızca `yigithan` dalında.
- `yigithan` dalında revert geri alındı (`git merge origin/main` + `git revert eff4de0`). Bu yüzden dalda `git fetch && git merge origin/main` güvenle çalışır. Sonraki `yigithan → main` PR'ı işi `main`'e geri getirir; ayrıca "revert'ün revert'ü" gerekmez.
- **Başka bir dalda çalışanlar için:** Dalınıza PR #9'dan sonraki `main`'i alırsanız T03/T05 dosyaları sizde de yok olur. Bu beklenen bir durum, siz bir şey yapmayın.
- PR #8 sonrası `main`'i çekip `docker compose up` çalıştıran biri olduysa, veritabanında migrasyon 0006 vardır. Revert sonrası API "Can't locate revision 0006" diye açılmazsa: önce `yigithan` dalında `docker compose exec api alembic downgrade 0005_feedback_reports` çalıştırın, sonra `main`'e dönün. Ya da PR yeniden merge edilene kadar bekleyin.

### 2026-12-11 · yigithan · P03-T05 bitti (sesler ölçümle seçildi)

- **Ses seçimi (sonradan eklendi):** Kullanıcının dinleme vakti olmadığı için sesler ölçümle seçildi: 4 test cümlesi Whisper small ile yazıya döküldü (kelime hata oranı) + perde ve ses rengi (MFCC) farkı. Seçilenler: `kadin_1` Kerstin (medium, WER %0), `kadin_2` Ramona (low, %4,4; Kerstin'den en farklı tını), `erkek_1` Thorsten (medium, %0), `erkek_2` Pavoque (low, %2,2). Yedek: Eva K (%8,9), Karlsson (%2,2). **Açık:** Hören sorumlusu (Kayra) bir kez dinleyip onaylamalı; beğenilmezse `de_DE-mls-medium` (236 konuşmacılı, orta kalite) denenebilir.

- **Betik:** `tools/tts_generate.py` (+ `tools/voices.yaml`, `tools/requirements-tools.txt`, `tools/Dockerfile`, compose'da `tools` profili). Senaryolar `content/media/_sources/<id>.yaml`. İçerik ekibinin `İsim (K/E): metin` diyalog biçimini doğrudan okur (P21'de Kayra'nın dosyaları elle dönüştürülmeden sese çevrilebilir). Ayrıntılı `lines:` biçimi de var (05 §4).
- **Tekrarlanabilirlik:** Piper (VITS) modelinde tohumsuz iki `RandomNormalLike` düğümü var; `onnxruntime.set_seed` bunları etkilemiyor. Çözüm: modele `seed` eklenip `<ses>.seed20261210.onnx` olarak saklanıyor ve her satır yeni oturumda sentezleniyor (satır başına ~0,4 sn yükleme). Aynı ortamda sıfırdan iki üretim bayt bayt aynı. **Ama** ffmpeg 6.1 ile 7.1 farklı bayt üretiyor (11.12'de Docker'da görüldü). Bu yüzden repodaki mp3'ler Docker `tools` servisiyle üretilir; `ex-audio.mp3` bu servisle yeniden üretildi. Gürültüyü kapatmak (noise_scale=0) da deterministik ama ses düzleşiyor, bu yüzden seçilmedi.
- **Sesler:** `voices.yaml`'da 3 kadın + 3 erkek; seçim yukarıda. Not: `*-low` modelleri Piper 1.9 ile "Missing phoneme from id map: ̧" uyarısı veriyor (eski fonem tablosu); medium modellerde yok.
- **Örnek:** `content/media/audio/ex-audio.mp3` artık gerçek TTS (27,6 sn, Kerstin + Thorsten); T03'teki yer tutucu ton kalktı.
- **Docker `tools` servisi** 11.12'de denendi: imaj derleniyor, betik konteynerde çalışıyor (Python 3.12, ffmpeg 7.1) ve sıfırdan iki üretim aynı mp3'ü veriyor. `docker compose exec api python -m pytest` API konteynerinde `tools/` klasörünü görmediği için TTS testlerini atlıyor; CI'da ve yerelde bu testler çalışıyor.

### 2026-12-10 · yigithan · P03-T03 bitti (AudioPlayer)

- **Bileşen:** `web/src/components/audio/audio-player.tsx` (`mode="practice" | "exam"`), saf mantık `web/src/lib/audio-phase.ts` (+ `audio-phase.test.ts`), transkript paneli `components/audio/transcript-panel.tsx`. `StimulusView` ses uyaranında varsayılan olarak alıştırma oynatıcısını gösterir; `audio` prop'u ile başka oynatıcı verilebilir.
- **Sınav modu:** aşamalar `preview → listening → review → done`, `onPhaseChange` ile dışarı verilir. **P06 için:** `onPhaseChange`'i sınav motoruna bağlayın; `onPlayStart` sunucuya `POST /api/attempts/{id}/audio/{stimulus_id}/played` yazar. Yenilemede ses baştan değil, gerçek zamana göre kaldığı yerden sürer (`initialExamState`); review/done aşamasında hiç çalmaz. Tarayıcı kendiliğinden oynatmayı engellerse "Audio starten" düğmesi çıkar.
- **Sunucu:** `attempts.audio_played_at` (JSONB, `stimulus_id → zaman`, migrasyon 0006). `POST /api/attempts` artık `mode: "exam"` kabul ediyor (tek görevlik sınav modu) ve açık sınav denemesini sürdürüyor; `exam_session_id` dolu denemeler (P06) bu sürdürmeye dahil değil. `GET /api/tasks/{id}/transcripts` (açık sınav denemesi varken 403). Medya: FastAPI `/media` (Range destekli) + `next.config.ts` yönlendirmesi; görev API'si `src`'yi `/media/...` olarak verir (önceden ham yol gidiyordu, görseller kırıktı).
- **Deneme:** `/aufgabe/ex-audio` (alıştırma) ve `/aufgabe/ex-audio?modus=pruefung` (sınav). Ses uyaranı olan görevlerin yönerge kutusunda mod geçiş bağlantısı var.
- **Dikkat:** `content/media/audio/ex-audio.mp3` şimdilik **yer tutucu** (iki ton, 12 sn); T05'te Piper ile `tools/scenarios/ex-audio.yaml`'dan üretilip değiştirilecek. Otomatik oynatma engellendiği durum (Safari/Firefox varsayılanı) elle denenmedi.

### 2026-12-10 · eren → yigithan · Devir

- P03'ün kod görevleri yigithan'da. Önerilen sıra:
  1. T03 `AudioPlayer`
  2. T05 Piper TTS
  3. T01 → T02 → T04 düzenleri
  4. T06 grafik
- Düzenler `content/_examples` ile test edilir, ekip içeriğini beklemez.
- İçerik ekibi (Mert, Emir, Ali Eren, Kayra) kendi soru ve materyallerini belge olarak Drive'a yüklüyor (rehber: [docs/icerik-ekibi-rehberi.md](../icerik-ekibi-rehberi.md), son teslim 16.12). Bunların platforma aktarılması ayrı bir faz: [P21](P21-icerik-ekibi-aktarimi.md). P03-T07/T08'in demo içeriği P21 ile birlikte düşünülmeli: ekipten gelen GEN alıştırmaları T07'nin GEN hedefini karşılayabilir.
