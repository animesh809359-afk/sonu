#!/bin/bash
# stability B now; after the ML queue ends: final model files, stability C with the best ML model of C
cd /tmp/claude-0/s/456182216175/scratchpad/rerun
python3 stab.py B RF 20 > logs/stab_B.log 2>&1 &
while pgrep -f run_ml.sh >/dev/null; do sleep 30; done
python3 final_ml.py > logs/final_ml.log 2>&1
BC=$(python3 -c "import res; print(res.best_ml('C'))")
N=50; [ "$BC" = RF ] && N=20
python3 stab.py C "$BC" $N > logs/stab_C.log 2>&1
wait
echo AFTERDONE >> logs/final_ml.log
