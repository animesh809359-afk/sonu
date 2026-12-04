# =====================================================================================
#  SCRIPT A - Texture EXTRACTION of each of the 4 UAV hyperspectral images (2025-26), plot level
#  (Ma et al., 2026; methodology v3, Steps C3, D1).  No feature selection here (that is Script B).
#  ONE PCA (and one 64-level range) is fitted on the crop pixels of the 33 TRAINING plots of ALL 4 images,
#  so that "PC1 mean" etc. mean the same thing on every date; then each image gets its own 24 texture features.
#  Run once all 4 images are ready (or set REFIT_PCA = False to reuse a saved PCA).
# =====================================================================================

# ===== Step 0: your files and settings =====
DATES = {   # date label: image header, ROI XML, DI sheet, output folder of that date
    "11_02_26": dict(hdr=r"D:\Coalighned\11_02_2026\subset_xxxxxx.hdr",
                     roi=r"D:\Coalighned\11_02_2026\48_plot_roi_new.xml",
                     di=r"D:\Animesh\UAV_HX_features\11_02_26\PLOT_DISEASE_SEVERITY.csv",
                     out=r"D:\Animesh\UAV_HX_features\11_02_26\textural features"),
    "24_02_26": dict(hdr=r"D:\Coalighned\24_02_2026\subset_200526.hdr",
                     roi=r"D:\Coalighned\24_02_2026\48_plot_roi_new.xml",
                     di=r"D:\Animesh\UAV_HX_features\24_02_26\PLOT_DISEASE_SEVERITY.csv",
                     out=r"D:\Animesh\UAV_HX_features\24_02_26\textural features"),
    "03_03_26": dict(hdr=r"D:\Coalighned\03_03_2026\subset_xxxxxx.hdr",
                     roi=r"D:\Coalighned\03_03_2026\48_plot_roi_new.xml",
                     di=r"D:\Animesh\UAV_HX_features\03_03_26\PLOT_DISEASE_SEVERITY.csv",
                     out=r"D:\Animesh\UAV_HX_features\03_03_26\textural features"),
    "13_03_26": dict(hdr=r"D:\Coalighned\13_03_2026\subset_xxxxxx.hdr",
                     roi=r"D:\Coalighned\13_03_2026\48_plot_roi_new.xml",
                     di=r"D:\Animesh\UAV_HX_features\13_03_26\PLOT_DISEASE_SEVERITY.csv",
                     out=r"D:\Animesh\UAV_HX_features\13_03_26\textural features"),
}
COMMON_DIR = r"D:\Animesh\UAV_HX_features\texture_4dates_common"     # shared PCA model and plot split
REFIT_PCA  = True          # False = reuse COMMON_DIR\01_pca_model_4dates_train.npz

# days after sowing and growth stage on each date (V vegetative, F flowering, P pod); default stage per date
DAS = {"11_02_26": {"D1": 64, "D2": 55, "D3": 46, "D4": 33}, "24_02_26": {"D1": 77, "D2": 68, "D3": 59, "D4": 46},
       "03_03_26": {"D1": 84, "D2": 75, "D3": 66, "D4": 53}, "13_03_26": {"D1": 94, "D2": 85, "D3": 76, "D4": 63}}
STAGE = {"11_02_26": {"D1V1": "F"},
         "24_02_26": {"D1V1": "F", "D1V2": "F", "D1V3": "F", "D2V1": "F", "D2V2": "F", "D2V3": "F", "D3V1": "F"},
         "03_03_26": {"D1V1": "P"},
         "13_03_26": {"D4V1": "F", "D4V2": "F", "D4V3": "F"}}
DEFAULT_STAGE = {"11_02_26": "V", "24_02_26": "V", "03_03_26": "F", "13_03_26": "P"}

# field design 2025-26: plot -> (sowing date, variety, block); C = healthy control
PLOT_TABLE = {
    1: ("D4", "V2", "C"), 2: ("D2", "V2", "C"), 3: ("D1", "V3", "C"), 4: ("D3", "V1", "C"), 5: ("D1", "V2", "C"), 6: ("D4", "V3", "C"),
    7: ("D1", "V1", "C"), 8: ("D2", "V3", "C"), 9: ("D2", "V1", "C"), 10: ("D3", "V3", "C"), 11: ("D3", "V2", "C"), 12: ("D4", "V1", "C"),
    13: ("D1", "V2", "R3"), 14: ("D4", "V1", "R3"), 15: ("D3", "V1", "R3"), 16: ("D2", "V3", "R3"), 17: ("D3", "V2", "R3"), 18: ("D4", "V2", "R3"),
    19: ("D2", "V2", "R3"), 20: ("D4", "V3", "R3"), 21: ("D3", "V3", "R3"), 22: ("D2", "V1", "R3"), 23: ("D1", "V3", "R3"), 24: ("D1", "V1", "R3"),
    25: ("D1", "V3", "R2"), 26: ("D4", "V2", "R2"), 27: ("D2", "V3", "R2"), 28: ("D4", "V1", "R2"), 29: ("D3", "V3", "R2"), 30: ("D1", "V2", "R2"),
    31: ("D2", "V1", "R2"), 32: ("D3", "V2", "R2"), 33: ("D4", "V3", "R2"), 34: ("D1", "V1", "R2"), 35: ("D2", "V2", "R2"), 36: ("D3", "V1", "R2"),
    37: ("D3", "V1", "R1"), 38: ("D1", "V3", "R1"), 39: ("D2", "V2", "R1"), 40: ("D2", "V3", "R1"), 41: ("D1", "V1", "R1"), 42: ("D1", "V2", "R1"),
    43: ("D2", "V1", "R1"), 44: ("D3", "V2", "R1"), 45: ("D4", "V2", "R1"), 46: ("D4", "V3", "R1"), 47: ("D4", "V1", "R1"), 48: ("D3", "V3", "R1")}
TEST_PLOTS = [1, 4, 5, 8, 13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48]   # Step D1: 4 of 12 healthy, 11 of 36 inoculated

N_PCS, LEVELS = 3, 64
DIRECTIONS = [(0, 1), (-1, 1), (-1, 0), (-1, -1)]          # 0, 45, 90, 135 degrees, distance 1
MEASURES = ["mean", "variance", "homogeneity", "contrast", "dissimilarity", "entropy", "ASM", "correlation"]
PCA_ROW_STEP, PCA_MAX_PER_PLOT, SEED = 3, 1500, 42       # 1500 px per plot per date -> about 200 000 px for the PCA

import re, json, warnings
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore", category=RuntimeWarning)

for d, p in DATES.items():
    for k in ("hdr", "roi", "di"):
        if not Path(p[k]).is_file():
            raise FileNotFoundError(f"{d}: {k} not found: {p[k]}  -> correct the path in Step 0")
COMMON = Path(COMMON_DIR); COMMON.mkdir(parents=True, exist_ok=True)

# ===== Step 1: plot table and the 7:3 split by whole plots (same for all dates)  -> COMMON\00_plot_split.csv =====
tr = pd.DataFrame([(p, *v) for p, v in PLOT_TABLE.items()], columns=["plot", "sowing", "variety", "block"])
tr["group"] = np.where(tr["block"] == "C", "healthy", "inoculated")
tr["treatment"] = tr["sowing"] + tr["variety"]
tr["split"] = np.where(tr["plot"].isin(TEST_PLOTS), "TEST", "TRAIN")
test = tr[tr["split"] == "TEST"]
assert len(tr) == 48 and (test["group"] == "healthy").sum() == 4 and (test["group"] == "inoculated").sum() == 11
assert set(test["sowing"]) == {"D1", "D2", "D3", "D4"} and set(test["variety"]) == {"V1", "V2", "V3"}
tr.to_csv(COMMON / "00_plot_split.csv", index=False)
TRAIN_PLOTS = set(tr.loc[tr["split"] == "TRAIN", "plot"])
print(tr.groupby(["split", "group"]).size().unstack())

# ===== Step 2: functions: ENVI image, ROI polygons, DI sheet, GLCM =====
def read_header(path):
    text = Path(path).read_text(errors="ignore")
    h = {}
    for m in re.finditer(r"^\s*([\w ]+?)\s*=\s*(\{[^}]*\}|[^\n\r]*)", text, re.M):
        h[m.group(1).strip().lower()] = m.group(2).strip().strip("{}").strip()
    return h

class Image:
    def __init__(self, hdr_file):
        h = read_header(hdr_file)
        self.samples, self.lines, self.bands = int(h["samples"]), int(h["lines"]), int(h["bands"])
        dt = np.dtype({1: "u1", 2: "i2", 3: "i4", 4: "f4", 5: "f8", 12: "u2"}[int(h["data type"])])
        dt = dt.newbyteorder(">" if h.get("byte order", "0") == "1" else "<")
        self.il = h["interleave"].lower()
        self.wl = np.array([float(v) for v in h["wavelength"].split(",") if v.strip()])
        mi = [v.strip() for v in h["map info"].split(",")]
        self.refx, self.refy, self.x0, self.y0, self.dx, self.dy = (float(v) for v in mi[1:7])
        base = Path(hdr_file).with_suffix("")
        f = next(p for p in [base] + [base.with_suffix(e) for e in (".dat", ".img", ".bil")] if p.is_file())
        shape = {"bil": (self.lines, self.bands, self.samples), "bsq": (self.bands, self.lines, self.samples),
                 "bip": (self.lines, self.samples, self.bands)}[self.il]
        self.mm = np.memmap(f, dtype=dt, mode="r", shape=shape, offset=int(h.get("header offset", 0)))

    def block(self, r0, r1, c0, c1, step=1):
        if self.il == "bil":
            return np.asarray(self.mm[r0:r1:step, :, c0:c1], dtype=np.float32).transpose(0, 2, 1)
        if self.il == "bsq":
            return np.asarray(self.mm[:, r0:r1:step, c0:c1], dtype=np.float32).transpose(1, 2, 0)
        return np.asarray(self.mm[r0:r1:step, c0:c1, :], dtype=np.float32)

    def window(self, roi, pad=2):
        pix = [np.column_stack(((p[:, 0] - self.x0) / self.dx + self.refx - 1, (self.y0 - p[:, 1]) / self.dy + self.refy - 1))
               for p in roi["polygons"]]
        a = np.vstack(pix)
        c0, c1 = max(int(np.floor(a[:, 0].min())) - pad, 0), min(int(np.ceil(a[:, 0].max())) + pad, self.samples)
        r0, r1 = max(int(np.floor(a[:, 1].min())) - pad, 0), min(int(np.ceil(a[:, 1].max())) + pad, self.lines)
        if c1 - c0 < 3 or r1 - r0 < 3:
            return None, None
        cc, rr = np.meshgrid(np.arange(c0, c1) + 0.5, np.arange(r0, r1) + 0.5)
        mask = np.zeros(cc.shape, bool)
        for p in pix:
            mask |= inside_polygon(cc, rr, p)
        return (r0, r1, c0, c1), mask

def inside_polygon(px, py, poly):
    inside = np.zeros(px.shape, bool)
    x, y = poly[:, 0], poly[:, 1]
    j = len(poly) - 1
    for i in range(len(poly)):
        dyy = (y[j] - y[i]) if y[j] != y[i] else 1e-30
        inside ^= ((y[i] > py) != (y[j] > py)) & (px < (x[j] - x[i]) * (py - y[i]) / dyy + x[i])
        j = i
    return inside

def read_rois(path):
    rois = []
    for k, reg in enumerate(ET.parse(path).getroot().iter("Region"), start=1):
        name = reg.get("name", f"ROI #{k}")
        polys = [np.array(c.text.split(), float).reshape(-1, 2) for c in reg.iter("Coordinates")]
        num = re.search(r"(\d+)\s*$", name)
        rois.append({"plot": int(num.group(1)) if num else k, "roi_name": name, "polygons": polys})
    return rois

def crop_pixels(blk):
    return np.all(np.isfinite(blk), 2) & np.any(blk != 0, 2)      # soil and grasses are 0 in your images

def read_di(path):
    """PLOT_DISEASE_SEVERITY sheet: 2 header rows; keeps Plot No, Plot DI (%), Disease Severity Level"""
    raw = (pd.read_excel(path, header=None) if path.lower().endswith((".xlsx", ".xls"))
           else pd.read_csv(path, header=None, encoding="latin-1"))
    head = [str(v).strip().lower() if pd.notna(v) else "" for v in raw.iloc[0]]
    c_plot = next(i for i, h in enumerate(head) if "plot" in h and "di" not in h)
    c_di = next(i for i, h in enumerate(head) if "di" in h and "%" in h and "range" not in h)
    c_lvl = next((i for i, h in enumerate(head) if "severity" in h or "level" in h), None)
    d = pd.DataFrame({"plot": pd.to_numeric(raw[c_plot], errors="coerce"),
                      "DI": pd.to_numeric(raw[c_di], errors="coerce"),
                      "severity_level": raw[c_lvl].astype(str).str.strip() if c_lvl is not None else ""})
    d = d.dropna(subset=["plot"]).astype({"plot": int})
    assert d["plot"].is_unique, f"a plot number appears twice in {path}"
    return d

def glcm_maps(q, use):
    """8 GLCM measures per pixel; 3x3 window; only pairs of two crop pixels of the plot are counted"""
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
        I = np.stack(A + B).astype(np.float32)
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

# ===== Step 3: ONE PCA on the crop pixels of the TRAINING plots of ALL 4 images
#               -> COMMON\01_pca_model_4dates_train.npz, 01_pca_loadings_train.csv, 01_pca_explained_train.csv =====
pca_file = COMMON / "01_pca_model_4dates_train.npz"
images = {d: Image(p["hdr"]) for d, p in DATES.items()}
wl = images[next(iter(DATES))].wl
for d, im in images.items():
    assert len(im.wl) == len(wl) and np.allclose(im.wl, wl, atol=0.5), f"{d}: bands differ from the other dates"
if REFIT_PCA or not pca_file.is_file():
    rng = np.random.default_rng(SEED)
    px_all, n_by_date = [], {}
    for d, p in DATES.items():
        im, n0 = images[d], sum(len(x) for x in px_all)
        for roi in read_rois(p["roi"]):
            if roi["plot"] not in TRAIN_PLOTS:
                continue
            win, poly = im.window(roi)
            if win is None:
                continue
            blk = im.block(*win, PCA_ROW_STEP)
            px = blk[crop_pixels(blk) & poly[::PCA_ROW_STEP]]
            if len(px):
                px_all.append(px[rng.choice(len(px), min(len(px), PCA_MAX_PER_PLOT), replace=False)])
        n_by_date[d] = sum(len(x) for x in px_all) - n0
    X = np.vstack(px_all).astype(np.float64)
    pca_mean = X.mean(0)
    val, vec = np.linalg.eigh(np.cov((X - pca_mean).T))
    order = np.argsort(val)[::-1]
    comps = vec[:, order[:N_PCS]].T
    comps *= np.sign(comps[np.arange(N_PCS), np.argmax(np.abs(comps), 1)])[:, None]
    explained = val[order[:N_PCS]] / val.sum()
    sc = (X - pca_mean) @ comps.T
    lo, hi = np.percentile(sc, 0.1, 0), np.percentile(sc, 99.9, 0)
    np.savez(pca_file, mean=pca_mean, components=comps, lo=lo, hi=hi, explained=explained, wavelength=wl)
    pd.DataFrame(comps.T, columns=[f"PC{k + 1}" for k in range(N_PCS)]).assign(wavelength_nm=wl)[
        ["wavelength_nm"] + [f"PC{k + 1}" for k in range(N_PCS)]].to_csv(COMMON / "01_pca_loadings_train.csv", index=False)
    pd.DataFrame({"PC": [f"PC{k + 1}" for k in range(N_PCS)], "explained_variance_pct": explained * 100,
                  "grey_level_low": lo, "grey_level_high": hi}).to_csv(COMMON / "01_pca_explained_train.csv", index=False)
    print(f"PCA on {len(X)} training-plot crop pixels {n_by_date}: PC1-PC3 explain {np.round(explained * 100, 2)} %")
else:
    z = np.load(pca_file)
    pca_mean, comps, lo, hi = z["mean"], z["components"], z["lo"], z["hi"]
    print("reusing", pca_file)

# ===== Step 4: 24 texture features of all 48 plots, separately for EACH image
#               -> <date folder>\A1_plot_pixel_counts_<date>.csv, A2_texture_24_features_<date>.csv =====
FEATS = [f"PC{k + 1}_{m}" for k in range(N_PCS) for m in MEASURES]
for d, p in DATES.items():
    im, out = images[d], Path(p["out"]); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for roi in read_rois(p["roi"]):
        win, poly = im.window(roi)
        row = {"plot": roi["plot"], "n_plot_px": 0, "n_crop_px": 0}
        if win is None:
            print(d, roi["roi_name"], "outside the image"); rows.append(row); continue
        blk = im.block(*win)
        crop = crop_pixels(blk)
        use = crop & poly
        row.update(n_plot_px=int(poly.sum()), n_crop_px=int(use.sum()))
        if use.sum() == 0:
            print(d, roi["roi_name"], "no crop pixels"); rows.append(row); continue
        hh, ww, bb = blk.shape
        pcs = np.zeros((hh * ww, N_PCS), np.float32)
        pcs[crop.ravel()] = (blk.reshape(-1, bb)[crop.ravel()] - pca_mean) @ comps.T
        for k in range(N_PCS):
            q = np.clip(np.floor((pcs[:, k].reshape(hh, ww) - lo[k]) / (hi[k] - lo[k]) * LEVELS), 0, LEVELS - 1)
            maps = glcm_maps(q, use)
            for m in MEASURES:
                row[f"PC{k + 1}_{m}"] = float(np.nanmean(maps[m][use]))
        rows.append(row)
    tex = pd.DataFrame(rows)
    tex[["plot", "n_plot_px", "n_crop_px"]].to_csv(out / f"A1_plot_pixel_counts_{d}.csv", index=False)
    tab = tr.merge(tex.drop(columns=["n_plot_px", "n_crop_px"]), on="plot", how="left").merge(read_di(p["di"]), on="plot", how="left")
    tab.insert(0, "date", d)
    tab["DAS"] = tab["sowing"].map(DAS[d])
    tab["stage"] = [STAGE[d].get(t, DEFAULT_STAGE[d]) for t in tab["treatment"]]
    cols = ["date", "plot", "split", "group", "block", "sowing", "variety", "treatment", "DAS", "stage", "DI", "severity_level"] + FEATS
    tab[cols].to_csv(out / f"A2_texture_24_features_{d}.csv", index=False)
    print(f"{d}: {tab[FEATS[0]].notna().sum()} plots with texture, {tab['DI'].notna().sum()} with DI -> {out / f'A2_texture_24_features_{d}.csv'}")

(COMMON / "01_run_log.json").write_text(json.dumps({"dates": DATES, "train_plots": sorted(TRAIN_PLOTS), "test_plots": TEST_PLOTS,
                                                     "pca_file": str(pca_file)}, indent=2))
print("Script A done. Next: Script B (combined selection on the 4 dates).")
