import csv, sys, statistics
from collections import Counter, defaultdict

# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
data, out = ROOT / "data", ROOT / "outputs"

rows = []
with open(f"{data}/freMTPL2freq.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append((int(float(r["IDpol"])), int(float(r["DrivAge"])), int(float(r["VehAge"])),
                     float(r["Exposure"]), int(float(r["ClaimNb"])), int(float(r["BonusMalus"])),
                     r["Region"], r["VehBrand"]))

def summ(sel):
    if not sel:
        return [0, "", "", "", "", ""]
    exp = sum(s[3] for s in sel)
    rg = Counter(s[6] for s in sel).most_common(1)[0]
    vb = Counter(s[7] for s in sel).most_common(1)[0]
    return [len(sel), round(statistics.median(s[3] for s in sel), 2),
            statistics.median(s[5] for s in sel), round(sum(s[4] for s in sel) / exp, 3),
            f"{rg[0]} ({rg[1]})", f"{vb[0]} ({vb[1]})"]

out_rows = []
driver_bands = [("76-85 (reference)", 76, 85), ("86-89", 86, 89), ("90-94", 90, 94), ("95-99", 95, 99), ("100", 100, 100)]
car_bands = [("11-20 (reference)", 11, 20), ("21-30", 21, 30), ("31-50", 31, 50), ("51-99", 51, 99), ("100", 100, 100)]
for name, lo, hi in driver_bands:
    out_rows.append(["band", "DrivAge", name] + summ([s for s in rows if lo <= s[1] <= hi]))
for name, lo, hi in car_bands:
    out_rows.append(["band", "VehAge", name] + summ([s for s in rows if lo <= s[2] <= hi]))

dc = Counter(s[1] for s in rows); vc = Counter(s[2] for s in rows)
for a in range(90, 101):
    out_rows.append(["single_year", "DrivAge", str(a), dc.get(a, 0)] + [""] * 5)
for a in list(range(30, 101)):
    if vc.get(a, 0) or a >= 95:
        out_rows.append(["single_year", "VehAge", str(a), vc.get(a, 0)] + [""] * 5)

with open(f"{out}/check_high_ages.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["section", "field", "group", "policies", "median_exposure", "median_bonusmalus",
                "claim_frequency", "top_region", "top_vehbrand"])
    w.writerows(out_rows)

for r in out_rows:
    print(r)
print("-- policies with DrivAge 100:")
for s in rows:
    if s[1] == 100:
        print(s)
print("-- policies with VehAge >= 50:")
for s in rows:
    if s[2] >= 50:
        print(s)
