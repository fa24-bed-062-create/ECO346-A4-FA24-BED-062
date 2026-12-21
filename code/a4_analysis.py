"""ECO346 A4 - foreign remittances across Pakistan's districts (PSLM 2019-20)
Reads everything straight from the course repo (no local copies)."""
import io, warnings, requests
import numpy as np, pandas as pd, geopandas as gpd, mapclassify as mc
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm, Normalize
from matplotlib.patches import Patch
warnings.filterwarnings("ignore")

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data"
REG_N = 62                                   # last three digits of FA24-BED-062
PROJ = "+proj=aea +lat_1=25 +lat_2=35 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m"
PROJ_TXT = "Albers equal-area conic (std. parallels 25N/35N, centre 70E)"

# ---------- read ----------
g = gpd.read_file(io.BytesIO(requests.get(B + "/geo/pak_districts_pslm2019.gpkg").content))
h = pd.read_csv(B + "/pslm_hh_subset.csv")
codes = pd.read_csv(B + "/geo/pslm2019_district_codes.csv")
h = h[h.hh_inc_remit_for.notna()].copy()             # missing values left out of every share
h["rem"] = (h.hh_inc_remit_for > 0).astype(float)

# ---------- Q1 ----------
def wshare(x): return pd.Series({"share": 100*np.average(x.rem, weights=x.hhweight), "n": len(x)})
d = h.groupby("dist_code").apply(wshare).reset_index()
m = g.merge(d, on="dist_code", how="left").to_crs(PROJ)
print("Q1 map units with value:", m.share.notna().sum(), "| n<50:", (d.n < 50).sum(),
      "| share==0:", (d.share == 0).sum())

# ---------- Q2 ----------
s = d.share.values
q5 = mc.Quantiles(s, k=5); print("Q2 quantile breaks (upper bounds):", np.round(q5.bins, 3), q5.counts)
fj = mc.FisherJenks(s, k=5); fj_bins = fj.bins; print("Q2 Jenks breaks:", np.round(fj_bins, 3), fj.counts)
CUSTOM_UP = [0, 5, 10, 20, np.inf]        # class 1 = exactly zero; then (0,5], (5,10], (10,20], >20
def custom_class(v): return 0 if v == 0 else int(np.searchsorted(CUSTOM_UP[1:], v, side="left")) + 1
cust = np.array([custom_class(v) for v in s]); print("custom class counts:", np.bincount(cust))
m["fj"] = m.share.apply(lambda v: np.nan if pd.isna(v) else int(np.searchsorted(fj_bins, v, side="left")))
m["cust"] = m.share.apply(lambda v: np.nan if pd.isna(v) else custom_class(v))
pal = ["#ffffcc", "#fed98e", "#fe9929", "#d95f0e", "#7f2704"]   # light -> dark
cm = ListedColormap(pal)
def draw(ax, col, labels, title):
    m[m[col].notna()].plot(column=col, cmap=cm, vmin=0, vmax=4, edgecolor="white", linewidth=.2, ax=ax)
    m[m[col].isna()].plot(ax=ax, color="#bdbdbd", edgecolor="white", linewidth=.2)
    low = m[m.n < 50]; low.plot(ax=ax, facecolor="none", edgecolor="black", hatch="////", linewidth=.3)
    ax.set_title(title, fontsize=9); ax.axis("off")
    for _, r in m[m[col].isna()].iterrows():
        c = r.geometry.representative_point(); ax.annotate("not surveyed", (c.x, c.y), fontsize=5, ha="center", color="black")
    hand = [Patch(fc=pal[i], ec="grey", label=labels[i]) for i in range(5)]
    hand += [Patch(fc="#bdbdbd", label="Not surveyed (GB, AJK, 5 Balochistan districts)"),
             Patch(fc="white", ec="black", hatch="////", label="Fewer than 50 households")]
    ax.legend(handles=hand, title="% households receiving foreign remittances", fontsize=6.5,
              title_fontsize=7, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=2, frameon=False)
cl = ["0 (exactly zero)", "0-5", "5-10", "10-20", "> 20"]
fb = np.r_[s.min(), fj_bins]; jl = [f"{fb[i]:.1f}-{fb[i+1]:.1f}" for i in range(5)]
fig, ax = plt.subplots(1, 2, figsize=(13, 7))
draw(ax[0], "cust", cl, "Own classification (zero as its own class)")
draw(ax[1], "fj", jl, "Fisher-Jenks, 5 classes")
fig.suptitle("Households receiving foreign remittances by district, PSLM 2019-20 (survey-weighted, hhweight)\n"
             f"Source: PBS PSLM 2019-20 / course repository. Projection: {PROJ_TXT}", fontsize=10)
fig.savefig("figures/fig2_district_maps.svg", bbox_inches="tight"); plt.close(fig)

# ---------- Q3 ----------
hp = h.merge(g[["dist_code", "pslm_prov"]], on="dist_code")
pn = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}
ps = hp.groupby("pslm_prov").apply(lambda x: 100*np.average(x.rem, weights=x.hhweight))
print("Q3 provincial shares:", ps.round(1).to_dict())
m["pshare"] = m.pslm_prov.map(ps)
vmax = float(np.nanmax(m.share)); norm = Normalize(0, vmax)
fig, ax = plt.subplots(1, 2, figsize=(13, 7))
for a, col, t in [(ax[0], "pshare", "Province (4 PSLM provinces)"), (ax[1], "share", "District (126 districts)")]:
    m[m[col].notna()].plot(column=col, cmap="OrRd", norm=norm, edgecolor="white", linewidth=.2, ax=a)
    m[m[col].isna()].plot(ax=a, color="#bdbdbd", edgecolor="white", linewidth=.2)
    a.set_title(t, fontsize=9); a.axis("off")
sm = plt.cm.ScalarMappable(norm=norm, cmap="OrRd")
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=.04, pad=.02)
cb.set_label("% households receiving foreign remittances (same scale on both maps). Gray = not surveyed")
fig.suptitle("Foreign remittances: province vs district, PSLM 2019-20 (survey-weighted)\n"
             f"Source: PBS PSLM 2019-20 / course repository. Projection: {PROJ_TXT}", fontsize=10)
fig.savefig("figures/fig3_province_vs_district.svg", bbox_inches="tight"); plt.close(fig)

# ---------- Q4 ----------
k = ((REG_N - 1) % 126) + 1; fd = codes.iloc[k - 1]
row = d[d.dist_code == fd.dist_code].iloc[0]
cls = int(np.searchsorted(fj_bins, row.share, side="left")) + 1
print(f"Q4 k={k} focus={fd.pslm_name} code={fd.dist_code} share={row.share:.3f} n={int(row.n)} FJ class={cls}")

# ---------- Q5 redesign: caterpillar with CIs (Kish effective n, Wilson interval) ----------
def ci(x):
    w = x.hhweight; p = np.average(x.rem, weights=w); ne = w.sum()**2 / (w**2).sum(); z = 1.96
    den = 1 + z*z/ne; c = (p + z*z/(2*ne))/den; hw = z*np.sqrt(p*(1-p)/ne + z*z/(4*ne*ne))/den
    return pd.Series({"p": 100*p, "lo": 100*(c-hw), "hi": 100*(c+hw), "n": len(x), "ne": ne})
cd = hp.groupby("dist_code").apply(ci).reset_index().merge(g[["dist_code", "district", "pslm_prov"]], on="dist_code")
cd = cd.sort_values("p").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(7, 14))
col = np.where(cd.n < 50, "#d95f02", "#1b7837")
ax.hlines(cd.index, cd.lo, cd.hi, color=col, lw=1)
ax.scatter(cd.p, cd.index, c=col, s=10, zorder=3)
foc = cd.index[cd.dist_code == fd.dist_code][0]
ax.scatter(cd.p[foc], foc, s=60, facecolor="none", edgecolor="black", zorder=4)
ax.set_yticks(cd.index[::3]); ax.set_yticklabels(cd.district[::3], fontsize=6)
ax.set_xlabel("% households receiving foreign remittances (95% interval)")
ax.set_title("District remittance shares with uncertainty, PSLM 2019-20\n"
             "Source: PBS PSLM 2019-20 (survey-weighted). Orange = fewer than 50 households; ring = focus district\n"
             "Wilson interval on Kish effective sample size; ignores PSU clustering, so intervals are optimistic", fontsize=7)
fig.savefig("figures/fig5_redesign_intervals.svg", bbox_inches="tight"); plt.close(fig)
cd.to_csv("district_ci.csv", index=False)
print("Rajanpur CI:", cd[cd.dist_code == fd.dist_code][["p", "lo", "hi", "n", "ne"]].round(2).to_dict("records"))
print("n<50 with CI:", cd[cd.n < 50][["district", "p", "lo", "hi", "n"]].round(1).to_string())
