# ===== Cell 1: your files =====
HDR_FILE = r"D:\Coalighned\24_02_2026\subset_200526.hdr"
ROI_FILE = r"D:\Coalighned\24_02_2026\48_plot_roi_new.xml"
OUT_DIR  = r"D:\Animesh\UAV_HX_features\24_02_26\textural features"
from pathlib import Path
Path(OUT_DIR).mkdir(parents=True, exist_ok=True)
OUT_CSV = str(Path(OUT_DIR) / "texture_features_per_plot_24_02_26.csv")

# ===== Cell 2: imports and settings (Ma et al. 2026; methodology v3, Step C3) =====
import re, warnings
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore", category=RuntimeWarning)

N_PCS = 3                                   # PC1-PC3
LEVELS = 64                                 # grey levels
DIRECTIONS = [(0, 1), (-1, 1), (-1, 0), (-1, -1)]   # 0, 45, 90, 135 degrees; distance 1
MEASURES = ["mean", "variance", "homogeneity", "contrast", "dissimilarity", "entropy", "ASM", "correlation"]
PCA_ROW_STEP, PCA_MAX_PER_PLOT, SEED = 3, 4000, 42

# ===== Cell 3: read the ENVI header and open the cube (memory-mapped, not loaded) =====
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
    """(rows, cols, bands) float32 for one plot window"""
    if interleave == "bil":
        return np.asarray(mm[r0:r1:step, :, c0:c1], dtype=np.float32).transpose(0, 2, 1)
    if interleave == "bsq":
        return np.asarray(mm[:, r0:r1:step, c0:c1], dtype=np.float32).transpose(1, 2, 0)
    return np.asarray(mm[r0:r1:step, c0:c1, :], dtype=np.float32)

print(f"{samples} x {lines} pixels, {bands} bands ({wl.min():.0f}-{wl.max():.0f} nm), {interleave.upper()}, file: {data_file}")

# ===== Cell 4: read the 48 plot polygons from the ENVI ROI XML =====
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
    """pixel window around the plot and the polygon mask inside it"""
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

rois = read_rois(ROI_FILE)
print(len(rois), "plots in the ROI file")

# ===== Cell 5: GLCM (3x3 window, distance 1, 4 directions, symmetric; only pairs of two crop pixels of the plot) =====
def glcm_maps(q, use):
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
        I = np.stack(A + B).astype(np.float32)          # (i, j) and (j, i)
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

# ===== Cell 6: PCA of the crop pixels of all plots -> PC1-PC3 and a fixed 64-level range =====
rng = np.random.default_rng(SEED)
samples_px = []
for roi in rois:
    win, poly = plot_window(roi)
    if win is None:
        continue
    r0, r1, c0, c1 = win
    blk = read_block(r0, r1, c0, c1, PCA_ROW_STEP)
    crop = np.all(np.isfinite(blk), 2) & np.any(blk != 0, 2)        # soil and grass are 0 in your image
    px = blk[crop & poly[::PCA_ROW_STEP]]
    if len(px):
        samples_px.append(px[rng.choice(len(px), min(len(px), PCA_MAX_PER_PLOT), replace=False)])
X = np.vstack(samples_px).astype(np.float64)
pca_mean = X.mean(0)
val, vec = np.linalg.eigh(np.cov((X - pca_mean).T))
order = np.argsort(val)[::-1]
comps = vec[:, order[:N_PCS]].T
comps *= np.sign(comps[np.arange(N_PCS), np.argmax(np.abs(comps), 1)])[:, None]
explained = val[order[:N_PCS]] / val.sum()
scores = (X - pca_mean) @ comps.T
lo, hi = np.percentile(scores, 0.1, 0), np.percentile(scores, 99.9, 0)
np.savez(Path(OUT_CSV).with_name("pca_model.npz"), mean=pca_mean, components=comps, lo=lo, hi=hi, explained=explained)
print(f"PCA on {len(X)} crop pixels: PC1-PC3 explain {np.round(explained * 100, 2)} %")

# ===== Cell 7: 24 texture features of every plot =====
rows = []
for roi in rois:
    win, poly = plot_window(roi)
    if win is None:
        print(roi["roi_name"], "outside the image"); continue
    r0, r1, c0, c1 = win
    blk = read_block(r0, r1, c0, c1)
    crop = np.all(np.isfinite(blk), 2) & np.any(blk != 0, 2)
    use = crop & poly                                              # crop pixels of this plot
    row = {"plot": roi["plot"], "roi_name": roi["roi_name"], "n_plot_px": int(poly.sum()), "n_crop_px": int(use.sum())}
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
    print(roi["roi_name"], row["n_crop_px"], "crop pixels")
df = pd.DataFrame(rows)

# ===== Cell 8: save =====
df.to_csv(OUT_CSV, index=False)
print("saved", OUT_CSV)
df
