# 05 – İçerik Üretim Süreci

> Platformun değeri içeriğindedir. Ekipte C1 seviyesinde Almanca bilen yok, ama TestDaF'a birden çok kez girmiş ve formatı iyi bilen üyeler var. Süreç bu duruma göre tasarlandı: **yapay zekâ yazar, makine kontrol eder, insan formatı ve mantığı onaylar.**

## 1. Telif ve kaynak kuralları

- Resmi TestDaF materyalleri (demo görevleri, modelltestler, tutorial videoları), ders kitapları ve Goethe/telc materyalleri **kopyalanmaz, çevrilmez, yeniden yazılmaz**. Bunlar yalnızca format referansıdır: görev tipi, uzunluk, süre, item sayısı.
- Konu fikirleri serbesttir. Metinlerin kendisi özgün olmalıdır.
- Açık lisanslı kaynaklar kullanılabilir. Kaynak ve lisans `meta.source_refs` alanına yazılır:
  - Tatoeba cümleleri (CC BY 2.0 FR)
  - Wikipedia (CC BY-SA; yalnızca uyarlama, atıfla)
  - Açık veri setleri (grafikler için, ör. Destatis/Eurostat verileri, kaynak belirtilerek)
- Resmi materyallere platform içinden **link** verilebilir ("Offizielle Übungsmaterialien").

## 2. İş akışı (her görev için)

```
1. Brief          görev tipi, seviye, konu, varsa hedef dilbilgisi/kelime alanı  (tools/briefs/*.yaml)
2. KI-Entwurf     LLM görev tipi şablonuyla YAML taslağı üretir                  (tools/generate_task.py)
3. Auto-Check     validate_content (şema, uzunluk, item sayısı) + LanguageTool (metin hataları)
                  + ikinci bir modelle "çözüm testi": cevap anahtarı olmadan görevi çözdür;
                  modelin cevabı anahtarla tutmuyorsa → işaretle (belirsiz soru veya yanlış anahtar)
4. Format-Review  TestDaF deneyimli üye kontrol listesiyle inceler (aşağıda) ve düzeltir
5. Medya          Hören: Piper ile ses; SCH-2/LES-7: veriden grafik
6. Approve        review_status = approved; PR ile repoya girer
```

`review_status` değerleri: `draft` → `auto_checked` → `format_reviewed` → `approved`. Demoda en az `format_reviewed` içerik kullanılır.

**Araç (P03-T07):** adım 2–3 `python3 tools/generate_task.py generate tools/briefs/<dosya>.yaml` ile; elle düzeltilen görevler `python3 tools/generate_task.py check <dosya> --promote` ile yeniden denetlenir. İstemler `tools/prompts/` altında. Ayrıntı: [P03 devir notları](phases/P03-lesen-hoeren.md#devir-notları).

## 3. Format inceleme kontrol listesi

- [ ] Görev tipi gerçek sınavdaki gibi mi (talimat dili, item sayısı, seçenek sayısı, metin türü)?
- [ ] Metin uzunluğu aralıkta mı? Konu alan bilgisi gerektirmeden anlaşılıyor mu?
- [ ] Her sorunun **tek** savunulabilir doğru cevabı var mı? Çeldiriciler makul ama açıkça yanlış mı?
- [ ] Cevap metinde mi? Açıklama (explanation) cevabın yerini gösteriyor mu?
- [ ] **Hören:** `explanation` cevabın geçtiği yeri transkriptten **aynen** alıntılıyor mu („…“ içinde; kısaltma için „… …“)? Uygulama gönderimden sonra bu alıntıları transkriptte işaretler. Tek item'da birden çok ifade varsa (HOE-4) alıntının önüne ifade numarası yazılır: `1: „…“ 2: „…“`. HOE-7'de yazılı metin kayıtla kelime kelime aynıdır, yalnızca işaretlenecek kelimeler tek kelimeyle değiştirilir.
- [ ] Soru, metni okumadan genel bilgiyle çözülebiliyor mu? (Çözülebiliyorsa düzelt.)
- [ ] Hören: transkriptteki bilgi sırası soru sırasıyla uyumlu mu? Konuşmacılar ayırt edilebiliyor mu?
- [ ] Schreiben/Sprechen: görev noktaları net mi? Süreye uygun mu? Rubrikte bu göreve özgü beklentiler yazılı mı?
- [ ] LanguageTool uyarılarının hepsi giderildi veya bilinçli olarak bırakıldı mı?
- [ ] "Çözüm testi" uyumsuzluğu varsa çözüldü mü?

## 4. Ses üretimi (Hören)

- **Senaryo dosyası** (`content/media/_sources/<id>.yaml`): konuşmacılar, satırlar, duraklamalar. İki yazım var. Kısa yazım içerik ekibi rehberindeki diyalog biçimidir; `(K)` kadın, `(E)` erkek sesi alır, sesler `tools/voices.yaml`'daki rollere sırayla atanır:

```yaml
id: hoe6-0001
task: content/hoeren/hoe6-0001.yaml   # transkript bu görevin ses uyaranına yazılır
dialog: |
  Lena (K): Hallo Tom, hast du heute Abend Zeit?
  Tom (E): Leider nicht, ich muss für die Prüfung lernen.
```

  Ayrıntılı yazım (ses ve duraklama satır satır seçilir; ses = `voices.yaml`'daki rol veya Piper ses kimliği):

```yaml
voices: {mod: erkek_1, prof: de_DE-kerstin-medium}
names: {mod: Moderator, prof: Professorin}   # transkriptte görünen ad
lines:
  - {speaker: mod, text: "Herzlich willkommen zu unserer Vorlesungsreihe ...", pause_after_ms: 400}
  - {speaker: prof, text: "Vielen Dank. Heute geht es um ..."}
```

- Çalıştırma: `python tools/tts_generate.py content/media/_sources/<id>.yaml` (bağımlılıklar: `tools/requirements-tools.txt` + ffmpeg) veya Docker ile `docker compose --profile tools run --rm tools python tools/tts_generate.py content/media/_sources/<id>.yaml`. Sesler ilk çalıştırmada Hugging Face'ten (`rhasspy/piper-voices`) indirilir. Ses örnekleri: `--samples`.
- **Tekrarlanabilirlik:** Piper modelindeki gürültü üreteçlerine sabit tohum eklenir ve her satır ayrı oturumda sentezlenir; aynı senaryo **aynı ortamda** aynı mp3'ü verir. ffmpeg sürümü farklı bir makinede baytlar değişebilir (ses aynı duyulur). Bu yüzden repoya girecek sesler **Docker `tools` servisiyle** üretilir. Senaryo değişmediyse mp3 yeniden üretilmez (`content/media/audio/tts-manifest.json`); değişen satırlar yeniden sentezlenir.

- `tools/tts_generate.py` her satırı Piper ile sentezler, satırları birleştirip normalleştirir ve `content/media/audio/<id>.mp3` dosyasını üretir. Transkript görev dosyasına otomatik yazılır.
- Hız: Piper'ın `length_scale` ayarıyla doğal hıza yakın (sınavdaki konuşma hızına benzer) bir değer seçilir (varsayılan `tools/voices.yaml` › `ayarlar.length_scale`; senaryoda `length_scale:` ile değiştirilebilir, ör. A1–A2 için daha yavaş).
- Kalite sınırı: TTS sesi doğal konuşmadan daha düzdür. İleride ekip üyelerinin kendi kayıtları veya daha doğal açık TTS modelleri değerlendirilebilir (P09).
- Video görevleri (HOE-4, HOE-5; P09): kişi görselleri veya slaytlar ile ses, ffmpeg ile MP4'e birleştirilir.

## 5. Grafik üretimi (SCH-2, LES-7, SPR-4)

- Veri `content/media/_sources/<id>.csv` dosyasında (Excel'den ";" ile kaydedilebilir, "12,5" ve "1.234" gibi Almanca sayılar olur), grafiğin tanımı `content/media/_sources/<id>.chart.yaml` dosyasındadır: tür (`bar`, `line`, `pie`), başlık, kategori sütunu (`x`), değer sütunları (`series`), eksen adı, birim ve kaynak satırı. Örnek: `ex-les7.chart.yaml`, `ex-sch2.chart.yaml`.
- `tools/chart_generate.py` matplotlib ile sınav tarzında sade bir PNG üretir (`content/media/charts/<id>.png`): Almanca etiketler, ondalık virgül, "12 %" biçimi, kaynak satırı altta. Komut: `docker compose --profile tools run --rm tools python tools/chart_generate.py content/media/_sources/<id>.chart.yaml`.
- Araç görevdeki grafik uyaranına `src`, `data` (satır listesi) ve yoksa `alt` (ekran okuyucu metni) yazar. LLM, SCH-2 değerlendirmesinde görsel yerine `data`yı kullanır. Uygulamada grafiğin altında "Daten als Tabelle anzeigen" ile aynı veri tablo olarak açılır.
- Veriler kurgusaldır ve kaynak satırında "(fiktive Daten)" yazar; gerçek bir istatistikten alınırsa kaynağı tam yazılır ve kopyalama kuralı (§1) geçerlidir.

## 6. Strateji kartları

Her görev tipi için bir `content/strategies/<KOD>.yaml` dosyası bulunur. İçeriği:
- Görevin amacı
- Adım adım çözüm stratejisi
- Sık yapılan hatalar
- Süre yönetimi
- Schreiben/Sprechen için Redemittel listesi

Bu kartlar, ekibin TestDaF deneyiminin platforma aktarıldığı yerdir. Sade Almanca yazılır.

## 7. Demo için içerik hedefi (P03–P05)

> **Karar (2026-12-08, kullanıcı):** Demoda **çok sayıda görev tipi** gösterilir, ama her tipten yalnızca **3–4 görev**, **farklı seviyelerde**. Amaç derinlik değil çeşitlilik: her tip katalogda birkaç seviyeyle görünsün ve uçtan uca çözülebilsin.

| Bölüm | Görev tipi | Adet | Seviyeler |
|---|---|---|---|
| Lesen | LES-1…LES-7 | 3–4'er | B1 · B2 · C1 (TestDaF tipleri doğası gereği B2–C1; B1 sürümü daha kısa metin ve daha basit dil) |
| Hören | HOE-1, HOE-4, HOE-6, HOE-7 | 3–4'er | B1 · B2 · C1 |
| Schreiben | SCH-1, SCH-2 | 3–4'er | B1 · B2 · C1 |
| Sprechen | SPR-1, SPR-2, SPR-3 | 3–4'er | B1 · B2 · C1 |
| Alıştırma (Wortschatz, Grammatik, A1–B1) | GEN-MC, GEN-GAP, GEN-ORDER, GEN-MATCH, GEN-READ | 3–4'er | A1 · A2 · B1 |
| Strateji kartları | Demodaki tüm görev tipleri | 1'er | – |
| Kalibrasyon metinleri | SCH-1/SCH-2 | 12 | – |

**Toplam:** ~65–85 görev. Simülasyon görevleri bu sayıya dahildir: 1 tam Lesen simülasyonu (LES-1…7'den birer B2/C1 görev).

- Her tipte en az bir görev **B2 veya C1** olmalı (gerçek sınav seviyesi).
- Aynı tipteki görevler farklı konulardan seçilir (§7 konu listesi, 02).
- Görevlerin hepsi demoda en az `format_reviewed` olmalı. İnceleme yükü arttığı için içerik üretimi 09.12'de başlar ve her gün gözden geçirilir. Gecikme olursa önce tip başına 2 göreve inilir (bkz. 06 §6 kesme listesi); tip sayısı korunur.
