# Devir (paslama) mesajları

Biri işi bırakırken veya başka birine devrederken Claude buraya bir dosya yazar ([CLAUDE.md §6](../../CLAUDE.md#6-oturumu-bırakırken-devir-paslama-mesajı-zorunlu)). İşi alan kişi oturumun başında **en yeni dosyayı** okur.

Dosya adı: `YYYY-MM-DD-<veren>-<alan>.md` (dal adları kullanılır, ör. `2026-12-08-eren-erenbag.md`). Alan kişi belli değilse `<alan>` yerine `ekip` yazılır.

## Şablon

```markdown
# Devir: <veren> → <alan> (<tarih>)

## 1. Şu ana kadar ne yapıldı
- ...

## 2. Kodun durumu
- `main`: ...
- `<veren>` dalı: ... (main'de olmayan commit'ler, açık PR)

## 3. Yarım kalanlar ve bilinen sorunlar
- ...

## 4. Sıradaki iş
- Faz / görev: ... · Neden: ...
- Paralel yapılabilecekler: ...

## 5. Dikkat edilecekler
- Kurulum: ...
- Tuzaklar: ...

## 6. Hazır prompt (Claude'a olduğu gibi yapıştır)

> Ben <ad soyad>, dalım `<dal>`. ...
```
