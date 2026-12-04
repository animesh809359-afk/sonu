#!/usr/bin/env python3
"""
Plot-level GLCM texture of UAV hyperspectral images (white-rust methodology v3, Step C3;
Ma et al. 2026 settings).  Output: one row of 24 texture features per plot (and date).
No images are written.

What it does
  1. Reads the ENVI cube (BIL / BSQ / BIP, any ENVI data type) with numpy.memmap, one plot
     window at a time, so a 10-GB cube never has to fit in memory.
  2. Reads the ENVI ROI XML (polygons in the image's map coordinates; "ROI #k" -> plot k).
  3. Plot pixels = every pixel inside the plot polygon (whole-plot texture). Pixels that are exactly
     0 in all bands (ENVI masked / no data) are left out. Optional --crop-mask restricts this to
     NDVI(R898, R684) > 0.6, eroded by 1 pixel (Step B10).
  4. PCA of the plot pixels (all plots and dates given) -> PC1-PC3 loadings (Step C3 (1)).
  5. Each PC image is quantised to 64 grey levels with ONE fixed range for all plots and dates.
  6. GLCM in a 3 x 3 moving window, distance 1, directions 0/45/90/135 deg (mean of the four),
     symmetric; 8 measures: mean, variance, homogeneity, contrast, dissimilarity, entropy,
     second moment (ASM), correlation (Ma et al. 2026; Step C3 (2)-(3)).
     Only pairs of two pixels of the same plot are counted (alleys and neighbouring plots excluded).
  7. Each measure is averaged over the pixels of the plot -> 3 x 8 = 24 features per plot.
  8. Optional (--di): |r| > 0.9 filter -> mRMR top 6 (TF1-TF6) -> 360 TTFI candidates
     (Steps 1.5.1-1.5.2).  Run this on training plots only (--train-plots).

Example (Windows):
  python hs_texture_per_plot.py ^
      --hdr "D:\\Coalighned\\24_02_2026\\subset_200526.hdr" ^
      --roi "D:\\Coalighned\\24_02_2026\\48_plot_roi_new.xml" ^
      --out "D:\\Coalighned\\texture_out"

Several dates (one PCA and one grey-level range for all of them, as the methodology requires):
  python hs_texture_per_plot.py --hdr d1.hdr d2.hdr d3.hdr d4.hdr --roi plots.xml --out out
  (give one --roi for all dates, or one per date in the same order)

Requires: numpy (and pandas for the CSV; scikit-learn only for the optional --di step).
"""
import argparse
import itertools
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------- settings (v3, C3)
N_PCS = 3                 # first three principal components
LEVELS = 64               # grey levels
DIRECTIONS = {"0": (0, 1), "45": (-1, 1), "90": (-1, 0), "135": (-1, -1)}   # distance 1
NDVI_NIR, NDVI_RED, NDVI_MIN = 898.0, 684.0, 0.6
ERODE_PIXELS = 1
PCA_ROW_STEP = 3          # PCA sample: every 3rd row of each plot window
PCA_MAX_PER_PLOT = 4000   # at most this many pixels per plot and date for the PCA
QUANT_PCT = (0.1, 99.9)   # grey-level range = these percentiles of the PC scores (fixed for all)
SEED = 42
MEASURES = ["mean", "variance", "homogeneity", "contrast", "dissimilarity", "entropy", "ASM", "correlation"]
ENVI_DTYPES = {1: "u1", 2: "i2", 3: "i4", 4: "f4", 5: "f8", 12: "u2", 13: "u4", 14: "i8", 15: "u8"}


# ------------------------------------------------------------------------------------ ENVI cube
def parse_header(hdr_path):
    text = Path(hdr_path).read_text(errors="ignore")
    fields = {}
    for m in re.finditer(r"^\s*([\w ]+?)\s*=\s*(\{[^}]*\}|[^\n\r]*)", text, re.M):
        fields[m.group(1).strip().lower()] = m.group(2).strip().strip("{}").strip()
    return fields


class EnviCube:
    def __init__(self, hdr_path):
        self.hdr_path = Path(hdr_path)
        h = parse_header(hdr_path)
        self.samples, self.lines, self.bands = int(h["samples"]), int(h["lines"]), int(h["bands"])
        dtype = np.dtype(ENVI_DTYPES[int(h["data type"])])
        dtype = dtype.newbyteorder(">" if h.get("byte order", "0").strip() == "1" else "<")
        self.interleave = h.get("interleave", "bsq").lower()
        self.wl = np.array([float(v) for v in h["wavelength"].replace("\n", " ").split(",") if v.strip()])
        if self.wl.max() < 30:
            self.wl = self.wl * 1000.0
        mi = [v.strip() for v in h["map info"].split(",")]
        self.proj = mi[0]
        self.refx, self.refy = float(mi[1]), float(mi[2])
        self.x0, self.y0, self.dx, self.dy = float(mi[3]), float(mi[4]), float(mi[5]), float(mi[6])
        if any("rotation" in v.lower() for v in mi):
            sys.exit("rotated map info is not supported; export the image without rotation")
        self.data_path = self._find_data()
        shape = {"bil": (self.lines, self.bands, self.samples),
                 "bsq": (self.bands, self.lines, self.samples),
                 "bip": (self.lines, self.samples, self.bands)}[self.interleave]
        self.mm = np.memmap(self.data_path, dtype=dtype, mode="r", shape=shape,
                            offset=int(h.get("header offset", "0")))
        self.i_nir = int(np.argmin(abs(self.wl - NDVI_NIR)))
        self.i_red = int(np.argmin(abs(self.wl - NDVI_RED)))

    def _find_data(self):
        base = self.hdr_path.with_suffix("")
        for p in [base] + [base.with_suffix(e) for e in (".dat", ".img", ".bil", ".bsq", ".bip", ".raw")]:
            if p.exists() and p.is_file() and p.suffix.lower() != ".hdr":
                return p
        sys.exit(f"data file for {self.hdr_path} not found (looked for {base} and .dat/.img/.bil)")

    def to_pixel(self, x, y):
        """map coordinates -> fractional (col, row), 0-based, pixel corner convention of ENVI."""
        col = (x - self.x0) / self.dx + (self.refx - 1.0)
        row = (self.y0 - y) / self.dy + (self.refy - 1.0)
        return col, row

    def read(self, r0, r1, c0, c1, row_step=1):
        """Return (h, w, bands) float32 for rows r0:r1:row_step, cols c0:c1."""
        if self.interleave == "bil":
            a = np.asarray(self.mm[r0:r1:row_step, :, c0:c1], dtype=np.float32).transpose(0, 2, 1)
        elif self.interleave == "bsq":
            a = np.asarray(self.mm[:, r0:r1:row_step, c0:c1], dtype=np.float32).transpose(1, 2, 0)
        else:
            a = np.asarray(self.mm[r0:r1:row_step, c0:c1, :], dtype=np.float32)
        return a


# ------------------------------------------------------------------------------------- ROI XML
def read_roi_xml(path):
    rois = []
    for k, reg in enumerate(ET.parse(path).getroot().iter("Region"), start=1):
        name = reg.get("name", f"ROI #{k}")
        polys = []
        for coords in reg.iter("Coordinates"):
            v = np.array(coords.text.split(), dtype=float)
            polys.append(v.reshape(-1, 2))
        if not polys:
            continue
        m = re.search(r"(\d+)\s*$", name)
        rois.append({"plot": int(m.group(1)) if m else k, "roi_name": name, "polygons": polys})
    return rois


def points_in_polygon(px, py, poly):
    inside = np.zeros(px.shape, bool)
    x, y = poly[:, 0], poly[:, 1]
    j = len(poly) - 1
    for i in range(len(poly)):
        cond = ((y[i] > py) != (y[j] > py)) & \
               (px < (x[j] - x[i]) * (py - y[i]) / ((y[j] - y[i]) if y[j] != y[i] else 1e-30) + x[i])
        inside ^= cond
        j = i
    return inside


def plot_window(cube, roi, pad=2):
    """Window (r0, r1, c0, c1) around the polygon(s) and the polygon mask inside it."""
    pix = [np.column_stack(cube.to_pixel(p[:, 0], p[:, 1])) for p in roi["polygons"]]
    allp = np.vstack(pix)
    c0 = max(int(np.floor(allp[:, 0].min())) - pad, 0)
    c1 = min(int(np.ceil(allp[:, 0].max())) + pad, cube.samples)
    r0 = max(int(np.floor(allp[:, 1].min())) - pad, 0)
    r1 = min(int(np.ceil(allp[:, 1].max())) + pad, cube.lines)
    if c1 - c0 < 3 or r1 - r0 < 3:
        return None, None
    cc, rr = np.meshgrid(np.arange(c0, c1) + 0.5, np.arange(r0, r1) + 0.5)
    inside = np.zeros(cc.shape, bool)
    for p in pix:
        inside |= points_in_polygon(cc, rr, p)
    return (r0, r1, c0, c1), inside


# ----------------------------------------------------------------------------------- crop mask
def erode(mask, n):
    for _ in range(n):
        p = np.pad(mask, 1, constant_values=False)
        out = mask.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                out &= p[1 + dy:1 + dy + mask.shape[0], 1 + dx:1 + dx + mask.shape[1]]
        mask = out
    return mask


def crop_mask(block, cube, use_ndvi=True, erode_px=ERODE_PIXELS):
    valid = np.all(np.isfinite(block), axis=2) & np.any(block != 0, axis=2)
    m = valid
    if use_ndvi:
        nir, red = block[..., cube.i_nir], block[..., cube.i_red]
        with np.errstate(invalid="ignore", divide="ignore"):
            m = m & ((nir - red) / (nir + red) > NDVI_MIN)
    return erode(m, erode_px) & valid, valid


# --------------------------------------------------------------------------------- GLCM (masked)
def glcm_plot(q, crop):
    """Per-pixel GLCM measures in a 3 x 3 window, averaged over the 4 directions.
    Only pairs of two pixels inside the mask (the plot) are counted.  Returns dict measure -> (H, W) array (NaN where a pixel has no crop pairs)."""
    H, W = q.shape
    qp = np.pad(q.astype(np.int32), 2, mode="edge")
    cp = np.pad(crop, 2, constant_values=False)
    win = lambda a, dy, dx: a[2 + dy:2 + dy + H, 2 + dx:2 + dx + W]
    offs = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    per_dir = {m: [] for m in MEASURES}
    for ddy, ddx in DIRECTIONS.values():
        A, B, Wt = [], [], []
        for dy, dx in offs:
            ny, nx = dy + ddy, dx + ddx
            if -1 <= ny <= 1 and -1 <= nx <= 1:
                A.append(win(qp, dy, dx)); B.append(win(qp, ny, nx))
                Wt.append(win(cp, dy, dx) & win(cp, ny, nx))
        I = np.stack(A + B).astype(np.float32)          # symmetric GLCM: (i, j) and (j, i)
        J = np.stack(B + A).astype(np.float32)
        w = np.stack(Wt + Wt).astype(np.float32)
        n = w.sum(0)
        ok = n > 0
        nn = np.where(ok, n, 1.0)
        mu = (w * I).sum(0) / nn
        var = (w * (I - mu) ** 2).sum(0) / nn
        d = I - J
        code = I * LEVELS + J
        cnt = ((code[:, None] == code[None, :]) * w[None, :]).sum(1)     # weight of each pair's cell
        cnt = np.where(w > 0, cnt, 1.0)
        res = {
            "mean": mu,
            "variance": var,
            "homogeneity": (w / (1.0 + d ** 2)).sum(0) / nn,
            "contrast": (w * d ** 2).sum(0) / nn,
            "dissimilarity": (w * np.abs(d)).sum(0) / nn,
            "entropy": -(w * np.log(cnt / nn)).sum(0) / nn,
            "ASM": (w * cnt).sum(0) / nn ** 2,
            "correlation": np.where(var > 0, (w * (I - mu) * (J - mu)).sum(0) / nn / np.where(var > 0, var, 1), 1.0),
        }
        for k, v in res.items():
            per_dir[k].append(np.where(ok, v, np.nan))
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            return {k: np.nanmean(np.stack(v), axis=0) for k, v in per_dir.items()}


# ---------------------------------------------------------------------------------------- PCA
def fit_pca(X):
    mean = X.mean(0)
    cov = np.cov((X - mean).T)
    val, vec = np.linalg.eigh(cov)
    order = np.argsort(val)[::-1]
    val, vec = val[order], vec[:, order]
    comps = vec[:, :N_PCS].T
    comps *= np.sign(comps[np.arange(N_PCS), np.argmax(np.abs(comps), axis=1)])[:, None]  # fixed sign
    return mean, comps, val[:N_PCS] / val.sum()


# ------------------------------------------------------------------------------ TTFI (optional)
def ttfi_selection(df, feats, di_col, out):
    from sklearn.feature_selection import mutual_info_regression
    X = df[feats].astype(float)
    y = df[di_col].astype(float).values
    r_di = X.corrwith(pd.Series(y, index=X.index)).abs().fillna(0)
    corr = X.corr().abs()
    kept = []
    for f in r_di.sort_values(ascending=False).index:            # |r| > 0.9 filter
        if all(corr.loc[f, k] <= 0.9 for k in kept):
            kept.append(f)
    Z = (X[kept] - X[kept].mean()) / X[kept].std(ddof=0).replace(0, 1)
    rel = pd.Series(mutual_info_regression(Z.values, y, random_state=SEED), index=kept)
    sel = [rel.idxmax()]
    while len(sel) < min(6, len(kept)):                          # mRMR (MID)
        best, best_s = None, -np.inf
        for f in kept:
            if f in sel:
                continue
            red = np.mean([mutual_info_regression(Z[[s]].values, Z[f].values, random_state=SEED)[0] for s in sel])
            s = rel[f] - red
            if s > best_s:
                best, best_s = f, s
        sel.append(best)
    rows = []
    for a, b, c in itertools.permutations(sel, 3):               # 120 ordered triplets x 3 = 360
        A, B, C = X[a].values, X[b].values, X[c].values
        with np.errstate(all="ignore"):
            cand = {"TTFI1": (A + B) / C, "TTFI2": A * B / C, "TTFI3": A * (A + B) / (B + C)}
        for name, v in cand.items():
            ok = np.isfinite(v)
            r = np.corrcoef(v[ok], y[ok])[0, 1] if ok.sum() > 2 and np.std(v[ok]) > 0 else np.nan
            rows.append({"formula": name, "TF_a": a, "TF_b": b, "TF_c": c, "r": r, "abs_r": abs(r)})
    cands = pd.DataFrame(rows).sort_values("abs_r", ascending=False)
    cands.to_csv(out / "ttfi_candidates.csv", index=False)
    pd.DataFrame({"rank": range(1, len(sel) + 1), "TF": sel, "MI_with_DI": rel[sel].values,
                  "abs_r_with_DI": r_di[sel].values}).to_csv(out / "mrmr_TF1_TF6.csv", index=False)
    return sel, cands.iloc[0].to_dict(), kept


def apply_ttfi(df, best):
    A, B, C = df[best["TF_a"]], df[best["TF_b"]], df[best["TF_c"]]
    return {"TTFI1": (A + B) / C, "TTFI2": A * B / C, "TTFI3": A * (A + B) / (B + C)}[best["formula"]]


# ----------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hdr", nargs="+", required=True, help="ENVI header(s), one per date")
    ap.add_argument("--roi", nargs="+", required=True, help="ENVI ROI XML: one for all dates or one per date")
    ap.add_argument("--dates", nargs="+", help="date labels (default: name of the folder of each .hdr)")
    ap.add_argument("--out", default="texture_out")
    ap.add_argument("--train-plots", nargs="+", type=int,
                    help="plot numbers used for the PCA loadings (and TTFI); default all plots")
    ap.add_argument("--crop-mask", action="store_true",
                    help="use only crop pixels (NDVI(R898,R684) > 0.6, eroded) instead of the whole plot")
    ap.add_argument("--erode", type=int, default=ERODE_PIXELS, help="erosion of the crop mask (with --crop-mask)")
    ap.add_argument("--pca-model", help="reuse PCA loadings and grey-level range from an earlier run (.npz)")
    ap.add_argument("--di", help="optional CSV with columns plot, DI [, date] for mRMR + TTFI")
    ap.add_argument("--di-col", default="DI")
    args = ap.parse_args()

    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    rois_files = args.roi if len(args.roi) == len(args.hdr) else args.roi * len(args.hdr)
    dates = args.dates or [Path(h).resolve().parent.name for h in args.hdr]
    cubes = [EnviCube(h) for h in args.hdr]
    rois = [read_roi_xml(r) for r in rois_files]
    use_ndvi = args.crop_mask
    erode_px = args.erode if args.crop_mask else 0
    rng = np.random.default_rng(SEED)
    for d, c, r in zip(dates, cubes, rois):
        print(f"[{d}] {c.samples} x {c.lines} px, {c.bands} bands ({c.wl.min():.0f}-{c.wl.max():.0f} nm), "
              f"{c.interleave.upper()}, {len(r)} ROIs; NDVI bands {c.wl[c.i_nir]:.1f} / {c.wl[c.i_red]:.1f} nm")
        if c.bands != cubes[0].bands or np.max(np.abs(c.wl - cubes[0].wl)) > 0.5:
            sys.exit("all dates must have the same bands")

    # ---- pass 1: PCA loadings and the fixed grey-level range
    if args.pca_model:
        z = np.load(args.pca_model)
        mean, comps, expl, lo, hi = z["mean"], z["components"], z["explained"], z["lo"], z["hi"]
        print(f"PCA loadings read from {args.pca_model}")
    else:
        samples, nir_check = [], []
        for d, c, rlist in zip(dates, cubes, rois):
            for roi in rlist:
                if args.train_plots and roi["plot"] not in args.train_plots:
                    continue
                win, inside = plot_window(c, roi)
                if win is None:
                    continue
                r0, r1, c0, c1 = win
                block = c.read(r0, r1, c0, c1, row_step=PCA_ROW_STEP)
                crop, _ = crop_mask(block, c, use_ndvi, 0)      # no erosion on the strided sample
                sel = crop & inside[::PCA_ROW_STEP]             # crop = all non-zero pixels unless --crop-mask
                px = block[sel]
                if len(px):
                    nir_check.append(np.median(px[:, c.i_nir]))
                    samples.append(px[rng.choice(len(px), min(len(px), PCA_MAX_PER_PLOT), replace=False)])
            print(f"[{d}] PCA sample collected")
        if not samples:
            sys.exit("no image pixels inside the ROIs: check the ROI XML "
                     "and that the ROI coordinates are in the image's map system")
        X = np.vstack(samples).astype(np.float64)
        mean, comps, expl = fit_pca(X)
        sc = (X - mean) @ comps.T
        lo, hi = np.percentile(sc, QUANT_PCT[0], axis=0), np.percentile(sc, QUANT_PCT[1], axis=0)
        np.savez(out / "pca_model.npz", mean=mean, components=comps, explained=expl, lo=lo, hi=hi,
                 wavelengths=cubes[0].wl)
        med = float(np.median(nir_check))
        print(f"PCA on {len(X)} plot pixels: PC1-PC3 explain {np.round(expl * 100, 2)} % "
              f"(sum {expl.sum() * 100:.1f} %)")
        print(f"median crop value at {cubes[0].wl[cubes[0].i_nir]:.0f} nm = {med:.4g} "
              + ("(looks like 0-1 reflectance)" if med < 1.5 else
                 "(NOT 0-1 reflectance: radiance or scaled values - check the NDVI mask and the input)"))

    # ---- pass 2: texture of every plot
    rows = []
    for d, c, rlist in zip(dates, cubes, rois):
        for roi in rlist:
            win, inside = plot_window(c, roi)
            base = {"date": d, "plot": roi["plot"], "roi_name": roi["roi_name"]}
            if win is None:
                print(f"[{d}] {roi['roi_name']}: outside the image, skipped")
                continue
            r0, r1, c0, c1 = win
            block = c.read(r0, r1, c0, c1)
            crop, valid = crop_mask(block, c, use_ndvi, erode_px)
            target = crop & inside
            base.update({"n_plot_px": int(inside.sum()), "n_used_px": int(target.sum()),
                         "n_zero_px": int((inside & ~valid).sum())})
            if target.sum() == 0:
                print(f"[{d}] {roi['roi_name']}: no image pixels, skipped")
                rows.append(base)
                continue
            h, w, b = block.shape
            scores = np.zeros((h * w, N_PCS), np.float32)
            vv = valid.ravel()
            scores[vv] = (block.reshape(-1, b)[vv] - mean) @ comps.T
            feats = {}
            for k in range(N_PCS):
                img = scores[:, k].reshape(h, w)
                q = np.clip(np.floor((img - lo[k]) / (hi[k] - lo[k]) * LEVELS), 0, LEVELS - 1)
                maps = glcm_plot(q, target)
                for m in MEASURES:
                    feats[f"PC{k + 1}_{m}"] = float(np.nanmean(maps[m][target]))
            rows.append({**base, **feats})
            print(f"[{d}] {roi['roi_name']}: {int(target.sum())} px, "
                  f"PC1 contrast {feats['PC1_contrast']:.3f}")
    df = pd.DataFrame(rows)
    feat_cols = [f"PC{k + 1}_{m}" for k in range(N_PCS) for m in MEASURES]

    # ---- optional: mRMR + TTFI (needs disease scores)
    if args.di:
        di = pd.read_csv(args.di)
        keys = ["plot"] + (["date"] if "date" in di.columns else [])
        if "date" in di.columns:
            di["date"] = di["date"].astype(str)
        df = df.merge(di, on=keys, how="left")
        sub = df.dropna(subset=feat_cols + [args.di_col])
        if args.train_plots:
            sub = sub[sub["plot"].isin(args.train_plots)]
        sel, best, kept = ttfi_selection(sub, feat_cols, args.di_col, out)
        df["TTFI_best"] = apply_ttfi(df, best)
        print(f"|r|>0.9 filter kept {len(kept)} of 24; mRMR TF1-TF6: {sel}")
        print(f"best TTFI: {best['formula']}({best['TF_a']}, {best['TF_b']}, {best['TF_c']}), r = {best['r']:.3f}")

    df.to_csv(out / "texture_features_per_plot.csv", index=False)
    log = {"dates": dates, "images": [str(h) for h in args.hdr], "rois": rois_files,
           "plots_with_features": int(df[feat_cols[0]].notna().sum()) if feat_cols[0] in df else 0,
           "settings": {"pcs": N_PCS, "grey_levels": LEVELS, "window": "3x3", "distance": 1,
                        "directions_deg": list(DIRECTIONS), "symmetric": True,
                        "pairs_counted": "pairs of two pixels of the same plot",
                        "pixels": (f"crop mask NDVI(R898,R684) > 0.6, eroded {erode_px} px" if use_ndvi
                                   else "whole plot: all non-zero pixels inside the polygon"),
                        "pca_on": f"plots {args.train_plots}" if args.train_plots else "all plots",
                        "grey_level_range_percentiles": QUANT_PCT},
           "pca_explained_variance": [float(v) for v in expl]}
    (out / "run_log.json").write_text(json.dumps(log, indent=2))
    print(f"\nwritten: {out / 'texture_features_per_plot.csv'}  ({len(df)} rows, 24 texture features)")


if __name__ == "__main__":
    main()
