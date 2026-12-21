import csv, sys
# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FREQ = ROOT / "data" / "freMTPL2freq.csv"
rows = [(int(float(r["VehAge"])), int(float(r["DrivAge"]))) for r in csv.DictReader(open(FREQ, encoding="utf-8"))]
unk = [r for r in rows if r[0] > 50]
print("new rule Unknown (VehAge > 50):", len(unk))
print("  at 99 or 100:", sum(1 for v, d in unk if v >= 99), "| 51-98:", sum(1 for v, d in unk if 51 <= v <= 98))
eq50 = [r for r in rows if r[0] >= 50 and r[0] == r[1]]
print("earlier 'car age 50+ equals driver age' cases:", len(eq50), "| still caught (VehAge > 50):", sum(1 for v, d in eq50 if v > 50),
      "| missed (exactly 50):", sum(1 for v, d in eq50 if v == 50))
old = [r for r in rows if r[0] >= 99 or (r[0] > 20 and r[0] == r[1])]
print("old Power Query rule Unknown:", len(old))
print("all car age == driver age with car age > 20:", sum(1 for v, d in rows if v > 20 and v == d), "| of which <= 50:", sum(1 for v, d in rows if 20 < v <= 50 and v == d))
