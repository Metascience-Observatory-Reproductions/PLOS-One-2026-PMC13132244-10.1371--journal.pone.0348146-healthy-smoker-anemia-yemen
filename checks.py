"""Consistency checks that need no generator. Reads the published CSV and compare.csv
(written by replay.py; run replay.py first)."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "PLOS-One-2026-PMC13132244-10.1371--journal.pone.0348146-healthy-smoker-anemia-yemen"
with open(HERE / f"{NAME}.csv", newline="", encoding="utf-8-sig") as fh:
    R = list(csv.DictReader(fh))
with open(HERE / "compare.csv", newline="") as fh:
    C = list(csv.DictReader(fh))
col = lambda k, rr=R: [r[k] for r in rr]
fl = lambda k, rr=R: np.array([float(r[k]) for r in rr])
A, B = R[:300], R[300:]
print(f"rows in S1 Data: {len(R)}  (rows 1-300: {len(A)}, rows 301-600: {len(B)})")

print("\n1. pt and ptt on the 36 rows with khat == 'Weekly' (not claimed): published - generated")
wk = [i for i in range(300) if A[i]["khat"] == "Weekly"]
for c in ("pt", "ptt"):
    d = np.array([float(C[i][f"{c}_published"]) - float(C[i][f"{c}_generated"]) for i in wk])
    other = np.array([float(C[i][f"{c}_published"]) - float(C[i][f"{c}_generated"]) for i in range(300) if i not in wk])
    print(f"   {c}: n={len(d)}, mean {d.mean():.2f}, min {d.min():.3f}, max {d.max():.3f}; "
          f"rows within 0.005 of the generated value: {(np.abs(d) <= 0.005 + 1e-9).sum()}; "
          f"non-Weekly rows, largest |diff|: {np.abs(other).max():.4f}")

print("\n2. Rows 1-300 vs rows 301-600 (mean, SD, min, max, distinct values)")
for c in ("bmi", "hb", "mchc", "plt", "pt", "ptt"):
    for lab, rr in (("1-300", A), ("301-600", B)):
        v = fl(c, rr)
        print(f"   {c:5s} rows {lab:8s} mean {v.mean():7.2f} SD {v.std(ddof=1):6.2f} min {v.min():7.2f} max {v.max():7.2f} distinct {len(set(v))}")
print("   abnormal-flag totals rows 1-300 / 301-600:",
      {f: (int(fl(f, A).sum()), int(fl(f, B).sum())) for f in ("hb_abn", "mchc_abn", "plt_abn", "pt_abn", "ptt_abn")})

print("\n3. bmi lower bound: rows with bmi == 15.0 (rows 1-300 / 301-600):",
      int((fl("bmi", A) == 15).sum()), "/", int((fl("bmi", B) == 15).sum()),
      "; min bmi rows 301-600:", fl("bmi", B).min())

print("\n4. Paper's summaries vs the CSV (Table 1, Table 2: N = 552, smokers 144, never-smokers 408)")
for lab, rr in (("all 600 rows", R), ("rows 1-300", A), ("rows 301-600", B)):
    sm = [r for r in rr if r["smoking"] == "Smoker"]
    ns = [r for r in rr if r["smoking"] != "Smoker"]
    b = fl("bmi", rr)
    print(f"   {lab}: n={len(rr)}, smokers {len(sm)}, non-smokers {len(ns)}, male {sum(r['gender']=='Male' for r in rr)}, "
          f"BMI {b.mean():.1f} ± {b.std(ddof=1):.1f}, daily khat {sum(r['khat']=='Daily' for r in rr)}, "
          f"sleep <3h {sum(r['sleep_cat']=='<3h' for r in rr)}, hb_abn smokers {sum(int(r['hb_abn']) for r in sm)}, "
          f"hb_abn non-smokers {sum(int(r['hb_abn']) for r in ns)}")
print("   paper: N=552, smokers 144, never-smokers 408, male 326, BMI 23.2 ± 3.1, daily khat 54, "
      "sleep <7h 288, anemia smokers 6 (4.2%), never-smokers 138 (33.8%)")
print("   columns in the CSV: no age in years, no parental education, asset index, food insecurity,"
      " dietary diversity, breakfast or university column:", ", ".join(R[0].keys()))

print("\n5. Abnormal flags vs the cut-offs stated in Methods (share of rows where the flag equals the rule)")
rules = {"hb_abn": lambda r: float(r["hb"]) < (13 if r["gender"] == "Male" else 12),
         "mchc_abn": lambda r: float(r["mchc"]) < 32, "plt_abn": lambda r: float(r["plt"]) < 150,
         "pt_abn": lambda r: float(r["pt"]) > 14, "ptt_abn": lambda r: float(r["ptt"]) > 38}
for f, fn in rules.items():
    print(f"   {f:9s} rows 1-300 {np.mean([fn(r) == (r[f] == '1') for r in A]):.3f}  rows 301-600 {np.mean([fn(r) == (r[f] == '1') for r in B]):.3f}")
for t in (35, 36, 37, 38):
    print(f"   ptt_abn vs ptt > {t}: rows 1-300 {np.mean([(float(r['ptt']) > t) == (r['ptt_abn']=='1') for r in A]):.3f}  rows 301-600 {np.mean([(float(r['ptt']) > t) == (r['ptt_abn']=='1') for r in B]):.3f}")
for t in (13, 13.5, 14):
    print(f"   pt_abn vs pt > {t}: rows 1-300 {np.mean([(float(r['pt']) > t) == (r['pt_abn']=='1') for r in A]):.3f}  rows 301-600 {np.mean([(float(r['pt']) > t) == (r['pt_abn']=='1') for r in B]):.3f}")

print("\n6. Indicator columns equal the categorical columns (all 600 rows)")
print("   khat_weekly == (khat=='Weekly'):", sum((r["khat"] == "Weekly") == (r["khat_weekly"] == "1") for r in R),
      "| khat_never:", sum((r["khat"] == "Never") == (r["khat_never"] == "1") for r in R),
      "| sleep_long == (sleep_cat=='8-11h'):", sum((r["sleep_cat"] == "8-11h") == (r["sleep_long"] == "1") for r in R),
      "| non_smoker:", sum((r["smoking"] == "Non-smoker") == (r["non_smoker"] == "1") for r in R), "of 600")

print("\n7. Gender exception row (generator says Male, file says Female)")
for i, c in enumerate(C):
    if c["gender_published"] != c["gender_generated"]:
        print(f"   row {c['row']}: file '{c['gender_published']}', draw-implied '{c['gender_generated']}', hb {c['hb_published']} (diff {c['hb_diff']})")
