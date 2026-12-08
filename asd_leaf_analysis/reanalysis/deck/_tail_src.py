
# ================================================================= order (53 slides) and notes
from notes_reanalysis import notes_for
lst = prs.slides._sldIdLst
ids = list(lst)
assert len(ids) == 53
by_old = {i + 1: ids[i] for i in range(50)}
nP, nQ, nI = ids[50], ids[51], ids[52]          # created in this order: t-SNE/UMAP, cosine/SAM, imbalance
order = [by_old[i] for i in range(1, 40)] + [nP, nQ, by_old[40], nI] + [by_old[i] for i in range(41, 51)]
for el in ids:
    lst.remove(el)
for el in order:
    lst.append(el)
NOTES = notes_for(OLD_NOTE_TEXT, globals())
assert sorted(NOTES) == list(range(1, 54)), sorted(NOTES)
for k, sl in enumerate(prs.slides, 1):
    for t in sl.shapes._spTree.xpath('.//a:fld[@type="slidenum"]/a:t'):
        t.text = str(k)
    ns = sl.notes_slide
    if ns.notes_text_frame is None:
        tree = ns.shapes._spTree
        for sp in tree.xpath('p:sp'):
            tree.remove(sp)
        for sp in OLD_NOTES_TPL:
            tree.append(copy.deepcopy(sp))
    ns.notes_text_frame.text = NOTES[k]
prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
