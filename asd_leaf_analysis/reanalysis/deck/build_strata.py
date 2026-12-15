"""Replace slide 53 (chosen models by stratum) with two slides showing EVERY model by stratum.

argv: input deck, strata_all.pkl, eval2.pkl, output deck
Slide 53 -> Task A (balanced accuracy), new slide 54 -> Task B (macro-F1).
Slide numbers quoted in the notes of later slides are shifted by one.
"""
import sys, pickle, copy, re
import numpy as np
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

DECK, STRATA, EVAL, OUT = sys.argv[1:5]
S = pickle.load(open(STRATA, 'rb'))
E = pickle.load(open(EVAL, 'rb'))

NAVY, NAVY2 = RGBColor(0x1F, 0x38, 0x64), RGBColor(0x2F, 0x5D, 0x8A)
TXT, GREY, GRID = RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x59, 0x59, 0x59), 'BFBFBF'
WHITE, LIGHT = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0xF2, 0xF2, 0xF2)
MODELS = ['SVM', 'RF', 'k-NN', 'PLS', 'DNN-F1', 'DT-EDNet', 'EfficientNet-B0', 'ResNet18', 'ConvNeXt V2-Atto']
SHOW = {'PLS': 'PLS-DA'}
GROUPS = [('Leaf position', 'Leaf', ['L3', 'L5', 'LL'], ['L3', 'L5', 'LL']),
          ('Growth stage', 'Stage', ['Vegetative', 'Flowering', 'Pod formation'], ['Vegetative', 'Flowering', 'Pod formation']),
          ('Date', 'Date', ['2026-02-11', '2026-02-24', '2026-03-03', '2026-03-13'], ['11 Feb', '24 Feb', '3 Mar', '13 Mar']),
          ('Variety', 'Variety', ['V1', 'V2', 'V3'], ['V1', 'V2', 'V3'])]
COLS = [(g, lv, lab) for _, g, lvs, labs in GROUPS for lv, lab in zip(lvs, labs)]


def heat(v):
    """The deck's heat scale (slides 55-56): red 0 -> yellow 0.5 -> green 1."""
    lo, mid, hi = (233, 141, 137), (254, 238, 191), (129, 198, 158)
    v = min(max(v, 0), 1)
    a, b, t = (lo, mid, v / 0.5) if v < 0.5 else (mid, hi, (v - 0.5) / 0.5)
    return RGBColor(*[round(x + (y - x) * t) for x, y in zip(a, b)])


def tcpr(cell, fill):
    tc = cell._tc
    pr = tc.get_or_add_tcPr()
    for ch in list(pr):
        pr.remove(ch)
    for k in ('marL', 'marR', 'marT', 'marB'):
        pr.set(k, '36576')
    pr.set('anchor', 'ctr')
    for side in ('lnL', 'lnR', 'lnT', 'lnB'):
        ln = etree.SubElement(pr, qn('a:' + side), w='6350', cap='flat', cmpd='sng', algn='ctr')
        sf = etree.SubElement(ln, qn('a:solidFill'))
        etree.SubElement(sf, qn('a:srgbClr'), val=GRID)
        etree.SubElement(ln, qn('a:prstDash'), val='solid')
    sf = etree.SubElement(pr, qn('a:solidFill'))
    etree.SubElement(sf, qn('a:srgbClr'), val=str(fill))


def write(cell, text, size=10, bold=False, color=TXT, fill=WHITE, align=PP_ALIGN.CENTER, underline=False):
    tf = cell.text_frame
    p = tf.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    p.alignment = align
    r = p.add_run()
    r.text = text
    f = r.font
    f.size, f.bold, f.name, f.underline = Pt(size), bool(bold), 'Calibri', bool(underline)
    f.color.rgb = color
    tcpr(cell, fill)


def table(slide, task, metric, chosen, n_row):
    D = S[task]
    W = {(r.stratum, r.level, r.model): getattr(r, metric) for r in D.itertuples()}
    overall = E[task]['table'][metric]
    widths = [1.55, 0.80] + [0.78] * len(COLS)
    nr, nc = 3 + len(MODELS), len(widths)
    gf = slide.shapes.add_table(nr, nc, Inches(0.42), Inches(1.12), Inches(sum(widths)), Inches(0.3 * nr))
    gf.name = f'every model by stratum, Task {task}'
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for k in list(tblPr.attrib):
        del tblPr.attrib[k]
    for ch in list(tblPr):
        tblPr.remove(ch)
    for j, w in enumerate(widths):
        tbl.columns[j].width = Inches(w)
    for i in range(nr):
        tbl.rows[i].height = Inches(0.27 if i < 3 else 0.32)
    # header: model / all leaves (merged over the three header rows)
    tbl.cell(0, 0).merge(tbl.cell(2, 0))
    tbl.cell(0, 1).merge(tbl.cell(1, 1))
    for i in range(3):
        write(tbl.cell(i, 0), 'Model' if i == 0 else '', bold=True, color=WHITE, fill=NAVY)
    write(tbl.cell(0, 1), 'All test leaves', size=9, bold=True, color=WHITE, fill=NAVY)
    write(tbl.cell(1, 1), '', bold=True, color=WHITE, fill=NAVY)
    j = 2
    for gname, _, lvs, labs in GROUPS:
        tbl.cell(0, j).merge(tbl.cell(0, j + len(lvs) - 1))
        for k in range(len(lvs)):
            write(tbl.cell(0, j + k), gname if k == 0 else '', bold=True, color=WHITE, fill=NAVY)
            write(tbl.cell(1, j + k), labs[k], size=9, bold=True, color=WHITE, fill=NAVY2)
        j += len(lvs)
    # third header row: leaves in each stratum
    write(tbl.cell(2, 1), n_row('all'), size=8, color=GREY, fill=LIGHT)
    for k, (g, lv, _) in enumerate(COLS):
        write(tbl.cell(2, 2 + k), n_row((g, lv)), size=8, color=GREY, fill=LIGHT)
    # best value of every column (3 decimals; ties all marked)
    best_all = max(round(overall[m], 3) for m in MODELS)
    best = {(g, lv): max(round(W[(g, lv, m)], 3) for m in MODELS) for g, lv, _ in COLS}
    for i, m in enumerate(MODELS):
        r = 3 + i
        ch = (m == chosen)
        name = SHOW.get(m, m) + (' ★' if ch else '')
        write(tbl.cell(r, 0), name, bold=ch, fill=(LIGHT if ch else WHITE), align=PP_ALIGN.LEFT)
        v = round(overall[m], 3)
        write(tbl.cell(r, 1), f'{v:.3f}', bold=ch, fill=heat(v), underline=(v == best_all))
        for k, (g, lv, _) in enumerate(COLS):
            v = round(W[(g, lv, m)], 3)
            write(tbl.cell(r, 2 + k), f'{v:.3f}', bold=ch, fill=heat(v), underline=(v == best[(g, lv)]))
    return W, overall


def textbox(slide, x, y, w, h, paras, size=10, name='notes text'):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(4)
        for text, b in runs:
            r = p.add_run()
            r.text = text
            r.font.size, r.font.bold, r.font.name = Pt(size), b, 'Calibri'
            r.font.color.rgb = NAVY if b else TXT
    return tb


def set_text(shape_text, runs):
    """Replace the text of the conclusion text box, keeping the run formatting of its first two runs."""
    p = shape_text.text_frame.paragraphs[0]
    rs = p.runs
    rs[0].text = runs[0]
    rs[1].text = runs[1]
    for r in rs[2:]:
        r._r.getparent().remove(r._r)


def set_title(slide, text):
    t = [s for s in slide.shapes if s.name == 'Text 3'][0]
    t.text_frame.paragraphs[0].runs[0].text = text
    for r in t.text_frame.paragraphs[0].runs[1:]:
        r._r.getparent().remove(r._r)


# ------------------------------------------------------------------ load and prepare the two slides
prs = Presentation(DECK)
old = prs.slides[52]
assert 'leaf position, stage, date and variety' in [s for s in old.shapes if s.name == 'Text 3'][0].text_frame.text

# new slide (Task B) on the same layout; replace its auto placeholders by copies of slide 53's frame shapes
new = prs.slides.add_slide(old.slide_layout)
for shp in list(new.shapes):
    shp._element.getparent().remove(shp._element)
for shp in old.shapes:
    if shp.name in ('Text 3', 'conclusion', 'Text 2', 'Slide Number Placeholder 0'):
        new.shapes._spTree.append(copy.deepcopy(shp._element))

# slide 53: drop the two charts of the chosen models
for shp in list(old.shapes):
    if shp.shape_type == 3:  # chart
        rid = shp._element.xpath('.//c:chart/@r:id')[0]
        shp._element.getparent().remove(shp._element)
        old.part.drop_rel(rid)

# move the new slide right after slide 53
lst = prs.slides._sldIdLst
el = lst[-1]
lst.remove(el)
lst.insert(53, el)

lt = E['A']  # test leaves, same order in both tasks
import pandas as pd
DA, DB = S['A'], S['B']
nA = {(r.stratum, r.level): f'{r.n_healthy} / {r.n_diseased}' for r in DA[DA.model == 'SVM'].itertuples()}
nB = {(r.stratum, r.level): f'{r.n} ({r.grades_present})' for r in DB[DB.model == 'SVM'].itertuples()}
yA = np.asarray(E['A']['y'])
nA['all'] = f'{(yA == 0).sum()} / {(yA == 1).sum()}'
nB['all'] = f'{len(yA)} (6)'

cA, cB = E['A']['best'], E['B']['best']
assert (cA, cB) == ('DNN-F1', 'ResNet18')
WA, oA = table(old, 'A', 'BA', cA, lambda k: nA[k])
WB, oB = table(new, 'B', 'macro_F1', cB, lambda k: nB[k])
# the table's macro-F1 on all leaves (Task B) uses the same definition as slide 50


# ------------------------------------------------------------------ numbers for the text
def grid(W):
    return pd.DataFrame({(g, lv): {m: W[(g, lv, m)] for m in MODELS} for g, lv, _ in COLS})


GA, GB = grid(WA), grid(WB)
winA, winB = GA.idxmax().value_counts(), GB.idxmax().value_counts()
lowA, lowB = GA.idxmin().value_counts(), GB.idxmin().value_counts()
feb = ('Date', '2026-02-11')
assert all(GA[m].idxmin() if False else GA.loc[m].idxmin() == feb for m in MODELS), 'every model weakest on 11 Feb'
f_lo, f_hi = GA[feb].min(), GA[feb].max()
oth = GA.loc[cA].drop(feb)
b_lo, b_hi = GB.values.min(), GB.values.max()
rf_lo, rf_hi = GB.loc['RF'].min(), GB.loc['RF'].max()
rn_lo, rn_hi = GB.loc[cB].min(), GB.loc[cB].max()
f2 = lambda v: f'{v:.2f}'
print('A wins', winA.to_dict(), 'A lowest', lowA.to_dict())
print('B wins', winB.to_dict(), 'B lowest', lowB.to_dict())

sens = DA[(DA.stratum == 'Date') & (DA.level == '2026-02-11')].set_index('model').sensitivity
LT = __import__('common').LEAF[__import__('common').TE].reset_index(drop=True)
g = LT.grade.values
d = LT.date.astype(str).values
n_d_feb, n_g1_feb = int(((d == '2026-02-11') & (yA == 1)).sum()), int(((d == '2026-02-11') & (g == 1)).sum())
fk = LT.unsprayed.values == 0
assert (yA[fk] == 0).all()
spec_f = {m: (np.asarray(E['A']['R'][m]['pred'])[fk] == 0).mean() for m in MODELS}
gr_feb = sorted(set(g[d == '2026-02-11']))
gr_veg = sorted(set(g[LT.stage.astype(str).values == 'Vegetative']))
yB = np.asarray(E['B']['y'])
base_b = []
for gg, lv, _ in COLS:
    mk = (LT[{'Leaf': 'leaf', 'Stage': 'stage', 'Date': 'date', 'Variety': 'variety'}[gg]].astype(str).values == lv)
    yy = yB[mk]
    k = len(np.unique(yy))
    p0 = (yy == 0).mean()
    base_b.append((2 * p0 / (1 + p0)) / k)  # F1 of grade 0 when every leaf is called grade 0, averaged over k grades
w1 = DB.groupby('model').within1.agg(['min', 'max'])


def names(cnt, total=13):
    parts = [f'{SHOW.get(m, m)} {n}' for m, n in cnt.items()]
    return ', '.join(parts)


def strata_of(G, m, how):
    idx = (G.idxmax() if how == 'max' else G.idxmin())
    labs = {(g, lv): lab for g, lv, lab in COLS}
    return ', '.join(labs[k] for k in idx.index if idx[k] == m)


# ------------------------------------------------------------------ slide 53: Task A
set_title(old, 'Step 7 results: Task A by stratum – every model')
textbox(old, 0.42, 4.98, 12.5, 1.10, [
    [('★', True), (f' = chosen before the test (best inner score: {cA}). ', False), ('Underlined', True),
     (' = highest balanced accuracy in that stratum. ', False), ('Colour:', True),
     (' green = high, red = low (same 0–1 scale as slides 56–57). Third header row: healthy / diseased test leaves.', False)],
    [('Balanced accuracy', True), (' = (sensitivity + specificity) / 2: it does not depend on the share of diseased leaves in a stratum; '
                                   'calling every leaf diseased gives 0.500 in every stratum (Brodersen et al., 2010).', False)],
    [('11 Feb:', True), (f' sensitivity {f2(sens.min())} ({SHOW.get(sens.idxmin(), sens.idxmin())}) to {f2(sens.max())} '
                         f'({SHOW.get(sens.idxmax(), sens.idxmax())}); {n_g1_feb} of the {n_d_feb} diseased test leaves of that date were grade 1 (slide 55).', False)],
], name='Task A notes text')
set_text([s for s in old.shapes if s.name == 'Text 2'][0], [
    'Conclusion: ',
    f'Every model is weakest on 11 Feb (BA {f2(f_lo)}–{f2(f_hi)}), when most diseased leaves were grade 1; '
    f'ResNet18 is highest in {winA["ResNet18"]} of the 13 strata, PLS-DA lowest in {lowA["PLS"]}, and the chosen '
    f'{cA} reaches {f2(oth.min())}–{f2(oth.max())} in the other strata.'])

notes_A = (
    f'PURPOSE – Balanced accuracy (BA) of every Task A model within each leaf position, growth stage, date and variety '
    f'(684 test leaves, 15 plots).\n\n'
    f'TABLE – Rows: the 9 models (★ = {cA}, chosen before the test by its inner score). Columns: all test leaves and the 13 strata; '
    f'the third header row gives the healthy / diseased test leaves of each stratum. Underlined = highest BA in the stratum. '
    f'BA = (sensitivity + specificity)/2 (Brodersen et al., 2010).\n\n'
    f'HIGHEST BA PER STRATUM – {names(winA)} '
    f'(ResNet18: {strata_of(GA, "ResNet18", "max")}; DNN-F1: {strata_of(GA, "DNN-F1", "max")}; '
    f'RF: {strata_of(GA, "RF", "max")}; DT-EDNet: {strata_of(GA, "DT-EDNet", "max")}). '
    f'Lowest: PLS-DA in {lowA["PLS"]} strata.\n\n'
    f'11 FEB – The weakest date for every model (BA {f2(f_lo)}–{f2(f_hi)}). Sensitivity: '
    + '; '.join(f'{SHOW.get(m, m)} {f2(v)}' for m, v in sens.sort_values().items())
    + f'. {n_g1_feb} of the {n_d_feb} diseased test leaves of that date were grade 1, the lightest infection (slide 55).\n\n'
    f'FUNGICIDE BLOCK – Its {int(fk.sum())} test leaves are all healthy, so only specificity applies: '
    + '; '.join(f'{SHOW.get(m, m)} {f2(spec_f[m])}' for m in MODELS) + '.\n\n'
    'INTERPRETATION – The date effect seen in t-SNE, UMAP and SAM (slides 42–43) appears in every model, not only in the chosen one. '
    'The model choice was fixed before the test and is not changed by these results (Cawley and Talbot, 2010).\n\n'
    'OUTPUT – Robustness of every Task A model.')
old.notes_slide.notes_text_frame.text = notes_A

# ------------------------------------------------------------------ slide 54: Task B
set_title(new, 'Step 7 results: Task B by stratum – every model')
textbox(new, 0.42, 4.98, 12.5, 1.10, [
    [('★', True), (f' = chosen before the test (best inner score: {cB}). ', False), ('Underlined', True),
     (' = highest macro-F1 in that stratum. ', False), ('Colour:', True),
     (' green = high, red = low (same 0–1 scale as slides 56–57). Third header row: test leaves (grades present).', False)],
    [('Macro-F1', True), (f' = mean F1 of the grades present in the stratum (11 Feb: grades {", ".join(map(str, gr_feb))}; '
                          f'vegetative: {", ".join(map(str, gr_veg))}; other strata: all six), so strata with fewer grades are not directly comparable.', False)],
    [('Baseline', True), (f' (every leaf called grade 0): macro-F1 {min(base_b):.2f}–{max(base_b):.2f} per stratum.', False)],
], name='Task B notes text')
set_text([s for s in new.shapes if s.name == 'Text 2'][0], [
    'Conclusion: ',
    f'No model grades well in any stratum (macro-F1 {f2(b_lo)}–{f2(b_hi)}); RF is highest in {winB["RF"]} of the 13 strata '
    f'({f2(rf_lo)}–{f2(rf_hi)}), PLS-DA lowest in {lowB["PLS"]}, and the chosen {cB} reaches {f2(rn_lo)}–{f2(rn_hi)}.'])

notes_B = (
    f'PURPOSE – Macro-F1 of every Task B model within each leaf position, growth stage, date and variety (684 test leaves, 15 plots).\n\n'
    f'TABLE – Rows: the 9 models (★ = {cB}, chosen before the test by its inner score). Columns: all test leaves and the 13 strata; '
    f'the third header row gives the test leaves and, in brackets, the number of grades present. Underlined = highest macro-F1 in the stratum. '
    f'Macro-F1 is averaged over the grades present: 11 Feb has grades {", ".join(map(str, gr_feb))} only and the vegetative stage '
    f'{", ".join(map(str, gr_veg))}.\n\n'
    f'HIGHEST MACRO-F1 PER STRATUM – {names(winB)} '
    f'(SVM: {strata_of(GB, "SVM", "max")}; ResNet18: {strata_of(GB, "ResNet18", "max")}; RF: all others). '
    f'Lowest: PLS-DA in {lowB["PLS"]} strata.\n\n'
    f'WITHIN ONE GRADE – Range over the 13 strata: RF {f2(w1.loc["RF", "min"])}–{f2(w1.loc["RF", "max"])}; '
    f'{cB} {f2(w1.loc[cB, "min"])}–{f2(w1.loc[cB, "max"])}; all models {f2(w1["min"].min())}–{f2(w1["max"].max())}.\n\n'
    f'BASELINE – Calling every leaf grade 0 gives macro-F1 {min(base_b):.2f}–{max(base_b):.2f} per stratum; every model is far above it.\n\n'
    'INTERPRETATION – RF leads in most strata, as it does on all test leaves (0.393, slide 50). '
    f'The chosen {cB} was fixed before the test by its inner score and is not changed by these results (Cawley and Talbot, 2010). '
    'Exact grading stays low in every leaf position, stage, date and variety.\n\n'
    'OUTPUT – Robustness of every Task B model.')
ns = new.notes_slide
if ns.notes_text_frame is None:  # the deck's notes master gives new notes pages no body: copy the one of slide 53
    body = [s for s in old.notes_slide.placeholders if s.placeholder_format.type == 2][0]
    ns.shapes._spTree.append(copy.deepcopy(body._element))
ns.notes_text_frame.text = notes_B

# ------------------------------------------------------------------ slide numbers quoted in the notes of other slides
FIX = {  # 1-based slide number in the NEW deck -> (old text, new text)
    19: [('(slide 54)', '(slide 55)')],
    23: [('(slide 53)', '(slides 53–54)')],
    42: [('(slide 53)', '(slides 53–54)')],
    51: [('(slide 54)', '(slide 55)')],
    61: [('Detection slides 51, 54 and 55', 'Detection slides 51, 53, 55 and 56'),
         ('grades slides 52, 56 and 40', 'grades slides 52, 54, 57 and 40'),
         ('time slides 57–58', 'time slides 58–59'),
         ('imbalance slides 45 and 55–56', 'imbalance slides 45 and 56–57'),
         ('discussion slide 59', 'discussion slide 60')],
}
for n, pairs in FIX.items():
    tf = prs.slides[n - 1].notes_slide.notes_text_frame
    for a, b in pairs:
        hit = 0
        for p in tf.paragraphs:
            for r in p.runs:
                if a in r.text:
                    r.text = r.text.replace(a, b)
                    hit += 1
        assert hit == 1, (n, a, hit)

prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
