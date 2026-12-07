# P12 – Canlı Quiz (Kahoot Benzeri) ve Oyunlaştırma

**Durum:** Demodan sonra · **Ön koşul:** P02, P08 (sınıflar)

## Amaç

Sınıf içinde etkileşimi artırmak ve öğrencinin düzenli çalışma motivasyonunu güçlendirmek. Canlı quiz soruları mevcut soru bankasından gelir. Yeni içerik formatı gerekmez.

## Kapsam

F-80, F-81, F-82.

## Görevler

- [ ] **P12-T01 – Quiz tanımı.** Öğretmen soru bankasından (seçmeli item tipleri: `single_choice`, `gap_select`, `category`) veya kart destesinden quiz oluşturur: soru listesi, soru başına süre (10–60 sn), puanlama (doğruluk + hız). **Kabul:** Quiz kaydediliyor ve önizleniyor.
- [ ] **P12-T02 – Canlı oturum altyapısı.** FastAPI WebSocket. Oturum durumları: `lobby → question → reveal → leaderboard → … → podium`. 6 haneli PIN. Durum sunucuda tutulur (tek süreçte bellek içinde; ölçek gerekirse Redis pub/sub). Bağlantı koparsa yeniden katılım. **Kabul:** 30 sanal istemciyle yük testi; gecikme < 300 ms.
- [ ] **P12-T03 – Öğretmen ekranı (tahta).** Büyük yazılı soru ve medya, geri sayım, cevap dağılımı grafiği, sıralama, sonraki soruya geçiş. Sunum modu düzeni (P13 ile ortak). **Kabul:** Projeksiyonda (1920×1080) okunaklı.
- [ ] **P12-T04 – Öğrenci ekranı (telefon).** PIN + takma ad ile katılım (sınıf üyesiyse hesapla). Büyük cevap düğmeleri, anlık geri bildirim, kendi sırası. **Kabul:** 360 px telefonda rahat kullanım.
- [ ] **P12-T05 – Quiz raporu.** Oturum sonunda öğretmene item bazında doğru oranı ve en zor sorular. Sonuçlar isteğe bağlı olarak sınıf sonuçlarına eklenir. **Kabul:** Rapor ekranı ve CSV dışa aktarma.
- [ ] **P12-T06 – Tek kişilik quiz (F-81).** Öğrenci istediği konu veya görev tipinden 10 soruluk süreli quiz çözer. Kendi rekorunu kırmaya çalışır. **Kabul:** Panelden başlatılabiliyor.
- [ ] **P12-T07 – XP, seri ve rozetler (F-82).** `xp_events` (alıştırma, simülasyon, kart tekrarı), günlük seri (streak), rozetler (ör. "Erste Simulation", "7 Tage in Folge", "TDN 4 im Lesen"). Paneldeki gösterim sade tutulur, dikkat dağıtmaz. **Kabul:** Kurallar yapılandırma dosyasında ve birim testli.

## Devir notları

<!-- En yeni en üstte -->
