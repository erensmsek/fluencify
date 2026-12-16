# 02 – İçerik Modeli ve Müfredat

> Platformun bel kemiği tek bir ortak içerik modelidir. Aynı görev alıştırma modunda, sınav simülasyonunda, ödevde, canlı quizde ve sunum modunda kullanılır. Bu dosya o modeli ve müfredatın iskeletini tanımlar.

## 1. Kavramlar

```
ExamSet (sınav seti / deneme)      ─┐
Lektion (A1–C1 dersi)              ─┼─► Task (görev, "Aufgabe") ─► Item (madde, "Item")
Assignment (öğretmen ödevi, P08)   ─┤          │
LiveQuiz (P12)                     ─┘          └─► Stimulus (metin, ses, video, görsel, grafik)
Deck (kart destesi, P11) ─► Card ◄── kelime bankası (görevlerdeki kelimelerden türetilebilir)
```

- **Task:** Kullanıcının tek seferde çözdüğü birim. Bir TestDaF görevi (ör. LES-3) veya genel bir alıştırma (ör. A1 boşluk doldurma) olabilir.
- **Item:** Görevin içindeki tek tek puanlanan madde. LES-3'te 7 item vardır.
- **Stimulus:** Görevin girdisi: okuma metni, ses kaydı, grafik, slayt.
- **ExamSet:** Görevlerin sıralı ve kurallı bir listesi. Örnek: "Lesen-Simulation 01" = LES-1…LES-7.

## 2. Depolama biçimi

- İçerik `content/` klasöründe **YAML** dosyaları olarak tutulur. Almanca uzun metinler YAML'da JSON'dan çok daha rahat yazılır. Her görev ayrı bir dosyadır, git ile sürümlenir.
- `tools/validate_content.py` dosyaları backend'deki Pydantic şemasına göre doğrular. `tools/seed_content.py` veritabanına yükler (upsert, `id` alanına göre). Asıl kod `api/app/content/` altında (`schema.py`, `task_type_rules.py`, `loader.py`, `seed.py`); konteynerde `python -m app.content.validate` ve `python -m app.content.seed` olarak da çalışır.
- Seed idempotenttir: değişmeyen görev yeniden yazılmaz (`content_hash`). Dosyası silinen görev veritabanından silinmez, `active=false` olur (eski denemeler görevi göstermeye devam eder).
- `content/_examples/` her item tipinden bir örnek görev içerir. Yalnızca geliştirme ortamında (`CONTENT_INCLUDE_EXAMPLES=true` veya `--include-examples`) yüklenir ve katalogda "Beispiel" etiketiyle görünür. Yeni bir görev yazarken buradaki dosyalar şablon olarak kullanılabilir.
- Medya dosyaları `content/media/` altında durur. Ses dosyaları Piper ile üretilir (bkz. 05). Kaynak dosyaları (diyalog senaryosu, grafik verisi) da repoda tutulur ki medya yeniden üretilebilsin.
- İlerleyen fazlarda (P13/P14) öğretmen ve admin arayüzünden oluşturulan içerik doğrudan veritabanına yazılır. Şema aynıdır.

```
content/
  testdaf/
    lesen/LES-1/les1-0001.yaml
    hoeren/HOE-6/hoe6-0001.yaml
    schreiben/SCH-1/sch1-0001.yaml
    sprechen/SPR-2/spr2-0001.yaml
  exam_sets/lesen-sim-01.yaml
  strategies/LES-1.yaml          # strateji kartları (her görev tipi için bir tane)
  rubrics/SCH-1.yaml             # KI puanlama rubrikleri (bkz. 04)
  lernpfad/                      # P10
  decks/                         # P11
  media/
    audio/  images/  charts/  video/
    _sources/                    # TTS diyalog senaryoları, grafik verisi (CSV/JSON)
```

## 3. Görev şeması (Task, `schema_version: 1`)

```yaml
id: les3-0001                 # benzersiz ve kalıcı; dosya adıyla aynı
schema_version: 1
task_type: LES-3              # bkz. §4 (dijital), §4b (kâğıt tabanlı) veya §6 (GEN-*)
exam_format: digital          # digital | papier | null (sürümden bağımsız, ör. GEN-*)
skill: lesen                  # lesen | hoeren | schreiben | sprechen | wortschatz | grammatik
level: C1                     # A1 | A2 | B1 | B2 | C1
topics: [medizin, forschung]  # sabit konu listesinden (§7)
title: "Schlaf und Gedächtnis"
instructions: >-              # resmi tarzda Almanca talimat
  Lesen Sie den Text und die Aufgaben. Wählen Sie bei jeder Aufgabe die richtige Antwort.
timing:                       # yalnızca sınav modunda zorunlu uygulanır
  work_seconds: 900           # görev süresi (Lesen/Schreiben)
  preview_seconds: null       # Hören: dinlemeden önce soruları okuma süresi
  review_seconds: null        # Hören: dinledikten sonra cevap süresi
  prep_seconds: null          # Sprechen: hazırlık süresi
  answer_seconds: null        # Sprechen: konuşma süresi
  stimulus_visible_seconds: null  # ör. SPR-3: metin 240 sn görünür
  listen_count: null          # Hören: sınav modunda kaç kez çalınır (dijital hep 1; kâğıt HV-3: 2)
stimulus:
  - id: s1
    kind: text                # text | audio | video | image | chart | slide
    title: "Wie das Gehirn im Schlaf lernt"
    body: |
      Absatz 1 ...
      Absatz 2 ...
items:
  - id: i1
    type: single_choice       # bkz. §5
    prompt: "Was ist laut Text die Hauptfunktion des Tiefschlafs?"
    options:
      - {id: a, text: "..."}
      - {id: b, text: "..."}
      - {id: c, text: "..."}
      - {id: d, text: "..."}
    answer: b
    explanation: "Absatz 2, Satz 3: ..."   # alıştırma modunda gösterilir
    points: 1
scoring:
  mode: auto                  # auto | short_answer | rubric_ai
  rubric_id: null             # rubric_ai için: SCH-1, SPR-2 ...
strategy_id: LES-3            # strateji kartı
meta:
  origin: ai_draft            # original | ai_draft | adapted_open (açık lisanslı kaynaktan uyarlanmış)
  authors: ["..."]
  review_status: draft        # draft | auto_checked | format_reviewed | approved
  reviewed_by: []
  license: internal           # internal | CC-BY-4.0 | ...
  source_refs: []             # adapted_open ise kaynak + lisans
  created_at: 2026-12-09
```

**Doğrulama kuralları** (`validate_content.py`):
- `id` benzersiz olmalı ve dosya adıyla eşleşmeli.
- `task_type` ile item tipleri ve sayısı uyumlu olmalı (§4 tablosu). Örnek: LES-3'te tam 7 `single_choice` item ve her birinde 4 seçenek.
- Metin uzunluğu §4'teki aralıkta olmalı (±%10 tolerans, uyarı verir).
- Referans verilen medya dosyaları mevcut olmalı. Hören görevlerinde transkript zorunlu.
- `answer` değerleri gerçekten var olan seçenekleri göstermeli.
- `approved` olmayan içerik yalnızca `CONTENT_INCLUDE_DRAFTS=true` ortamında yüklenir. Demo için içerik en az `format_reviewed` olmalı.

## 4. Dijital TestDaF görev tipleri (23)

Kaynak: [research/01-testdaf-sinav-analizi.md](research/01-testdaf-sinav-analizi.md). Süreler sınav modunda kullanılır.

### Lesen

| Kod | Görev tipi | Item tipi | Item sayısı | Metin | Süre | Demo |
|---|---|---|---|---|---|---|
| LES-1 | Lückentext ergänzen | `gap_select` (4 seçenek) | 5 | 150–200 kelime | 4 dk | M |
| LES-2 | Textabschnitte ordnen | `order` (5 parça, parça başına 1 puan) | 5 | 100–150 kelime | 5 dk | M |
| LES-3 | Multiple-Choice | `single_choice` (4 seçenek) | 7 | 600–680 kelime | 15 dk | M |
| LES-4 | Sprachhandlungen zuordnen | `match` (8 seçenekten 4'ü) | 4 | 220–270 kelime | 6 dk | M |
| LES-5 | Aussagen Kategorien zuordnen | `category` (4 kategori) | 7 | 320–370 kelime | 9 dk | S |
| LES-6 | Aussagen einem Begriffspaar zuordnen | `match` (8 seçenekten 4'ü) | 4 | 280–320 kelime | 7 dk | S |
| LES-7 | Fehler in Zusammenfassung erkennen | `text_select` (özette 3 cümle) | 3 | 200–250 kelime + grafik + özet | 7 dk | S |

### Hören (sınav modunda tek dinleme)

| Kod | Görev tipi | Item tipi | Item | Kayıt | Süre (önce / sonra) | Demo |
|---|---|---|---|---|---|---|
| HOE-1 | Kurzantwort: Übersicht ergänzen | `short_answer` (tablo hücreleri) | 5 | Diyalog 400–500 kelime | 15 sn / 20 sn | M |
| HOE-2 | Kurzantwort: Textstellen zu Begriffspaar notieren | `short_answer` | 4 | Tartışma 300–400 kelime | – / 3 dk | – |
| HOE-3 | Fehler in Zusammenfassung erkennen | `text_select` (özet dinlemeden sonra açılır) | 2 | Sunum 400–500 + özet 100–150 | – / 2:30 | – |
| HOE-4 | Aussagen Personen zuordnen | `category` (4 kişi) | 6 | Tartışma 400–550, video | 45 sn / 45 sn | S (ses + görseller) |
| HOE-5 | Kurzantwort: Gliederungspunkte ergänzen | `short_answer` | 4 | Sunum 300–450, video + slayt | 10 sn / 3 dk | – |
| HOE-6 | Multiple-Choice | `single_choice` (4 seçenek) | 5 | Sunum 400–500 kelime | 1:30 / 1:30 | M |
| HOE-7 | Laut- und Schriftbild abgleichen | `text_select` (metinde 4 kelime) | 4 | Popüler bilim 80–120 kelime | – / 20 sn | M |

### Schreiben

| Kod | Görev tipi | Item tipi | Uzunluk | Girdi | Süre | Demo |
|---|---|---|---|---|---|---|
| SCH-1 | Argumentativen Text schreiben | `open_text` | ≥ 200 kelime | Konu (+ kısa ifadeler) | 30 dk | M |
| SCH-2 | Informationen aus Lesetext und Grafik zusammenfassen | `open_text` | 100–150 kelime | Metin 250–300 kelime + grafik | 30 dk | M |

### Sprechen (yarı doğrudan: önce hazırlık, sonra kayıt)

| Kod | Görev tipi | Konuşma süresi | Girdi | Puanlanır mı | Demo |
|---|---|---|---|---|---|
| SPR-1 | Rat geben | 0:45 | – | Hayır (ısınma) | M |
| SPR-2 | Optionen abwägen | 1:30 | – | Evet | M |
| SPR-3 | Text zusammenfassen | 2:00 | Metin 250–300 kelime, 4 dk görünür | Evet | M |
| SPR-4 | Informationen abgleichen, Stellung nehmen | 1:30 | Grafik + kısa yorum | Evet | – |
| SPR-5 | Thema präsentieren | 2:30 | Slayt/el notu | Evet | C |
| SPR-6 | Argumente wiedergeben, Stellung nehmen | 2:00 | Uzun seminer konuşması (ses) | Evet | – |
| SPR-7 | Maßnahmen kritisieren | 1:30 | Duyuru/program | Evet | – |

> **Hazırlık süreleri** resmi demo ses kayıtlarında söyleniyor, yazılı kaynaklarda yok. P05-T01'de demo ses kayıtlarından teyit edildi (15.12, kayra): SPR-1 30 sn, SPR-2 45 sn, SPR-3 metin 4 dk görünür (ayrı hazırlık yok), SPR-4 90 sn, SPR-5 120 sn, SPR-6 90 sn, SPR-7 90 sn. `timing.prep_seconds` bu değerlerle yazılır.

## 4b. Kâğıt tabanlı TestDaF görev tipleri (14)

Kaynak: [research/02-papierbasierter-testdaf-analizi.md](research/02-papierbasierter-testdaf-analizi.md). `exam_format: papier`. Bölüm süreleri, item ve dinleme sayıları P16-T01'de (2026-12-13) teyit edildi. Kalan ⚠️ işaretlerinin nedeni araştırma dokümanında yazıyor. Bölüm süreleri kodda: `PAPIER_SECTIONS` (`api/app/content/task_type_rules.py`). Kâğıt sürümde süre **bölüm başınadır** (görev başına değil); bkz. §8 `timing_scope`.

| Kod | Bölüm | Görev | Item tipi | Item | Not |
|---|---|---|---|---|---|
| LV-1 | Leseverstehen (60 dk) | Kısa metinleri eşleştirme | `match` | 10 | |
| LV-2 | Leseverstehen | Gazete metni, Multiple-Choice | `single_choice` (3 seçenek ⚠️ PDF'ten teyit bekliyor) | 10 | |
| LV-3 | Leseverstehen | Akademik metin, Ja / Nein / Text sagt dazu nichts | `single_choice` (3 sabit seçenek) | 10 | 50. dk'dan sonra 10 dk aktarma |
| HV-1 | Hörverstehen (~40 dk) | Diyalog, kısa cevap | `short_answer` | 8 | 1× dinleme |
| HV-2 | Hörverstehen | Röportaj, Richtig / Falsch | `single_choice` (2 seçenek) | 10 | 1× dinleme |
| HV-3 | Hörverstehen | Ders/röportaj, kısa cevap | `short_answer` | 7 | **2×** dinleme · sonunda 10 dk aktarma |
| SA-1 | Schriftlicher Ausdruck (60 dk) | Grafik betimleme + argümantasyon | `open_text` | – | Kelime sınırı yok, gerçek sınavda el yazısı |
| MA-1…7 | Mündlicher Ausdruck (~35 dk) | 7 konuşma görevi | `speech` | – | Hazırlık/konuşma süreleri ⚠️ (P16-T06'dan önce PDF'ten) |

## 5. Item tipleri

| Tip | Arayüz | Cevap biçimi | Puanlama |
|---|---|---|---|
| `single_choice` | Radyo düğmeleri | `"b"` | Doğruysa 1 |
| `gap_select` | Metin içinde açılır liste / seçenek kartları | `{gap_1: "c", ...}` | Doğru boşluk başına 1 |
| `order` | Sürükle-bırak (mobilde ok tuşları) | `["anrede","problem",...]` | Doğru konumlanan parça başına 1 (LES-2: 5 parça = 5 puan). Parça doğru yerdeyse **veya** bir komşusuyla doğru ikili oluşturuyorsa puan alır; arayüzde aynı parçalar yeşil görünür (puan = yeşil satır sayısı). Cevap tam bir permütasyon değilse 0 |
| `match` | Hedeflere seçenek atama (n'den m) | `{t1: "o5", ...}` | Doğru eşleşme başına 1; bir seçenek en fazla bir kez kullanılır |
| `category` | Her ifade için kategori seçimi (tablo) | `{s1: "k2", ...}` | Doğru ifade başına 1 |
| `text_select` | Metindeki cümle veya kelimeleri tıklayarak işaretleme | `["sent_4","sent_7"]` | Doğru işaret başına 1; fazla işaret yapılırsa ceza: puan = doğru − fazla (en az 0) |
| `short_answer` | Kısa metin kutusu | `"Mensa"` | Normalleştirme + kabul listesi + yazım toleransı (§5.1) |
| `open_text` | Editör, kelime sayacı | metin | `rubric_ai` (bkz. 04) |
| `speech` | Kayıt bileşeni | ses dosyası → transkript | `rubric_ai` + akıcılık metrikleri |

**Puan birimleri:** §4 tablolarındaki "item" sayısı aslında *puan birimi* (`max_score`) sayısıdır. Örneğin LES-1 tek bir `gap_select` item'ıdır ama 5 boşluğu vardır ve 5 puan eder. LES-2 tek bir `order` item'ıdır: 5 parça → 5 puan (gerçek sınav 4 geçişi puanlar; platformda öğrenciye daha anlaşılır olduğu için parça başına puan verilir, karar 2026-12-08). Doğrulayıcı bu birimleri sayar.

**Kimlikler cevabı ele vermemeli:** Seçenek, parça ve segment `id`'leri öğrencinin tarayıcısına gider. `order` parçalarına `p1, p2, p3` gibi sırayı ele veren adlar verilmez; anlamlı adlar kullanılır (`anrede`, `problem`, `bitte` …). API parçaları her görev için sabit ama karışık bir sırayla gönderir. Cevap anahtarı (`answer`, `accepted`, `keywords_*`), açıklama ve transkript hiçbir zaman görev yanıtında yer almaz; açıklama ve çözüm yalnızca alıştırma modunda, gönderimden sonra döner.

**Bozuk cevaplar:** Yanlış biçimde gelen bir cevap (ör. `match` için liste) hata vermez, boş cevap gibi 0 puan alır.

### 5.1 Kısa cevap puanlaması (HOE-1/2/5)

1. Normalleştirme: küçük harfe çevirme, baş/son boşluk ve noktalama temizliği, `ae/oe/ue/ss` ↔ `ä/ö/ü/ß` eşdeğerliği.
2. `accepted` listesiyle tam eşleşme veya `keywords` kuralı (ör. "Bibliothek" ve "Montag" birlikte geçmeli).
3. Yazım toleransı: 6 harften uzun kelimelerde Levenshtein ≤ 1.
4. Belirsiz kalanlar demoda yanlış sayılır ve "manuel kontrol" işaretlenir (`needs_review`): cevap bir kabul edilen cevaba çok yakınsa (Levenshtein ≤ 2) veya anahtar kelimelerden yalnızca bir kısmını içeriyorsa. P09'da LLM hakem eklenecek.
5. Kelime sınırı: doğru bilgi var ama `max_words` aşılmışsa puan verilir ve işaretlenir. Cevap `max_words`'ün iki katından uzunsa (muhtemelen metinden kopyalanmış) 0 puan + işaret.
6. Uygulama: `api/app/attempts/scoring/` (`text.py` normalleştirme ve tolerans, `__init__.py` item tipine göre puanlama).

```yaml
- id: i2
  type: short_answer
  prompt: "Öffnungszeiten am Wochenende"
  accepted: ["10 bis 16 Uhr", "10-16 Uhr", "von 10 bis 16 Uhr"]
  keywords_all: ["10", "16"]
  max_words: 5
```

## 6. Genel görev tipleri (A1–B1 ve alıştırmalar; P10)

Aynı item tipleri TestDaF dışı alıştırmalarda da kullanılır:

| Kod | Kullanım |
|---|---|
| GEN-MC | Dilbilgisi ve kelime için çoktan seçmeli |
| GEN-GAP | Boşluk doldurma (seçmeli veya yazmalı) |
| GEN-ORDER | Cümle veya kelime sıralama (fiil yeri alıştırması) |
| GEN-MATCH | Eşleştirme (kelime ↔ anlam, soru ↔ cevap) |
| GEN-READ | Kısa okuma + sorular (A1–B1) |
| GEN-LISTEN | Kısa dinleme + sorular (A1–B1) |
| GEN-DICTATION | Dikte: dinle ve yaz (`short_answer` çok satırlı) |
| GEN-WRITE | Serbest yazma (e-posta, mesaj; seviyeye göre rubrik) |
| GEN-SPEAK | Serbest konuşma (kendini tanıtma, tarif etme) |

## 7. Konu listesi (topics)

TestDaF konu alanlarına göre: `geistes_sozialwiss`, `naturwiss`, `technik`, `wirtschaft`, `medizin`, `umwelt`, `bildung`, `gesellschaft`, `digitalisierung`, `hochschule_alltag`, `forschung`, `kultur`. A1–B1 için: `alltag`, `familie`, `wohnen`, `essen`, `reisen`, `arbeit`, `freizeit`, `gesundheit`, `einkaufen`.

## 8. Sınav seti şeması (ExamSet)

```yaml
id: lesen-sim-01
kind: section_simulation      # section_simulation | full_exam | practice_set
section: lesen
title: "Lesen – Simulation 1"
tasks: [les1-0003, les2-0003, les3-0002, les4-0002, les5-0001, les6-0001, les7-0001]
exam_format: digital          # digital | papier
rules:
  enforce_timing: true
  timing_scope: task          # task (dijital: görev başına süre) | section (kâğıt: bölüm başına süre)
  section_seconds: null       # timing_scope: section ise bölüm süresi (ör. LV: 3000 = 50 dk)
  transfer_seconds: null      # kâğıt: cevap kâğıdına aktarma süresi (ör. 600)
  allow_back: false           # kâğıt modunda true (bölüm içinde serbest gezinme)
  auto_advance: true
  show_solutions: after_finish
score_estimate: linear_v1     # bkz. §9
```

## 9. Tahmini puan (0–20 ve TDN)

Resmi TestDaF puanı Rasch modeli ve test eşitlemesiyle hesaplanır, bunu birebir taklit edemeyiz. Platform **şeffaf bir tahmin** gösterir:

- **`linear_v1` (Lesen/Hören):** `skaliert = round(20 × doğru_oran)`. TDN bandı: 0–4 TDN 3 altı, 5–9 TDN 3, 10–15 TDN 4, 16–20 TDN 5.
- **Schreiben:** 2 görev × 0–5 (KI) = 0–10 → ×2 = 0–20.
- **Sprechen:** Puanlanan görevler (SPR-2…7) × 0–5. Toplam, çözülen görev sayısına oranlanarak 0–20'ye ölçeklenir. Demoda 2 puanlanan görev vardır.
- **`papier_linear_v1` (kâğıt LV/HV):** Kâğıt sürümde resmi sayısal puan yok, yalnızca TDN var ve eşikler her test setinde değişiyor. Platform doğru oranından bir TDN tahmini gösterir (başlangıç eşikleri: <%40 TDN 3 altı, %40–59 TDN 3, %60–79 TDN 4, ≥%80 TDN 5; P16'da gözden geçirilir).
- **Kâğıt SA/MA:** KI rubriği her ölçüt için TDN 3/4/5 tahmini verir, bölüm sonucu ölçütlerin ortancasıdır.
- Arayüzde her zaman şu not yer alır: "Schätzung – kein offizielles TestDaF-Ergebnis".
- P09'da ekipten ve pilot kullanıcılardan veri toplanırsa eşleme kalibre edilebilir.

## 10. Müfredat iskeleti A1–C1 (P10'da ayrıntılandırılacak)

```
Niveau (A1…C1)
  └─ Einheit (tema; ör. A1-E03 "Wohnen")
       └─ Lektion (30–45 dk)
            ├─ Grammatik: kısa açıklama + örnekler + 2–3 GEN alıştırması
            ├─ Wortschatz: tema destesi (P11 kartları)
            ├─ Fertigkeiten: GEN-READ / GEN-LISTEN / GEN-WRITE / GEN-SPEAK
            └─ Mini-Test (ünite sonunda)
```

| Seviye | Odak | Dilbilgisi ilerleyişi (özet) |
|---|---|---|
| A1 | Kendini tanıtma, gündelik hayat | Präsens, fiilin yeri, artikel, Nominativ/Akkusativ, olumsuzluk, Modalverben, trennbare Verben, Perfekt'e giriş |
| A2 | Gündelik konular, geçmişi anlatma | Dativ, iki yönlü edatlar, Perfekt/Präteritum (sein, haben, Modal), weil/dass/wenn yan cümleleri, Komparativ/Superlativ, refleksive fiiller |
| B1 | Görüş bildirme, deneyim anlatma | Passiv (Präsens/Präteritum), Relativsätze, Konjunktiv II, Plusquamperfekt, Genitiv, n-Deklination, zu + Infinitiv, Konnektoren (obwohl, trotzdem, deshalb) |
| B2 | Akademik giriş, tartışma | Passiv + Modal, Partizipialattribute, Nominalisierung, Konjunktiv I (dolaylı anlatım), zweiteilige Konnektoren, Futur II, Modalverben (öznel kullanım) |
| C1 | Akademik metin ve sunum | Nominalstil, genişletilmiş Partizipialattribute, Funktionsverbgefüge, karmaşık Konnektoren, Modalpartikeln, register farkları |

- **TestDaF-Training** (B2–C1) ayrı bir moduldür: her görev tipi için strateji kartı, alıştırma görevleri, Schreiben/Sprechen için Redemittel ve örnek cevaplar, sınav setleri.
- Seviye geçişi: ünite sonu mini-testleri + seviye sonu testi (≥ %70). Seviye tespit testi (P10) kullanıcıyı uygun seviyeden başlatır.
