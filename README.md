# Mülkrehberim Reels otomatik paylaşım

- Panel (Instagram → Mülkrehberim → Paylaşıma hazır): her video için **Onayla** (sıraya girer) ya da **Hemen paylaş**.
- `reels.json`: yalnız onaylanan Reels'ler. GitHub Actions her 15 dk çalışır; `paylas.py` içindeki `SAATLER` (TR, varsayılan her gün 19:30) gelince sıradaki onaylı Reels'i paylaşır.
- Durdurmak: `paylas.py` içinde `DURDUR = True`. Atlamak: kaydına `"beklet": true`.
- Anahtar: `anahtar-kaydet.command` (çift tıkla; anahtar GitHub Secrets'e gider, dosyaya yazılmaz). Sayfa anahtarı ~60 günde biter.
