#!/bin/zsh
# Mülkrehberim Instagram anahtarını GitHub'a gizli olarak kaydeder. Anahtar ekranda görünmez, hiçbir dosyaya yazılmaz.
# Graph API Gezgini'nden (developers.facebook.com/tools/explorer) alınan kullanıcı ya da sayfa anahtarını yapıştırın.
REPO=ahmet96037-oss/mulkrehberim-paylasim
G=https://graph.facebook.com/v21.0
echo "Mülkrehberim — Instagram anahtarı kaydetme"
echo -n "Anahtarı yapıştırın ve Enter'a basın: "; read -s TOKEN; echo
[ -z "$TOKEN" ] && { echo "Boş."; read; exit 1; }
SEC=$(mktemp); chmod 600 "$SEC"
SAYFALAR=$(curl -s "$G/me/accounts?fields=name,access_token,instagram_business_account%7Busername%7D&access_token=$TOKEN")
python3 - "$SAYFALAR" "$TOKEN" <<'PY' > "$SEC" || { echo "Olmadı."; read; exit 1; }
import json, sys, urllib.request
s = json.loads(sys.argv[1]); t = sys.argv[2]
if "error" in s or not s.get("data"):
    # Sayfa anahtarı olabilir: doğrudan dene
    m = json.load(urllib.request.urlopen(f"https://graph.facebook.com/v21.0/me?fields=name,instagram_business_account%7Busername%7D&access_token={t}"))
    ig = m.get("instagram_business_account")
    if not ig: sys.stderr.write("Bu anahtarla bağlı Instagram işletme hesabı bulunamadı.\n"); sys.exit(1)
    sys.stderr.write(f"Sayfa: {m['name']} → @{ig.get('username')}\n"); print(ig["id"]); print(t); sys.exit()
ad = [p for p in s["data"] if p.get("instagram_business_account")]
for i, p in enumerate(ad): sys.stderr.write(f"{i+1}) {p['name']} → @{p['instagram_business_account'].get('username')}\n")
if not ad: sys.stderr.write("Instagram bağlı sayfa yok.\n"); sys.exit(1)
sec = [p for p in ad if "mulk" in (p["instagram_business_account"].get("username") or "").lower() or "mülk" in p["name"].lower()]
p = sec[0] if len(sec) == 1 else ad[0] if len(ad) == 1 else None
if p is None:
    sys.stderr.write("Mülkrehberim hesabı otomatik seçilemedi; listedeki sırayı kontrol edin.\n"); sys.exit(1)
sys.stderr.write(f"Seçilen: {p['name']} → @{p['instagram_business_account'].get('username')}\n")
print(p["instagram_business_account"]["id"]); print(p["access_token"])
PY
IG=$(sed -n 1p "$SEC"); PT=$(sed -n 2p "$SEC"); rm -f "$SEC"
gh secret set IG_USER_ID -R $REPO -b "$IG" && gh secret set IG_TOKEN -R $REPO -b "$PT" && echo "✓ Kaydedildi. Pencereyi kapatabilirsiniz."
curl -s "$G/debug_token?input_token=$PT&access_token=$PT" | python3 -c "import json,sys,datetime;d=json.load(sys.stdin).get('data',{});e=d.get('expires_at');print('Anahtar bitişi:', 'süresiz' if e==0 else datetime.datetime.fromtimestamp(e).strftime('%d.%m.%Y') if e else '?')"
read
