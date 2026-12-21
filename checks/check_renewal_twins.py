import csv, sys

# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
data, out = ROOT / "data", ROOT / "outputs"
pol = {}
with open(f"{data}/freMTPL2freq.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        pol[int(float(r["IDpol"]))] = (int(float(r["DrivAge"])), r["Region"], r["VehBrand"], r["Area"], r["VehGas"])

total = len(pol)
pairs = [(i, i + 1_000_000) for i in pol if i + 1_000_000 in pol]
match = [(a, b) for a, b in pairs
         if pol[b][0] == pol[a][0] + 1 and pol[b][1:] == pol[a][1:]]
in_pairs = {x for p in pairs for x in p}
in_match = {x for p in match for x in p}
chains = sum(1 for i in pol if i + 1_000_000 in pol and i + 2_000_000 in pol)

rows = [
    ["all_policies", total, "", ""],
    ["pairs (IDpol + 1,000,000 exists)", len(pairs), len(in_pairs), round(100 * len(in_pairs) / total, 2)],
    ["matching pairs (driver age +1, same Region, VehBrand, Area, VehGas)", len(match), len(in_match), round(100 * len(in_match) / total, 2)],
    ["non-matching pairs", len(pairs) - len(match), "", ""],
    ["chains of 3+ (IDpol, +1M, +2M all exist)", chains, "", ""],
]
with open(f"{out}/check_renewal_twins.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["measure", "pairs", "distinct_policies_involved", "pct_of_all_policies"])
    w.writerows(rows)
for r in rows:
    print(r)
print("pairs as % of all policies:", round(100 * len(pairs) / total, 2), "matching:", round(100 * len(match) / total, 2))
