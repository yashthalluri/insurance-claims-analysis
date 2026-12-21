import csv, sys
# Paths are relative to the project folder (the folder above checks\), so this runs on any machine.
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FREQ = ROOT / "data" / "freMTPL2freq.csv"
from collections import Counter
pol={}
for r in csv.DictReader(open(FREQ, encoding="utf-8")):
    pol[int(float(r["IDpol"]))]=(int(float(r["DrivAge"])), r["Region"], r["VehBrand"], r["Area"], r["VehGas"], int(float(r["VehAge"])))
pairs=[(i,i+1_000_000) for i in pol if i+1_000_000 in pol]
same=[(a,b) for a,b in pairs if pol[a][1:5]==pol[b][1:5]]
print("pairs:",len(pairs),"same Region/Brand/Area/Gas:",len(same))
print("age diff among those:",Counter(pol[b][0]-pol[a][0] for a,b in same).most_common(6))
ids=sorted(pol); print("IDpol range:",ids[0],ids[-1],"count",len(ids))
