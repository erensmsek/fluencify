# P12 – Canlı Quiz (Kahoot Benzeri) ve Oyunlaştırma

**Durum:** Vitrin sürümü yapılıyor (T01–T04, A4, 13.12–) · önceki plan: demodan sonra · **Ön koşul:** P02, P08 (sınıflar)

## Amaç

Sınıf içinde etkileşimi artırmak ve öğrencinin düzenli çalışma motivasyonunu güçlendirmek. Canlı quiz soruları mevcut soru bankasından gelir. Yeni içerik formatı gerekmez.

## Kapsam

F-80, F-81, F-82.

## Görevler

- [x] **P12-T01 – Quiz tanımı.** Öğretmen soru bankasından (seçmeli item tipleri: `single_choice`, `gap_select`, `category`) veya kart destesinden quiz oluşturur: soru listesi, soru başına süre (10–60 sn), puanlama (doğruluk + hız). **Kabul:** Quiz kaydediliyor ve önizleniyor.
- [x] **P12-T02 – Canlı oturum altyapısı.** FastAPI WebSocket. Oturum durumları: `lobby → question → reveal → leaderboard → … → podium`. 6 haneli PIN. Durum sunucuda tutulur (tek süreçte bellek içinde; ölçek gerekirse Redis pub/sub). Bağlantı koparsa yeniden katılım. **Kabul:** 30 sanal istemciyle yük testi; gecikme < 300 ms.
- [ ] **P12-T03 – Öğretmen ekranı (tahta).** Büyük yazılı soru ve medya, geri sayım, cevap dağılımı grafiği, sıralama, sonraki soruya geçiş. Sunum modu düzeni (P13 ile ortak). **Kabul:** Projeksiyonda (1920×1080) okunaklı.
- [ ] **P12-T04 – Öğrenci ekranı (telefon).** PIN + takma ad ile katılım (sınıf üyesiyse hesapla). Büyük cevap düğmeleri, anlık geri bildirim, kendi sırası. **Kabul:** 360 px telefonda rahat kullanım.
- [ ] **P12-T05 – Quiz raporu.** Oturum sonunda öğretmene item bazında doğru oranı ve en zor sorular. Sonuçlar isteğe bağlı olarak sınıf sonuçlarına eklenir. **Kabul:** Rapor ekranı ve CSV dışa aktarma.
- [ ] **P12-T06 – Tek kişilik quiz (F-81).** Öğrenci istediği konu veya görev tipinden 10 soruluk süreli quiz çözer. Kendi rekorunu kırmaya çalışır. **Kabul:** Panelden başlatılabiliyor.
- [ ] **P12-T07 – XP, seri ve rozetler (F-82).** `xp_events` (alıştırma, simülasyon, kart tekrarı), günlük seri (streak), rozetler (ör. "Erste Simulation", "7 Tage in Folge", "TDN 4 im Lesen"). Paneldeki gösterim sade tutulur, dikkat dağıtmaz. **Kabul:** Kurallar yapılandırma dosyasında ve birim testli.

## Devir notları

<!-- En yeni en üstte -->

### 2026-12-13 · yigithan · P12-T02 bitti (canlı oturum sunucusu)

- **Dosyalar:** `api/app/quiz/live.py` (oturum durumu, puan, zamanlayıcı, PIN kaydı), `api/app/quiz/live_router.py` (uç noktalar), `api/app/main.py`'de 2 router satırı.
- **Uç noktalar:** `POST /api/lehrkraft/quiz/{id}/live` → `{pin, title, state, players}` (yalnızca quiz'in öğretmeni). `GET /api/quiz/live/{pin}` → PIN geçerli mi (herkese açık, yoksa 404 `QUIZ_PIN_INVALID`). `WS /api/quiz/live/{pin}/host` (oturum çereziyle; giriş yok 4401, başka kullanıcı 4403, PIN yok 4404). `WS /api/quiz/live/{pin}/play` (hesapsız, takma adla).
- **Protokol (T03/T04 bunu kullanır):**
  - Tahta → sunucu: `{"type": "start" | "next" | "end"}`. `next` her basışta bir adım: `lobby → question → reveal → leaderboard → (sonraki question) … → podium`.
  - Telefon → sunucu: önce `{"type": "join", "nickname", "token"?}`, sonra `{"type": "answer", "option_id"}`.
  - Sunucu → herkes: her değişiklikte `{"type": "state", …}` (tahta: oyuncular, soru, cevaplayan sayısı, reveal'da dağılım, sıralama ilk 5, podyum ilk 3; telefon: kendi puanı, sırası, cevapladı mı, reveal'da doğru/yanlış ve puan). Soru sırasında telefona doğru cevap **gönderilmez**. Ayrıca `joined` (token), `error` (`NICK_TAKEN`, `NICK_REQUIRED`, `SESSION_FULL`, `QUIZ_OVER`, `NOT_OPEN`, `ALREADY_ANSWERED`, `BAD_OPTION`, `NO_PLAYERS`, `ALREADY_STARTED`), `ended` (öğretmen bitirdi).
- **Kurallar:** süre dolunca veya herkes cevaplayınca otomatik `reveal`. Puan: doğru cevap 500 + kalan süre oranı × 500. En çok 60 oyuncu. Telefon `token` saklar; bağlantı koparsa aynı token'la yeniden katılınca puan ve cevap korunur. Oturum bellekte tutulur (tek API süreci; 3 saat sonra silinir). Podyuma gelince sonuç `quiz_runs` tablosuna yazılır (sıralama + soru başına doğru oranı).
- **Sınır (bilinçli):** API birden fazla süreçle (`--workers` > 1) çalışırsa oturumlar paylaşılmaz. Demo tek süreç, sorun yok. Ölçek gerekirse Redis pub/sub (faz planında yazıyor).
- **Test kaydı:**
  - *Claude, otomatik:* `api/tests/test_quiz_live.py` (11). Gerçek uvicorn sunucusu + gerçek WebSocket istemcileriyle: tam oyun (2 oyuncu, puan sırası, `quiz_runs` kaydı), takma ad çakışması ve token'la yeniden katılım, yetki (anonim 4401, öğrenci/başka öğretmen 4403), geçersiz PIN 4404, oyuncusuz başlatma hatası, süre dolunca otomatik reveal, öğretmen bitirince `ended`. **Yük testi:** 30 sanal istemci, p95 gecikme başlatma ≈ 12 ms, reveal ≈ 150 ms (< 300 ms, kabul ✓; bulut çalışma alanı, 2 çekirdek). Tüm API testleri + ruff geçti.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* Docker'da (Next yönlendirmesi + gerçek telefonlar aynı Wi‑Fi'da) bağlantı; Docker'daki API'nin tek süreçle çalıştığı (`--workers` yok) kontrolü.

### 2026-12-13 · yigithan · P12-T01 bitti (quiz tanımı, vitrin)

- **Soru kaynağı (yeni içerik formatı yok):** `single_choice` item'ları ve `gap_select` item'larının her boşluğu (boşluğun geçtiği cümle, boşluk `____`, diğer boşluklar doğru cevaplarla dolu). `category` ve kart destesi bu vitrinde yok. Anahtar `task_id:item_id[:gap_id]` (`api/app/quiz/questions.py`). Not: mevcut bankada tek başına anlamlı soru az (LES-3 soruları metne bağlı); P21'de gelecek dilbilgisi/kelime içeriği aday listesini zenginleştirir.
- **Veri:** `quizzes` (öğretmen, başlık, soru süresi 10–60 sn, `questions` JSONB: oluşturma anındaki soru kopyaları — içerik değişse de quiz aynı kalır) ve `quiz_runs` (biten canlı oturumun sıralaması + soru istatistikleri; T02'de yazılır, P24 demo verisi için). Migrasyon `0010_a4_quiz.py` (`down_revision = "0010_a4_assignments"`).
- **API:** `GET /api/lehrkraft/quiz/fragen?skill=&level=` (adaylar), `GET/POST /api/lehrkraft/quiz`, `GET/DELETE /api/lehrkraft/quiz/{id}` (önizleme doğru cevaplarla; başka öğretmen 403). 1–20 soru (arayüz 5–10 önerir), yinelenen soru 422, bilinmeyen anahtar 422 `QUESTION_NOT_FOUND`.
- **Web:** `/lehrkraft` sayfasında "Live-Quiz" kartı → `/lehrkraft/quiz` (liste + "Neues Quiz": başlık, süre, fertigkeit filtresi, görev başına gruplu soru seçimi) → `/lehrkraft/quiz/[id]` önizleme (doğru cevap yeşil, silme). Metinler `de.json` › `quiz` (+ `lehrkraft.quizKarte`).
- **Puanlama (T02'de uygulanacak):** doğruluk + hız; doğru cevap 500 + kalan sürenin oranı × 500 (en çok 1000).
- **Test kaydı:**
  - *Claude, otomatik:* `api/tests/test_quiz.py` (10: adaylar seçmeli + boşluk, boşluk cümlesi, oluştur/önizle/listele/sil, geçersiz girdiler, erişim) + ruff; web lint/tsc. Playwright 1280 px: `/lehrkraft` → Live-Quiz → 5 soru seç → Quiz anlegen → önizlemede 5 soru; konsol temiz → geçti.
  - *Yiğithan, gözle:* yok.
  - *Hiç test edilmedi → Eren:* Docker'da `0010_a4_quiz` migrasyonu; telefonda quiz oluşturma formu (öğretmen için masaüstü düşünüldü).
- **WebSocket notu (T02 için doğrulandı):** `ws://localhost:3000/api/...` Next.js yönlendirmesi üzerinden FastAPI'ye ulaşıyor ve oturum çerezi iletiliyor (Next dev, 13.12). Ek port/ayar gerekmez.

