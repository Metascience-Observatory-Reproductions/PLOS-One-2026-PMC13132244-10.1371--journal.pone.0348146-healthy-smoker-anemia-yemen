"""Regenerate the first 300 rows of the hematology and BMI columns of S1 Data
(pone.0348146.s020.csv, "Raw data anonymized") from a seeded NumPy generator.

Plain NumPy only. One program: seed 42 once, draw in order.  Writes compare.csv and exits
non-zero unless every claimed cell equals the generator's output at the printed precision.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "PLOS-One-2026-PMC13132244-10.1371--journal.pone.0348146-healthy-smoker-anemia-yemen"
N = 300                       # rows 1-300 of the 600-row file

with open(HERE / f"{NAME}.csv", newline="", encoding="utf-8-sig") as fh:
    rows = list(csv.DictReader(fh))
pub = {k: [r[k] for r in rows] for k in rows[0]}


def num(col):
    return np.array([float(v) for v in pub[col]])


# ---- the generating program (legacy NumPy RandomState, seed 42) -------------------------
rs = np.random.RandomState(42)
rs.randint(0, 2**32, size=615, dtype=np.uint32)   # 615 raw 32-bit words, not explained (see README)
u_sex = rs.random_sample(N)                       # 300 doubles
male = u_sex < 0.48                               # Male if u < 0.48 (np.random.choice(p=[.48,.52]))
bmi = np.maximum(rs.normal(23, 3, N), 15)         # normal(23, 3), lower bound 15
z_hb = rs.normal(0, 1, N)                         # hb: sex-specific mean + 0.9 * z
hb = np.where(male, 14.5, 12.4) + 0.9 * z_hb
mchc = rs.normal(32.4, 0.9, N)
plt_ = rs.normal(290, 60, N)
plt8 = rs.normal(300, 90, 51)                     # 51 further draws (see below)
pt = rs.normal(12.5, 0.8, N)
ptt = rs.normal(32, 3, N)

smoker = np.array([v == "Smoker" for v in pub["smoking"][:N]])
mchc = mchc + 0.6 * smoker                        # smokers: +0.6
hb = hb + np.where(smoker, np.where(male, 1.3, 0.9), 0.0)   # smokers: +1.3 (male draw) / +0.9
long_sleep = np.array([v == "8-11h" for v in pub["sleep_cat"][:N]])
assert long_sleep.sum() == 51
plt_[long_sleep] = plt8                           # rows with sleep_cat "8-11h" take the extra draws
weekly = np.array([v == "Weekly" for v in pub["khat"][:N]])   # pt, ptt shifted on these rows (not explained)

gen = {"bmi": (bmi, 1), "hb": (hb, 2), "mchc": (mchc, 2), "plt": (plt_, 0), "pt": (pt, 2), "ptt": (ptt, 2)}
claimed_mask = {c: np.ones(N, bool) for c in gen}
claimed_mask["pt"] = ~weekly
claimed_mask["ptt"] = ~weekly

# ---- compare ---------------------------------------------------------------------------
out_cols = ["row", "gender_published", "gender_generated", "gender_diff"]
for c in gen:
    out_cols += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
table = []
ok = {c: 0 for c in gen}
tot = {c: int(claimed_mask[c].sum()) for c in gen}
for i in range(N):
    rec = {"row": i + 1, "gender_published": pub["gender"][i],
           "gender_generated": "Male" if male[i] else "Female", "gender_diff": ""}
    for c, (g, dec) in gen.items():
        p = float(pub[c][i])
        d = p - g[i]
        rec[f"{c}_published"] = pub[c][i]
        rec[f"{c}_generated"] = repr(float(g[i]))
        rec[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
        if claimed_mask[c][i] and abs(d) <= 0.5 * 10 ** (-dec) + 1e-9:
            ok[c] += 1
    table.append(rec)
with open(HERE / "compare.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=out_cols)
    w.writeheader()
    w.writerows(table)

sex_ok = sum(("Male" if male[i] else "Female") == pub["gender"][i] for i in range(N))
print(f"gender (not claimed): {sex_ok} of {N} rows equal Male if u < 0.48 (row exceptions: "
      f"{[i + 1 for i in range(N) if ('Male' if male[i] else 'Female') != pub['gender'][i]]})")
for c in gen:
    print(f"{c}: {ok[c]} of {tot[c]} claimed cells reproduced")
n_ok, n_tot = sum(ok.values()), sum(tot.values())
print(f"{n_ok} of {n_tot} claimed cells reproduced.")
sys.exit(0 if n_ok == n_tot else 1)
