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

## 3. Format inceleme kontrol listesi

- [ ] Görev tipi gerçek sınavdaki gibi mi (talimat dili, item sayısı, seçenek sayısı, metin türü)?
- [ ] Metin uzunluğu aralıkta mı? Konu alan bilgisi gerektirmeden anlaşılıyor mu?
- [ ] Her sorunun **tek** savunulabilir doğru cevabı var mı? Çeldiriciler makul ama açıkça yanlış mı?
- [ ] Cevap metinde mi? Açıklama (explanation) cevabın yerini gösteriyor mu?
- [ ] Soru, metni okumadan genel bilgiyle çözülebiliyor mu? (Çözülebiliyorsa düzelt.)
- [ ] Hören: transkriptteki bilgi sırası soru sırasıyla uyumlu mu? Konuşmacılar ayırt edilebiliyor mu?
- [ ] Schreiben/Sprechen: görev noktaları net mi? Süreye uygun mu? Rubrikte bu göreve özgü beklentiler yazılı mı?
- [ ] LanguageTool uyarılarının hepsi giderildi veya bilinçli olarak bırakıldı mı?
- [ ] "Çözüm testi" uyumsuzluğu varsa çözüldü mü?

## 4. Ses üretimi (Hören)

- **Senaryo dosyası** (`content/media/_sources/hoe6-0001.yaml`): konuşmacılar (ses kimliği, rol), satırlar, duraklamalar.

```yaml
voices: {mod: de_DE-thorsten-medium, prof: de_DE-kerstin-low}   # P03-T05'te seçilecek
lines:
  - {speaker: mod, text: "Herzlich willkommen zu unserer Vorlesungsreihe ...", pause_after_ms: 400}
  - {speaker: prof, text: "Vielen Dank. Heute geht es um ..."}
```

- `tools/tts_generate.py` her satırı Piper ile sentezler, satırları birleştirip normalleştirir ve `content/media/audio/<id>.mp3` dosyasını üretir. Transkript görev dosyasına otomatik yazılır.
- Hız: Piper'ın `length_scale` ayarıyla doğal hıza yakın (sınavdaki konuşma hızına benzer) bir değer seçilir.
- Kalite sınırı: TTS sesi doğal konuşmadan daha düzdür. İleride ekip üyelerinin kendi kayıtları veya daha doğal açık TTS modelleri değerlendirilebilir (P09).
- Video görevleri (HOE-4, HOE-5; P09): kişi görselleri veya slaytlar ile ses, ffmpeg ile MP4'e birleştirilir.

## 5. Grafik üretimi (SCH-2, LES-7, SPR-4)

- Veri `content/media/_sources/<id>.csv` dosyasında tutulur. `tools/chart_generate.py` matplotlib ile sınav tarzında sade bir grafik üretir (başlık, eksen etiketleri, kaynak satırı Almanca).
- Grafik verisi görev dosyasına da yazılır (`stimulus.data`). LLM, SCH-2 değerlendirmesinde görsel yerine bu veriyi kullanır.

## 6. Strateji kartları

Her görev tipi için bir `content/strategies/<KOD>.yaml` dosyası bulunur. İçeriği:
- Görevin amacı
- Adım adım çözüm stratejisi
- Sık yapılan hatalar
- Süre yönetimi
- Schreiben/Sprechen için Redemittel listesi

Bu kartlar, ekibin TestDaF deneyiminin platforma aktarıldığı yerdir. Sade Almanca yazılır.

## 7. Demo için içerik hedefi (P03–P05)

| Bölüm | Görev tipi | Adet |
|---|---|---|
| Lesen | LES-1…LES-4 (M) | 2'şer (1 alıştırma + 1 simülasyon) |
| Lesen | LES-5…LES-7 (S) | 1'er (simülasyonda) |
| Hören | HOE-1, HOE-6, HOE-7 (M) | 2'şer |
| Hören | HOE-4 (S) | 1 |
| Schreiben | SCH-1, SCH-2 | 2'şer |
| Sprechen | SPR-1, SPR-2, SPR-3 | 2'şer |
| Strateji kartları | Demodaki tüm görev tipleri | 1'er |
| Kalibrasyon metinleri | SCH-1/SCH-2 | 12 |

**Toplam:** ~30 görev ve 1 tam Lesen simülasyonu (7 görev).
