#!/bin/bash
# Finish the 2025-26 ASD leaf re-analysis (Tasks A and B) from this folder.
# Run from anywhere:  bash asd_leaf_analysis/reanalysis/handoff/run_remaining.sh
# Each step is skipped if its output already exists, so the script can be re-run after an interruption.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
WORK="$HERE/work"
# The scripts use the absolute path of the original session; point that path at this folder.
mkdir -p /tmp/claude-0/s/456182216175
ln -sfn "$WORK" /tmp/claude-0/s/456182216175/scratchpad
S=/tmp/claude-0/s/456182216175/scratchpad
cd "$S/rerun"; mkdir -p logs out models

echo "== 1. Task B EfficientNet-B0 (about 15 min on 4 CPUs)"
[ -f "out/nn_B_EfficientNet-B0.pkl" ] || python3 nets.py B EfficientNet-B0 2 | tee -a logs/nn.log

echo "== 2. Network weight files (.pt) that are still missing; each re-run must reproduce the saved result"
for x in "B DNN-F1" "A DT-EDNet" "A ResNet18" "B EfficientNet-B0" "A DNN-F1" "A EfficientNet-B0" "A ConvNeXt V2-Atto" "B DT-EDNet" "B ResNet18" "B ConvNeXt V2-Atto"; do
  set -- $x; t=$1; shift; m="$*"
  [ -f "models/nn_${t}_${m}.pt" ] && continue
  cp "out/nn_${t}_${m}.pkl" "out/prev_nn_${t}_${m}.pkl"
  python3 nets.py $t "$m" 2 | tee -a logs/nn_pt.log
  python3 - "$t" "$m" <<'EOF'
import sys, pickle, numpy as np
t, m = sys.argv[1], sys.argv[2]
a = pickle.load(open(f'out/prev_nn_{t}_{m}.pkl', 'rb')); b = pickle.load(open(f'out/nn_{t}_{m}.pkl', 'rb'))
for k in ('best_epoch', 'best_val', 'test_pred'):
    assert np.allclose(np.asarray(a[k], float), np.asarray(b[k], float)), (t, m, k, 're-run differs from the saved result')
print('re-run reproduces', t, m)
EOF
done

echo "== 3. SFFS stability of the best Task B ML model (RF, 20 divisions, about 40 min)"
[ -f "out/stab_B_RF.pkl" ] || python3 stab.py B RF 20 | tee logs/stab_B.log

echo "== 4. Test metrics, figures and independent checks"
python3 evalm2.py
python3 figs_a.py || true
python3 figs_b.py
python3 verify_v3.py
python3 -c "import pandas as pd; v=pd.read_csv('out/verify_v3.csv'); print(v.result.value_counts()); assert (v.result=='PASS').all()"

echo "== 5. Updated PPT (53 slides)"
cd "$REPO/asd_leaf_analysis/reanalysis/deck"
cat _helpers_src.py _edits_src.py _tail_src.py > update_deck_reanalysis.py
mkdir -p ../deliverables
OLDNOTES="$REPO/asd_leaf_analysis/deck_update" RERUN="$S/rerun" python3 update_deck_reanalysis.py \
  ../../deck_update/ASD_2025-26_leaf_analysis_presentation_50_slides_tasks_AB.pptx \
  ../deliverables/ASD_2025-26_leaf_reanalysis_53_slides_tasks_AB.pptx

echo "== 6. Word methodology report (then refresh its table of contents)"
cd "$S/rep2"
python3 build.py ../meth/report.docx ../meth/report_reanalysis.docx
echo "Refresh the TOC: open the docx in Word and press F9 on the table of contents,"
echo "or run upd/tools/lo_toc.py (needs LibreOffice + the docx skill's office/soffice.py; edit its sys.path line)."
cp ../meth/report_reanalysis.docx "$REPO/asd_leaf_analysis/reanalysis/deliverables/ASD_2025-26_methodology_reanalysis_tasks_AB.docx"
echo "DONE: deck and report in asd_leaf_analysis/reanalysis/deliverables. Workbook and slide guide: see HANDOFF.md."
