# Kalibrasyon seti (P04-T02, 04 §3)

Her dosya, bir Schreiben görevine yazılmış **bir öğrenci metni** ve onun **beklenen puanıdır** (0–5, rubrik bantları). Görev değildir; içerik yükleyicisi bu klasörü atlar.

```yaml
id: kal-01
task_id: sch1-0002          # content/testdaf altındaki görev
expected_score: 5           # 0–5; bant: 0–1 / 2–3 / 4–5
written_level: C1           # metnin yazıldığı düzey
rationale: "…"              # neden bu puan (rubrik + sert kurallar)
text: |
  …
```

Çalıştırma: `python tools/eval_feedback.py [--models groq,groq_alt,cloudflare] [--repeats 3]` (ayrıntı: P04 devir notları).

Metinler özgündür (Claude taslağı, kasıtlı hata ve eksiklerle); beklenen puanlar rubriğe ve sert kurallara göre verildi. TestDaF deneyimli bir hoca puanlarsa `expected_score` güncellenir ve `rationale`'a eklenir.
