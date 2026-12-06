# Figures for the net-house slides.
#   setup_figure: methodology Figure 14 edited - no T/RH logger in the polythene tent, no hyperspectral camera on the
#                 stand (hyperspectral data come from the ASD only).
#   pot_processing_figure: synthetic pot image - upper-surface view (pustules are on the lower surface, so only
#                 chlorotic patches are visible), OSAVI, Otsu crop mask (threshold set automatically per image; no
#                 fixed value), thermal image with the mask moved inward by a small buffer.
import io, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def setup_figure(docx, out):
    with zipfile.ZipFile(docx) as z:
        im = Image.open(io.BytesIO(z.read("word/media/image14.png"))).convert("RGB")
    d = ImageDraw.Draw(im)
    f28 = ImageFont.truetype(FONT_SANS, 28)
    f20 = ImageFont.truetype(FONT_SANS, 21)
    tent = im.getpixel((700, 600))
    d.rectangle((808, 448, 888, 562), fill=tent)                      # T/RH logger and its label
    d.rectangle((1592, 216, 1654, 297), fill="white")                 # HS camera box and its label
    d.rectangle((1140, 150, 1725, 182), fill="white")                 # 'HS line scanner moves along the boom'
    d.text(((1140 + 1725) / 2, 166), "stand with boom: RGB, MS and thermal (TIR) cameras", fill="black", font=f20,
           anchor="mm")
    d.rectangle((1484, 272, 1525, 295), fill="white")                 # camera label 'MX' -> 'MS' (deck abbreviation)
    d.text((1504, 291), "MS", fill=(26, 26, 26), font=ImageFont.truetype(FONT_SANS, 19), anchor="ms")
    for (x0, y0, x1, y1), text in (((222, 90, 772, 135), "(a) Droplet inoculation and polythene cover"),
                                   ((1260, 26, 1808, 71), "(b) Imaging the plant from above (nadir)")):
        d.rectangle((x0, y0, x1, y1), fill="white")
        d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, fill="black", font=f28, anchor="mm")
    im = im.crop((0, 8, im.width, 872))
    im.save(out, optimize=True)
    return im.size


def pot_processing_figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from scipy import ndimage as ndi
    from skimage.filters import threshold_otsu
    from skimage import morphology, measure

    for fp in ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",):
        font_manager.fontManager.addfont(fp)
    plt.rcParams["font.family"] = "Liberation Serif"
    rng = np.random.default_rng(7)
    n = 320
    yy, xx = np.mgrid[0:n, 0:n]
    cx = cy = n / 2
    r = np.hypot(xx - cx, yy - cy)
    cls = np.zeros((n, n), int)                                       # 0 cloth, 1 rim, 2 soil, 3 leaf, 4 chlorotic, 5 marker/panel
    cls[r < 146] = 1
    cls[r < 136] = 2
    leaves = np.zeros((n, n), bool)
    patch = np.zeros((n, n), bool)
    noise = ndi.gaussian_filter(rng.random((n, n)), 4)
    for k, ang in enumerate(np.deg2rad([10, 55, 100, 150, 200, 245, 290, 335])):
        L, W = (78, 22) if k % 2 else (66, 19)
        ex, ey = cx + 0.55 * L * np.cos(ang), cy + 0.55 * L * np.sin(ang)
        u = (xx - ex) * np.cos(ang) + (yy - ey) * np.sin(ang)
        v = -(xx - ex) * np.sin(ang) + (yy - ey) * np.cos(ang)
        leaf = (u / L) ** 2 + (v / W) ** 2 < 1
        leaves |= leaf
        if k in (1, 4, 6):                                            # chlorotic patches on the upper surface
            patch |= leaf & (noise > np.quantile(noise[leaf], 0.62))
    cls[leaves] = 3
    cls[patch] = 4
    for (x0, y0) in ((8, 8), (n - 24, 8), (8, n - 24), (n - 24, n - 24)):
        cls[y0:y0 + 14, x0:x0 + 14] = 5
    cls[10:30, n - 70:n - 34] = 5
    # RGB
    col = {0: (0.08, 0.08, 0.08), 1: (0.36, 0.24, 0.17), 2: (0.45, 0.33, 0.24), 3: (0.20, 0.52, 0.19),
           4: (0.60, 0.66, 0.26), 5: (0.86, 0.86, 0.88)}
    rgb = np.zeros((n, n, 3))
    for c, v in col.items():
        rgb[cls == c] = v
    rgb = np.clip(rgb + rng.normal(0, 0.015, rgb.shape), 0, 1)
    # MS (multispectral) reflectance and OSAVI
    red = {0: 0.03, 1: 0.20, 2: 0.18, 3: 0.05, 4: 0.10, 5: 0.60}
    nir = {0: 0.07, 1: 0.27, 2: 0.25, 3: 0.46, 4: 0.39, 5: 0.60}
    R = np.zeros((n, n)); N = np.zeros((n, n))
    for c in red:
        R[cls == c] = red[c]; N[cls == c] = nir[c]
    R += rng.normal(0, 0.008, R.shape); N += rng.normal(0, 0.012, N.shape)
    osavi = 1.16 * (N - R) / (N + R + 0.16)
    t = threshold_otsu(osavi)
    mask = osavi > t
    lab = measure.label(mask)
    if lab.max():
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        mask = lab == sizes.argmax()                                  # keep the plant (largest connected region)
    mask = ndi.binary_closing(mask, structure=morphology.disk(2))
    # thermal (coarser pixels)
    temp = {0: 29.5, 1: 26.8, 2: 25.9, 3: 19.2, 4: 19.2, 5: 27.5}
    T = np.zeros((n, n))
    for c in temp:
        T[cls == c] = temp[c]
    T += rng.normal(0, 0.25, T.shape)
    b = 4                                                             # one thermal pixel = 4 x 4 MS pixels here
    Tt = T.reshape(n // b, b, n // b, b).mean(axis=(1, 3))            # thermal image on its own (coarser) grid
    mask_t = mask[b // 2::b, b // 2::b]                               # MS mask moved onto the thermal grid (nearest neighbour)
    keep_t = ndi.binary_erosion(mask_t, iterations=1)                 # inner buffer: one thermal pixel
    ring_t = mask_t & ~keep_t                                         # mixed leaf-background edge pixels, dropped

    fig, ax = plt.subplots(1, 4, figsize=(16, 4.6), gridspec_kw=dict(wspace=0.32))
    ttl = ["(1) RGB, upper surface: chlorotic patches\n(white pustules are on the lower surface)",
           "(2) OSAVI from the calibrated\nMS bands (840, 668 nm)",
           "(3) Crop mask: Otsu threshold set\nautomatically for each image",
           "(4) Thermal (°C): mask moved onto the\nthermal pixels; edge pixels (cyan) dropped"]
    ax[0].imshow(rgb)
    im1 = ax[1].imshow(osavi, cmap="RdYlGn", vmin=-0.1, vmax=0.8)
    cb = fig.colorbar(im1, ax=ax[1], fraction=0.046, pad=0.03); cb.ax.tick_params(labelsize=10)
    ax[2].imshow(mask, cmap="gray")
    im3 = ax[3].imshow(Tt, cmap="inferno", vmin=17, vmax=31, interpolation="nearest")
    ov = np.zeros(Tt.shape + (4,))
    ov[~mask_t] = (1, 1, 1, 0.62)                                     # outside the mask: not used (faded)
    ov[ring_t] = (0, 1, 1, 1)                                         # edge pixels removed by the buffer
    ax[3].imshow(ov, interpolation="nearest")
    cb = fig.colorbar(im3, ax=ax[3], fraction=0.046, pad=0.03); cb.ax.tick_params(labelsize=10)
    for a, s in zip(ax, ttl):
        a.set_title(s, fontsize=13.5); a.set_xticks([]); a.set_yticks([])
    fig.savefig(out, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return Image.open(out).size
