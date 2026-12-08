#!/bin/bash
cd /tmp/claude-0/s/456182216175/scratchpad/rerun
while pgrep -f run_nn.sh >/dev/null; do sleep 30; done
for x in "A DNN-F1" "B DNN-F1" "A DT-EDNet" "A ResNet18" "A EfficientNet-B0" "A ConvNeXt V2-Atto" "B DT-EDNet" "B ResNet18" "B ConvNeXt V2-Atto" "B EfficientNet-B0"; do
  set -- $x; t=$1; shift; m="$*"
  [ -f "models/nn_${t}_${m}.pt" ] && continue
  cp "out/nn_${t}_${m}.pkl" "out/prev_nn_${t}_${m}.pkl"
  python3 nets.py $t "$m" 2
done
echo PTDONE
