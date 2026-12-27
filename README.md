# Mülkrehberim Reels paylaşımı (yalnız sizin seçtiğiniz gün)

- Otomatik sıra YOK. Panel (Instagram → Mülkrehberim → İçerikler) her videoda: **Bugün**, **Yarın**, **Tarih seç** ya da **Hemen paylaş**.
- Tarih verilen video `reels.json`'a o tarih ve saatle (varsayılan 19:30) yazılır; GitHub Actions her 15 dk bakar, günü ve saati gelince paylaşır. Tarihsiz video asla kendiliğinden paylaşılmaz.
- Plan kaldırılırsa kayıt silinir. Hata olursa en çok 3 kez denenir.
- Durdurmak: `paylas.py` içinde `DURDUR = True`.
- Anahtar: `anahtar-kaydet.command` (çift tıkla; anahtar GitHub Secrets'e gider). Sayfa anahtarı ~60 günde biter.
