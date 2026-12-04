# UAV hyperspectral feature extraction – post-symptomatic white rust (previous-year images)

Scope: **UAV hyperspectral camera only** (Headwall Co-Aligned HP, VNIR–SWIR), post-symptomatic dates.
Follows Parts B–C of *White_rust_methodology_2026-27_v3* (Steps B3, B4, B9–B10, B13, C1, C1.1, C2, C3).
Everything here is **label-free**: it runs on all plots and dates, before the split and before any disease score is used.

## 1. What is extracted for every subplot on every date (≈ 1055 features)

| Group | Step | Count | Definition |
|---|---|---|---|
| Reflectance | C1 | 483 | mean of the crop-mask pixels of the subplot, native Headwall bands (no binning) |
| First derivative | C1 | 483 (≈ 465 used) | FD(λi) = [R(λi+1) − R(λi−1)] / (λi+1 − λi−1) within each continuous segment; bands within 10 nm of a removed region are dropped |
| Red-edge parameters | C1 | 3 | REP = λ of max FD in 680–760 nm; Dr = that max FD; SDr = Σ FD over 680–760 nm |
| Continuum-removal parameters | C1.1 | 12 | feature-wise upper hull in 400–560, 561–750, 930–1100, 1110–1330 nm; per region: max band depth (MBD), its wavelength (λMBD), area Σ BD·Δλ |
| Published indices | C2 | 48 | 17 greenness/structure, 12 pigment, 4 stress (PRI, NPQI, RVSI, HI), 3 water, 3 base SWIR (DWSI-1, DWSI-4, ROTI), 9 SWIR disease (DWSI-2/3/5, NDWI, MSI, NDII, RBIM, NDBI, RBIR); formulas = Tables 186–187 |
| Texture | C3 | 24 | GLCM of PC1–PC3 (3 × 3 window, distance 1, mean of 0/45/90/135°, 64 grey levels): mean, variance, homogeneity, contrast, dissimilarity, entropy, second moment, correlation; averaged over the crop-mask pixels |

Also written: the whole-spectrum continuum-removed spectrum (for Step 1.1.4) and the mean reflectance spectrum of every subplot (for the NDSI/RSI R² maps and the WRI search).

**Not extracted here (they need the disease index and the plot split):** NDSI / RSI R² maps → best NDSI, best RSI; WRI search; SHAP-top-40% → CARS optimal wavelengths; |r| > 0.9 filter → ReliefF (VI); mRMR (TF1–TF6) → TTFI; VIF → DSF-HS; the single z-score with training-plot mean and SD (Step D3). These run on `hs_features_all_dates.csv` once the DI scores are joined.

## 2. Pre-processing done inside the script

1. **B3 band subset:** keeps 399–2398 nm; removes 900–915, 1335–1460, 1785–1965, 2400–2500 nm; VNIR ≤ 919.72 nm and SWIR ≥ 921.37 nm at the detector join → 483 bands from the 613-band cube. An ENVI cube already subset to 483 bands passes through unchanged.
2. **B4 Savitzky–Golay (5, 2)** on each continuous segment (skip with `--skip-sg` if already smoothed in ENVI).
3. **B10 crop mask:** your ENVI mask raster (mustard = 2), or else NDVI(R898, R684) > 0.6 [× SAM ≤ 0.3 rad if `--sam-ref` is given], eroded by 1 pixel.
4. **B13:** mean spectrum of crop-mask pixels inside each subplot polygon (flowers kept).
5. **PCA for texture:** loadings from crop pixels of the **training plots** of all dates (`--train-col`), stored in `pca_loadings.npz` with a fixed grey-level range so texture is comparable between dates.

Only the window around each polygon is read, so multi-GB cubes never have to fit in memory.

## 3. How to run (on the computer that has the cubes)

```bash
pip install numpy pandas scipy scikit-learn rasterio geopandas
```

Make `dates.csv` (one row per flight date; `mask` column optional):

```
date,cube,rois,mask
240205,D:/wr2024/hs_240205_refl.dat,D:/wr2024/subplots.shp,D:/wr2024/mask_240205.dat
240212,...
240219,...
240226,D:/wr2024/hs_240226_refl.dat,D:/wr2024/subplots.shp,D:/wr2024/mask_240226.dat
```

The subplot polygon file needs ID columns (e.g. `plot`, `subplot`) and, ideally, a `train` column (1 = training plot) for the PCA loadings.

```bash
python extract_hs_features.py --config dates.csv --id-cols plot subplot --train-col train --out features
```

Options: `--labels di.csv` (columns `date, plot, subplot, DI, ...`) joins the scores; `--skip-sg`; `--mask-value 2`; `--scale 10000` if the cube is stored ×10000 (otherwise read from the header or detected); `--wavelengths wl.txt` if the header has no wavelength list.

Outputs in `features/`: `hs_features_all_dates.csv` (one row per subplot × date), `mean_reflectance_spectra.csv`, `continuum_removed_spectra.csv`, `pca_loadings.npz`, `run_log.json` (feature counts and checks).

Self-test without real data: `python make_synthetic_test.py <folder>` writes two synthetic 613-band dates plus `dates.csv`; then run the extractor on that `dates.csv`.

## 4. Checks after running (from the methodology)

- `run_log.json` → `bands_kept` should be 483; `REP_outside_690_740` should be 0 or close to it.
- λMBD near 495, 670, 970 and 1200 nm on healthy subplots.
- `n_crop_px` per subplot: **severely infected subplots can fall below NDVI 0.6** (chlorosis, stagheads) and lose pixels. Plot `n_crop_px` against DI; if the most diseased subplots lose most of their pixels, the mask is removing the disease signal — use the ENVI SAM × NDVI mask, or lower the NDVI threshold for that date and record it.
- With 4 dates of one season, evaluate any model with plot-grouped CV (all dates of a plot on one side).

## 5. Assumptions to confirm

- WI/NDVI uses NDVI = (R900 − R680)/(R900 + R680) (Peñuelas et al. 1997); the table does not say which NDVI.
- Index wavelengths use the nearest band; the script reports any index band more than 5 nm away.
- GLCM grey levels: 64 levels between the 0.1 and 99.9 percentiles of the training crop-pixel PC scores, fixed for all dates.

---

# Plot-level texture only (Step C3, Ma et al. 2026): `HS_texture_per_plot.ipynb`

The notebook (and the same code as a script, `hs_texture_per_plot.py`) gives **one row per plot with the 24 GLCM texture features** of the UAV hyperspectral image. It needs only `numpy` and `pandas`; the optional TTFI step also needs `scikit-learn`.

- **Input:** the ENVI cube, e.g. `D:\Coalighned\24_02_2026\subset_200526.hdr` (483 bands, BIL, float32, geographic WGS-84), and the ENVI ROI XML `48_plot_roi_new.xml` (ROI #1–#48 → plots 1–48).
- **Settings:** PCA of the plot pixels → PC1–PC3; 64 grey levels with one fixed range; GLCM in a 3 × 3 window, distance 1, mean of 0°/45°/90°/135°, symmetric; 8 measures (mean, variance, homogeneity, contrast, dissimilarity, entropy, ASM, correlation); averaged over all pixels of each plot polygon.
- **Pixels:** every non-zero pixel inside the plot polygon. The input image is already masked in ENVI (soil and grasses = 0), so these are the crop pixels of the plot. Only pairs of two pixels of the same plot enter the GLCM, so alleys and neighbouring plots do not. ROI #1 and #48 reach slightly past the image edge; only their part inside the image is used. (A crop-mask option, NDVI > 0.6, exists but is off.)
- **Optional, with DI scores:** |r| > 0.9 filter → mRMR top 6 (TF1–TF6) → 360 TTFI candidates; uses the training plots only.
- **Outputs** (in `OUT_DIR`): `texture_features_per_plot.csv`, `pca_model.npz` (reuse it for the other dates so that all dates share one PCA and one grey-level range), `run_log.json`; with DI: `mrmr_TF1_TF6.csv`, `ttfi_candidates.csv`.

To use it, open the notebook in Jupyter, edit the paths in Section 2 and run all cells. For several dates, list all headers in `HDR_FILES`.
