# ===== Cell 9: files for the selection step =====
import itertools
import numpy as np
import pandas as pd
from pathlib import Path

TEXTURE_FILES = {                      # date label -> texture CSV of Cells 1-8 (add the other dates here later)
    "24_02_26": r"D:\Animesh\UAV_HX_features\24_02_26\textural features\texture_features_per_plot_24_02_26.csv",
}
TREATMENT_FILE = r"D:\Animesh\UAV_HX_features\treatment_detail.xlsx"     # your plot / sowing date / variety / block file
DI_FILE        = r"D:\Animesh\UAV_HX_features\DI_plot.xlsx"              # columns: date, plot, DI  (date as in TEXTURE_FILES)
SEL_DIR        = r"D:\Animesh\UAV_HX_features\texture_selection"
USE_SPEARMAN   = False                 # False = Pearson r (methodology allows either)
SEED = 42
Path(SEL_DIR).mkdir(parents=True, exist_ok=True)

# growth stage on each flight date (DAS, stage per sowing date x variety; V vegetative, F flowering, P pod)
DAS = {"11_02_26": {"D1": 64, "D2": 55, "D3": 46, "D4": 33}, "24_02_26": {"D1": 77, "D2": 68, "D3": 59, "D4": 46},
       "03_03_26": {"D1": 84, "D2": 75, "D3": 66, "D4": 53}, "13_03_26": {"D1": 94, "D2": 85, "D3": 76, "D4": 63}}
STAGE = {"11_02_26": {"D1V1": "F", "D1V2": "V", "D1V3": "V"},
         "24_02_26": {"D1V1": "F", "D1V2": "F", "D1V3": "F", "D2V1": "F", "D2V2": "F", "D2V3": "F", "D3V1": "F"},
         "03_03_26": {"D1V1": "P", "D4V1": "F", "D4V2": "F", "D4V3": "F"},
         "13_03_26": {"D4V1": "F", "D4V2": "F", "D4V3": "F"}}
DEFAULT_STAGE = {"11_02_26": "V", "24_02_26": "V", "03_03_26": "F", "13_03_26": "P"}

# ===== Cell 10: plot table and the 7:3 split by whole plots (methodology v3, Step D1) =====
tr = pd.read_excel(TREATMENT_FILE)
tr = tr.iloc[:, :4]
tr.columns = ["plot", "sowing", "variety", "block"]
tr["plot"] = tr["plot"].astype(int)
tr["sowing"], tr["variety"], tr["block"] = tr["sowing"].str.strip(), tr["variety"].str.strip(), tr["block"].str.strip()
tr["group"] = np.where(tr["block"] == "C", "healthy", "inoculated")
tr["treatment"] = tr["sowing"] + tr["variety"]

TEST_PLOTS = [1, 4, 5, 8,                                        # healthy: 4 of 12
              13, 14, 18, 25, 27, 31, 35, 37, 44, 46, 48]        # inoculated: 11 of 36
tr["split"] = np.where(tr["plot"].isin(TEST_PLOTS), "TEST", "TRAIN")

test = tr[tr["split"] == "TEST"]
assert len(tr) == 48 and tr["plot"].is_unique, "48 different plots expected"
assert (test["group"] == "healthy").sum() == 4 and (test["group"] == "inoculated").sum() == 11
assert set(test["sowing"]) == {"D1", "D2", "D3", "D4"} and set(test["variety"]) == {"V1", "V2", "V3"}
assert set(test[test["group"] == "inoculated"].block) == {"R1", "R2", "R3"}
print(tr.groupby(["split", "group"]).size().unstack())
print("TEST plots:", sorted(test["plot"].tolist()))
tr.to_csv(Path(SEL_DIR) / "plot_split.csv", index=False)

# ===== Cell 11: join texture features, DI, growth stage and the split =====
tex = pd.concat([pd.read_csv(f).assign(date=d) for d, f in TEXTURE_FILES.items()], ignore_index=True)
feat_cols = [c for c in tex.columns if c.startswith("PC")]                     # the 24 texture features
di = pd.read_excel(DI_FILE) if DI_FILE.lower().endswith((".xlsx", ".xls")) else pd.read_csv(DI_FILE)
di.columns = [c.strip() for c in di.columns]
di["date"], di["plot"] = di["date"].astype(str), di["plot"].astype(int)
data = tex.merge(tr, on="plot", how="left").merge(di[["date", "plot", "DI"]], on=["date", "plot"], how="left")
data["DAS"] = [DAS.get(d, {}).get(s, np.nan) for d, s in zip(data["date"], data["sowing"])]
data["stage"] = [STAGE.get(d, {}).get(t, DEFAULT_STAGE.get(d, "")) for d, t in zip(data["date"], data["treatment"])]
missing = data[data["DI"].isna()]
if len(missing):
    print("WARNING: no DI for", missing[["date", "plot"]].values.tolist())
data = data.dropna(subset=feat_cols + ["DI"])
train = data[data["split"] == "TRAIN"].copy()
print(f"{len(data)} plot-dates; TRAIN {len(train)}, TEST {(data['split'] == 'TEST').sum()}")

# ===== Cell 12: single z-score with TRAINING-plot mean and SD (Step D3); stored for the models =====
mu, sd = train[feat_cols].mean(), train[feat_cols].std(ddof=0).replace(0, 1)
z = data.copy()
z[feat_cols] = (data[feat_cols] - mu) / sd
pd.DataFrame({"feature": feat_cols, "train_mean": mu.values, "train_sd": sd.values}).to_csv(
    Path(SEL_DIR) / "texture_zscore_constants_train.csv", index=False)
ztrain = z[z["split"] == "TRAIN"]

# ===== Cell 13: |r| > 0.9 filter on the training plots (greedy, by relevance |r| with DI) =====
method = "spearman" if USE_SPEARMAN else "pearson"
y = ztrain["DI"]
relevance = ztrain[feat_cols].corrwith(y, method=method).abs().fillna(0)
inter = ztrain[feat_cols].corr(method=method).abs()
kept, removed = [], []
for f in relevance.sort_values(ascending=False).index:
    near = [k for k in kept if inter.loc[f, k] > 0.9]
    (removed if near else kept).append((f, near[0]) if near else f)
removed_tab = pd.DataFrame(removed, columns=["feature", "near_copy_of"])
pd.DataFrame({"feature": relevance.index, "abs_r_with_DI": relevance.values,
              "kept": relevance.index.isin(kept)}).sort_values("abs_r_with_DI", ascending=False).to_csv(
    Path(SEL_DIR) / "r09_filter_train.csv", index=False)
print(f"|r| > 0.9 filter: {len(kept)} of {len(feat_cols)} kept")
removed_tab

# ===== Cell 14: mRMR on the training plots -> TF1-TF6 =====
from sklearn.feature_selection import mutual_info_regression
Xk = ztrain[kept]
mi_rel = pd.Series(mutual_info_regression(Xk.values, y.values, random_state=SEED), index=kept)
selected, scores = [mi_rel.idxmax()], [mi_rel.max()]
mi_pair = {}
def mi(a, b):
    if (a, b) not in mi_pair:
        mi_pair[(a, b)] = mi_pair[(b, a)] = mutual_info_regression(Xk[[a]].values, Xk[b].values, random_state=SEED)[0]
    return mi_pair[(a, b)]
while len(selected) < min(6, len(kept)):
    cand = {f: mi_rel[f] - np.mean([mi(f, s) for s in selected]) for f in kept if f not in selected}
    best = max(cand, key=cand.get)
    selected.append(best); scores.append(cand[best])
TF = {f"TF{i + 1}": f for i, f in enumerate(selected)}
mrmr_tab = pd.DataFrame({"TF": list(TF), "feature": selected, "mRMR_score": scores,
                         "MI_with_DI": mi_rel[selected].values, "abs_r_with_DI": relevance[selected].values})
mrmr_tab.to_csv(Path(SEL_DIR) / "mrmr_TF1_TF6_train.csv", index=False)
mrmr_tab

# ===== Cell 15: TTFI search on the training plots (unscaled texture values; 120 triplets x 3 formulas = 360) =====
FORMULAS = {"TTFI1": lambda a, b, c: (a + b) / c,
            "TTFI2": lambda a, b, c: a * b / c,
            "TTFI3": lambda a, b, c: a * (a + b) / (b + c)}
rows = []
for ta, tb, tc in itertools.permutations(TF, 3):
    A, B, C = (train[TF[t]].values for t in (ta, tb, tc))
    for name, f in FORMULAS.items():
        with np.errstate(all="ignore"):
            v = f(A, B, C)
        ok = np.isfinite(v)
        if ok.sum() < 3 or np.std(v[ok]) == 0:
            r = np.nan
        else:
            r = pd.Series(v[ok]).corr(pd.Series(train["DI"].values[ok]), method=method)
        rows.append({"formula": name, "TFa": ta, "TFb": tb, "TFc": tc,
                     "a": TF[ta], "b": TF[tb], "c": TF[tc], "r": r, "abs_r": abs(r)})
ttfi = pd.DataFrame(rows).sort_values("abs_r", ascending=False).reset_index(drop=True)
ttfi.to_csv(Path(SEL_DIR) / "ttfi_candidates_train.csv", index=False)
best = ttfi.iloc[0]
print(f"{len(ttfi)} candidates; best TTFI = {best.formula}({best.TFa}={best.a}, {best.TFb}={best.b}, "
      f"{best.TFc}={best.c}), r = {best.r:.3f} on {len(train)} training plot-dates")
ttfi.head(10)

# ===== Cell 16: apply the fixed TF1-TF6 and TTFI to ALL plots (train and test) and save =====
with np.errstate(all="ignore"):
    data["TTFI"] = FORMULAS[best.formula](data[best.a], data[best.b], data[best.c])
for t, f in TF.items():
    data[t] = data[f]
z["TTFI"] = (data["TTFI"] - data.loc[data["split"] == "TRAIN", "TTFI"].mean()) / data.loc[data["split"] == "TRAIN", "TTFI"].std(ddof=0)
for t, f in TF.items():
    z[t] = z[f]
keep_cols = ["date", "plot", "split", "group", "block", "sowing", "variety", "treatment", "DAS", "stage", "DI"]
data[keep_cols + list(TF) + ["TTFI"] + feat_cols].to_csv(Path(SEL_DIR) / "texture_TF_TTFI_all_plots_raw.csv", index=False)
z[keep_cols + list(TF) + ["TTFI"]].to_csv(Path(SEL_DIR) / "texture_TF_TTFI_all_plots_zscore.csv", index=False)
print("TEST plots were not used for the filter, mRMR, TTFI search or z-score constants.")
print("TTFI r (TRAIN):", round(data.loc[data["split"] == "TRAIN", ["TTFI", "DI"]].corr(method=method).iloc[0, 1], 3),
      "| TTFI r (TEST, for reporting only):", round(data.loc[data["split"] == "TEST", ["TTFI", "DI"]].corr(method=method).iloc[0, 1], 3))
data[keep_cols + list(TF) + ["TTFI"]].head()
