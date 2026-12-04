#!/usr/bin/env python3
"""
Label-free feature extraction from UAV hyperspectral cubes (Headwall Co-Aligned HP VNIR-SWIR),
following the White-rust methodology v3:

  B3   band subset 613 -> 483 bands (399-2398 nm; 900-915, 1335-1460, 1785-1965, 2400-2500 nm removed)
  B4   Savitzky-Golay smoothing (width 5, order 2), run on each continuous segment
  B10  crop mask (ENVI mask raster, or NDVI(R898,R684) > 0.6 [x SAM <= 0.3 rad], eroded 1 px)
  B13  mean spectrum of the crop-mask pixels of every ROI (subplot / plot)
  C1   reflectance + first derivative + red-edge parameters (REP, Dr, SDr)
  C1.1 continuum removal: 4 absorption regions x (max band depth, its wavelength, area) = 12
  C2   48 published indices (39 base + 9 SWIR disease indices)
  C3   GLCM texture of PC1-PC3 (3x3 window, distance 1, 4 directions, 64 grey levels, 8 measures) = 24

Everything here is computed on UNSCALED reflectance and needs no disease labels, so it can be run on
all plots of all dates. The label-dependent steps (NDSI/RSI R2 maps, WRI, SHAP-CARS, |r|>0.9 filter,
ReliefF, mRMR, TTFI, VIF) and the single z-score with training-plot constants come AFTER this, on the
output table.

Usage:
  python extract_hs_features.py --config dates.csv --id-cols plot subplot --out features/
      [--train-col train] [--labels di_scores.csv] [--skip-sg] [--sam-ref mustard.csv]

dates.csv columns: date,cube,rois[,mask]
  cube : ENVI reflectance file (.dat/.img/.bsq with a .hdr beside it) or any GDAL raster
  rois : polygon file (shp / gpkg / geojson) with one polygon per subplot and the --id-cols columns
  mask : optional ENVI crop-mask raster (B10 output, mustard class value --mask-value, default 2)
"""
import argparse
import json
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.vrt import WarpedVRT
from rasterio.windows import Window, from_bounds
from scipy.ndimage import binary_erosion
from scipy.signal import savgol_filter
from sklearn.decomposition import PCA

# ----------------------------------------------------------------------------------------- settings
REMOVED = [(900.0, 915.0), (1335.0, 1460.0), (1785.0, 1965.0), (2400.0, 2500.0)]
WL_MIN, WL_MAX = 398.5, 2398.5
VNIR_MAX, SWIR_MIN = 919.72, 921.37          # spectral subset at the VNIR/SWIR join (Step B3)
SG_WINDOW, SG_ORDER = 5, 2                     # Step B4
FD_EDGE_NM = 10.0                              # FD within 10 nm of a removed region is not used (C1)
RED_EDGE = (680.0, 760.0)                      # C1
CR_REGIONS = {                                 # C1.1 / Table 188 (UAV hyperspectral)
    "400_560": (400.0, 560.0),
    "561_750": (561.0, 750.0),
    "930_1100": (930.0, 1100.0),
    "1110_1330": (1110.0, 1330.0),
}
NDVI_MASK = (898.0, 684.0, 0.6)                # B10: NDVI(R898, R684) > 0.6
SAM_MAX_RAD = 0.3
GLCM_LEVELS = 64
N_PCS = 3
SEED = 42


# ------------------------------------------------------------------------------------- 48 indices
def published_indices(r):
    """r(wl) returns reflectance at the nearest band. Tables 186-187 of the methodology."""
    R = r
    ndvi_wi = (R(900) - R(680)) / (R(900) + R(680))   # NDVI used in WI/NDVI (Penuelas et al. 1997)
    ix = {
        # Greenness and canopy structure (17)
        "NDVI780": (R(780) - R(670)) / (R(780) + R(670)),
        "NDVI850": (R(850) - R(650)) / (R(850) + R(650)),
        "NDVI761": (R(761) - R(651)) / (R(761) + R(651)),
        "SR900": R(900) / R(680),
        "SR850": R(850) / R(680),
        "SR761": R(761) / R(651),
        "GNDVI": (R(850) - R(550)) / (R(850) + R(550)),
        "RDVI": (R(800) - R(670)) / np.sqrt(R(800) + R(670)),
        "MSR": (R(800) / R(670) - 1) / np.sqrt(R(800) / R(670) + 1),
        "TVI": 0.5 * (120 * (R(750) - R(550)) - 200 * (R(670) - R(550))),
        "MTVI1": 1.2 * (1.2 * (R(800) - R(550)) - 2.5 * (R(670) - R(550))),
        "MTVI2": 1.5 * (1.2 * (R(800) - R(550)) - 2.5 * (R(670) - R(550)))
                 / np.sqrt((2 * R(800) + 1) ** 2 - (6 * R(800) - 5 * np.sqrt(R(670))) - 0.5),
        "MCARI1": 1.2 * (2.5 * (R(800) - R(670)) - 1.3 * (R(800) - R(550))),
        "TCARI": 3 * ((R(700) - R(670)) - 0.2 * (R(700) - R(550)) * (R(700) / R(670))),
        "VIgreen": (R(550) - R(670)) / (R(550) + R(670)),
        "GI": R(554) / R(677),
        "RR": 1 / R(700),
        # Pigment ratios (12)
        "PSSRa": R(800) / R(680),
        "PSSRb": R(800) / R(635),
        "PSSRc": R(800) / R(470),
        "RARSa": R(675) / R(700),
        "RARSb": R(675) / (R(700) * R(650)),
        "RARSc": R(760) / R(500),
        "SIPI": (R(800) - R(445)) / (R(800) - R(680)),
        "NPCI": (R(680) - R(430)) / (R(680) + R(430)),
        "PSRI": (R(680) - R(500)) / R(750),
        "ARI": 1 / R(550) - 1 / R(700),
        "PPR": (R(550) - R(450)) / (R(550) + R(450)),
        "NRI": (R(570) - R(670)) / (R(570) + R(670)),
        # Photosynthesis and stress (4)
        "PRI": (R(531) - R(570)) / (R(531) + R(570)),
        "NPQI": (R(415) - R(435)) / (R(415) + R(435)),
        "RVSI": (R(712) + R(752)) / 2 - R(732),
        "HI": (R(534) - R(698)) / (R(534) + R(698)) - 0.5 * R(704),
        # Water (3)
        "WI": R(900) / R(970),
        "WI_NDVI": (R(900) / R(970)) / ndvi_wi,
        "NWI2": (R(970) - R(850)) / (R(970) + R(850)),
        # SWIR disease-water, base (3)
        "DWSI1": R(800) / R(1660),
        "DWSI4": R(550) / R(680),
        "ROTI": R(1175) / (R(1982) + R(691)),
        # SWIR disease indices (9)
        "DWSI2": R(1660) / R(550),
        "DWSI3": R(1660) / R(680),
        "DWSI5": (R(800) + R(550)) / (R(1660) + R(680)),
        "NDWI": (R(860) - R(1240)) / (R(860) + R(1240)),
        "MSI": R(1600) / R(820),
        "NDII": (R(819) - R(1649)) / (R(819) + R(1649)),
        "RBIM": R(1148) / R(1301),
        "NDBI": (R(1148) - R(1301)) / (R(1148) + R(1301)),
        "RBIR": (R(1068) - R(1560)) / (R(1068) + R(1560)),
    }
    return ix


INDEX_WAVELENGTHS = sorted({400, 415, 430, 435, 445, 450, 470, 500, 531, 534, 550, 554, 570, 635,
                            650, 651, 670, 675, 677, 680, 691, 698, 700, 704, 712, 732, 750, 752,
                            760, 761, 780, 800, 819, 820, 850, 860, 900, 970, 1068, 1148, 1175,
                            1240, 1301, 1560, 1600, 1649, 1660, 1982})


# ------------------------------------------------------------------------------------ wavelengths
def read_envi_header(path):
    p = Path(path)
    for h in (p.with_suffix(".hdr"), Path(str(p) + ".hdr")):
        if h.exists():
            text = h.read_text(errors="ignore")
            break
    else:
        return None, None
    m = re.search(r"\bwavelength\s*=\s*\{([^}]*)\}", text, re.I)
    if not m:
        return None, None
    wl = np.array([float(v) for v in m.group(1).replace("\n", " ").split(",") if v.strip()])
    u = re.search(r"wavelength units\s*=\s*([^\n\r]+)", text, re.I)
    if (u and u.group(1).strip().lower().startswith(("micro", "um", "µm"))) or wl.max() < 30:
        wl = wl * 1000.0
    s = re.search(r"reflectance scale factor\s*=\s*([0-9.eE+-]+)", text, re.I)
    return wl, (float(s.group(1)) if s else None)


def select_bands(wl):
    """Step B3. Works on the raw 613-band cube and leaves an already-subset 483-band cube unchanged."""
    idx = np.arange(len(wl))
    drops = np.where(np.diff(wl) < 0)[0]
    if len(drops):                                   # VNIR block followed by SWIR block (overlap)
        sensor = np.where(idx <= drops[0], "V", "S")
    else:
        sensor = np.where(wl <= VNIR_MAX + 0.01, "V", "S")
    keep = (wl >= WL_MIN) & (wl <= WL_MAX)
    keep &= ~((sensor == "V") & (wl > VNIR_MAX + 0.01))
    keep &= ~((sensor == "S") & (wl < SWIR_MIN - 0.01))
    for a, b in REMOVED:
        keep &= ~((wl >= a) & (wl <= b))
    sel = idx[keep]
    order = np.argsort(wl[sel], kind="stable")
    return sel[order], sensor[sel][order]


def segment_ids(wl, sensor):
    seg = np.zeros(len(wl), int)
    for i in range(1, len(wl)):
        gap = any(wl[i - 1] <= b and wl[i] >= a for a, b in REMOVED)
        seg[i] = seg[i - 1] + int(gap or sensor[i] != sensor[i - 1])
    return seg


def fd_valid_mask(wl):
    ok = np.ones(len(wl), bool)
    for a, b in REMOVED:
        dist = np.maximum.reduce([a - wl, wl - b, np.zeros_like(wl)])
        ok &= dist >= FD_EDGE_NM
    return ok


# ------------------------------------------------------------------------------- spectral helpers
def smooth(arr, seg, axis):
    out = arr.copy()
    for s in np.unique(seg):
        ii = np.where(seg == s)[0]
        if len(ii) >= SG_WINDOW:
            sl = [slice(None)] * arr.ndim
            sl[axis] = ii
            out[tuple(sl)] = savgol_filter(np.take(arr, ii, axis=axis), SG_WINDOW, SG_ORDER, axis=axis)
    return out


def first_derivative(R, wl, seg):
    """FD(i) = [R(i+1) - R(i-1)] / (wl(i+1) - wl(i-1)) inside each segment (one-sided at its ends)."""
    FD = np.full_like(R, np.nan, dtype=float)
    for s in np.unique(seg):
        ii = np.where(seg == s)[0]
        if len(ii) < 2:
            continue
        r, w = R[ii], wl[ii]
        f = np.empty(len(ii))
        f[1:-1] = (r[2:] - r[:-2]) / (w[2:] - w[:-2])
        f[0] = (r[1] - r[0]) / (w[1] - w[0])
        f[-1] = (r[-1] - r[-2]) / (w[-1] - w[-2])
        FD[ii] = f
    return FD


def upper_hull(x, y):
    """Upper convex hull (continuum), interpolated at every x."""
    hull = []
    for i in range(len(x)):
        while len(hull) >= 2:
            i1, i2 = hull[-2], hull[-1]
            if (x[i2] - x[i1]) * (y[i] - y[i1]) - (y[i2] - y[i1]) * (x[i] - x[i1]) >= 0:
                hull.pop()
            else:
                break
        hull.append(i)
    return np.interp(x, x[hull], y[hull])


def continuum_features(R, wl):
    cr_whole = R / upper_hull(wl, R)
    feats = {}
    for name, (a, b) in CR_REGIONS.items():
        ii = np.where((wl >= a) & (wl <= b))[0]
        w, r = wl[ii], R[ii]
        bd = 1.0 - r / upper_hull(w, r)
        k = int(np.argmax(bd))
        feats[f"CR_{name}_MBD"] = bd[k]
        feats[f"CR_{name}_wlMBD"] = w[k]
        feats[f"CR_{name}_area"] = float(np.sum(bd * np.gradient(w)))
    return cr_whole, feats


def red_edge(FD, wl, fd_ok):
    ii = np.where((wl >= RED_EDGE[0]) & (wl <= RED_EDGE[1]) & fd_ok & np.isfinite(FD))[0]
    k = ii[np.argmax(FD[ii])]
    return {"REP": wl[k], "Dr": FD[k], "SDr": float(np.sum(FD[ii]))}


# --------------------------------------------------------------------------------------- texture
def glcm_maps(q, levels=GLCM_LEVELS):
    """Per-pixel GLCM in a 3x3 window, distance 1, symmetric, mean of 0/45/90/135 deg.
    Returns dict of 8 (H, W) maps: mean, variance, homogeneity, contrast, dissimilarity,
    entropy, second moment (ASM), correlation."""
    qp = np.pad(q.astype(np.int32), 2, mode="reflect")
    offs = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    directions = [(0, 1), (-1, 1), (-1, 0), (-1, -1)]     # 0, 45, 90, 135 degrees
    names = ["mean", "variance", "homogeneity", "contrast", "dissimilarity", "entropy", "ASM", "correlation"]
    acc = {n: 0.0 for n in names}
    for ddy, ddx in directions:
        a_list, b_list = [], []
        for dy, dx in offs:
            ny, nx = dy + ddy, dx + ddx
            if -1 <= ny <= 1 and -1 <= nx <= 1:
                a_list.append(_win(qp, dy, dx))
                b_list.append(_win(qp, ny, nx))
        I = np.stack(a_list + b_list).astype(float)     # symmetric: (i, j) and (j, i)
        J = np.stack(b_list + a_list).astype(float)
        n = I.shape[0]
        mu = I.mean(0)
        var = ((I - mu) ** 2).mean(0)
        d = I - J
        code = I * levels + J
        counts = (code[:, None] == code[None, :]).sum(1)   # how often each pair's cell occurs
        acc["mean"] += mu
        acc["variance"] += var
        acc["homogeneity"] += (1.0 / (1.0 + d ** 2)).mean(0)
        acc["contrast"] += (d ** 2).mean(0)
        acc["dissimilarity"] += np.abs(d).mean(0)
        acc["entropy"] += -(np.log(counts / n)).mean(0)
        acc["ASM"] += counts.sum(0) / n ** 2
        cov = ((I - mu) * (J - mu)).mean(0)
        acc["correlation"] += np.where(var > 0, cov / np.where(var > 0, var, 1), 1.0)
    return {k: v / len(directions) for k, v in acc.items()}


def _win(qp, dy, dx):
    """Value at window offset (dy, dx) for every centre pixel of the original image."""
    h, w = qp.shape[0] - 4, qp.shape[1] - 4
    return qp[2 + dy:2 + dy + h, 2 + dx:2 + dx + w]


# ------------------------------------------------------------------------------------- image I/O
class DateImage:
    """One flight date: cube, ROIs, optional crop-mask raster."""

    def __init__(self, date, cube, rois, mask, args):
        self.date, self.args = str(date), args
        self.src = rasterio.open(cube)
        wl, hdr_scale = read_envi_header(cube)
        if wl is None:
            if args.wavelengths is None:
                sys.exit(f"[{date}] no wavelengths in the ENVI header of {cube}; pass --wavelengths file")
            wl = np.loadtxt(args.wavelengths, delimiter=",", ndmin=1).astype(float)
        if len(wl) != self.src.count:
            sys.exit(f"[{date}] header lists {len(wl)} wavelengths but the cube has {self.src.count} bands")
        self.sel, sensor = select_bands(wl)
        self.wl = wl[self.sel]
        self.seg = segment_ids(self.wl, sensor)
        print(f"[{date}] {self.src.count} bands -> {len(self.sel)} kept "
              f"({self.wl.min():.1f}-{self.wl.max():.1f} nm)"
              + ("" if len(self.sel) == 483 else "  NOTE: methodology expects 483"))
        self.scale = args.scale if args.scale else hdr_scale
        self.rois = gpd.read_file(rois)
        missing = [c for c in args.id_cols if c not in self.rois.columns]
        if missing:
            sys.exit(f"[{date}] ROI file has no column(s) {missing}; columns: {list(self.rois.columns)}")
        if self.src.crs and self.rois.crs and self.rois.crs != self.src.crs:
            self.rois = self.rois.to_crs(self.src.crs)
        self.mask_src = None
        if isinstance(mask, str) and mask.strip():
            m = rasterio.open(mask)
            same = (m.width, m.height, m.transform) == (self.src.width, self.src.height, self.src.transform)
            self.mask_src = m if same else WarpedVRT(m, crs=self.src.crs, transform=self.src.transform,
                                                     width=self.src.width, height=self.src.height,
                                                     resampling=Resampling.nearest)
        self.sam_ref = None
        if args.sam_ref:
            ref = np.loadtxt(args.sam_ref, delimiter=",", skiprows=1)
            self.sam_ref = np.interp(self.wl, ref[:, 0], ref[:, 1])

    def nearest(self, target):
        return int(np.argmin(np.abs(self.wl - target)))

    def read_roi(self, geom):
        """Smoothed reflectance (bands, h, w), ROI mask and crop mask for one polygon."""
        win = from_bounds(*geom.bounds, transform=self.src.transform)
        win = win.round_offsets(op="floor").round_lengths(op="ceil")
        pad = 3
        win = Window(win.col_off - pad, win.row_off - pad, win.width + 2 * pad, win.height + 2 * pad)
        win = win.intersection(Window(0, 0, self.src.width, self.src.height))
        cube = self.src.read(indexes=[int(i) + 1 for i in self.sel], window=win, out_dtype="float32")
        valid = np.all(np.isfinite(cube), 0) & np.any(cube != 0, 0)
        if self.src.nodata is not None:
            valid &= ~np.all(cube == self.src.nodata, 0)
        scale = self.scale
        if scale is None:                                     # auto: 0-1 floats or 0-10000 integers
            med = np.nanmedian(cube[:, valid]) if valid.any() else 0
            scale = 10000.0 if med > 2 else 1.0
        cube = cube / scale
        if not self.args.skip_sg:
            cube = smooth(cube, self.seg, axis=0)
        tr = self.src.window_transform(win)
        roi = geometry_mask([geom], out_shape=cube.shape[1:], transform=tr, invert=True)
        if self.mask_src is not None:
            crop = self.mask_src.read(1, window=win) == self.args.mask_value
        else:
            nir, red = cube[self.nearest(NDVI_MASK[0])], cube[self.nearest(NDVI_MASK[1])]
            with np.errstate(invalid="ignore", divide="ignore"):
                crop = (nir - red) / (nir + red) > NDVI_MASK[2]
            if self.sam_ref is not None:
                ref = self.sam_ref
                with np.errstate(invalid="ignore", divide="ignore"):
                    cosang = np.tensordot(ref, cube, axes=(0, 0)) / (
                        np.linalg.norm(ref) * np.linalg.norm(cube, axis=0))
                crop &= np.arccos(np.clip(cosang, -1, 1)) <= SAM_MAX_RAD
            crop = binary_erosion(crop & valid, structure=np.ones((3, 3)))
        crop &= valid
        return cube, roi, crop, valid


# ---------------------------------------------------------------------------- per-ROI features
def spectral_features(img, R, fd_ok):
    wl = img.wl
    f = {}
    for w, v in zip(wl, R):
        f[f"R_{w:.2f}"] = v
    FD = first_derivative(R, wl, img.seg)
    for w, v, ok in zip(wl, FD, fd_ok):
        if ok:
            f[f"FD_{w:.2f}"] = v
    f.update(red_edge(FD, wl, fd_ok))
    cr_whole, crf = continuum_features(R, wl)
    f.update(crf)
    r = lambda target: R[img.nearest(target)]
    with np.errstate(invalid="ignore", divide="ignore"):
        f.update({k: float(v) for k, v in published_indices(r).items()})
    return f, cr_whole


def texture_features(cube, valid, roi_crop, pca, lo, hi):
    b, h, w = cube.shape
    X = cube.reshape(b, -1).T
    scores = np.zeros((h * w, N_PCS))
    vv = valid.ravel()
    scores[vv] = pca.transform(X[vv])
    f = {}
    for k in range(N_PCS):
        img = scores[:, k].reshape(h, w)
        q = np.floor((img - lo[k]) / (hi[k] - lo[k]) * GLCM_LEVELS)
        q = np.clip(q, 0, GLCM_LEVELS - 1)
        q[~valid] = 0
        maps = glcm_maps(q)
        for name, m in maps.items():
            f[f"PC{k + 1}_{name}"] = float(m[roi_crop].mean())
    return f


# ------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="CSV with columns date,cube,rois[,mask]")
    ap.add_argument("--id-cols", nargs="+", required=True, help="ROI columns that identify a subplot, e.g. plot subplot")
    ap.add_argument("--out", default="features", help="output folder")
    ap.add_argument("--train-col", help="ROI column (1/0) marking training plots; PCA loadings use only these")
    ap.add_argument("--labels", help="optional CSV with date, the id columns and DI / class to join")
    ap.add_argument("--mask-value", type=int, default=2, help="mustard class in the ENVI crop mask (default 2)")
    ap.add_argument("--sam-ref", help="CSV wavelength,reflectance of the mustard endmember (adds SAM <= 0.3 rad)")
    ap.add_argument("--skip-sg", action="store_true", help="cube already Savitzky-Golay smoothed in ENVI")
    ap.add_argument("--scale", type=float, help="divide the cube by this (default: header or auto 1 / 10000)")
    ap.add_argument("--wavelengths", help="text file of band wavelengths (nm) if the header has none")
    ap.add_argument("--pixels-per-roi", type=int, default=500, help="pixels sampled per ROI for the PCA")
    ap.add_argument("--min-pixels", type=int, default=20, help="warn when a ROI has fewer crop pixels")
    args = ap.parse_args()

    cfg = pd.read_csv(args.config, dtype=str)
    if "mask" not in cfg:
        cfg["mask"] = ""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    images = [DateImage(r.date, r.cube, r.rois, r["mask"] if pd.notna(r["mask"]) else "", args)
              for _, r in cfg.iterrows()]
    wl0 = images[0].wl
    for im in images[1:]:
        if len(im.wl) != len(wl0) or np.max(np.abs(im.wl - wl0)) > 0.5:
            sys.exit(f"[{im.date}] kept wavelengths differ from [{images[0].date}]; all dates need the same bands")
    fd_ok = fd_valid_mask(wl0)
    far = [(t, abs(wl0[np.argmin(abs(wl0 - t))] - t)) for t in INDEX_WAVELENGTHS]
    for t, d in far:
        if d > 5:
            print(f"NOTE: index wavelength {t} nm uses a band {d:.1f} nm away")

    # Pass 1: PCA loadings from crop pixels of the training plots (all dates)
    samples = []
    for im in images:
        rois = im.rois
        if args.train_col:
            rois = rois[rois[args.train_col].astype(str).isin(["1", "True", "true", "train", "yes"])]
        for _, row in rois.iterrows():
            cube, roi, crop, valid = im.read_roi(row.geometry)
            px = cube[:, roi & crop].T
            if len(px):
                samples.append(px[rng.choice(len(px), min(len(px), args.pixels_per_roi), replace=False)])
    if not samples:
        sys.exit("no crop pixels found inside the ROIs; check the mask / NDVI threshold / ROI file")
    S = np.vstack(samples)
    pca = PCA(n_components=N_PCS, random_state=SEED).fit(S)
    sc = pca.transform(S)
    lo, hi = np.percentile(sc, 0.1, axis=0), np.percentile(sc, 99.9, axis=0)   # fixed 64-level range, all dates
    cum = np.cumsum(pca.explained_variance_ratio_)[-1]
    print(f"PCA on {len(S)} crop pixels ({'training plots' if args.train_col else 'ALL plots'}): "
          f"PC1-PC{N_PCS} explain {cum * 100:.1f}% of variance")
    np.savez(out / "pca_loadings.npz", components=pca.components_, mean=pca.mean_, lo=lo, hi=hi,
             wavelengths=wl0, explained=pca.explained_variance_ratio_)

    # Pass 2: features of every ROI on every date
    rows, spectra, crs_ = [], [], []
    for im in images:
        n_low = 0
        for _, row in im.rois.iterrows():
            cube, roi, crop, valid = im.read_roi(row.geometry)
            rc = roi & crop
            ids = {c: row[c] for c in args.id_cols}
            base = {"date": im.date, **ids, "n_crop_px": int(rc.sum()), "n_roi_px": int(roi.sum())}
            if args.train_col:
                base[args.train_col] = row[args.train_col]
            if rc.sum() == 0:
                print(f"[{im.date}] {ids}: no crop pixels, skipped")
                continue
            n_low += rc.sum() < args.min_pixels
            R = cube[:, rc].mean(1)
            f, cr_whole = spectral_features(im, R, fd_ok)
            f.update(texture_features(cube, valid, rc, pca, lo, hi))
            rows.append({**base, **f})
            spectra.append({**base, **{f"{w:.2f}": v for w, v in zip(im.wl, R)}})
            crs_.append({**base, **{f"{w:.2f}": v for w, v in zip(im.wl, cr_whole)}})
        print(f"[{im.date}] {len(im.rois)} ROIs done" + (f"; {n_low} with < {args.min_pixels} crop pixels" if n_low else ""))

    df = pd.DataFrame(rows)
    keys = ["date"] + args.id_cols
    if args.labels:
        lab = pd.read_csv(args.labels, dtype={"date": str})
        df = df.merge(lab, on=keys, how="left")
    df.to_csv(out / "hs_features_all_dates.csv", index=False)
    pd.DataFrame(spectra).to_csv(out / "mean_reflectance_spectra.csv", index=False)
    pd.DataFrame(crs_).to_csv(out / "continuum_removed_spectra.csv", index=False)

    groups = [("R_", "reflectance (C1)"), ("FD_", "first derivative (C1)"),
              ("CR_", "continuum-removal parameters (C1.1)"), ("PC", "GLCM texture of PC1-PC3 (C3)")]
    with np.errstate(all="ignore"):
        names = list(published_indices(lambda t: np.float64(t)).keys())
    counts = {g: sum(c.startswith(p) for c in df.columns) for p, g in groups}
    counts["red-edge parameters (C1)"] = 3
    counts["published indices (C2)"] = len(names)
    total = sum(counts.values())
    rep = df["REP"]
    log = {"dates": [im.date for im in images], "n_rows": len(df), "feature_counts": counts,
           "total_features": total, "bands_kept": len(wl0),
           "fd_bands_dropped_within_10nm_of_removed_regions": int((~fd_ok).sum()),
           "savitzky_golay": None if args.skip_sg else [SG_WINDOW, SG_ORDER],
           "crop_mask": "ENVI raster" if images[0].mask_src is not None else
                        f"NDVI(R898,R684) > 0.6{' x SAM <= 0.3 rad' if args.sam_ref else ''}, eroded 1 px",
           "pca_cumulative_variance": float(cum),
           "pca_fitted_on": "training plots" if args.train_col else "all plots (set --train-col!)",
           "REP_outside_690_740": int(((rep < 690) | (rep > 740)).sum())}
    (out / "run_log.json").write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=2))


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=rasterio.errors.NotGeoreferencedWarning)
    main()
