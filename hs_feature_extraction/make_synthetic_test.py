import numpy as np, rasterio, geopandas as gpd, sys
from rasterio.transform import from_origin
from shapely.geometry import box
out = sys.argv[1]
wl = np.r_[400 + 2.2 * np.arange(273), np.linspace(900, 2500, 340)]
def veg(s):  # s = severity 0..1
    g = lambda c, w, a: a * np.exp(-0.5 * ((wl - c) / w) ** 2)
    vis = 0.04 + g(550, 25, 0.06 * (1 - 0.5 * s)) + 0.03 * s * (wl < 700)
    rep = 715 - 12 * s
    nir = (0.48 - 0.15 * s) / (1 + np.exp(-(wl - rep) / 12))
    r = vis + nir - g(970, 25, 0.03) - g(1200, 40, 0.06) - g(1450, 60, 0.30) - g(1940, 70, 0.35)
    r = np.where(wl > 1300, r - 0.00012 * (wl - 1300), r)
    return np.clip(r, 0.01, 1)
soil = 0.08 + 0.00012 * (wl - 400)
rng = np.random.default_rng(0)
H, W = 80, 160
for date, sev_scale in [("240205", 0.2), ("240226", 0.6)]:
    cube = np.zeros((len(wl), H, W), np.float32)
    rois = []
    for p in range(4):
        for s in range(2):
            r0, c0 = 10 + s * 35, 10 + p * 37
            sev = sev_scale * (p / 3)
            cover = rng.random((30, 30)) > 0.25
            px = np.where(cover[None], veg(sev)[:, None, None], soil[:, None, None])
            px = px + rng.normal(0, 0.003, px.shape)
            cube[:, r0:r0 + 30, c0:c0 + 30] = px
            x0, y0 = 500000 + c0 * 0.022, 3100000 - r0 * 0.022
            rois.append(dict(plot=f"P{p+1}", subplot=s + 1, train=int(p < 3), geometry=box(x0 + 0.05, y0 - 30 * 0.022 + 0.05, x0 + 30 * 0.022 - 0.05, y0 - 0.05)))
    cube[cube == 0] = 0
    cube = (cube * 10000).astype(np.int16)
    prof = dict(driver="ENVI", width=W, height=H, count=len(wl), dtype="int16", crs="EPSG:32643",
                transform=from_origin(500000, 3100000, 0.022, 0.022))
    with rasterio.open(f"{out}/hs_{date}.dat", "w", **prof) as d:
        d.write(cube)
    with open(f"{out}/hs_{date}.hdr", "a") as h:
        h.write("wavelength units = Nanometers\nwavelength = {" + ", ".join(f"{w:.2f}" for w in wl) + "}\n")
    gpd.GeoDataFrame(rois, crs="EPSG:32643").to_file(f"{out}/rois_{date}.gpkg")
open(f"{out}/dates.csv", "w").write("date,cube,rois\n" + "".join(f"{d},{out}/hs_{d}.dat,{out}/rois_{d}.gpkg\n" for d in ["240205", "240226"]))
