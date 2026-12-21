# ECO346 Assignment 4: Foreign Remittances across Pakistan's Districts

**Student:** FA24-BED-062 | **Section:** B | **Language:** Python
**Data:** PSLM 2019–20 household file, district map and district codes, all read directly from the course repository (`raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`).
**Code:** [`code/a4_analysis.py`](code/a4_analysis.py) (run top to bottom; produces every number and figure below).

A household receives foreign remittances if `hh_inc_remit_for > 0`. Households with a missing value (19 of 19,556) are left out of every share. All shares are survey-weighted with `hhweight`. Maps use an Albers equal-area conic projection (standard parallels 25°N and 35°N, centre 70°E).

---

## Question 1: District shares and the join

| Item | Result |
|---|---|
| Districts with a computed share | 126 |
| Map units that receive a value (join on `dist_code`) | **126** (of 133 units) |
| Districts with fewer than 50 households | **7** |
| Districts with a share of exactly zero | **43** |

The 7 map units without data are Gilgit-Baltistan, Azad Jammu and Kashmir, and the five unsurveyed Balochistan districts (Panjgur, Jhal Magsi, Chagai, Zhob, Musakhel).
The 7 districts under 50 households are Sherani (26), Duki (37), Shaheed Sikandar Abad (37), Lasbela (43), Kohlu (44), Awaran (46) and Gwadar (49).

---

## Question 2: When quantiles break down

**2.1 Five-class quantile breaks** (upper bounds, % of households)

| Class | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Upper break | 0.000 | 0.771 | 3.619 | 9.570 | 37.683 |
| Districts | 43 | 8 | 25 | 25 | 25 |

**What goes wrong and why:**
> The first quantile break is exactly zero because 43 districts have a zero remittance share. This is much larger than the roughly 25 districts expected in each of five equal-count classes. Since all 43 districts have the same value, they cannot be split across different classes without separating identical observations. As a result, the first class contains 43 districts and the next contains only 8. The ties at zero therefore prevent five balanced quantile groups.

**2.2 Maps** (same palette on both; gray = not surveyed; hatching = fewer than 50 households)

![District maps](figures/fig2_district_maps.svg)

| Map | Class 1 | Class 2 | Class 3 | Class 4 | Class 5 |
|---|---|---|---|---|---|
| **Own classification** (upper breaks) | 0 (exactly zero) | 5 | 10 | 20 | 37.683 |
| Districts | 43 | 38 | 20 | 16 | 9 |
| **Fisher–Jenks** (upper breaks) | 2.746 | 8.390 | 15.844 | 25.892 | 37.683 |
| Districts | 71 | 28 | 16 | 6 | 5 |

My classification puts exactly-zero districts in their own class, then uses the cut points 0–5, 5–10, 10–20 and above 20 (right-closed). Fisher–Jenks (5 classes, from `mapclassify`) minimizes within-class variance; its lowest class starts at 0.

**2.3 Defence of my classification (max 80 words):**
> I prefer my classification because zero has a clear meaning: no receiving households were observed in that district. Keeping zero separate avoids combining it with small but positive shares, as Fisher–Jenks does in its first class of 71 districts. The rounded cut points (5, 10 and 20) are also easier to explain and compare. Fisher–Jenks has the advantage of following natural gaps in the data, but it hides the important zero-versus-positive distinction.

---

## Question 3: Province against district

**3.1 Weighted provincial shares** (Islamabad grouped with Punjab, using `pslm_prov`)

| Province | Share of households receiving foreign remittances |
|---|---|
| Khyber Pakhtunkhwa | **12.7%** |
| Punjab (incl. Islamabad) | **5.6%** |
| Sindh | **0.3%** |
| Balochistan | **0.4%** |

**3.2 Province and district maps on one color scale**

![Province vs district](figures/fig3_province_vs_district.svg)

**3.3 What the province map hides (max 80 words):**
> The province map hides substantial differences between districts within the same province. Punjab’s average is 5.6%, but Gujrat is much higher at 29.1% and Sialkot reaches 15.8%. Similarly, Khyber Pakhtunkhwa averages 12.7%, while Hangu is 37.7%, Kurram 36.1% and Swat 30.0%. A single provincial value therefore conceals local concentrations and makes districts with very different experiences appear similar.

---

## Question 4: Focus district

Registration number FA24-BED-**062** gives N = 62 and k = ((62 − 1) mod 126) + 1 = 62. The 62nd district in `pslm2019_district_codes.csv` is **Rajanpur** (code 230).

| Item | Result |
|---|---|
| Share receiving foreign remittances | **6.6%** (6.553) |
| Households in the file | **160** |
| Fisher–Jenks class (1 = lowest) | **2** (range 2.7–8.4) |

**Does a zero share mean no household receives money from abroad? (max 80 words):**
> No. A zero share describes the surveyed sample, not every household in the district. A small sample may miss a relatively rare event, so zero does not prove that no household receives remittances. This caution is especially important in districts with fewer than 50 households. Rajanpur has 160 households and a positive weighted share of 6.6%, so the survey records remittance receipt there, although the estimate still has sampling uncertainty.

---

## Question 5: Critique and redesign

**Three weaknesses of my Fisher–Jenks map (Chapter 7 checklist):**
1. The five Fisher–Jenks classes combine zero and small positive shares in the lowest class, hiding the meaningful difference between no observed recipients and some observed recipients.
2. The map gives each district a colour class but does not show its sample size. Estimates based on very small samples can therefore look as reliable as estimates based on many households.
3. Five classes simplify the data and hide variation within each class. Districts with noticeably different shares may receive the same colour, while small changes near a class boundary can produce a different colour.

**Redesigned figure:** district shares with 95% intervals, sorted, with districts under 50 households in orange and Rajanpur ringed. Intervals use a Wilson interval on the Kish effective sample size and ignore PSU clustering, so they are somewhat optimistic.

![Redesign](figures/fig5_redesign_intervals.svg)

**What the redesign shows that the original hides, and what it gives up (max 150 words):**
> The redesigned dot plot shows the district estimates in rank order and adds 95% intervals, making uncertainty and sample-size concerns easier to see. All seven districts with fewer than 50 households have a zero point estimate, but their intervals extend as high as approximately 8–21%, showing that zero is not precise evidence of no remittance receipt. Rajanpur’s estimate is 6.6%, with an interval of about 3.6–11.6%. The redesign therefore reveals uncertainty that the Fisher–Jenks colours conceal. However, it gives up the map’s geographic context, so neighbouring patterns and regional clusters are harder to identify.

---

## Reproducing

```bash
pip install geopandas mapclassify pandas matplotlib requests pyogrio
python code/a4_analysis.py
```
Figures are written to `figures/` as SVG.
