# =====================================================================================
#  SCRIPT B - COMBINED texture feature selection on the 4 dates (2025-26), TRAINING plots only
#  Input: the 4 files A2_texture_24_features_<date>.csv of Script A (same PCA for all dates).
#  33 training plots x 4 dates = 132 training plot-dates: z-score -> |r| > 0.9 filter -> mRMR TF1-TF6 -> TTFI.
#  The fixed TF1-TF6 and TTFI are then computed for all 48 plots x 4 dates = 192 plot-dates.
#  All 4 dates of a plot are on the same side (TRAIN or TEST).
# =====================================================================================

# ===== Step 0: your files =====
TEXTURE_FILES = {
    "11_02_26": r"D:\Animesh\UAV_HX_features\11_02_26\textural features\A2_texture_24_features_11_02_26.csv",
    "24_02_26": r"D:\Animesh\UAV_HX_features\24_02_26\textural features\A2_texture_24_features_24_02_26.csv",
    "03_03_26": r"D:\Animesh\UAV_HX_features\03_03_26\textural features\A2_texture_24_features_03_03_26.csv",
    "13_03_26": r"D:\Animesh\UAV_HX_features\13_03_26\textural features\A2_texture_24_features_13_03_26.csv",
}
OUT_DIR = r"D:\Animesh\UAV_HX_features\texture_selection_4dates"
R_LIMIT, N_TF, SEED = 0.9, 6, 42

import json, itertools, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_selection import mutual_info_regression
warnings.filterwarnings("ignore", category=RuntimeWarning)
OUT = Path(OUT_DIR); OUT.mkdir(parents=True, exist_ok=True)

# ===== Step 1: join the 4 dates  -> B1_texture_24_features_4dates.csv =====
data = pd.concat([pd.read_csv(f) for f in TEXTURE_FILES.values()], ignore_index=True)
data["date"] = data["date"].astype(str)
FEATS = [c for c in data.columns if c.startswith("PC")]
assert len(FEATS) == 24, FEATS
assert data.groupby("plot")["split"].nunique().max() == 1, "a plot is TRAIN on one date and TEST on another"
data.to_csv(OUT / "B1_texture_24_features_4dates.csv", index=False)
train = data[data["split"] == "TRAIN"].dropna(subset=FEATS + ["DI"]).copy()
print(f"{len(data)} plot-dates; TRAIN {len(train)} ({train['plot'].nunique()} plots), "
      f"TEST {(data['split'] == 'TEST').sum()} ({data.loc[data['split'] == 'TEST', 'plot'].nunique()} plots)")
print(pd.crosstab(train["date"], train["severity_level"]))

# ===== Step 2: one z-score with the TRAINING mean and SD (all 4 dates together)
#               -> B2_zscore_constants_train.csv =====
mu, sd = train[FEATS].mean(), train[FEATS].std(ddof=0).replace(0, 1)
z = data.copy()
z[FEATS] = (data[FEATS] - mu) / sd
pd.DataFrame({"feature": FEATS, "train_mean": mu.values, "train_sd": sd.values}).to_csv(OUT / "B2_zscore_constants_train.csv", index=False)
ztrain = z.loc[train.index]

# ===== Step 3: |r| > 0.9 filter on the 132 TRAINING plot-dates  -> B3_r09_filter_train.csv
#               (also |r| with DI within each date, to see if a feature works on every date) =====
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
if len(kept) < N_TF:
    kept += [f for f in relevance.sort_values(ascending=False).index if f not in kept][:N_TF - len(kept)]
r_tab = pd.DataFrame({"feature": relevance.index, "abs_r_with_DI_pooled": relevance.values})
for d, g in ztrain.groupby("date"):
    r_tab[f"abs_r_{d}"] = r_tab["feature"].map(g[FEATS].corrwith(g["DI"]).abs())
r_tab["abs_r_with_DAS"] = r_tab["feature"].map(ztrain[FEATS].corrwith(ztrain["DAS"]).abs())
r_tab["kept"] = r_tab["feature"].isin(kept)
r_tab["removed_as_near_copy_of"] = r_tab["feature"].map(near_of).where(~r_tab["kept"])
r_tab.sort_values("abs_r_with_DI_pooled", ascending=False).to_csv(OUT / "B3_r09_filter_train.csv", index=False)
print(f"|r| > {R_LIMIT} filter: {len(kept)} of 24 kept")

# ===== Step 4: mRMR on the TRAINING plot-dates -> TF1-TF6  -> B4_mrmr_TF1_TF6_train.csv =====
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
pd.DataFrame({"TF": list(TF), "feature": selected, "mRMR_score": scores, "MI_with_DI": mi_rel[selected].values,
              "abs_r_with_DI": relevance[selected].values}).to_csv(OUT / "B4_mrmr_TF1_TF6_train.csv", index=False)
print("TF1-TF6:", TF)

# ===== Step 5: TTFI search on the TRAINING plot-dates (unscaled values; 120 triplets x 3 formulas = 360)
#               -> B5_ttfi_candidates_train.csv =====
FORMULAS = {"TTFI1": (lambda a, b, c: (a + b) / c,           lambda a, b, c: c,     "(a + b) / c"),
            "TTFI2": (lambda a, b, c: a * b / c,             lambda a, b, c: c,     "a * b / c"),
            "TTFI3": (lambda a, b, c: a * (a + b) / (b + c), lambda a, b, c: b + c, "a * (a + b) / (b + c)")}
cand_rows = []
for ta, tb, tc in itertools.permutations(TF, 3):
    A, B, Cc = (train[TF[t]].values for t in (ta, tb, tc))
    for name, (fn, den, text) in FORMULAS.items():
        dd = den(A, B, Cc)
        valid = bool(np.all(dd > 0) or np.all(dd < 0)) and np.min(np.abs(dd)) > 1e-6 * max(np.max(np.abs(dd)), 1e-12)
        with np.errstate(all="ignore"):
            v = fn(A, B, Cc)
        r = np.corrcoef(v, train["DI"].values)[0, 1] if valid and np.all(np.isfinite(v)) and np.std(v) > 0 else np.nan
        cand_rows.append({"formula": name, "expression": text, "TFa": ta, "TFb": tb, "TFc": tc, "a": TF[ta], "b": TF[tb], "c": TF[tc],
                          "denominator_ok": valid, "r_with_DI": r, "abs_r": abs(r)})
ttfi = pd.DataFrame(cand_rows).sort_values("abs_r", ascending=False, na_position="last").reset_index(drop=True)
ttfi.to_csv(OUT / "B5_ttfi_candidates_train.csv", index=False)
best = ttfi.iloc[0]
print(f"TTFI = {best.formula}: {best.expression}, a={best.a}, b={best.b}, c={best.c}; r = {best.r_with_DI:.3f} "
      f"on {len(train)} training plot-dates")

# ===== Step 6: FINAL TF1-TF6 + TTFI of all 48 plots x 4 dates (fixed on TRAIN)
#               -> B6_TF_TTFI_definition.csv, B6_TF1_TF6_TTFI_4dates.csv, B6_TF1_TF6_TTFI_4dates_zscore.csv
#               and one file per date in OUT_DIR\per_date\ =====
final = data[["date", "plot", "split", "group", "sowing", "variety", "DAS", "stage", "DI", "severity_level"]].copy()
for t, f in TF.items():
    final[t] = data[f]
with np.errstate(all="ignore"):
    final["TTFI"] = FORMULAS[best.formula][0](data[best.a], data[best.b], data[best.c])
OUTCOLS = list(TF) + ["TTFI"]
f_mu, f_sd = final.loc[train.index, OUTCOLS].mean(), final.loc[train.index, OUTCOLS].std(ddof=0).replace(0, 1)
final_z = final.copy()
final_z[OUTCOLS] = (final[OUTCOLS] - f_mu) / f_sd
defs = pd.DataFrame({"name": OUTCOLS,
                     "definition": [TF[t] for t in TF] + [f"{best.formula} = {best.expression}; a={best.a}, b={best.b}, c={best.c}"],
                     "abs_r_with_DI_train": [relevance[TF[t]] for t in TF] + [abs(best.r_with_DI)],
                     "train_mean": f_mu.values, "train_sd": f_sd.values})
defs.to_csv(OUT / "B6_TF_TTFI_definition.csv", index=False)
final.to_csv(OUT / "B6_TF1_TF6_TTFI_4dates.csv", index=False)
final_z.to_csv(OUT / "B6_TF1_TF6_TTFI_4dates_zscore.csv", index=False)
(OUT / "per_date").mkdir(exist_ok=True)
for d, g in final.groupby("date"):
    g.to_csv(OUT / "per_date" / f"TF1_TF6_TTFI_{d}.csv", index=False)

# ===== Step 7: how well TTFI and TF1-TF6 work, by date and split  -> B7_r_with_DI_by_date.csv, B7_summary.json =====
rep = []
for (d, sp), g in final.groupby(["date", "split"]):
    rep.append({"date": d, "split": sp, "n": len(g), **{f"r_{c}": round(g[c].corr(g["DI"]), 3) for c in OUTCOLS}})
rep = pd.DataFrame(rep)
rep.to_csv(OUT / "B7_r_with_DI_by_date.csv", index=False)
summary = {"n_train_plot_dates": int(len(train)), "kept_after_r09": kept, "TF": TF,
           "TTFI": {"formula": best.formula, "expression": best.expression, "a": best.a, "b": best.b, "c": best.c,
                    "r_train_pooled": float(best.r_with_DI)},
           "r_TTFI_test_pooled_reporting_only": float(final.loc[final["split"] == "TEST", ["TTFI", "DI"]].corr().iloc[0, 1])}
(OUT / "B7_summary.json").write_text(json.dumps(summary, indent=2))
print(rep[["date", "split", "n", "r_TTFI"]].to_string(index=False))
print(defs[["name", "definition"]].to_string(index=False))
print("done ->", OUT / "B6_TF1_TF6_TTFI_4dates.csv")
final.head()
