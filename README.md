# Reproducing data in "The Healthy Smoker Paradox: Socioeconomic status as a fundamental cause of reversed anemia risk among Yemeni youth" with a random number generator

**Summary**

- In the paper's S1 Data ("Raw data anonymized", `pone.0348146.s020.csv`), rows 1–300 of six columns (`bmi`, `hb`, `mchc`, `plt`, `pt`, `ptt`) equal the output of one NumPy `RandomState(42)` program, plus a few simple group adjustments. 1,728 of 1,728 claimed cells reproduce at the printed precision.
- The recipe is round-number normal draws (`bmi` mean 23, SD 3; `hb` 14.5 or 12.4 + 0.9 z by sex; `mchc` 32.4 + 0.9 z; `plt` 290 + 60 z; `pt` 12.5 + 0.8 z; `ptt` 32 + 3 z), drawn column after column in one stream.
- The paper presents these as measured data: "Data on smoking, socioeconomic proxies, and hematological parameters were collected." (Methods). It does not say any column was simulated.
- Rows 301–600 do not reproduce; they look different (SDs 1.3 to 6.8 times smaller, 9 to 49 distinct values per column), and the paper's own summary numbers (N = 552, 144 smokers, 326 men) do not match the file.
- 72 `pt` and `ptt` cells (rows with `khat` = "Weekly") are not explained.

## Paper

Radfan Saleh Abdullah, Naif Taleb Ali, Mansour Abdelnabi H. Mehdi. "The Healthy Smoker Paradox: Socioeconomic status as a fundamental cause of reversed anemia risk among Yemeni youth". *PLOS One* 2026, 21(4): e0348146. DOI: [10.1371/journal.pone.0348146](https://doi.org/10.1371/journal.pone.0348146). Europe PMC: [PMC13132244](https://europepmc.org/article/PMC/PMC13132244).

## Dataset

S1 Data is a 600-row CSV, one row per participant, with the columns `age_group, gender, bmi, khat, sleep_cat, smoking, hb, hb_abn, mchc, mchc_abn, plt, plt_abn, pt, pt_abn, ptt, ptt_abn, khat_weekly, khat_never, sleep_long, non_smoker`. It is stored here unchanged as `PLOS-One-2026-PMC13132244-10.1371--journal.pone.0348146-healthy-smoker-anemia-yemen.csv`.

What the paper says about the data:

- Methods: "We conducted a multi-center cross-sectional study of 600 Yemeni university students (aged 18–25). Data on smoking, socioeconomic proxies, and hematological parameters were collected."
- Laboratory analysis: "4 mL of venous blood was drawn from each participant following an overnight fast."
- Study design and participants: "A stratified random sampling technique was employed across faculties (Medical Sciences, Engineering, and Humanities) to recruit a representative sample of undergraduate students aged 18–25 years." This is the only "random" statement about the participants.
- Data Availability: "All anonymized data and supporting materials supporting the findings of this study are publicly available through the Open Science Framework (OSF) repository." The supplementary list calls the file "S1 Data Raw data anonymized."
- Table 1 caption: "Baseline characteristics of study participants by smoking status (N = 552)."

No sentence says that any value was generated, simulated or randomised.

## Finding

```python
import numpy as np
rs = np.random.RandomState(42)
rs.randint(0, 2**32, size=615, dtype=np.uint32)   # 615 raw 32-bit words, not explained
male  = rs.random_sample(300) < 0.48               # sex of each row
bmi   = np.maximum(rs.normal(23, 3, 300), 15)
hb    = np.where(male, 14.5, 12.4) + 0.9 * rs.normal(0, 1, 300)
mchc  = rs.normal(32.4, 0.9, 300)
plt_  = rs.normal(290, 60, 300)
plt8  = rs.normal(300, 90, 51)                     # one draw per row with sleep_cat == "8-11h"
pt    = rs.normal(12.5, 0.8, 300)
ptt   = rs.normal(32, 3, 300)
# then, using the file's own categories:
mchc += 0.6 * (smoking == "Smoker")
hb   += np.where(smoking == "Smoker", np.where(male, 1.3, 0.9), 0)
plt_[sleep_cat == "8-11h"] = plt8
```

- **Rows 1–300 only.** The first half of the file is generated; the draws are consumed in this order (`bmi`, `hb`, `mchc`, `plt`, the 51 extra `plt` draws, `pt`, `ptt`), consecutive in one stream.
- **Cells reproduced (`python replay.py`):** `bmi` 300, `hb` 300, `mchc` 300, `plt` 300 (all 51 rows with `sleep_cat` "8-11h" take the extra 300 + 90 z draws), `pt` 264, `ptt` 264: 1,728 in all. Values equal the generated number rounded to the printed digits (1 decimal for `bmi`, 2 for `hb`, `mchc`, `pt`, `ptt`, 0 for `plt`).
- **`bmi` lower bound.** Row 202 would be 12.30; the file has 15.0, so the generated values are bounded below at 15. The file's maximum is 32.5 and the largest unbounded draw rounds to 32.5, so an upper bound cannot be told apart.
- **Group adjustments.** All 72 smokers in rows 1–300 have `mchc` = draw + 0.6; their `hb` is the draw + 1.3 (male) or + 0.9 (female). The sex used for `hb` is the one implied by the `rs.random_sample` draw (Male if u < 0.48), not always the `gender` label (see below).
- **`gender` (not claimed).** 299 of 300 labels equal "Male if u < 0.48". The cut-off 0.48 is fitted: any value between 0.4777 and 0.4800 works.
- **Not drawn from the stream:** the other categorical columns (`age_group`, `khat`, `sleep_cat`, `smoking`) and the `*_abn` flags. See "Not explained".
- Run `python replay.py`; it writes `compare.csv` and ends with:

```
1728 of 1728 claimed cells reproduced.
```

## Published vs generated values

Eight of the 300 compared rows, from `compare.csv` (`row` 1 is the first data row; `diff` columns are in `compare.csv`). Rows 12 and 202 are "Weekly" rows: their `pt` and `ptt` are not reproduced (see "Not explained"). Row 202's `bmi` is the bounded value.

<table>
<tr><th rowspan="2">row</th><th rowspan="2">smoking / khat / sleep_cat</th><th colspan="2">bmi</th><th colspan="2">hb</th><th colspan="2">mchc</th><th colspan="2">plt</th><th colspan="2">pt</th><th colspan="2">ptt</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>Non-smoker / Never / 4-7h</td><td>21.9</td><td>21.9</td><td>12.59</td><td>12.59</td><td>31.61</td><td>31.61</td><td>372</td><td>372</td><td>12.49</td><td>12.49</td><td>39.31</td><td>39.31</td></tr>
<tr><td>2</td><td>Non-smoker / Daily / 4-7h</td><td>20.5</td><td>20.5</td><td>14.18</td><td>14.18</td><td>30.94</td><td>30.94</td><td>267</td><td>267</td><td>12.18</td><td>12.18</td><td>33.44</td><td>33.44</td></tr>
<tr><td>3</td><td>Non-smoker / Never / 4-7h</td><td>21.1</td><td>21.1</td><td>13.56</td><td>13.56</td><td>33.95</td><td>33.95</td><td>395</td><td>395</td><td>12.45</td><td>12.45</td><td>31.48</td><td>31.48</td></tr>
<tr><td>4</td><td>Non-smoker / Never / 4-7h</td><td>22.2</td><td>22.2</td><td>10.8</td><td>10.80</td><td>33.78</td><td>33.78</td><td>338</td><td>338</td><td>12.93</td><td>12.93</td><td>31.49</td><td>31.49</td></tr>
<tr><td>12</td><td>Smoker / Weekly / 4-7h</td><td>23.2</td><td>23.2</td><td>16.71</td><td>16.71</td><td>32.47</td><td>32.47</td><td>244</td><td>244</td><td>12.23</td><td>12.20</td><td>38.65</td><td>33.81</td></tr>
<tr><td>14</td><td>Non-smoker / Occasionally / 4-7h</td><td>20.7</td><td>20.7</td><td>14.54</td><td>14.54</td><td>31.37</td><td>31.37</td><td>423</td><td>423</td><td>12.4</td><td>12.40</td><td>29.75</td><td>29.75</td></tr>
<tr><td>202</td><td>Non-smoker / Weekly / 4-7h</td><td>15</td><td>15.0</td><td>12.95</td><td>12.95</td><td>32.55</td><td>32.55</td><td>276</td><td>276</td><td>13.7</td><td>12.21</td><td>35.48</td><td>30.91</td></tr>
<tr><td>300</td><td>Non-smoker / Never / 8-11h</td><td>19.9</td><td>19.9</td><td>11.76</td><td>11.76</td><td>32.05</td><td>32.05</td><td>266</td><td>266</td><td>11.73</td><td>11.73</td><td>31.46</td><td>31.46</td></tr>
</table>


## Supporting observations (`python checks.py`)

1. **Second half differs.** Rows 301–600 have far smaller spread than rows 1–300 (SD: `bmi` 1.2 vs 3.2, `hb` 1.1 vs 1.4, `mchc` 0.36 vs 1.0, `plt` 9.0 vs 61, `pt` 0.51 vs 0.97, `ptt` 1.6 vs 3.4) and few distinct values (`plt` 9, `mchc` 11, `pt` 13, `ptt` 20, `hb` 26). Their abnormal flags: `mchc_abn` 0 and `plt_abn` 0 of 300 (rows 1–300: 100 and 3), `hb_abn` 1 (rows 1–300: 53).
2. **Paper vs file.** The paper's Table 1 has N = 552 (144 smokers, 408 never-smokers, 326 men, BMI 23.2 ± 3.1, 54 daily khat chewers). The file has 600 rows: 139 smokers, 461 non-smokers, 289 men, BMI 23.9 ± 2.5, 83 daily chewers. Rows 1–300 alone give BMI 23.2 ± 3.2. Table 2 reports 6 anemia cases in smokers and 138 in never-smokers; the file has 3 (of 139) and 51 (of 461) `hb_abn` flags. The file has no column for age in years, parental education, asset index, food security, diet or university.
3. **Flags vs stated cut-offs.** Methods define anemia as hemoglobin < 13 (men) / < 12 (women), hypochromia as MCHC < 32, thrombocytopenia as platelets < 150, PT > 14 and PTT > 38. The file's `mchc_abn` and `plt_abn` follow the stated rules in 600 and 599 rows of 600. `pt_abn` follows "PT > 14" in 85% (rows 1–300) and 84% (rows 301–600); `ptt_abn` follows "PTT > 38" in 82% and 78%, and follows "PTT > 35" in 99% and 100%.
4. **Indicator columns** (`khat_weekly`, `khat_never`, `sleep_long`, `non_smoker`) equal the categorical columns in 599–600 of 600 rows.
5. **`bmi` = 15.0.** One row in rows 1–300 (row 202), none in rows 301–600 (minimum 21.5).

## Not explained

- **`pt` and `ptt` on rows with `khat` = "Weekly"** (36 rows in 1–300, 72 cells). Published minus generated is +1.3 on average for `pt` (up to 2.7) and +4.3 for `ptt` (1.0 to 8.3); only 1 of 36 `pt` cells is within rounding. `rngdetect screen` of these 36 `pt` and `ptt` values and offsets (`screen/out_weekly/`, CPU, default matchers) found no generator match, so their source is unknown. Perhaps they were edited by hand or drawn in another way.
- **The first 615 words** of the stream (1 word plus 307 doubles) before the `gender` draws. They could come from earlier draws, for example of other categorical columns, but the other categorical columns could not be matched to any stream position (`age_group`, `smoking`, `khat`, `sleep_cat`, with or without conditioning on sex).
- **Row 14** (spreadsheet row 15): `gender` is "Female" but the draw says Male; its `hb` (14.54) equals the male recipe, so the label may have been changed after `hb` was made.
- **The `*_abn` flags** follow the stated cut-offs only partly (observation 3); their rule is not reproduced.
- **Rows 301–600.** No match: `rngdetect screen` of these six columns (300 values each) against all indexed generators and seeds, default matchers, reported no hit (`screen/out_rows_301_600/`; a first run with `--deep` timed out after 600 s with no hits and was discarded).
- **Where the generated half came from, and why rows 301–600 differ.**  Nothing in the paper or the file says.

## Open checks

- The OSF repository (https://doi.org/10.17605/OSF.IO/8RV29) named in Data Availability and the supplementary R scripts (S3 File, S8 File) were not downloaded and not compared with S1 Data.
- The paper's Table 3 and the regression results were not recomputed because the file lacks the covariates used (age, university).
- No earlier version (thesis, preprint) was found or searched for by the screening step.
- The `hb` smoker offsets (+0.9 / +1.3) and the `gender` cut-off were fitted from the file, not known in advance.

## Technical notes

- `RandomState(42)` is the legacy NumPy Mersenne Twister. `rs.normal(m, s, n)` equals `m + s * standard_normal`, and the polar method's cached second value carries over from one call to the next (the 51 extra `plt` draws are an odd count and the next call starts from the cached value).
- 1,215 raw 32-bit words are consumed before the first `bmi` draw: 615 unexplained words, then 300 doubles (600 words) for `gender`. In the screen's own notation the first `bmi` value is stream position 492 of `numpy_legacy:normal:odd:w1`, seed 42; `hb` starts at 792, `mchc` at 1092, `plt` at 1392, the 51 extra `plt` draws at 1692, `pt` at 1743 and `ptt` at 2043.
- The paper says R was used for analysis (S3 File), but the stream is NumPy's legacy generator: R's `set.seed(42)` produces a different stream, so there is no `replay.R`.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, with the article's supplementary spreadsheet, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'bmi' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(23, 3, 792)` | — | 492–791 | 299 of 299 |
| F1B2 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 1785)` | — | 1760–1784 | 24 of 24 |
| F1B3 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2158)` | — | 2135–2157 | 23 of 23 |
| F1B4 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 1858)` | — | 1835–1857 | 23 of 23 |
| F1B5 | , column 'mchc' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32.4, 0.9, 1392)` | — | 1372–1391 | 20 of 20 |
| F1B6 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2235)` | — | 2216–2234 | 19 of 19 |
| F1B7 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 1935)` | — | 1916–1934 | 19 of 19 |
| F1B8 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2193)` | — | 2176–2192 | 17 of 17 |
| F1B9 | , column 'mchc' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32.4, 0.9, 1345)` | — | 1328–1344 | 17 of 17 |
| F1B10 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 1893)` | — | 1876–1892 | 17 of 17 |
| F1B11 | , column 'plt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(290, 60, 1584)` | — | 1568–1583 | 16 of 16 |
| F1B12 | , column 'plt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(290, 60, 1642)` | — | 1626–1641 | 16 of 16 |
| F1B13 | , column 'plt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(290, 60, 1613)` | — | 1599–1612 | 14 of 14 |
| F1B14 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2270)` | — | 2256–2269 | 14 of 14 |
| F1B15 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 1970)` | — | 1956–1969 | 14 of 14 |
| F1B16 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2073)` | — | 2060–2072 | 13 of 13 |
| F1B17 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2115)` | — | 2102–2114 | 13 of 13 |
| F1B18 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2296)` | — | 2283–2295 | 13 of 13 |
| F1B19 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2310)` | — | 2297–2309 | 13 of 13 |
| F1B20 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 1815)` | — | 1802–1814 | 13 of 13 |
| F1B21 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 1996)` | — | 1983–1995 | 13 of 13 |
| F1B22 | , column 'pt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(12.5, 0.8, 2010)` | — | 1997–2009 | 13 of 13 |
| F1B23 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2054)` | — | 2043–2053 | 11 of 11 |
| F1B24 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2085)` | — | 2074–2084 | 11 of 11 |
| F1B25 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2282)` | — | 2271–2281 | 11 of 11 |
| F1B26 | , column 'mchc' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32.4, 0.9, 1137)` | — | 1126–1136 | 11 of 11 |
| F1B27 | , column 'ptt' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(32, 3, 2335)` | — | 2325–2334 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PLOS-One-2026-PMC13132244-10.1371--journal.pone.0348146-healthy-smoker-anemia-yemen.csv` | S1 Data as published (600 rows, the paper's column names) |
| `replay.py` | regenerates rows 1–300 with NumPy only; writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | published, generated (exact) and diff for rows 1–300 of `bmi`, `hb`, `mchc`, `plt`, `pt`, `ptt`, and the gender label |
| `checks.py` | consistency checks that need no generator |
| `screen/` | inputs and outputs of `rngdetect screen` on rows 301–600 and on the Weekly-row `pt`/`ptt` values |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) received no specific funding for this work."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
