"""Mülkrehberim Instagram otomatik Reels paylaşımı.

OTOMATİK SIRA YOK: yalnız panelde tarih verilen Reels paylaşılır.
GitHub Actions her 15 dk çalıştırır; reels.json'da "tarih" alanı bugün olan ve saati ("saat", varsayılan 19:30)
gelmiş Reels'i yayınlar. Tarihsiz kayıt asla kendiliğinden paylaşılmaz. "Hemen paylaş" = HEDEF ile tek seferlik.

GitHub Secrets:
  IG_USER_ID  Instagram işletme hesabı kimliği
  IG_TOKEN    Facebook Sayfası erişim anahtarı (instagram_content_publish izinli)
Ortam:
  TUR=otomatik  saatli çalışma (zamanlayıcı)   |  boş: sıradakini hemen paylaş
  KURU=1 sadece yaz · KURU=2 Instagram'da hazırla, yayınlama
  HEDEF=<id>    deneme için belirli Reels
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

API = "https://graph.facebook.com/v21.0"
KUYRUK = "reels.json"
DURUM = "durum.json"
# Paylaşım saatleri (Türkiye): her gün 19:30. Değiştirmek için listeyi düzenle, ör. [(12, 30), (19, 30)]
SAATLER = [(19, 30)]
BASLANGIC = "2026-12-19"  # bu günden önce paylaşmaz
DURDUR = False  # True → otomatik paylaşım durur


def istek(yol, veri=None, yontem="GET"):
    url = f"{API}/{yol}"
    if yontem == "GET" and veri:
        url += "?" + urllib.parse.urlencode(veri); veri = None
    govde = urllib.parse.urlencode(veri).encode() if veri else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=govde, method=yontem), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Instagram hatası ({e.code}): {e.read().decode(errors='replace')}")


def tek():
    kuyruk = json.load(open(KUYRUK, encoding="utf8"))
    hedef = os.environ.get("HEDEF")
    if not hedef:
        print("Hedef verilmedi; otomatik sıra kapalı, hiçbir şey paylaşılmadı."); return
    sira = next((k for k in kuyruk if k["id"] == hedef), None)
    if not sira:
        print("Hedef bulunamadı:", hedef); return
    if sira.get("paylasildi"):
        print("Bu Reels zaten paylaşıldı:", hedef); return
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    kok = os.environ.get("GORSEL_KOK") or f"https://raw.githubusercontent.com/{repo}/main"
    url = lambda g: f"{kok}/{urllib.parse.quote(g)}"
    print(f"Sıradaki: {sira['sira']}. Reels ({sira['id']}) → {url(sira['video'])}")
    if os.environ.get("KURU") == "1":
        print("KURU mod: paylaşılmadı.\n---\n" + sira["aciklama"]); return
    ig, token = os.environ.get("IG_USER_ID"), os.environ.get("IG_TOKEN")
    if not ig or not token:
        print("IG_USER_ID / IG_TOKEN henüz ayarlanmadı; paylaşım atlandı."); return
    veri = {"media_type": "REELS", "video_url": url(sira["video"]), "caption": sira["aciklama"], "share_to_feed": "true", "access_token": token}
    if sira.get("kapak"):
        veri["cover_url"] = url(sira["kapak"])
    kap = istek(f"{ig}/media", veri, "POST")["id"]
    for _ in range(90):  # video işlenene kadar (~15 dk'ya kadar)
        d = istek(kap, {"fields": "status_code", "access_token": token}).get("status_code")
        if d == "FINISHED": break
        if d in ("ERROR", "EXPIRED"): raise SystemExit(f"Video işlenemedi: {d}")
        time.sleep(10)
    else:
        raise SystemExit("Video zamanında işlenmedi.")
    if os.environ.get("KURU") == "2":
        print(f"DENEME: {sira['id']} Instagram'da hazırlandı ama yayınlanmadı ({kap})."); return
    yayin = istek(f"{ig}/media_publish", {"creation_id": kap, "access_token": token}, "POST")
    sira["paylasildi"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    sira["medya_id"] = yayin.get("id")
    json.dump(kuyruk, open(KUYRUK, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(f"Paylaşıldı: {sira['id']} (medya {sira['medya_id']}). Kalan: {sum(1 for k in kuyruk if not k.get('paylasildi'))}")


def otomatik():
    """Panelde tarihi bugün olan, saati gelmiş, paylaşılmamış Reels'leri paylaşır (her çalıştırmada en çok biri)."""
    if DURDUR:
        print("Otomatik paylaşım durduruldu (DURDUR=True)."); return
    simdi = datetime.now(timezone.utc) + timedelta(hours=3)
    bugun = f"{simdi:%Y-%m-%d}"
    kuyruk = json.load(open(KUYRUK, encoding="utf8"))
    def saati_geldi(k):
        s, d = (int(x) for x in (k.get("saat") or "%02d:%02d" % SAATLER[0]).split(":"))
        return simdi >= simdi.replace(hour=s, minute=d, second=0, microsecond=0)
    aday = [k for k in kuyruk if k.get("tarih") == bugun and not k.get("paylasildi") and not k.get("beklet") and saati_geldi(k)]
    if not aday:
        print("Bugün için saati gelmiş planlı Reels yok."); return
    durum = json.load(open(DURUM, encoding="utf8")) if os.path.exists(DURUM) else {}
    aday = [k for k in aday if durum.get(f"{k['id']} deneme", 0) < 3]  # hata verirse en çok 3 kez dener
    if not aday:
        print("Planlı Reels 3 kez denendi, paylaşılamadı; panelden kontrol edin."); return
    durum[f"{aday[0]['id']} deneme"] = durum.get(f"{aday[0]['id']} deneme", 0) + 1
    json.dump(durum, open(DURUM, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    os.environ["HEDEF"] = aday[0]["id"]
    print("Planlı:", aday[0]["id"], bugun, aday[0].get("saat", ""))
    tek()


if __name__ == "__main__":
    sys.exit(otomatik() if os.environ.get("TUR") == "otomatik" else tek())
