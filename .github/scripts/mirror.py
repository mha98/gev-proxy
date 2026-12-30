import urllib.request, os, re, sys

GROUPS = ["stations","visual","active","gps-ops","glo-ops","galileo","beidou",
          "sbas","science","geo","intelsat","ses","iridium-NEXT","starlink",
          "oneweb","orbcomm","globalstar","amateur","gnss","resource","sarsat",
          "tdrss","argos","planet","spire","weather","noaa","goes","cubesat",
          "sar","last-30-days"]
UA = {"User-Agent": "Mozilla/5.0 (GodsEyeView mirror)"}
os.makedirs("data", exist_ok=True)
tle_re = re.compile(r'(?m)^1 ')
ok = fail = 0
print("DBG groups=%d" % len(GROUPS))
for g in GROUPS:
    url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=%s&FORMAT=tle" % g
    try:
        req = urllib.request.Request(url, headers=UA)
        data = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    except Exception as e:
        print("FAIL %s ERR %s" % (g, e)); fail += 1; continue
    if tle_re.search(data):
        with open("data/%s.tle" % g, "w", encoding="utf-8") as f:
            f.write(data)
        print("OK   %s  %d lineas" % (g, data.count(chr(10)))); ok += 1
    else:
        print("FAIL %s head=[%r]" % (g, data[:80])); fail += 1
# satcat
try:
    req = urllib.request.Request("https://celestrak.org/pub/satcat.csv", headers=UA)
    sc = urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")
    if sc.startswith("OBJECT_NAME,"):
        with open("data/satcat.csv", "w", encoding="utf-8") as f:
            f.write(sc)
        print("OK   satcat  %d lineas" % sc.count(chr(10))); ok += 1
    else:
        print("FAIL satcat head=[%r]" % sc[:60]); fail += 1
except Exception as e:
    print("FAIL satcat ERR %s" % e); fail += 1

import datetime
with open("data/_updated.txt", "w") as f:
    f.write(datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))
print("=== RESUMEN: ok=%d fail=%d ===" % (ok, fail))
