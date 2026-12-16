# P11 – Kelime Kartları (Quizlet Benzeri)

**Durum:** Demodan sonra · **Ön koşul:** P02 (öğretmen paylaşımı için P08)

## Amaç

Kelime öğrenimini aralıklı tekrar (SRS) ve oyun modlarıyla desteklemek. Desteler öğrenme yolundan (P10), TestDaF görevlerinden ve öğretmenlerden gelebilir.

## Kapsam

F-60…F-63.

## Görevler

- [x] **P11-T01 – Veri modeli.** *(Demo vitrini, 13.12, mert: sistem desteleri; öğretmen/öğrenci desteleri T06'da.)* `decks` (sahip: sistem/öğretmen/öğrenci, görünürlük), `cards` (kelime, artikel, çoğul, tür, anlam açıklaması [Almanca tanım veya görsel], örnek cümle, ses, seviye, etiketler), `card_reviews` (kullanıcı, kart, SRS durumu). Kart içeriği YAML'dan yüklenebilir (`content/decks/`). **Kabul:** Migrasyon ve seed çalışıyor.
- [~] **P11-T02 – SRS algoritması.** *(Vitrin bitti: basit Leitner kutuları, "Gewusst / Nochmal". FSRS ve 4 düğmeli değerlendirme sprint dışı.)* FSRS (veya basit başlangıç için SM-2). Değerlendirme: "Nochmal / Schwer / Gut / Leicht". Günlük tekrar kuyruğu. **Kabul:** Algoritma birim testli. Panelde "Heute fällig: 23 Karten".
- [~] **P11-T03 – Çalışma modları.** *(Vitrin bitti: "Lernen" kart çevirme. Schreiben/Zuordnen/Test sprint dışı.)*
  - **Lernen:** kartı çevirme.
  - **Schreiben:** anlamı görüp kelimeyi artikeliyle yazma; artikel hatası ayrı gösterilir.
  - **Zuordnen:** süreli eşleştirme oyunu.
  - **Test:** karışık soru tipleri, item motorunu kullanır.

  **Kabul:** Dört mod mobilde ve masaüstünde çalışıyor.
- [ ] **P11-T04 – Ses ve örnek cümleler.** Piper ile kelime ve cümle sesleri (çevrimdışı toplu üretim). Örnek cümleler Tatoeba'dan (CC BY, atıfla), yoksa LLM + LanguageTool ile üretilir. **Kabul:** Hazır destelerdeki kartların hepsinde ses var.
- [ ] **P11-T05 – Otomatik desteler (F-63).** Bir görevin metnindeki önemli kelimelerden (seviyenin üstündeki kelimeler, frekans listesine göre) "Wortschatz aus dieser Aufgabe" destesi önerilir. **Kabul:** Görev sonuç ekranında "Wörter lernen" düğmesi.
- [ ] **P11-T06 – Kendi destesini oluşturma ve paylaşma.** Öğrenci ve öğretmen deste oluşturur, CSV içe aktarır. Öğretmen desteyi sınıfıyla paylaşır veya ödev olarak atar. **Kabul:** Paylaşılan deste sınıftaki öğrencilerde görünüyor.
- [ ] **P11-T07 – Hazır desteler.** A1–B2 tema desteleri (P10 üniteleriyle eşleşik) ve "TestDaF-Wortschatz" (akademik kelimeler, Redemittel). **Kabul:** En az 1.500 kart, `approved`.
- [ ] **P11-T08 – Kitaptan kelime listesi (`uni-sicher.pdf`).** Kaynak: `docs/resources/uni-sicher.pdf` (Wortschatzübungen für Fortgeschrittene, 284 sayfa, taranmış, metin katmanı yok). Dosya repoya **commit edilmez** (`.gitignore`), her geliştiricide yerelde durur.
  - **OCR:** Açık kaynak Tesseract (`deu` dil paketi) veya OCRmyPDF ile sayfalar metne çevrilir. Çıktı yalnızca yerelde, ara dosya olarak tutulur.
  - **Çıkarım:** Yalnızca **kelimeler** alınır: lemma, artikel, çoğul, tür ve kitaptaki konu başlığı (ör. "1.2 Studium", "3.3 Geld"). Konu başlıkları `topics` etiketine eşlenir. Alıştırma cümleleri, Infobox metinleri, Redemittel kutuları ve cevap anahtarındaki cümleler **alınmaz**.
  - **Temizlik:** OCR hataları ayıklanır; tekrar eden kelimeler birleştirilir; kelime, frekans listesi ve LanguageTool/Wiktionary-tabanlı bir sözlükle doğrulanır; seviye (B2/C1) frekansa göre önerilir.
  - **Kart içeriği özgün:** Anlam açıklaması ve örnek cümle bizden (P11-T04: Tatoeba veya LLM + LanguageTool), kitaptan kopyalanmaz.
  - **Kaynakça:** Yalnızca kelimeler alındığı için uygulamada kaynakça gösterilmez (karar: eren, 11.12). Kaynak yalnızca iç kayıt olarak deste YAML'ının `meta` alanında durur.
  - **Çıktı:** `content/decks/testdaf-wortschatz-*.yaml` (konu başına bir deste), `review_status: auto_checked`; içerik ekibi kontrol edince `approved`.
  - **Kabul:** Konu başına deste, toplam kelime sayısı raporlanır; rastgele 50 kartlık örneklemde OCR hatası < %2; desteler P11-T07'deki "TestDaF-Wortschatz" destesine katılır.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-13 · mert (Claude) · P11 vitrini + P20 vitrini + P24-T02 (dal `mert`)

**Ne yapıldı**
- **Veri modeli (T01):** `api/app/cards/` (models, schema, seed, router, srs, demo_data). Migrasyon `0010_a5_cards.py` (`down_revision = "0009_user_goals"`): `decks`, `cards`, `card_reviews` (kullanıcı × kart, Leitner kutusu), `card_review_log` (her tekrar bir satır → "heute wiederholt" ve seri). Desteler `content/decks/*.yaml`'dan `python -m app.cards.seed` ile yüklenir (`--check` yalnızca doğrular). `docker-compose.yml` api komutuna bu seed eklendi (tek satır).
- **Aktarım:** Mert'in 6 destesi (`content-inbox/mert/… Kelime kartları …md`) → `content/decks/` (150 kart, hepsi şemadan geçti; isimlerde artikel zorunlu). Çevirici: `python api/app/cards/import_inbox.py content-inbox/mert content/decks`. Düzeltme Markdown'da yapılıp çevirici tekrar çalıştırılır. Türkçe "Püf noktası" notları bölüm ipucu (`tip_tr`), Türkçe karşılık kartın arka yüzünde küçük gösterilir. `review_status: format_reviewed` (taslak değil, varsayılan seed'de görünür).
- **Tekrar (T02 vitrini):** Leitner: Gewusst → bir üst kutu (1/3/7/14/30 gün), Nochmal → kutu 0, hemen tekrar sırada; oturumda 3 kart sonra yeniden gelir. 3. kutu ve üstü "gelernt".
- **API:** `GET /api/cards/decks`, `GET /api/cards/decks/{id}`, `GET /api/cards/decks/{id}/session?limit=20`, `POST /api/cards/{card_id}/review` (`gewusst|nochmal`), `GET /api/cards/summary` (fällig, neu, heute, Serie, önerilen deste).
- **Web:** `/karteikarten` (deste listesi), `/karteikarten/<deste>` (kelime listesi + Türkçe ipuçları), `/wiederholen` (Gewusst/Nochmal, klavye 1/2/Leertaste), `/lernen` (T03: çevir, ileri/geri, karıştır). Menüye "Karteikarten" (tek satır). Metinler `de.json` › `karteikarten`.
- **Demo verisi (P24-T02):** `app/cards/demo_data.py` › `seed_demo(db, users)`: desteleri yükler; Deniz'e 13 güne yayılmış tekrar geçmişi (75 kart, 5 günlük seri, bugün ~29 fällig). Lena boş. Sabit tohum. `app.demo.reset` (yigithan'ın P24-T03'ü) bunu kendisi bulur.
- `api/tests/test_demo_reset.py`: sürüm kontrolü `0009` yerine Alembic head (yigithan'ın dalındaki değişikliğin aynısı, birleşirken çakışmaz).

**Test kaydı**
- *Claude, otomatik:* `api/tests/test_cards.py` (14 test) + bütün API testleri, ruff; web lint, tsc, `npm test` (session-core, heute-core), `npm run build`. Yerel Postgres'te reset + seed_demo + Playwright: Deniz ve Lena ile panel, deste listesi, tekrar (Gewusst/Nochmal sayaçları), Lernen (375 px). Konsol temiz.
- *Hiç test edilmedi → Eren:* Docker'da `docker compose up` (yeni seed satırı), 0010 zincirinin diğer akışlarla sıraya konması.

**Son kontrol (16.12, main `a111212` üzerinde, Mert + Claude):** PR #23 main'de. Docker'da `docker compose up -d --build db api web` temiz açıldı (migrasyonlar, 6 deste / 150 kart seed). Bütün API testleri ve web `npm test` (105/105) yeşil; Kartlar ve Heute klasörlerinde eslint ve `tsc` temiz. Tarayıcıda yeni hesapla: deste listesi (neu/fällig sayıları), Wiederholen (Umdrehen, Gewusst, Nochmal; Nochmal kartı sıraya geri dönüyor, klavye 1/2/Boşluk), Lernen (çevirme, ←/→), 375 px'de taşma yok. Hata bulunmadı.
- Not: klavyede "1/2" kart çevrilmeden basılırsa yok sayılıyor (bilinçli; önce Boşluk ile çevrilmeli).

**Sonraki pencerede:** A5 vitrini bitti, açık iş yok. Kalan P11 işleri (FSRS, diğer modlar, ses) sprint dışı (P23 §6).
