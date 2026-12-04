# =====================================================================================
#  Texture analysis of ONE UAV hyperspectral image, plot level (Ma et al., 2026; methodology v3, Steps C3, D1, D3, 1.5)
#  Output: the selected texture features (TF1-TF6 + TTFI) of each of the 48 plots.
#  Everything that is LEARNED (PCA, grey-level range, z-score constants, |r| filter, mRMR, TTFI formula)
#  uses the 33 TRAINING plots only; the 15 test plots only receive the fixed transforms.
#  Run the steps in order (one notebook cell per step, or the whole file at once).
#  No treatment file is needed: the 2025-26 field design is typed in Step 0.
# =====================================================================================

# ===== Step 0: your files and settings (only these 4 paths to check) =====
HDR_FILE   = r"D:\Coalighned\24_02_2026\subset_200526.hdr"
ROI_FILE   = r"D:\Coalighned\24_02_2026\48_plot_roi_new.xml"
DI_FILE    = r"D:\Animesh\UAV_HX_features\DI_plot.xlsx"     # plot disease index: a column 'plot' and a column 'DI' (.xlsx or .csv)
OUT_DIR    = r"D:\Animesh\UAV_HX_features\24_02_26\textural features"
DATE_LABEL = "24_02_26"            # if the DI file also has a 'date' column, only rows with this date are used

# If you have no DI file, type the 48 plot DI values here instead, e.g. DI_VALUES = {1: 0, 2: 0, ..., 48: 35.2}
DI_VALUES = {}

# field design 2025-26 (from treatment_detail.xlsx): plot -> (sowing date, variety, block); C = healthy control
PLOT_TABLE = {
    1: ("D4", "V2", "C"), 2: ("D2", "V2", "C"), 3: ("D1", "V3", "C"), 4: ("D3", "V1", "C"), 5: ("D1", "V2", "C"), 6: ("D4", "V3", "C"),
    7: ("D1", "V1", "C"), 8: ("D2", "V3", "C"), 9: ("D2", "V1", "C"), 10: ("D3", "V3", "C"), 11: ("D3", "V2", "C"), 12: ("D4", "V1", "C"),
    13: ("D1", "V2", "R3"), 14: ("D4", "V1", "R3"), 15: ("D3", "V1", "R3"), 16: ("D2", "V3", "R3"), 17: ("D3", "V2", "R3"), 18: ("D4", "V2", "R3"),
    19: ("D2", "V2", "R3"), 20: ("D4", "V3", "R3"), 21: ("D3", "V3", "R3"), 22: ("D2", "V1", "R3"), 23: ("D1", "V3", "R3"), 24: ("D1", "V1", "R3"),
    25: ("D1", "V3", "R2"), 26: ("D4", "V2", "R2"), 27: ("D2", "V3", "R2"), 28: ("D4", "V1", "R2"), 29: ("D3", "V3", "R2"), 30: ("D1", "V2", "R2"),
    31: ("D2", "V1", "R2"), 32: ("D3", "V2", "R2"), 33: ("D4", "V3", "R2"), 34: ("D1", "V1", "R2"), 35: ("D2", "V2", "R2"), 36: ("D3", "V1", "R2"),
    37: ("D3", "V1", "R1"), 38: ("D1", "V3", "R1"), 39: ("D2", "V2", "R1"), 40: ("D2", "V3", "R1"), 41: ("D1", "V1", "R1"), 42: ("D1", "V2", "R1"),
    43: ("D2", "V1", "R1"), 44: ("D3", "V2", "R1"), 45: ("D4", "V2", "R1"), 46: ("D4", "V3", "R1"), 47: ("D4", "V1", "R1"), 48: ("D3", "V3", "R1")}
TEST_PLOTS = [1, 4, 5, 8,                                  # healthy: 4 of 12
              13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48]  # inoculated: 11 of 36  (methodology Step D1)
DAS_THIS_DATE = {"D1": 77, "D2": 68, "D3": 59, "D4": 46}   # days after sowing on 24 Feb 2026
FLOWERING_THIS_DATE = {"D1V1", "D1V2", "D1V3", "D2V1", "D2V2", "D2V3", "D3V1"}   # the others are vegetative

N_PCS, LEVELS = 3, 64                                      # PC1-PC3, 64 grey levels
DIRECTIONS = [(0, 1), (-1, 1), (-1, 0), (-1, -1)]          # 0, 45, 90, 135 degrees, distance 1
MEASURES = ["mean", "variance", "homogeneity", "contrast", "dissimilarity", "entropy", "ASM", "correlation"]
R_LIMIT, N_TF = 0.9, 6                                     # |r| > 0.9 filter; TF1-TF6
PCA_ROW_STEP, PCA_MAX_PER_PLOT, SEED = 3, 4000, 42

import re, json, itertools, warnings
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_selection import mutual_info_regression
warnings.filterwarnings("ignore", category=RuntimeWarning)

for name, f in [("HDR_FILE", HDR_FILE), ("ROI_FILE", ROI_FILE)]:
    if not Path(f).is_file():
        raise FileNotFoundError(f"{name} not found: {f}  -> correct the path in Step 0")
HAVE_DI = bool(DI_VALUES) or Path(DI_FILE).is_file()
if not HAVE_DI:
    print(f"NOTE: DI file not found ({DI_FILE}) and DI_VALUES is empty.\n"
          "      Steps 1-4 (texture of all 48 plots) will run; the selection (Steps 5-11) needs DI.")
OUT = Path(OUT_DIR)
OUT.mkdir(parents=True, exist_ok=True)
print("outputs ->", OUT)

# ===== Step 1: plot table and the 7:3 split by whole plots  -> 01_plot_split.csv =====
tr = pd.DataFrame([(p, *v) for p, v in PLOT_TABLE.items()], columns=["plot", "sowing", "variety", "block"])
tr["group"] = np.where(tr["block"] == "C", "healthy", "inoculated")
tr["treatment"] = tr["sowing"] + tr["variety"]
tr["DAS"] = tr["sowing"].map(DAS_THIS_DATE)
tr["stage"] = np.where(tr["treatment"].isin(FLOWERING_THIS_DATE), "F", "V")
tr["split"] = np.where(tr["plot"].isin(TEST_PLOTS), "TEST", "TRAIN")

test = tr[tr["split"] == "TEST"]
assert len(tr) == 48 and tr["plot"].is_unique, "48 different plots expected"
assert (test["group"] == "healthy").sum() == 4 and (test["group"] == "inoculated").sum() == 11
assert set(test["sowing"]) == {"D1", "D2", "D3", "D4"} and set(test["variety"]) == {"V1", "V2", "V3"}
tr.to_csv(OUT / "01_plot_split.csv", index=False)
TRAIN_PLOTS = set(tr.loc[tr["split"] == "TRAIN", "plot"])
print(tr.groupby(["split", "group"]).size().unstack(), "\nTEST plots:", sorted(TEST_PLOTS))

# ===== Step 2: open the image, read the 48 plot polygons  -> 02_plot_pixel_counts.csv =====
def read_header(path):
    text = Path(path).read_text(errors="ignore")
    h = {}
    for m in re.finditer(r"^\s*([\w ]+?)\s*=\s*(\{[^}]*\}|[^\n\r]*)", text, re.M):
        h[m.group(1).strip().lower()] = m.group(2).strip().strip("{}").strip()
    return h

h = read_header(HDR_FILE)
samples, lines, bands = int(h["samples"]), int(h["lines"]), int(h["bands"])
dtype = np.dtype({1: "u1", 2: "i2", 3: "i4", 4: "f4", 5: "f8", 12: "u2"}[int(h["data type"])])
dtype = dtype.newbyteorder(">" if h.get("byte order", "0") == "1" else "<")
interleave = h["interleave"].lower()
wl = np.array([float(v) for v in h["wavelength"].split(",") if v.strip()])
mi = [v.strip() for v in h["map info"].split(",")]
refx, refy, x0, y0, dx, dy = (float(v) for v in mi[1:7])
base = Path(HDR_FILE).with_suffix("")
data_file = next(p for p in [base] + [base.with_suffix(e) for e in (".dat", ".img", ".bil")] if p.is_file())
shape = {"bil": (lines, bands, samples), "bsq": (bands, lines, samples), "bip": (lines, samples, bands)}[interleave]
mm = np.memmap(data_file, dtype=dtype, mode="r", shape=shape, offset=int(h.get("header offset", 0)))

def read_block(r0, r1, c0, c1, step=1):
    """(rows, cols, bands) float32 of one plot window"""
    if interleave == "bil":
        return np.asarray(mm[r0:r1:step, :, c0:c1], dtype=np.float32).transpose(0, 2, 1)
    if interleave == "bsq":
        return np.asarray(mm[:, r0:r1:step, c0:c1], dtype=np.float32).transpose(1, 2, 0)
    return np.asarray(mm[r0:r1:step, c0:c1, :], dtype=np.float32)

def read_rois(path):
    rois = []
    for k, reg in enumerate(ET.parse(path).getroot().iter("Region"), start=1):
        name = reg.get("name", f"ROI #{k}")
        polys = [np.array(c.text.split(), float).reshape(-1, 2) for c in reg.iter("Coordinates")]
        num = re.search(r"(\d+)\s*$", name)
        rois.append({"plot": int(num.group(1)) if num else k, "roi_name": name, "polygons": polys})
    return rois

def inside_polygon(px, py, poly):
    inside = np.zeros(px.shape, bool)
    x, y = poly[:, 0], poly[:, 1]
    j = len(poly) - 1
    for i in range(len(poly)):
        dyy = (y[j] - y[i]) if y[j] != y[i] else 1e-30
        inside ^= ((y[i] > py) != (y[j] > py)) & (px < (x[j] - x[i]) * (py - y[i]) / dyy + x[i])
        j = i
    return inside

def plot_window(roi, pad=2):
    """pixel window around the plot and the polygon mask inside it (part outside the image is dropped)"""
    pix = [np.column_stack(((p[:, 0] - x0) / dx + refx - 1, (y0 - p[:, 1]) / dy + refy - 1)) for p in roi["polygons"]]
    allp = np.vstack(pix)
    c0, c1 = max(int(np.floor(allp[:, 0].min())) - pad, 0), min(int(np.ceil(allp[:, 0].max())) + pad, samples)
    r0, r1 = max(int(np.floor(allp[:, 1].min())) - pad, 0), min(int(np.ceil(allp[:, 1].max())) + pad, lines)
    if c1 - c0 < 3 or r1 - r0 < 3:
        return None, None
    cc, rr = np.meshgrid(np.arange(c0, c1) + 0.5, np.arange(r0, r1) + 0.5)
    mask = np.zeros(cc.shape, bool)
    for p in pix:
        mask |= inside_polygon(cc, rr, p)
    return (r0, r1, c0, c1), mask

def crop_pixels(blk):
    return np.all(np.isfinite(blk), 2) & np.any(blk != 0, 2)      # soil and grasses are 0 in your image

rois = read_rois(ROI_FILE)
counts = []
for roi in rois:
    win, poly = plot_window(roi)
    if win is None:
        counts.append({"plot": roi["plot"], "roi_name": roi["roi_name"], "n_plot_px": 0, "n_crop_px": 0}); continue
    blk = read_block(*win)
    counts.append({"plot": roi["plot"], "roi_name": roi["roi_name"], "n_plot_px": int(poly.sum()),
                   "n_crop_px": int((crop_pixels(blk) & poly).sum())})
counts = pd.DataFrame(counts)
counts.to_csv(OUT / "02_plot_pixel_counts.csv", index=False)
print(f"{samples} x {lines} pixels, {bands} bands ({wl.min():.0f}-{wl.max():.0f} nm); {len(rois)} plots in the ROI file")

# ===== Step 3: PCA of the crop pixels of the TRAINING plots -> PC1-PC3 and the 64-level range
#               -> 03_pca_model_train.npz, 03_pca_loadings_train.csv, 03_pca_explained_train.csv =====
rng = np.random.default_rng(SEED)
px_train = []
for roi in rois:
    if roi["plot"] not in TRAIN_PLOTS:
        continue
    win, poly = plot_window(roi)
    if win is None:
        continue
    blk = read_block(*win, PCA_ROW_STEP)
    px = blk[crop_pixels(blk) & poly[::PCA_ROW_STEP]]
    if len(px):
        px_train.append(px[rng.choice(len(px), min(len(px), PCA_MAX_PER_PLOT), replace=False)])
X = np.vstack(px_train).astype(np.float64)
pca_mean = X.mean(0)
val, vec = np.linalg.eigh(np.cov((X - pca_mean).T))
order = np.argsort(val)[::-1]
comps = vec[:, order[:N_PCS]].T
comps *= np.sign(comps[np.arange(N_PCS), np.argmax(np.abs(comps), 1)])[:, None]
explained = val[order[:N_PCS]] / val.sum()
pc_scores = (X - pca_mean) @ comps.T
lo, hi = np.percentile(pc_scores, 0.1, 0), np.percentile(pc_scores, 99.9, 0)
np.savez(OUT / "03_pca_model_train.npz", mean=pca_mean, components=comps, lo=lo, hi=hi, explained=explained, wavelength=wl)
pd.DataFrame(comps.T, columns=[f"PC{k + 1}" for k in range(N_PCS)]).assign(wavelength_nm=wl)[
    ["wavelength_nm"] + [f"PC{k + 1}" for k in range(N_PCS)]].to_csv(OUT / "03_pca_loadings_train.csv", index=False)
pd.DataFrame({"PC": [f"PC{k + 1}" for k in range(N_PCS)], "explained_variance_pct": explained * 100,
              "grey_level_low": lo, "grey_level_high": hi}).to_csv(OUT / "03_pca_explained_train.csv", index=False)
print(f"PCA on {len(X)} crop pixels of {len(px_train)} training plots: PC1-PC3 explain {np.round(explained * 100, 2)} %")

# ===== Step 4: GLCM texture (3x3 window, d = 1, 4 directions, symmetric) of ALL 48 plots
#               with the fixed training PCA -> 04_texture_24_features_all_plots.csv =====
def glcm_maps(q, use):
    """8 GLCM measures per pixel; only pairs of two crop pixels of the plot are counted"""
    H, W = q.shape
    qp = np.pad(q.astype(np.int32), 2, mode="edge")
    up = np.pad(use, 2, constant_values=False)
    win = lambda a, oy, ox: a[2 + oy:2 + oy + H, 2 + ox:2 + ox + W]
    per_dir = {m: [] for m in MEASURES}
    for ddy, ddx in DIRECTIONS:
        A, B, Wt = [], [], []
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                ny, nx = oy + ddy, ox + ddx
                if -1 <= ny <= 1 and -1 <= nx <= 1:
                    A.append(win(qp, oy, ox)); B.append(win(qp, ny, nx))
                    Wt.append(win(up, oy, ox) & win(up, ny, nx))
        I = np.stack(A + B).astype(np.float32)            # (i, j) and (j, i): symmetric GLCM
        J = np.stack(B + A).astype(np.float32)
        w = np.stack(Wt + Wt).astype(np.float32)
        n = w.sum(0); ok = n > 0; nn = np.where(ok, n, 1.0)
        mu = (w * I).sum(0) / nn
        var = (w * (I - mu) ** 2).sum(0) / nn
        d = I - J
        code = I * LEVELS + J
        cnt = ((code[:, None] == code[None, :]) * w[None, :]).sum(1)
        cnt = np.where(w > 0, cnt, 1.0)
        res = {"mean": mu, "variance": var,
               "homogeneity": (w / (1 + d ** 2)).sum(0) / nn,
               "contrast": (w * d ** 2).sum(0) / nn,
               "dissimilarity": (w * np.abs(d)).sum(0) / nn,
               "entropy": -(w * np.log(cnt / nn)).sum(0) / nn,
               "ASM": (w * cnt).sum(0) / nn ** 2,
               "correlation": np.where(var > 0, (w * (I - mu) * (J - mu)).sum(0) / nn / np.where(var > 0, var, 1), 1.0)}
        for k, v in res.items():
            per_dir[k].append(np.where(ok, v, np.nan))
    with np.errstate(all="ignore"):
        return {k: np.nanmean(np.stack(v), axis=0) for k, v in per_dir.items()}

rows = []
for roi in rois:
    win, poly = plot_window(roi)
    row = {"plot": roi["plot"]}
    if win is None:
        print(roi["roi_name"], "outside the image"); rows.append(row); continue
    blk = read_block(*win)
    crop = crop_pixels(blk)
    use = crop & poly
    if use.sum() == 0:
        print(roi["roi_name"], "no crop pixels"); rows.append(row); continue
    hh, ww, bb = blk.shape
    pcs = np.zeros((hh * ww, N_PCS), np.float32)
    pcs[crop.ravel()] = (blk.reshape(-1, bb)[crop.ravel()] - pca_mean) @ comps.T
    for k in range(N_PCS):
        q = np.clip(np.floor((pcs[:, k].reshape(hh, ww) - lo[k]) / (hi[k] - lo[k]) * LEVELS), 0, LEVELS - 1)
        maps = glcm_maps(q, use)
        for m in MEASURES:
            row[f"PC{k + 1}_{m}"] = float(np.nanmean(maps[m][use]))
    rows.append(row)
    print(f"plot {roi['plot']:2d}: {int(use.sum())} crop pixels")
tex = pd.DataFrame(rows)
FEATS = [f"PC{k + 1}_{m}" for k in range(N_PCS) for m in MEASURES]          # the 24 texture features
tex = tr[["plot", "split", "group", "block", "sowing", "variety", "treatment", "DAS", "stage"]].merge(tex, on="plot", how="left")
tex.to_csv(OUT / "04_texture_24_features_all_plots.csv", index=False)

# ===== Step 5: add the plot disease index (DI)  -> 05_texture_24_features_DI.csv =====
if not HAVE_DI:
    raise SystemExit(f"Texture of the 48 plots saved in {OUT / '04_texture_24_features_all_plots.csv'}.\n"
                     "Selection stopped: give DI_FILE or DI_VALUES in Step 0, then run again.")
if DI_VALUES:
    di = pd.DataFrame({"plot": list(DI_VALUES), "DI": list(DI_VALUES.values())})
else:
    di = pd.read_excel(DI_FILE) if DI_FILE.lower().endswith((".xlsx", ".xls")) else pd.read_csv(DI_FILE)
    di.columns = [str(c).strip() for c in di.columns]
    low = {c.lower(): c for c in di.columns}
    if "date" in low:
        di = di[di[low["date"]].astype(str).str.strip() == DATE_LABEL]
    plot_col = low.get("plot") or next(c for c in di.columns if "plot" in c.lower())
    di_col = low.get("di") or next(c for c in di.columns if c.lower() in ("pdi", "disease index", "di (%)", "di%"))
    di = di.rename(columns={plot_col: "plot", di_col: "DI"})[["plot", "DI"]]
di["plot"] = di["plot"].astype(int)
di["DI"] = pd.to_numeric(di["DI"], errors="coerce")
data = tex.merge(di, on="plot", how="left")
data.to_csv(OUT / "05_texture_24_features_DI.csv", index=False)
if data["DI"].isna().any():
    print("WARNING: no DI for plots", data.loc[data["DI"].isna(), "plot"].tolist())
train = data[(data["split"] == "TRAIN")].dropna(subset=FEATS + ["DI"]).copy()
print(f"training plots with texture and DI: {len(train)} of {len(TRAIN_PLOTS)}")

# ===== Step 6: one z-score with the TRAINING mean and SD (Step D3)
#               -> 06_zscore_constants_train.csv, 06_texture_24_features_zscore.csv =====
mu, sd = train[FEATS].mean(), train[FEATS].std(ddof=0).replace(0, 1)
z = data.copy()
z[FEATS] = (data[FEATS] - mu) / sd
pd.DataFrame({"feature": FEATS, "train_mean": mu.values, "train_sd": sd.values}).to_csv(OUT / "06_zscore_constants_train.csv", index=False)
z.to_csv(OUT / "06_texture_24_features_zscore.csv", index=False)
ztrain = z.loc[train.index]

# ===== Step 7: |r| > 0.9 filter on the TRAINING plots (greedy, ordered by |r| with DI)
#               -> 07_r09_filter_train.csv =====
y = ztrain["DI"]
relevance = ztrain[FEATS].corrwith(y).abs().fillna(0)
inter = ztrain[FEATS].corr().abs()
kept, near_of = [], {}
for f in relevance.sort_values(ascending=False).index:
    near = [k for k in kept if inter.loc[f, k] > R_LIMIT]
    if near:
        near_of[f] = near[0]
    else:
        kept.append(f)
print(f"|r| > {R_LIMIT} filter: {len(kept)} of {len(FEATS)} texture features kept")
if len(kept) < N_TF:                     # always leave at least 6 candidates for mRMR
    refill = [f for f in relevance.sort_values(ascending=False).index if f not in kept][:N_TF - len(kept)]
    print(f"only {len(kept)} kept -> added back the most relevant removed features: {refill}")
    kept += refill
r_tab = pd.DataFrame({"feature": relevance.index, "abs_r_with_DI": relevance.values})
r_tab["kept"] = r_tab["feature"].isin(kept)
r_tab["removed_as_near_copy_of"] = r_tab["feature"].map(near_of).where(~r_tab["kept"])
r_tab.sort_values("abs_r_with_DI", ascending=False).to_csv(OUT / "07_r09_filter_train.csv", index=False)

# ===== Step 8: mRMR on the TRAINING plots -> exactly 6 texture features TF1-TF6
#               -> 08_mrmr_TF1_TF6_train.csv =====
Xk = ztrain[kept]
mi_rel = pd.Series(mutual_info_regression(Xk.values, y.values, random_state=SEED), index=kept)
selected, scores, mi_pair = [mi_rel.idxmax()], [mi_rel.max()], {}
def mi_ff(a, b):
    if (a, b) not in mi_pair:
        mi_pair[(a, b)] = mi_pair[(b, a)] = mutual_info_regression(Xk[[a]].values, Xk[b].values, random_state=SEED)[0]
    return mi_pair[(a, b)]
while len(selected) < N_TF:
    cand = {f: mi_rel[f] - np.mean([mi_ff(f, s) for s in selected]) for f in kept if f not in selected}
    best_f = max(cand, key=cand.get)
    selected.append(best_f); scores.append(cand[best_f])
TF = {f"TF{i + 1}": f for i, f in enumerate(selected)}
assert len(TF) == 6
pd.DataFrame({"TF": list(TF), "feature": selected, "mRMR_score": scores, "MI_with_DI": mi_rel[selected].values,
              "abs_r_with_DI": relevance[selected].values}).to_csv(OUT / "08_mrmr_TF1_TF6_train.csv", index=False)
print("TF1-TF6:", TF)

# ===== Step 9: TTFI search on the TRAINING plots: 120 ordered triplets of TF1-TF6 x 3 formulas = 360
#               (unscaled values); a candidate is valid only if its denominator keeps one sign and is not ~0
#               on the training plots -> 09_ttfi_candidates_train.csv; the best valid one = the TTFI =====
FORMULAS = {"TTFI1": (lambda a, b, c: (a + b) / c,           lambda a, b, c: c,     "(a + b) / c"),
            "TTFI2": (lambda a, b, c: a * b / c,             lambda a, b, c: c,     "a * b / c"),
            "TTFI3": (lambda a, b, c: a * (a + b) / (b + c), lambda a, b, c: b + c, "a * (a + b) / (b + c)")}
cand_rows = []
for ta, tb, tc in itertools.permutations(TF, 3):
    A, B, C = (train[TF[t]].values for t in (ta, tb, tc))
    for name, (fn, den, text) in FORMULAS.items():
        d = den(A, B, C)
        valid = bool(np.all(d > 0) or np.all(d < 0)) and np.min(np.abs(d)) > 1e-6 * max(np.max(np.abs(d)), 1e-12)
        with np.errstate(all="ignore"):
            v = fn(A, B, C)
        r = np.corrcoef(v, train["DI"].values)[0, 1] if valid and np.all(np.isfinite(v)) and np.std(v) > 0 else np.nan
        cand_rows.append({"formula": name, "expression": text, "TFa": ta, "TFb": tb, "TFc": tc,
                          "a": TF[ta], "b": TF[tb], "c": TF[tc], "denominator_ok": valid, "r_with_DI": r, "abs_r": abs(r)})
ttfi = pd.DataFrame(cand_rows).sort_values("abs_r", ascending=False, na_position="last").reset_index(drop=True)
ttfi.to_csv(OUT / "09_ttfi_candidates_train.csv", index=False)
best = ttfi.iloc[0]
assert np.isfinite(best.r_with_DI), "no valid TTFI candidate"
print(f"{len(ttfi)} candidates ({int(ttfi['denominator_ok'].sum())} valid); "
      f"TTFI = {best.formula}: {best.expression} with a={best.TFa} ({best.a}), b={best.TFb} ({best.b}), c={best.TFc} ({best.c}); "
      f"r = {best.r_with_DI:.3f} on {len(train)} training plots")

# ===== Step 10: FINAL 6 TF + 1 TTFI of every plot (fixed on TRAIN, applied to all 48 plots)
#                -> 10_TF_TTFI_definition.csv           what TF1-TF6 and TTFI are
#                -> 10_TF1_TF6_TTFI_per_plot.csv        values (texture units)
#                -> 10_TF1_TF6_TTFI_per_plot_zscore.csv z-scores with TRAIN mean/SD = model input =====
fn_best = FORMULAS[best.formula][0]
final = data[["plot", "split", "group", "sowing", "variety", "DAS", "stage", "DI"]].copy()
for t, f in TF.items():
    final[t] = data[f]
with np.errstate(all="ignore"):
    final["TTFI"] = fn_best(data[best.a], data[best.b], data[best.c])
OUTCOLS = list(TF) + ["TTFI"]                                   # TF1, TF2, TF3, TF4, TF5, TF6, TTFI
tr_rows = final["plot"].isin(train["plot"])
f_mu, f_sd = final.loc[tr_rows, OUTCOLS].mean(), final.loc[tr_rows, OUTCOLS].std(ddof=0).replace(0, 1)
final_z = final.copy()
final_z[OUTCOLS] = (final[OUTCOLS] - f_mu) / f_sd
defs = pd.DataFrame({"name": OUTCOLS,
                     "definition": [TF[t] for t in TF] + [f"{best.formula} = {best.expression}; a={best.a}, b={best.b}, c={best.c}"],
                     "abs_r_with_DI_train": [relevance[TF[t]] for t in TF] + [abs(best.r_with_DI)],
                     "train_mean": f_mu.values, "train_sd": f_sd.values})
defs.to_csv(OUT / "10_TF_TTFI_definition.csv", index=False)
final.sort_values("plot").to_csv(OUT / "10_TF1_TF6_TTFI_per_plot.csv", index=False)
final_z.sort_values("plot").to_csv(OUT / "10_TF1_TF6_TTFI_per_plot_zscore.csv", index=False)
if final["TTFI"].isna().any() or not np.isfinite(final["TTFI"]).all():
    print("WARNING: TTFI not finite for plots", final.loc[~np.isfinite(final["TTFI"]), "plot"].tolist())

# ===== Step 11: record of every choice  -> 11_selection_summary.json =====
summary = {"image": HDR_FILE, "date": DATE_LABEL, "train_plots": sorted(TRAIN_PLOTS), "test_plots": sorted(TEST_PLOTS),
           "n_train_used": int(len(train)), "pca_explained_pct": [round(float(e) * 100, 3) for e in explained],
           "kept_after_r09": kept, "TF": TF,
           "TTFI": {"formula": best.formula, "expression": best.expression, "a": best.a, "b": best.b, "c": best.c,
                    "r_train": float(best.r_with_DI)},
           "r_TTFI_test_reporting_only": float(final.loc[final["split"] == "TEST", ["TTFI", "DI"]].corr().iloc[0, 1])}
(OUT / "11_selection_summary.json").write_text(json.dumps(summary, indent=2))
print("TTFI r: TRAIN", round(summary["TTFI"]["r_train"], 3), "| TEST (report only)", round(summary["r_TTFI_test_reporting_only"], 3))
print(defs[["name", "definition"]].to_string(index=False))
print("done ->", OUT / "10_TF1_TF6_TTFI_per_plot.csv")
final.sort_values("plot")
