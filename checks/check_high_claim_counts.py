import csv, sys, statistics
from collections import defaultdict

# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
data, out = ROOT / "data", ROOT / "outputs"

amts = defaultdict(list)
with open(f"{data}/freMTPL2sev.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        amts[int(float(r["IDpol"]))].append(float(r["ClaimAmount"]))

groups = {"ClaimNb 0": [], "ClaimNb 1-4": [], "ClaimNb 5+": []}
high = []
with open(f"{data}/freMTPL2freq.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        pid = int(float(r["IDpol"])); n = int(float(r["ClaimNb"]))
        exp = float(r["Exposure"]); bm = float(r["BonusMalus"])
        a = amts.get(pid, [])
        g = "ClaimNb 0" if n == 0 else ("ClaimNb 1-4" if n <= 4 else "ClaimNb 5+")
        groups[g].append((exp, bm, a))
        if n >= 5:
            high.append([pid, n, exp, round(n / exp, 1), int(bm), int(float(r["DrivAge"])),
                         r["VehBrand"], r["Region"], len(a),
                         round(sum(a), 2) if a else "", round(statistics.median(a), 2) if a else "",
                         round(max(a), 2) if a else "", sorted(round(x, 2) for x in a)])

high.sort(key=lambda x: -x[1])
cols = ["section", "IDpol", "ClaimNb", "Exposure", "claims_per_year", "BonusMalus", "DrivAge",
        "VehBrand", "Region", "amount_rows", "amount_total", "amount_median", "amount_max",
        "group", "policies", "median_exposure", "median_bonusmalus", "median_claim_amount", "claim_amount_rows"]
with open(f"{out}/check_high_claim_counts.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(cols)
    for h in high:
        w.writerow(["policy"] + h[:12] + [""] * 6)
    for name, rows in groups.items():
        allamt = [x for _, _, a in rows for x in a]
        w.writerow(["comparison"] + [""] * 12 + [name, len(rows),
                    round(statistics.median(e for e, _, _ in rows), 2),
                    statistics.median(b for _, b, _ in rows),
                    round(statistics.median(allamt), 2) if allamt else "", len(allamt)])

for h in high:
    print(h[:12])
    print("   amounts:", h[12])
for name, rows in groups.items():
    allamt = [x for _, _, a in rows for x in a]
    print(name, len(rows), round(statistics.median(e for e, _, _ in rows), 2),
          statistics.median(b for _, b, _ in rows),
          round(statistics.median(allamt), 2) if allamt else None, len(allamt))
