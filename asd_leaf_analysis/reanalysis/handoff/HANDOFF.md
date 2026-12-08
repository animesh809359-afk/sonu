# Handoff: re-analysis of the 2025-26 ASD leaf data (Tasks A and B)

Upload or clone this repository (branch `claude/lucid-babbage-66wg5l`) in the new session and tell Claude:

> Read `asd_leaf_analysis/reanalysis/handoff/HANDOFF.md`, run `run_remaining.sh`, then finish the pending items in the order listed.

## 1. What the user asked for (keep these rules)

- Re-analyse the 2025-26 ASD leaf data for **Task A** (healthy vs diseased) and **Task B** (six grades: 0, 1, 3, 5, 7, 9) **only**. Task C is dropped everywhere.
- Verify every step against papers, and prefer disease papers. Do not use any method without a proper reference that suits this dataset.
- Fix the class imbalance and normalise properly.
- Remove L8 (M0, M1, M2 calendar/crop models): prediction must use the ASD data only.
- Add Selvaprakash-style separability: PCA, t-SNE, UMAP, a cosine-similarity matrix and SAM.
- Keep the methodology clear and simple, and keep all the important metrics so models can be compared.
- Don't repeat anything. Everything must be clear from beginning to end; ask the user when in doubt.
- Before changing the data, tell the user what will change.
- Deliver in this order:
  1. The PPT first (it should look like the previous ASD deck, updated).
  2. The Word methodology report with detailed explanations.
  3. The Excel workbook with the data of every step in sequence, with every table and figure built properly in Excel.
  4. A second Word file that explains every slide in order, in at most 50 pages.
  5. The model files.
- Don't open a PR unless asked. Push only to `claude/lucid-babbage-66wg5l`.

## 2. Folder layout

| Path | What it is |
|---|---|
| `handoff/work/rerun/` | Analysis scripts, data (`data.pkl`), results (`out/`), figures (`fig/`) and model files (`models/`) |
| `handoff/work/rep2/` | Builder for the Word report: `build.py` with `part1`–`part3.py` and `dx.py` |
| `handoff/work/meth/` | Source report (`report.docx`) and the source workbook (`steps.xlsx`; still the OLD version, see §5) |
| `handoff/work/wb/xlw.py` | Sheet-writer helper for the workbook update (style, tables, native charts) |
| `reanalysis/deck/` | Deck builder: `_helpers_src.py`, `_edits_src.py` and `_tail_src.py`, plus speaker notes in `notes_reanalysis.py` |
| `reanalysis/deliverables/` | Current deck and report, marked PROVISIONAL (Task B results before the final runs) |

The scripts use the absolute path `/tmp/claude-0/s/456182216175/scratchpad`. `run_remaining.sh` creates that path as a symlink to `handoff/work`, so no code changes are needed.

Python needs these packages: numpy, pandas, scikit-learn, scipy, torch, timm, umap-learn, matplotlib, python-docx, lxml, openpyxl, python-pptx and joblib. LibreOffice is needed for rendering and the TOC.

## 3. Status

### Done

**Data steps L1–L5.3.** Unchanged from the earlier analysis.

**L5.4 (VI).** VI = top 10% of the ReliefF ranking, rounded to the nearest whole number = 3 features per task (Lv et al. 2023).
- A: CR_lam_2100_2400, CR_lam_1800_2100, WRI
- B: REP, RSI_best, CR_lam_1800_2100

**L5.5 (DSF).** VIF < 10 on 38 optimal wavelengths + 3 VI = 41 features.
- DSF-A has 16 features; DSF-B has 15.
- 13 first-derivative bands are shared.
- Largest VIF: 8.60 (A) and 7.73 (B).

**L5.6 (JM).**
- Task A: healthy vs diseased 1.701; grade 0 vs 1 = 1.501.
- Task B: neighbouring grades 0.433–0.888; grade 0 vs 9 = 1.930.

**L5.7 (separability).**
- PCA: 56.06%, 31.92% and 6.81%; five PCs explain 98.94%.
- SAM within a date 0.083 vs between dates 0.122. Within a grade 0.113 vs between grades 0.125.
- Mean cosine similarity ≥ 0.984 for every grade pair.
- t-SNE and UMAP group the leaves by date, and 13 March forms its own cluster.

**L6 (imbalance and model choice).**
- SVM and RF use balanced class weights.
- k-NN and PLS-DA use random oversampling after the scaler (scaler fitted on the real leaves).
- Networks use weighted cross-entropy, and the epoch is chosen by validation macro-F1.
- SFFS and grid search are scored on pooled out-of-fold macro-F1.
- The chosen model is the one with the highest inner score (Cawley & Talbot 2010).

**L7 (Task A).** Chosen model DNN-F1: macro-F1 0.830 (CI 0.726–0.888), BA 0.866, MCC 0.675, AUC 0.938.

**Deck.** 53-slide builder finished, with notes for every slide. The current output is in `deliverables/` (PROVISIONAL).

**Report.** Builder finished. The current output is in `deliverables/` (PROVISIONAL). Its TOC still needs refreshing.

### Was still running when the session ended (`run_remaining.sh` redoes these)

- Task B EfficientNet-B0.
- SFFS stability, Task B RF (20 divisions).
- Re-runs that write the missing network weight files: B DNN-F1, A DT-EDNet, A ResNet18 and B EfficientNet-B0.
  - Each re-run must reproduce the saved result. The script asserts this; A DNN-F1 was already checked and is identical.

### Expected changes after the final runs

The current `out/eval2.pkl` predates the Task B ResNet18 run (validation 0.4545) and ConvNeXt run (0.406). After `evalm2.py` runs again, the chosen Task B model is likely ResNet18, unless Task B EfficientNet scores higher.

The deck and report read every number from `rerun/res.py` and `out/eval2.pkl`, so they update automatically. Afterwards, check:
- slide 50 (Task B table, now 9 models + baseline);
- slide 46 (Task B stability chart);
- the text naming the chosen Task B model.

## 4. Run order (done by `run_remaining.sh`)

1. `nets.py B EfficientNet-B0 2`
2. Missing `.pt` re-runs, each with a reproduction check
3. `stab.py B RF 20`
4. `evalm2.py`, then `figs_a.py`, `figs_b.py` and `verify_v3.py` (every row must be PASS)
5. Deck build, written to `deliverables/ASD_2025-26_leaf_reanalysis_53_slides_tasks_AB.pptx`
6. Report build, written to `deliverables/ASD_2025-26_methodology_reanalysis_tasks_AB.docx`

After the script, do the following:
- Render the deck with LibreOffice and look at every slide. In particular, check slides 46 and 50 and the t-SNE/UMAP slides.
- Run the pptx skill's `validate.py` on the deck.
- Refresh the report TOC.
- Render the report and scan it for "Task C", "RReliefF", "SVR", "L8" or "M0". Only the TOC and real R²/RMSE mentions in L5.2 should remain.

## 5. Still to do after the script

### A. Excel workbook

**Source.** `work/meth/steps.xlsx` is the OLD version: it has the top-5 VI, 43 → 17 DSF and Task C. It has 36 sheets and 144 native charts, and openpyxl keeps the charts when it loads the file. Use `work/wb/xlw.py`; it matches the old style:
- title: Arial 14, navy 1F3864;
- card labels filled DCE6F1;
- table headers white on navy;
- captions `Table L5.x.n – …` and `Figure cNN – …`;
- chart data in column P next to each chart, with the note "Chart data – … (cNN). Edit these cells to change the chart."

**Sheet changes.**

1. Delete the `L8` and `L8_Predictions` sheets.
2. Rebuild `L5.4`:
   - Card from the final report.
   - Count table for A and B only, with "ReliefF top 10% (VI) = 3".
   - Filter tables and ReliefF tables: keep the Task A and B rows of the old sheet and drop Task C.
   - VI table with 3 features per task.
   - Charts c28a and c28b: top-10 ReliefF bars with the 3 VI in gold. Chart c28d: counts.
   - Formula checks: COUNTIF of kept features (29 and 31); VI = LARGE(weights, 1..3) via INDEX/MATCH; MAX |r| among kept features ≤ 0.9 (|r| and ρ matrices computed from `data.pkl['l4']`, training leaves).
3. Rebuild `L5.5` from `vif3.pkl` (A and B):
   - DSF table, removal order, final VIF.
   - Charts c29a (VIF A) and c29 (VIF B).
   - Checks: COUNTA = 16 / 15; MAX(VIF) < 10; every DSF feature is an optimal wavelength or a VI (COUNTIF).
4. Rebuild `L5.6` from `jmA.pkl` and `jm3.pkl`:
   - Task A JM table and chart c30a.
   - Task B 6×6 matrix with a colour scale, the 15-pair table and chart c30.
   - Checks: JM = 2(1 − EXP(−B)) next to each value; MIN ≥ 0 and MAX ≤ 2.
5. Rebuild `L5.7` from `out/sep.pkl` and `out/sep_date.pkl`:
   - Variance of all 401 PCs, with a SUM = 100 check.
   - Charts: c18 scree, c19 loadings, c20 PC1–PC2 by grade.
   - Charts c41a (PCA, t-SNE and UMAP by grade) and c41b (by date). Draw each group in 8 interleaved chunks and hide the extra legend entries with `LegendEntry(delete=True)`, so no group hides another.
   - Mean cosine and SAM matrices: 6×6 by grade and 4×4 by date, with colour scales. Chart c42: within-grade SAM and SAM to grade 0.
   - Block-mean heat map of the 2255×2255 cosine and SAM matrices: about 75×75 blocks, leaves ordered by grade and then date, conditional colour scale.
   - Formula check: cosine and SAM of two leaves from `Data_R5` with SUMPRODUCT, SQRT and ACOS, equal to Python within 1e-9.
   - New sheet `L5.7_Projections`: leaf_id, grade, date, PC1–5, tSNE1–2 and UMAP1–2, in two blocks (sorted by grade, and sorted by date).
6. Rebuild `L6`:
   - Card.
   - Imbalance table.
   - Class-weight table, with COUNTIFS on `Leaf_table` (split = TRAIN) and w = N/(K·n), plus a Σn·w = N check.
   - ML table (SFFS features, scores, best grid setting).
   - Full SFFS paths (`ml_*.pkl['path']`) and the full grid results (`['grid']`).
   - Network table and per-epoch history (`nn_*.pkl['hist']`).
   - Stability table (`stab_*.pkl`).
   - Charts c31a/b (SFFS path), c32a/b (validation curves) and c40a/b (stability).
   - New sheet `L6_OOF`: the out-of-fold predictions (`ml_*.pkl['oof']`, 1571 training leaves) and macro-F1 recomputed with COUNTIFS. It must equal `grid_cv`; this was already checked in Python.
7. Rebuild `L7` from `out/eval2.pkl`:
   - Metric tables for A and B with inner score and CI.
   - Confusion matrices of ALL models, with colour scales.
   - Per-grade precision/recall/F1, inner vs test, low severity, and the A and B strata.
   - Charts c33a/b (macro-F1 with CI error bars), c34, c35b, c35, c36 (ROC), c38a/b and c39.
   - Rebuild `L7_Predictions` (every model, A and B).
   - Rebuild `L7_Formulas`: confusion matrix with COUNTIFS, then OA, BA, macro-F1, MCC (multiclass R_K), kappa, sensitivity, specificity, within-one, QWK (with a weight matrix), MAE and AMAE. Compare each with Python (difference < 1e-6).
8. Rebuild `L5_features` for the union of DSF-A and DSF-B.
9. Text sheets:
   - README: contents without L8; add L5.7_Projections and L6_OOF.
   - Steps and Data_flow: rows from the step cards of the final report; remove L8.
   - Checks, Findings, Deviations and References: from the matching report tables.
   - Steps L1–L5.3: copy the report's citation fixes into their cards (e.g. "Beal and Eamon (2009)").
10. Recalculate in LibreOffice, then read the file with `data_only` and confirm every check cell is PASS.
11. Scan every sheet for "Task C", "RReliefF", "SVR", "L8" and "M0".

**Report wording.** In `work/rep2/part3.py` (`checks()`), change "COUNTIFS / SUMXMY2" to "COUNTIFS"; SUMXMY2 was for Task C regression.

### B. Second Word file: slide guide

- Explain every slide of the final 53-slide deck in order, in at most 50 pages.
- Base it on the speaker notes (`reanalysis/deck/notes_reanalysis.py`, function `notes_for`).
- The earlier guide for the 50-slide deck is `asd_leaf_analysis/guide/ASD_2025-26_presentation_guide.docx` and can be used as the layout model.

### C. Model files package

Collect `work/rerun/models/*.joblib` and `*.pt`, `predict.py` and a README in `reanalysis/models/`.
- `predict.py` usage: `python predict.py MODEL_FILE FEATURES.csv [OUT.csv]`.
- The README must say: the inputs are raw DSF values; Task A outputs 0 = healthy and 1 = diseased; Task B outputs classes 0–5 = grades 0, 1, 3, 5, 7 and 9.

### D. Final message to the user

Cover these points:
- The changes, with references.
- Task C was dropped.
- Stratified grouped folds (StratifiedGroupKFold) were not used. Every grade already occurs in every GroupKFold(3) fold, those folds were already used in L5.2, and the pooled out-of-fold score does not depend on fold size.
- Deviation DEV-6: the 4 × 4 pseudo-image is enlarged to 32 × 32 by nearest-neighbour repetition, the smallest input ConvNeXt V2-Atto accepts.
- The top-10% rounding rule.
- The difference between the chosen model (inner score) and the model with the highest test score.
- The Selvaprakash et al. (2026) citation form.
- The papers whose full text was not checked.

## 6. Key numbers

**Leaves and plots**
- 2255 leaves: 1571 training leaves (33 plots) and 684 test leaves (15 plots).
- Networks: 1045 fitting leaves and 526 validation leaves.
- Inner folds: GroupKFold(3).

**Class weights**

| | Classes | Training leaves | w (training) | w (network fitting) |
|---|---|---|---|---|
| Task A | healthy, diseased | 382, 1189 | 2.056, 0.661 | 2.065, 0.660 |
| Task B | grades 0, 1, 3, 5, 7, 9 | 382, 273, 277, 349, 199, 91 | 0.685, 0.959, 0.945, 0.750, 1.316, 2.877 | 0.688, 0.875, 0.867, 0.764, 1.489, 3.706 |

**Test results (current)**
- Task A highest test macro-F1: ResNet18, 0.865 (not used for the choice).
- Task B in the current `eval2.pkl`: chosen DNN-F1, 0.334; highest test RF, 0.393. Both are provisional.
- Task A, 11 Feb: sensitivity 0.32; 44 of that day's 60 diseased test leaves are grade 1.
- Fungicide block: 126 test leaves, specificity 0.897.
