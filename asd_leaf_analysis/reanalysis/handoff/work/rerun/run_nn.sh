for t in A B; do [ -f out/nn_${t}_DNN-F1.pkl ] || python3 nets.py $t DNN-F1 2; done
for t in A B; do for m in DT-EDNet ResNet18 "ConvNeXt V2-Atto" EfficientNet-B0; do [ -f "out/nn_${t}_${m}.pkl" ] || python3 nets.py $t "$m" 2; done; done
echo ALLDONE
