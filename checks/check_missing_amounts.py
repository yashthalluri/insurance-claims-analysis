import csv, sys
from collections import defaultdict

# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
data, out = ROOT / "data", ROOT / "outputs"

with open(f"{data}/freMTPL2sev.csv", encoding="utf-8") as f:
    sev_ids = {int(float(r["IDpol"])) for r in csv.DictReader(f)}

def age_band(a):
    if a <= 25: return "18-25"
    if a <= 35: return "26-35"
    if a <= 50: return "36-50"
    if a <= 65: return "51-65"
    return "66+"

def bm_band(b):
    if b == 50: return "50"
    if b <= 75: return "51-75"
    if b <= 100: return "76-100"
    return "100+ (101 and up)"

def cn_band(n):
    return "3+" if n >= 3 else str(n)

dims = ["Area", "Region", "VehBrand", "VehGas", "DriverAgeBand", "BonusMalusBand", "ClaimNbBand"]
stats = {d: defaultdict(lambda: [0, 0]) for d in dims}
total = [0, 0]

with open(f"{data}/freMTPL2freq.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        n = int(float(r["ClaimNb"]))
        if n <= 0:
            continue
        missing = int(float(r["IDpol"])) not in sev_ids
        vals = {
            "Area": r["Area"], "Region": r["Region"], "VehBrand": r["VehBrand"], "VehGas": r["VehGas"],
            "DriverAgeBand": age_band(float(r["DrivAge"])),
            "BonusMalusBand": bm_band(float(r["BonusMalus"])),
            "ClaimNbBand": cn_band(n),
        }
        total[0] += 1; total[1] += missing
        for d in dims:
            s = stats[d][vals[d]]
            s[0] += 1; s[1] += missing

overall = total[1] / total[0]
order = {"DriverAgeBand": ["18-25", "26-35", "36-50", "51-65", "66+"],
         "BonusMalusBand": ["50", "51-75", "76-100", "100+ (101 and up)"],
         "ClaimNbBand": ["1", "2", "3+"]}

rows = [["Overall", "All", total[0], total[1], round(100 * overall, 1), 0.0]]
for d in dims:
    keys = order.get(d) or sorted(stats[d], key=lambda k: (len(k), k))
    for k in keys:
        n, m = stats[d][k]
        rate = 100 * m / n
        rows.append([d, k, n, m, round(rate, 1), round(rate - 100 * overall, 1)])

with open(f"{out}/check_missing_amounts.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["dimension", "group", "policies_with_claims", "missing_amount", "missing_rate_pct", "diff_vs_overall_pts"])
    w.writerows(rows)

for r in rows:
    print(f"{r[0]:15} {r[1]:18} {r[2]:>7,} {r[3]:>6,} {r[4]:>6}% {r[5]:>+6}")
