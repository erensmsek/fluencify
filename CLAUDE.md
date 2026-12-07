# Fluencify – Çalışma Talimatı

Fluencify, **TestDaF** sınavına (hem **dijital** hem **kâğıt tabanlı** sürüm) A1'den C1'e kadar hazırlanan öğrenciler için bir web platformudur. Arayüz dili **Almanca**, proje dokümanları **Türkçe**dir.

## 1. Git kuralı: herkes kendi dalında çalışır (EN ÖNEMLİ KURAL)

Ekipte Git ve Claude'u yeni öğrenenler var. Kimsenin işi başkasının işini bozmasın diye:

- **Herkes yalnızca kendi isminde bir dalda çalışır.** Dal adı küçük harfle ve Türkçe karakter olmadan yazılan ilk isimdir: `eren` (Eren Şimşek), `mert`, `kayra`, `ali`, `emir`, `yigithan`, `muhammed`. İlk isim başka birinde zaten varsa ilk isim + soyadı kullanılır: `erenbag` (Eren Bağ).
- **`main` dalına doğrudan commit veya push yapılmaz.** Değişiklikler ancak çalıştığı doğrulandıktan sonra (testler ve CI yeşil, `docker compose up` çalışıyor) bir Pull Request ile `main` dalına alınır.
- `main` dalına birleştirme kararını ekip verir (en az bir kişi PR'ı inceler). **Claude kendi başına `main` dalına merge veya push yapmaz**, kullanıcı açıkça istese bile önce onay sorar.

### Claude için zorunlu adımlar (her oturumun başında)

1. `git branch --show-current` ile hangi dalda olunduğuna bak.
2. Dal `main` ise veya kişinin dalı değilse **değişiklik yapmadan önce** kullanıcıya adını sor. Sonra:
   - Dal yoksa: `git checkout main && git pull && git checkout -b <isim>`
   - Dal varsa: `git checkout <isim> && git pull origin <isim>` (uzakta varsa)
3. Çalışmaya başlamadan önce `main` dalındaki yenilikleri al: `git merge origin/main` (önce `git fetch`). Çakışma çıkarsa kullanıcıya sade bir dille açıkla ve birlikte çöz.
4. Commit mesajı görev kimliğiyle başlar: `P03-T04: Kurzantwort-Bewertung hinzugefügt`.
5. Push yalnızca kişinin kendi dalına yapılır: `git push -u origin <isim>`.
6. İş bitince ve testler geçince kullanıcıya PR açmayı **öner**: `<isim>` → `main`, başlıkta görev kimlikleri, açıklamada kabul kriterlerinin işaretli listesi.

### Git'i yeni öğrenenler için kısa rehber

Claude'a şunu söylemek yeterli: **"Ben <isim>, P0X fazından devam et."** Claude dalı ayarlar ve işi yapar. Elle yapmak isterseniz:

```bash
git checkout eren        # kendi dalına geç (ilk sefer: git checkout -b eren)
git fetch && git merge origin/main   # main'deki yenilikleri al
# ... çalış ...
git add -A && git commit -m "P03-T04: kısa açıklama"
git push -u origin eren  # yalnızca kendi dalına
```

Sonra GitHub'da "Compare & pull request" ile `eren → main` PR'ı açılır. Biri inceleyip onaylayınca birleştirilir.

## 2. Bir işe başlamadan önce

1. [docs/README.md](docs/README.md) dosyasını oku: faz haritası, bağımlılıklar, kurallar.
2. [docs/STATUS.md](docs/STATUS.md) dosyasını oku: hangi fazın ve görevin sırada olduğunu, kimin neyle meşgul olduğunu gösterir.
3. İlgili faz dosyasını aç (`docs/phases/Pxx-*.md`). Bağımlılıkları tamamlanmış ilk açık görevle başla.
4. "Devam etme protokolü"ne (README §5) uy: görevi STATUS.md'de üstüne al, bitirince işaretle, faz dosyasındaki **Devir notları** bölümüne not düş.

> STATUS.md'deki "Şu an üzerinde çalışılan" tablosu, iki kişinin aynı görev üzerinde çalışmasını engeller. Başkasının üstüne aldığı göreve veya onun dosyalarına dokunma.

## 3. Değişmez kurallar

- Yalnızca **ücretsiz, açık kaynak / açık ağırlıklı** yapay zekâ modelleri kullanılır. Ücretli API eklenmez. LLM ve STT çağrıları her zaman `api/app/ai/` altındaki gateway üzerinden yapılır.
- Resmi TestDaF materyalleri (metin, ses, görev) **kopyalanmaz**. Formatlar taklit edilir, içerik özgün üretilir ([docs/05-icerik-uretim-sureci.md](docs/05-icerik-uretim-sureci.md)).
- Tüm içerik [docs/02-icerik-modeli-ve-mufredat.md](docs/02-icerik-modeli-ve-mufredat.md) dosyasındaki ortak şemaya uyar ve `tools/validate_content.py` kontrolünden geçmelidir.
- Yapay zekâ puanları arayüzde her zaman "KI-Einschätzung" olarak etiketlenir.
- Arayüz metinleri koda gömülmez, `web/messages/de.json` (next-intl) dosyasından gelir.
- API anahtarları ve şifreler yalnızca `.env` dosyasında durur, asla commit edilmez.

## 4. Her değişiklikten sonra: "Şimdi kontrol et" notu (zorunlu)

Ekipte yazılımı yeni öğrenenler var. Claude her değişikliğin (kod, doküman, ayar) sonunda, cevabının sonuna **"Şimdi kontrol etmen gerekenler"** başlıklı kısa bir liste ekler:

- **Basit bir dille** yazılır, teknik terim gerekiyorsa bir cümleyle açıklanır.
- Her madde **ne yapılacağını, nerede yapılacağını ve ne görülmesi gerektiğini** söyler. Örnek: "Tarayıcıda http://localhost:3000/register adresini aç, kayıt ol. Panelde 'Hallo, <adın>!' yazısını görmelisin."
- Gerekiyorsa çalıştırılacak komut kopyalanabilir biçimde verilir.
- Claude'un kendisinin zaten kontrol ettiği şeyler ayrıca belirtilir ("Ben kontrol ettim: testler geçiyor"), böylece kullanıcı yalnızca gözle bakılması gereken şeylere odaklanır.
- Bir şey kontrol edilemediyse veya yarım kaldıysa bu açıkça yazılır.

## 5. Teknoloji

Next.js (React, TypeScript) · FastAPI (Python 3.12) · PostgreSQL 16 · SQLAlchemy 2 + Alembic · Docker Compose · LanguageTool · Whisper (Groq ücretsiz kotası veya yerel faster-whisper) · Piper TTS. Ayrıntılar: [docs/03-mimari.md](docs/03-mimari.md).

## 6. Oturumu bırakırken: devir (paslama) mesajı (zorunlu)

Kullanıcı limitinin bittiğini, işi bıraktığını veya işi başka birine devrettiğini söylerse ("limitim bitiyor", "X'e paslayalım", "bugünlük bu kadar") Claude şunları yapar:

1. **Temiz bırak:** Testleri ve kontrolleri çalıştır. Yarım iş varsa çalışan bir noktaya getir veya yarım olduğunu açıkça yazarak commit'le. Kişinin **kendi dalına** push et. `main` bozulmaz.
2. **Dokümanları güncelle:** STATUS.md ("Şu an üzerinde çalışılan" ve "Son tamamlananlar") ve ilgili faz dosyasının **Devir notları** bölümü. Kalıcı bilgi (ne yapıldı, neye dikkat edilmeli) buraya yazılır.
3. **Devir mesajını sohbette yaz:** Kullanıcının arkadaşına WhatsApp vb. ile olduğu gibi gönderebileceği kısa bir mesaj. Bu mesaj proje dosyalarına **eklenmez**. İçinde şunlar olur:
   - Şu ana kadar ne yapıldı (kısa, maddeli)
   - Kodun durumu: hangi dal, hangi PR, `main`'de ne var
   - Yarım kalanlar ve bilinen sorunlar
   - Sıradaki iş: hangi faz ve görev, neden o
   - Sonraki kişinin dal adı (§1) ve kurulumda dikkat edilecekler
   - **Hazır prompt:** sonraki kişinin Claude'a olduğu gibi yapıştıracağı metin, kopyalanabilir bir kod bloğunda. Prompt, Claude'a CLAUDE.md → docs/README.md → STATUS.md → ilgili faz dosyası ve devir notlarını okumasını ve hangi görevle başlayacağını söyler.

Devri **alan** kişinin Claude'u oturumun başında §1 ve §2'deki adımları uygular.
