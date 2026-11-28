# يجلب قائمة الدول من GoatCounter ويكتبها في stats.json (يشغّله GitHub Actions كل ساعة)
import json, os, sys, time, urllib.request
base = "https://silllahs.goatcounter.com"
token = os.environ.get("GOATCOUNTER_TOKEN", "")
if not token:
    print("::warning::لم يُضبط GOATCOUNTER_TOKEN"); sys.exit(0)
def get(path):
    for i in range(4):
        try:
            req = urllib.request.Request(f"{base}/api/v0/{path}", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if i == 3: raise
            time.sleep(10 * (i + 1))
try:
    d = get("stats/locations?start=2026-01-01&limit=100")
except Exception as e:
    print("::warning::تعذّر جلب الدول مؤقتاً:", e); sys.exit(0)
agg = {}
for s in d.get("stats", []):
    code = (s.get("id") or "").split("-")[0].upper()
    if len(code) == 2:
        agg[code] = agg.get(code, 0) + int(s.get("count") or 0)
countries = [{"code": k, "count": v} for k, v in sorted(agg.items(), key=lambda x: -x[1])]
new = {"countries": countries}
try:
    old = json.load(open("stats.json"))
    if old.get("countries") == countries:
        print("لا تغيير"); sys.exit(0)
except Exception:
    pass
new["updated"] = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
json.dump(new, open("stats.json", "w"), ensure_ascii=False)
print("حُدّثت الدول:", len(countries))
