import csv, sys, statistics
from collections import Counter

# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
# Put the two OpenML .arff files in data\raw\ first. The CSVs are written to data\.
raw, out = ROOT / "data" / "raw", ROOT / "data"

def convert(name):
    cols, rows = [], []
    with open(f"{raw}/{name}.arff", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("%"):
                continue
            low = s.lower()
            if low.startswith("@attribute"):
                cols.append(s.split()[1].strip("'\""))
            elif low.startswith("@data"):
                break
        for r in csv.reader(f, quotechar="'", skipinitialspace=True):
            if r:
                rows.append(r)
    with open(f"{out}/{name}.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(cols)
        w.writerows(rows)
    return cols, rows

def report(name, cols, rows):
    print(f"== {name}: {len(rows):,} rows x {len(cols)} cols: {', '.join(cols)}")
    bad = [r for r in rows if len(r) != len(cols)]
    print("  rows with wrong field count:", len(bad))
    for i, c in enumerate(cols):
        miss = sum(1 for r in rows if r[i] in ("?", ""))
        if miss:
            print(f"  missing in {c}: {miss}")
    return {c: i for i, c in enumerate(cols)}

fc, fr = convert("freMTPL2freq")
sc, sr = convert("freMTPL2sev")
fi = report("freMTPL2freq", fc, fr)
si = report("freMTPL2sev", sc, sr)

def num(rows, idx):
    return [float(r[idx]) for r in rows]

ids = [int(float(r[fi["IDpol"]])) for r in fr]
print("freq unique IDpol:", f"{len(set(ids)):,}")
for c in ["ClaimNb", "Exposure", "VehPower", "VehAge", "DrivAge", "BonusMalus", "Density"]:
    v = num(fr, fi[c])
    print(f"  {c}: min {min(v)} max {max(v)} mean {statistics.fmean(v):.3f}")
print("  ClaimNb counts:", sorted(Counter(int(float(r[fi['ClaimNb']])) for r in fr).items()))
exp = num(fr, fi["Exposure"])
print("  Exposure > 1:", sum(1 for e in exp if e > 1))
print("  VehGas values:", Counter(r[fi["VehGas"]] for r in fr))
print("  total ClaimNb:", f"{int(sum(num(fr, fi['ClaimNb']))):,}")

sid = [int(float(r[si["IDpol"]])) for r in sr]
amt = num(sr, si["ClaimAmount"])
idset = set(ids)
match = sum(1 for i in sid if i in idset)
print(f"sev rows {len(sid):,}; distinct IDpol {len(set(sid)):,}")
print(f"  sev rows whose IDpol is in freq: {match:,}; not in freq: {len(sid)-match:,}")
print(f"  distinct sev IDpol in freq: {len(set(sid) & idset):,}")
print(f"  ClaimAmount: min {min(amt)} max {max(amt):,.2f} mean {statistics.fmean(amt):,.2f} median {statistics.median(amt):,.2f}")
print("  ClaimAmount <= 0:", sum(1 for a in amt if a <= 0))
claims_by_pol = Counter(sid)
cn = {int(float(r[fi["IDpol"]])): int(float(r[fi["ClaimNb"]])) for r in fr}
with_claims = {i for i, n in cn.items() if n > 0}
print(f"  freq policies with ClaimNb>0: {len(with_claims):,}; of these with no sev row: {len(with_claims - set(sid)):,}")
mism = sum(1 for i, n in claims_by_pol.items() if i in cn and cn[i] != n)
print(f"  matched policies where sev row count != ClaimNb: {mism:,}")
