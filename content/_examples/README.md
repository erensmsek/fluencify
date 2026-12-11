# Örnek görevler (yalnızca geliştirme)

Her item tipi için bir örnek görev. Yeni içerik yazarken şablon olarak kullanın.
Bu dosyalar yalnızca `CONTENT_INCLUDE_EXAMPLES=true` iken veritabanına yüklenir; demo/üretim içeriği değildir.

| Dosya | Item tipi |
|---|---|
| ex-single-choice.yaml | `single_choice` |
| ex-gap-select.yaml | `gap_select` |
| ex-order.yaml | `order` |
| ex-match.yaml | `match` |
| ex-category.yaml | `category` |
| ex-text-select.yaml | `text_select` |
| ex-short-answer.yaml | `short_answer` |
| ex-open-text.yaml | `open_text` (puanlama P04'te) |
| ex-speech.yaml | `speech` (puanlama P05'te) |
| ex-audio.yaml | `single_choice` + ses uyaranı (`AudioPlayer`, P03-T03). Ses: `content/media/audio/ex-audio.mp3` (senaryo: `content/media/_sources/ex-audio.yaml`, P03-T05); sınav modu: `/aufgabe/ex-audio?modus=pruefung` |
| ex-les1.yaml … ex-les4.yaml | TestDaF LES-1…4 (`gap_select`, `order`, `single_choice`, `match`): görev tipine özgü düzenler (P03-T01, `web/src/components/tasks/registry.ts`). LES-4'te `targets[].text` metinde aynen geçmeli (işaretli bölüm) |
| ex-les5.yaml … ex-les7.yaml | TestDaF LES-5…7 (`category`, `match`, `text_select` + grafik verisi): P03-T02 düzenleri. LES-7'nin grafiği şimdilik `data` tablosu olarak gösterilir (gerçek grafik: P03-T06) |
| ex-hoe1.yaml, ex-hoe4.yaml, ex-hoe6.yaml, ex-hoe7.yaml | TestDaF HOE-1 (Übersicht, `short_answer`), HOE-4 (kişiler, `category`), HOE-6 (MC), HOE-7 (`text_select`, kelime başına segment): P03-T04 düzenleri. Sesler `content/media/_sources/ex-hoe*.yaml` senaryolarından Piper ile üretildi |
| ex-sch2.yaml | TestDaF SCH-2 (metin + çizgi grafik, `open_text`, `rubric_ai`). Grafik `tools/chart_generate.py` ile `_sources/ex-sch2.chart.yaml` + `.csv`'den; LES-7 grafiği de aynı yolla (`ex-les7.chart.yaml`) |
| ex-spr2.yaml | TestDaF SPR-2 (Optionen abwägen, B2): durum + `speech`, `rubric_id: SPR-2` |
| ex-spr3.yaml | TestDaF SPR-3 (Text zusammenfassen, B2): 267 kelimelik metin, `stimulus_visible_seconds: 240`, `rubric_id: SPR-3` |
| ex-spr1.yaml | TestDaF SPR-1 (Rat geben, B1, puansız): muhatap sesi (`audio`, Piper) + `speech`, `rubric_id: SPR-1` |
