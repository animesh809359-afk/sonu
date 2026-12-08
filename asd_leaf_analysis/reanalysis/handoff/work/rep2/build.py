"""Build the re-analysis methodology report (Tasks A and B) from the earlier 2025-26 report."""
import sys
sys.path.insert(0, '/tmp/claude-0/s/456182216175/scratchpad/rerun')
from dx import Rep
import part1, part2, part3
SRC, OUT = sys.argv[1], sys.argv[2]
r = Rep(SRC)
part1.front(r); part1.norm(r); part1.l11_l2(r)
assert r.replace('L6 SVM/SVR, k-NN, PLS and networks', 'L6 SVM, k-NN, PLS-DA and networks') >= 1
assert r.replace('targets: diseased (Task A), grade class (B), grade value (C).', 'targets: diseased (Task A), grade class (Task B).') >= 1
part1.l54(r); part1.l55(r); part1.l56(r); part1.l57(r)
part2.l6(r); part2.l7(r)
nref = part3.run(r)
nt, nf = r.renumber()
r.save(OUT)
print('saved', OUT, 'tables', nt, 'figures', nf, 'references', nref)
