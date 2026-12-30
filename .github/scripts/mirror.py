import urllib.request, os, re, datetime

# grupos core del GEV + extendidos (los 11 primeros son los coreGroups del provider)
GROUPS = ["stations","visual","gps-ops","glo-ops","galileo","geo","resource",
          "weather","planet","sar","science",
          "active","beidou","sbas","intelsat","ses","iridium-NEXT","starlink",
          "oneweb","orbcomm","globalstar","amateur","gnss","sarsat","tdrss",
          "argos","spire","goes","cubesat"]
UA = {"User-Agent": "Mozilla/5.0 (GodsEyeView mirror)"}
os.makedirs("data", exist_ok=True)
tle_re = re.compile(r'(?m)^1 ')

def fetch(url, timeout=90):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")

ok = fail = 0
print("DBG groups=%d" % len(GROUPS))
for g in GROUPS:
    # --- TLE ---
    try:
        data = fetch("https://celestrak.org/NORAD/elements/gp.php?GROUP=%s&FORMAT=tle" % g)
        if tle_re.search(data):
            open("data/%s.tle" % g, "w", encoding="utf-8").write(data)
            print("OK   tle    %s  %d lineas" % (g, data.count("\n"))); ok += 1
        else:
            print("FAIL tle    %s head=[%r]" % (g, data[:70])); fail += 1
    except Exception as e:
        print("FAIL tle    %s ERR %s" % (g, e)); fail += 1
    # --- SATCAT por grupo ---
    try:
        sc = fetch("https://celestrak.org/satcat/records.php?GROUP=%s&FORMAT=CSV" % g)
        if sc.startswith("OBJECT_NAME,"):
            open("data/%s.satcat.csv" % g, "w", encoding="utf-8").write(sc)
            print("OK   satcat %s  %d lineas" % (g, sc.count("\n"))); ok += 1
        else:
            print("FAIL satcat %s head=[%r]" % (g, sc[:70])); fail += 1
    except Exception as e:
        print("FAIL satcat %s ERR %s" % (g, e)); fail += 1

open("data/_updated.txt", "w").write(datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))
print("=== RESUMEN: ok=%d fail=%d ===" % (ok, fail))
