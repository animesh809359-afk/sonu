for t in A B C; do for m in SVM k-NN PLS; do [ -f out/ml_${t}_${m}.pkl ] || python3 ml.py $t $m; done; done
for t in A B C; do [ -f out/ml_${t}_RF.pkl ] || python3 ml.py $t RF; done
echo ALLDONE
