import csv, sys, statistics
# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FREQ = ROOT / "data" / "freMTPL2freq.csv"
from collections import Counter
rows=[r for r in csv.DictReader(open(FREQ, encoding="utf-8"))]
d99=[r for r in rows if int(float(r["DrivAge"]))==99]
print("DrivAge 99:", len(d99), "median BM", statistics.median(float(r["BonusMalus"]) for r in d99),
      "median exp", statistics.median(float(r["Exposure"]) for r in d99),
      Counter(r["Region"] for r in d99).most_common(3), Counter(r["VehBrand"] for r in d99).most_common(3),
      "VehAge", Counter(int(float(r["VehAge"])) for r in d99).most_common(5),
      "claims", sum(int(float(r["ClaimNb"])) for r in d99))
for lo in (30, 50):
    hi=[r for r in rows if int(float(r["VehAge"]))>=lo]
    eq=[r for r in hi if r["VehAge"]==r["DrivAge"]]
    print(f"VehAge>={lo}: {len(hi)}; VehAge == DrivAge: {len(eq)}")
print("All policies VehAge == DrivAge:", sum(1 for r in rows if r["VehAge"]==r["DrivAge"]))
