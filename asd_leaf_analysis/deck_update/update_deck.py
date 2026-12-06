"""Update the 49-slide ASD 2025-26 leaf deck to 50 slides for Tasks A and B only.

- Task C (grade as a number) removed everywhere; regression kept only as a ranking tool in selection.
- New slides: normalisation/fusion (5) and CARS subsets + 38 optimal wavelengths (28).
- ReliefF charts show every feature kept by the filter; SFFS table lists the selected features.
- Speaker notes (purpose, method, references, output) on every slide from notes_asd.py.

Usage: python update_deck.py original.pptx output.pptx
"""
import copy
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.text.text import _Paragraph
from pptx.util import Emu, Inches, Pt

from notes_asd import NOTES

SRC, OUT = sys.argv[1], sys.argv[2]
prs = Presentation(SRC)
OLD = list(prs.slides)          # OLD[i-1] = original slide i
OLD_NOTES_TPL = [copy.deepcopy(sp) for sp in OLD[0].notes_slide.shapes._spTree.xpath('p:sp')]
ORANGE = 'E67E22'


# ---------------------------------------------------------------- helpers
def S(i):
    return OLD[i - 1]


def shp(slide, sid):
    for sh in slide.shapes:
        if sh.shape_id == sid:
            return sh
    raise KeyError(f'shape {sid} not on slide')


def set_runs(para, *texts):
    """Put texts into the first len(texts) runs of a paragraph; drop the others."""
    runs = para.runs
    assert len(runs) >= len(texts), (len(runs), texts)
    for r, t in zip(runs, texts):
        r.text = t
    for r in runs[len(texts):]:
        r._r.getparent().remove(r._r)


def para(sh, k):
    return sh.text_frame.paragraphs[k]


def edit(sh, k, text, expect=None):
    p = para(sh, k)
    if expect:
        assert expect in p.text, (expect, p.text)
    lead = p.runs[0].text[:5] if p.runs[0].text.startswith('\xa0') else ''
    set_runs(p, lead + text)


def insert_after(p, text, like=None, size=None):
    new = copy.deepcopy((like if like is not None else p)._p)
    p._p.addnext(new)
    q = _Paragraph(new, p._parent)
    set_runs(q, text)
    if size:
        q.runs[0].font.size = Pt(size)
    return q


def conclusion(slide, sid, text):
    p = para(shp(slide, sid), 0)
    assert p.runs[0].text.startswith(('Conclusion', 'Output')), p.text
    set_runs(p, p.runs[0].text, text)


def concl_id(slide):
    return [sh.shape_id for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.startswith('Conclusion')][0]


def set_title(slide, text):
    set_runs(para(shp(slide, 2), 0), text)


def remove_shape(slide, sh):
    el = sh._element
    rids = el.xpath('.//c:chart/@r:id')
    el.getparent().remove(el)
    for rid in rids:
        slide.part.drop_rel(rid)


def place(sh, x, y, w=None, h=None):
    sh.left, sh.top = Inches(x), Inches(y)
    if w is not None:
        sh.width = Inches(w)
    if h is not None:
        sh.height = Inches(h)


def del_row(tbl, idx):
    tbl._tbl.remove(tbl._tbl.tr_lst[idx])


def del_col(tbl, idx):
    grid = tbl._tbl.tblGrid
    grid.remove(grid.gridCol_lst[idx])
    for tr in tbl._tbl.tr_lst:
        tr.remove(tr.tc_lst[idx])


def next_id(slide):
    return max(int(x) for x in slide.shapes._spTree.xpath('.//p:cNvPr/@id')) + 1


def chart_title(chart, text):
    ts = chart._chartSpace.xpath('c:chart/c:title//a:t')
    ts[0].text = text
    for t in ts[1:]:
        r = t.getparent()
        r.getparent().remove(r)


def axis_titles(chart, x_text, y_text):
    axes = chart._chartSpace.xpath('c:chart/c:plotArea/c:valAx')
    for ax, txt in zip(axes, (x_text, y_text)):
        ax.xpath('c:title//a:t')[0].text = txt


def font_sz(el, xpath, sz):
    for d in el.xpath(xpath):
        d.set('sz', str(sz))


# ---------------------------------------------------------------- table builder (clones the deck's table style)
_tpl = shp(S(39), 38)._element
_tpl_tr = _tpl.xpath('.//a:tr')
TC_HEAD = _tpl_tr[0].xpath('a:tc')[0]
TC_BODY = [_tpl_tr[1].xpath('a:tc')[0], _tpl_tr[2].xpath('a:tc')[0]]


def _cell(tpl, value, sz, bold_all=False, align=None):
    tc = copy.deepcopy(tpl)
    p = tc.find('.//' + qn('a:p'))
    r0 = p.find(qn('a:r'))
    for r in p.findall(qn('a:r'))[1:]:
        p.remove(r)
    parts = value if isinstance(value, list) else [(value, bold_all)]
    end = p.find(qn('a:endParaRPr'))
    p.remove(r0)
    for text, bold in parts:
        r = copy.deepcopy(r0)
        r.find(qn('a:t')).text = text
        rpr = r.find(qn('a:rPr'))
        rpr.set('sz', str(sz))
        if bold:
            rpr.set('b', '1')
        elif 'b' in rpr.attrib and tpl is not TC_HEAD:
            del rpr.attrib['b']
        end.addprevious(r)
    end.set('sz', str(sz))
    ppr = p.find(qn('a:pPr'))
    if align:
        ppr.set('algn', align)
    elif 'algn' in ppr.attrib and tpl is not TC_HEAD:
        del ppr.attrib['algn']
    return tc


def add_table(slide, x, y, widths, rows, sz=1000, hsz=1100, name='table', aligns=None):
    gf = copy.deepcopy(_tpl)
    nv = gf.find('.//' + qn('p:cNvPr'))
    nv.set('id', str(next_id(slide)))
    nv.set('name', name)
    ext = gf.find('.//' + qn('p:nvPr')).find(qn('p:extLst'))
    if ext is not None:
        ext.getparent().remove(ext)
    gf.find('.//' + qn('a:off')).set('x', str(Inches(x)))
    gf.find('.//' + qn('a:off')).set('y', str(Inches(y)))
    gf.find('.//' + qn('a:ext')).set('cx', str(Inches(sum(widths))))
    gf.find('.//' + qn('a:ext')).set('cy', str(Inches(0.3 * len(rows))))
    tbl = gf.find('.//' + qn('a:tbl'))
    grid = tbl.find(qn('a:tblGrid'))
    for g in list(grid):
        grid.remove(g)
    for tr in tbl.findall(qn('a:tr')):
        tbl.remove(tr)
    for w in widths:
        etree.SubElement(grid, qn('a:gridCol')).set('w', str(Inches(w)))
    for i, row in enumerate(rows):
        tr = etree.SubElement(tbl, qn('a:tr'))
        tr.set('h', '0')
        for j, val in enumerate(row):
            al = aligns[j] if aligns else None
            if i == 0:
                tr.append(_cell(TC_HEAD, val, hsz, bold_all=True, align='ctr'))
            else:
                tr.append(_cell(TC_BODY[(i - 1) % 2], val, sz, align=al))
    slide.shapes._spTree.append(gf)
    return gf


def add_textbox(slide, x, y, w, h, paras, size=11):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for k, item in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        parts = item if isinstance(item, list) else [(item, False)]
        for text, bold in parts:
            r = p.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.name = 'Calibri'
            r.font.color.rgb = RGBColor.from_string('1F3864' if bold else '1A1A1A')
        p.space_after = Pt(4)
    return tb


# ---------------------------------------------------------------- chart helpers
def relief_chart(sh, items, title):
    """items: list of (feature, weight) in any order -> ascending bars, top five orange."""
    items = sorted(items, key=lambda t: t[1])
    cd = CategoryChartData()
    cd.categories = [f for f, _ in items]
    cd.add_series('weight', [w for _, w in items])
    ch = sh.chart
    ch.replace_data(cd)
    chart_title(ch, title)
    ser = ch.plots[0].series[0]
    for i in range(len(items) - 5, len(items)):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(ORANGE)
    cs = ch._chartSpace
    font_sz(cs, './/c:ser/c:dLbls/c:txPr//a:defRPr', 700)
    font_sz(cs, './/c:catAx/c:txPr//a:defRPr', 700)
    cat = cs.find('.//' + qn('c:catAx'))
    skip = etree.Element(qn('c:tickLblSkip'))
    skip.set('val', '1')
    cat.find(qn('c:lblOffset')).addnext(skip)
    gap = cs.find('.//' + qn('c:gapWidth'))
    gap.set('val', '35')


MCCV_PART = shp(S(26), 5).chart_part


def xy_chart(slide, x, y, w, h, title, xt, yt, main, marker_pt, label, xmax):
    """Clone the deck's XY style; main = [(x, y)], marker_pt = (x, y) highlighted in orange."""
    cd = XyChartData()
    s1 = cd.add_series('all subsets')
    for a, b in main:
        s1.add_data_point(a, b)
    s2 = cd.add_series('optimal subset')
    s2.add_data_point(*marker_pt)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    cp = gf.chart_part
    wb_rid = cp._element.find(qn('c:externalData')).get(qn('r:id'))
    el = copy.deepcopy(MCCV_PART._element)
    el.find(qn('c:externalData')).set(qn('r:id'), wb_rid)
    cp._element = el
    ch = gf.chart
    ch.replace_data(cd)
    cs = ch._chartSpace
    for e in cs.xpath('.//c:ser/c:extLst'):
        e.getparent().remove(e)
    chart_title(ch, title)
    axis_titles(ch, xt, yt)
    xax = cs.xpath('c:chart/c:plotArea/c:valAx')[0]
    xax.find('.//' + qn('c:max')).set('val', str(xmax))
    xax.find('.//' + qn('c:min')).set('val', '0')
    mu = etree.Element(qn('c:majorUnit'))
    mu.set('val', '10')
    xax.find(qn('c:crossBetween')).addnext(mu)
    sers = cs.xpath('.//c:ser')
    sers[0].find(qn('c:marker')).find(qn('c:size')).set('val', '3')
    s2x = sers[1]
    ln = s2x.find(qn('c:spPr')).find(qn('a:ln'))
    for c in list(ln):
        ln.remove(c)
    etree.SubElement(ln, qn('a:noFill'))
    mk = s2x.find(qn('c:marker'))
    mk.find(qn('c:size')).set('val', '9')
    for clr in mk.xpath('.//a:srgbClr'):
        clr.set('val', ORANGE)
    if not label:
        return gf
    s = ch.plots[0].series[1]
    dl = s.points[0].data_label
    dl.has_text_frame = True
    dl.text_frame.text = label
    dl.position = XL_LABEL_POSITION.BELOW
    for r in dl.text_frame.paragraphs[0].runs:
        r.font.size = Pt(9)
        r.font.bold = True
        r.font.color.rgb = RGBColor.from_string('B35A00')
    return gf


def clone_chart(slide, tmpl_el, chart_type, x, y, w, h, cd):
    """New chart that copies the formatting of an existing chart element, then takes the new data."""
    gf = slide.shapes.add_chart(chart_type, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    cp = gf.chart_part
    wb_rid = cp._element.find(qn('c:externalData')).get(qn('r:id'))
    el = copy.deepcopy(tmpl_el)
    el.find(qn('c:externalData')).set(qn('r:id'), wb_rid)
    for e in el.xpath('.//c:ser/c:dPt | .//c:ser/c:extLst'):
        e.getparent().remove(e)
    cp._element = el
    gf.chart.replace_data(cd)
    return gf


def move_chart(src, sh, dst, x, y, w, h):
    rid = sh._element.xpath('.//c:chart/@r:id')[0]
    part = src.part.related_part(rid)
    new_rid = dst.part.relate_to(part, RT.CHART)
    el = copy.deepcopy(sh._element)
    el.xpath('.//c:chart')[0].set(qn('r:id'), new_rid)
    el.find('.//' + qn('p:cNvPr')).set('id', str(next_id(dst)))
    dst.shapes._spTree.append(el)
    remove_shape(src, sh)
    moved = dst.shapes[-1]
    place(moved, x, y, w, h)
    return moved


def new_slide(template, title):
    sl = prs.slides.add_slide(template.slide_layout)
    for ph in list(sl.placeholders):
        ph._element.getparent().remove(ph._element)
    for sid in (2, 25):
        sl.shapes._spTree.append(copy.deepcopy(shp(template, sid)._element))
    set_title(sl, title)
    return sl


def add_conclusion(sl, template, box_id, text_id, text):
    for sid in (box_id, text_id):
        el = copy.deepcopy(shp(template, sid)._element)
        el.find('.//' + qn('p:cNvPr')).set('id', str(next_id(sl)))
        sl.shapes._spTree.append(el)
    tb = sl.shapes[-1]
    set_runs(para(tb, 0), 'Conclusion: ', text)


# ================================================================= slide edits (original numbering)
# --- 2 glance
s = S(2)
set_runs(para(shp(s, 9), 0), '2')
set_runs(para(shp(s, 10), 0), 'tasks: detection (A) and six grades (B)')
t = shp(s, 11).table
assert t.cell(3, 0).text.startswith('Task C')
del_row(t, 3)
add_textbox(s, 0.50, 4.30, 12.30, 1.60, [
    [('Grades: ', True), ('the six grades are ordered classes (Task B); within-one-grade accuracy and quadratic weighted kappa credit near misses. Regression appears only inside feature selection (R² maps, CARS–PLS, |r|, VIF) to rank bands.', False)],
    [('Normalisation: ', True), ('z-score only inside the scale-sensitive selection steps and models, with training-leaf constants – never at the start (slide 5).', False)],
], size=13)

# --- 3 data and design
edit(shp(S(3), 3), 6, 'Tasks: A = healthy vs diseased (grade 0 vs > 0); B = six grades (ordered classes)', 'Tasks:')

# --- 24 -> L5.2 method with counts
s = S(24)
tx = shp(s, 3)
edit(tx, 1, 'NDSI and RSI R² maps of all pairs of the 401 five-nm bands with the grade (80,200 pairs per map, 160,400 indices); effective ranges = R² > 0.5 in both maps, else the top 5% of each map (no pair reached 0.5: maximum R² 0.355, thresholds 0.216 NDSI and 0.213 RSI)', 'NDSI and RSI')
edit(tx, 3, 'SHAP ranking (random forest, 500 trees) of the 474 reflectance and derivative bands in the ranges; top 40% kept', 'SHAP')
edit(tx, 5, 'CARS with PLS on z-scored bands (training-leaf mean and SD; 14 components by Monte-Carlo cross-validation; 50 iterations); subset with the lowest GroupKFold(3) RMSE = optimal wavelengths (OW)', 'CARS')
insert_after(para(tx, 6), 'PLS regression on the grade only ranks the bands; the final models classify (Tasks A, B)', like=para(tx, 5))
for k in (1, 3, 5, 7):
    for r in para(tx, k).runs:
        r.font.size = Pt(15)
set_runs(para(shp(s, 5), 1), 'reflectance + derivative at the 237 bands of the 6 ranges')

# --- 25 R² maps
conclusion(S(25), concl_id(S(25)),
           'Each map holds 80,200 band pairs; the best pair NDSI/RSI(795, 805) reaches only R² = 0.355, so the top 5% of each map (R² ≥ 0.216 / 0.213) gave six effective ranges (237 bands, 520–2090 nm).')

# --- 26 SHAP + MCCV (OW chart moves to the new CARS slide)
s26 = S(26)
set_title(s26, 'L5.2 results: SHAP ranking and number of PLS components')
place(shp(s26, 5), 4.85, 1.10, 8.05, 3.20)
add_table(s26, 4.85, 4.42, [1.15, 2.75, 2.75, 1.40], [
    ['Step', 'Input', 'Rule', 'Output'],
    ['R² maps', '401 bands, 80,200 pairs per map', 'top 5% of both maps', '237 bands (6 ranges)'],
    ['SHAP', '474 bands (R + FD at the 237 bands)', 'top 40% by mean |SHAP|', '190 bands'],
    ['CARS–PLS', '190 z-scored bands, 14 components', '50 iterations; lowest GroupKFold(3) RMSE', '38 OW (all FD)'],
], sz=1000, hsz=1050, name='selection chain', aligns=[None, None, None, 'ctr'])
conclusion(s26, 7, 'SHAP favours the slopes of the red edge / NIR shoulder and of 1810–1820 nm (FD815 0.597); MCCV chose 14 PLS components (RMSE 2.033) for CARS.')

# --- new slide: CARS subsets and the 38 OW
sC = new_slide(s26, 'L5.2 results: CARS subsets and the 38 optimal wavelengths')
move_chart(s26, shp(s26, 4), sC, 0.40, 1.00, 12.50, 2.75)
bands = [104, 69, 53, 47, 38, 37, 32, 29, 23, 20, 18, 16, 12, 11, 9, 8, 8, 8, 7, 7, 6, 6, 6, 5, 3, 3, 3] + [2] * 13 + [1] * 10
rmse = [2.02423, 2.00315, 1.99975, 2.00047, 1.99758, 1.99767, 2.01029, 2.00066, 1.99956, 2.00343, 2.01459, 2.02385,
        2.046, 2.06683, 2.07482, 2.12421, 2.12421, 2.12421, 2.16375, 2.16375, 2.16522, 2.16522, 2.16522, 2.21366,
        2.21234, 2.21234, 2.21234] + [2.25506] * 13 + [2.2677] * 10
assert len(bands) == 50 and len(rmse) == 50
xy_chart(sC, 0.40, 3.85, 3.85, 2.30, 'CARS: bands kept at each iteration (orange = 38 OW)', 'CARS iteration', 'Bands kept',
         list(zip(range(1, 51), bands)), (5, 38), None, 50)
xy_chart(sC, 4.35, 3.85, 3.85, 2.30, 'CARS: GroupKFold(3) RMSE of each subset (minimum = optimal wavelengths)',
         'CARS iteration', 'RMSE (grade units)', list(zip(range(1, 51), rmse)), (5, 1.99758), '1.998', 50)
add_table(sC, 8.35, 3.95, [1.45, 2.70, 0.40], [
    ['Region', 'First-derivative bands (nm)', 'n'],
    ['Green', '525, 535, 550, 560, 565, 590, 595', '7'],
    ['Red, red edge, NIR shoulder', '645, 650, 665, 755, 800, 810, 825, 830, 855, 870', '10'],
    ['970-nm water feature', '915, 975, 995, 1000, 1055, 1075, 1080, 1090, 1095', '9'],
    ['1200- and 1450-nm water', '1190, 1250, 1350, 1455, 1465', '5'],
    ['1730-nm and 1940-nm flank', '1725, 1755, 1795, 1800, 1810, 1815, 1820', '7'],
], sz=950, hsz=1000, name='OW by region', aligns=[None, None, 'ctr'])
add_conclusion(sC, s26, 6, 7, 'CARS reached its lowest GroupKFold(3) RMSE (1.998) at iteration 5 with 38 bands – all first-derivative bands on the flanks of pigment and water absorptions; 23–69 bands give almost the same RMSE.')

# --- 27 L5.3 method with counts
tx = shp(S(27), 3)
edit(tx, 1, 'Best NDSI and RSI: all 5-nm band pairs ≥ 10 nm apart (79,800 per index), ranked by R² with the grade', 'Best NDSI')
edit(tx, 3, 'White Rust Index WRI = NDSI(λ1, λ2) + w·R(λ3): the 200 best NDSI pairs with λ1, λ2 ≥ 50 nm apart × 5 weights w ∈ {−1, −0.5, 0, 0.5, 1} = 1000 combinations (λ3 searched every 10 nm); chosen by |r| with the grade (the ordered label of Task B)', 'White Rust')
edit(tx, 5, 'Balanced accuracy of healthy vs diseased (one threshold) as a second score; highest BA 0.775 for NDSI(800, 870), r = −0.571', 'Balanced')
for k in (1, 3, 5):
    for r in para(tx, k).runs:
        r.font.size = Pt(15)

# --- 29 L5.4 method
s = S(29)
tx = shp(s, 3)
edit(tx, 2, 'Greedy redundancy filter: relevance = single-feature Jeffries–Matusita (JM) distance healthy vs diseased (A; 0–2) or |r| with the grade (B); keep the most relevant feature, remove every feature with |Pearson r| or |Spearman ρ| > 0.9 to it, repeat', 'Greedy')
edit(tx, 4, 'ReliefF, k = 10 (features min–max scaled inside the algorithm); top five per task = leaf vegetation-index set (VI)', 'ReliefF')
# the counts chart repeats slide 33 (new numbering): it is replaced by the Task A JM chart after the ReliefF section

# --- 30 ReliefF weights, all features
s30 = S(30)
RA = [('WRI', .0334522), ('WI/NDVI', .0070086), ('NWI-2', .0226808), ('CR_MBD_1350_1800', .0151014), ('HI', .0304753),
      ('CR_lam_2100_2400', .0395209), ('RR', .0238959), ('CR_lam_400_560', .00679339), ('REP', .0256274),
      ('CR_A_1800_2100', .0151199), ('VIgreen', .0155837), ('SDr', .0174279), ('CR_lam_1800_2100', .0345421),
      ('GNDVI', .0155509), ('CR_lam_930_1100', .0265776), ('PSRI', .00667691), ('Dr', .0143119), ('CR_A_930_1100', .0202147),
      ('CR_A_400_560', .0121502), ('CR_lam_1110_1350', .0175543), ('RARSc', .0142544), ('CR_A_2100_2400', .0150369),
      ('TCARI', .0126612), ('CR_lam_561_750', .0259389), ('NPQI', .00867417), ('DWSI-2', .0192349),
      ('CR_lam_1350_1800', .00686915), ('RARSa', .0147684), ('PPR', .0109861)]
RB = [('RSI_best', .0227029), ('RVSI', .0166852), ('PSSRb', .0142874), ('ARI', .0153836), ('REP', .0235533), ('RR', .0160707),
      ('CR_MBD_561_750', .00646924), ('CR_lam_1800_2100', .0180945), ('NWI-2', .0119978), ('CR_MBD_1350_1800', .00655867),
      ('TVI', .00763531), ('CR_lam_400_560', .00368214), ('CR_A_1800_2100', .00774853), ('DWSI-3', .012295), ('NRI', .00814185),
      ('CR_A_930_1100', .0129466), ('CR_A_400_560', .00858139), ('NPQI', .00608503), ('PSRI', .00316555),
      ('CR_lam_1350_1800', .00396103), ('PPR', .00874356), ('RARSc', .00863456), ('GNDVI', .00904239),
      ('CR_lam_930_1100', .0119759), ('CR_A_2100_2400', .00900908), ('DWSI-2', .0132253), ('CR_lam_561_750', .0166348),
      ('CR_lam_2100_2400', .0112495), ('RARSa', .0112486), ('CR_lam_1110_1350', .00936066), ('TCARI', .00883081)]
assert len(RA) == 29 and len(RB) == 31
relief_chart(shp(s30, 3), RA, 'ReliefF weights, task A: all 29 features kept by the filter (orange = VI)')
relief_chart(shp(s30, 4), RB, 'ReliefF weights, task B: all 31 features kept by the filter (orange = VI)')
place(shp(s30, 3), 0.40, 1.00, 4.35, 5.10)
place(shp(s30, 4), 4.85, 1.00, 4.35, 5.10)
remove_shape(s30, shp(s30, 5))
remove_shape(s30, shp(s30, 31))
add_table(s30, 9.25, 1.10, [0.28, 1.25, 0.43, 1.25, 0.44], [
    ['#', 'VI task A', 'JM', 'VI task B', '|r|'],
    ['1', 'CR_lam_2100_2400', '0.256', 'REP', '0.491'],
    ['2', 'CR_lam_1800_2100', '0.163', 'RSI_best', '0.596'],
    ['3', 'WRI', '0.455', 'CR_lam_1800_2100', '0.442'],
    ['4', 'HI', '0.264', 'RVSI', '0.553'],
    ['5', 'CR_lam_930_1100', '0.135', 'CR_lam_561_750', '0.102'],
], sz=900, hsz=950, name='VI table', aligns=['ctr', None, 'ctr', None, 'ctr'])
add_textbox(s30, 9.25, 3.05, 3.65, 3.00, [
    [('Read: ', True), ('bars = ReliefF weight of every feature kept by the |r| > 0.9 filter; orange = top five (VI). Table: relevance used by the filter – JM healthy vs diseased (A, 0–2) and |r| with the grade (B).', False)],
    [('Why ReliefF: ', True), ('it rewards features that differ between a leaf and its nearest leaves of another class, so a feature of modest relevance can rank first (CR_lam_2100_2400: JM 0.256, 6th in the filter; r −0.10).', False)],
], size=11)
JM_A = [('WRI', 0.454525), ('WI/NDVI', 0.382832), ('NWI-2', 0.276986), ('CR_MBD_1350_1800', 0.273194), ('HI', 0.26414),
        ('CR_lam_2100_2400', 0.256061), ('RR', 0.231037), ('CR_lam_400_560', 0.204663), ('REP', 0.192461),
        ('CR_A_1800_2100', 0.17759), ('VIgreen', 0.177512), ('SDr', 0.163847), ('CR_lam_1800_2100', 0.162686),
        ('GNDVI', 0.147494), ('CR_lam_930_1100', 0.134567), ('PSRI', 0.130524), ('Dr', 0.10725), ('CR_A_930_1100', 0.106803),
        ('CR_A_400_560', 0.106608), ('CR_lam_1110_1350', 0.0990952), ('RARSc', 0.09118), ('CR_A_2100_2400', 0.0649575),
        ('TCARI', 0.0583861), ('CR_lam_561_750', 0.0464064), ('NPQI', 0.041575), ('DWSI-2', 0.0386208),
        ('CR_lam_1350_1800', 0.0301999), ('RARSa', 0.0274716), ('PPR', 0.0136242)]   # Excel Table L5.4.2, task A
assert len(JM_A) == 29
VI_A = {'CR_lam_2100_2400', 'CR_lam_1800_2100', 'WRI', 'HI', 'CR_lam_930_1100'}
s29 = S(29)
remove_shape(s29, shp(s29, 4))
jm_sorted = sorted(JM_A, key=lambda t: t[1])
cd = CategoryChartData()
cd.categories = [f for f, _ in jm_sorted]
cd.add_series('JM', [v for _, v in jm_sorted])
gf = clone_chart(s29, shp(s30, 3).chart_part._element, XL_CHART_TYPE.BAR_CLUSTERED, 7.85, 1.10, 5.05, 5.05, cd)
ch = gf.chart
chart_title(ch, 'Task A relevance: single-feature JM distance, healthy vs diseased, of the 29 features kept by the filter (orange = VI)')
ch._chartSpace.xpath('c:chart/c:plotArea/c:valAx/c:title//a:t')[0].text = 'JM distance (0–2)'
ser = ch.plots[0].series[0]
for i, (f, _) in enumerate(jm_sorted):
    if f in VI_A:
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(ORANGE)

conclusion(s30, 8, 'CR wavelengths rank high in ReliefF: they fill 3 (A) and 2 (B) of the five VI places, and the 1940-nm water-band wavelength (CR_lam_1800_2100) is in both VIs.')

# --- 31 selection summary
s = S(31)
set_runs(para(shp(s, 30), 0), '29 / 31')
set_runs(para(shp(s, 30), 2), 'relevance: JM (A), |r| (B); Pearson or Spearman')
set_runs(para(shp(s, 33), 0), '5 / 5')
set_runs(para(shp(s, 33), 2), 'ReliefF, k = 10')
set_runs(para(shp(s, 36), 0), '17 / 16')
set_runs(para(shp(s, 37), 0), 'Counts are Task A / Task B (A: healthy vs diseased, B: six grades).')
gf = shp(s, 38)
t = gf.table
assert t.cell(0, 9).text == 'DSF C' and t.cell(0, 6).text == 'VI C'
del_col(t, 9)
del_col(t, 6)
t.cell(0, 3).text_frame.paragraphs[0].runs[0].text = 'Filter B'
widths = [3.30, 0.95, 1.20, 1.20, 1.35, 1.50, 1.50, 1.50]
for c, w in zip(t.columns, widths):
    c.width = Inches(w)
gf.width = Inches(sum(widths))
conclusion(s, 40, 'Of the 48 published indices, 13 (A) and 16 (B) pass the redundancy filter and one reaches each VI (HI; RVSI). None is left after VIF < 10: the final DSF holds 14 first-derivative bands plus 3 (A) or 2 (B) continuum-removal wavelengths.')

# --- 32 redundancy filter tables
s = S(32)
set_runs(para(shp(s, 28), 0), 'Task B – relevance = |r| with the grade')
t = shp(s, 29).table
c = t.cell(4, 1)
assert c.text == 'ARI'
for r in c.text_frame.paragraphs[0].runs:
    r.font.bold = False
conclusion(s, 31, 'The NDVI/SR/PSSR family collapses into one feature (WI/NDVI in A, PSSRb in B) and seven water/SWIR indices into NWI-2. Bold = kept feature that entered the VI of that task.')

# --- 33 VIF -> DSF, with fusion
s = S(33)
tx = shp(s, 3)
q = insert_after(para(tx, 3), 'Fusion: the kept first-derivative bands and continuum-removal parameters are joined side by side (feature-level fusion of raw values); each scale-sensitive model z-scores every column with training constants', like=para(tx, 2))
insert_after(q, '\xa0' * 5 + '(Shafiee et al., 2021; Bijlwan et al., 2025)', like=para(tx, 3))
edit(tx, 2, 'On z-scored features (training-leaf mean and SD), remove the feature with the largest variance inflation factor, recompute, repeat until all VIF < 10 (A: 26 removed, B: 27 removed)', 'On z-scored')
set_runs(para(shp(s, 9), 0), '13')
set_runs(para(shp(s, 9), 1), 'first-derivative bands shared by the A and B feature sets')

# --- 34 DSF table
s = S(34)
t = [sh for sh in s.shapes if sh.has_table][0].table
assert t.cell(3, 0).text == 'C'
del_row(t, 3)
conclusion(s, concl_id(s),
           '13 first-derivative bands are shared by both tasks (green, red, red edge, 970-nm water, SWIR 1190–1820 nm); CR parameters complete each set, CR_lam_1800_2100 in both.')

# --- 35 JM + PCA: what they show
tx = shp(S(35), 3)
edit(tx, 1, 'L5.6: Jeffries–Matusita (JM) distance on the z-scored DSF (training-leaf mean and SD; 0 = identical, 2 = fully separable): healthy vs diseased and grade 0 vs each grade on the task-A DSF; every pair of grades on the task-B DSF', 'L5.6')
q = insert_after(para(tx, 2), 'Shows: how well the selected features separate healthy from diseased leaves (A) and which grade pairs they can separate (B), before any classifier', like=para(tx, 1), size=15)
set_runs(para(shp(S(35), 5), 0), '6 + 15')
set_runs(para(shp(S(35), 5), 1), 'JM pairs: 6 for Task A, 15 grade pairs for Task B')
set_title(S(35), 'Steps L5.6–L5.7 – JM separability (Tasks A, B) and PCA')
conclusion(S(35), 9, 'JM distances (expected separability for Tasks A and B) and PCA scores and loadings → interpretation of L6–L7.')
q2 = insert_after(para(tx, 5), 'Shows: the main directions of variation of all spectra (PC1 brightness, PC2 NIR versus red/water contrast) and whether the grades form groups; unsupervised, not used for selection', like=para(tx, 1), size=15)
for k in (1, 4):
    for r in para(tx, k).runs:
        r.font.size = Pt(15)

# --- 36 JM results for both tasks
s36 = S(36)
set_title(s36, 'L5.6 results: JM distance for Task A and between the grades (Task B)')
set_runs(para(shp(s36, 3), 0), 'Task B: JM matrix of the grades (16 DSF-B features)')
gfm = shp(s36, 35)
for row in gfm.table.rows:
    row.height = Inches(0.40)
gfm.height = Inches(0.40 * 7)
lab = copy.deepcopy(shp(s36, 3)._element)
lab.find('.//' + qn('p:cNvPr')).set('id', str(next_id(s36)))
s36.shapes._spTree.append(lab)
la = s36.shapes[-1]
place(la, 0.60, 4.55)
set_runs(para(la, 0), 'Task A: JM on the 17 DSF-A features (healthy vs diseased)')
add_table(s36, 0.60, 4.92, [0.86, 1.00, 0.72, 0.72, 0.72, 0.72, 0.72], [
    ['Pair', 'healthy vs diseased', '0 vs 1', '0 vs 3', '0 vs 5', '0 vs 7', '0 vs 9'],
    [[('JM', True)], [('1.71', True)], '1.52', '1.68', '1.80', '1.88', '1.96'],
], sz=1150, hsz=1050, name='Task A JM', aligns=['ctr'] * 7)
chart_title(shp(s36, 5).chart, 'Task B: Jeffries–Matusita distance between grade pairs (max 2)')
conclusion(s36, 7, 'Task A: healthy and diseased leaves are well separated on the DSF-A features (JM 1.71; 1.52 against grade 1). Task B: only grade 0 vs 9 is nearly separable (1.94); neighbouring grades overlap (0.51–0.93).')

# --- 37 PCA conclusion
s = S(37)
conclusion(s, concl_id(s),
           'PC1–PC3 explain 94.8%: PC1 = overall brightness, PC2 = NIR versus red/water contrast (the disease direction), PC3 = pigments; the grades overlap strongly and shift only gradually – as the low JM of neighbouring grades predicts.')

# --- 38 L6 method
tx = shp(S(38), 3)
edit(tx, 2, 'Machine learning: SVM, random forest, k-NN, PLS-DA; feature subset by SFFS, then grid search, both with GroupKFold(3) by plot and macro-F1; z-score inside the SVM and k-NN pipelines (training folds), built-in scaling in PLS-DA, none for random forest', 'Machine learning')
edit(tx, 4, 'Networks (Tasks A, B): DNN-F1 on the feature vector; DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto on pseudo-images (p features in a k × k grid, k = ⌈√p⌉: 5 × 5 for 17, 4 × 4 for 16); inputs z-scored with the 1045 network-fitting leaves; AdamW, early stopping on 11 validation plots', 'Networks')

# --- 39 SFFS table with feature lists
s39 = S(39)
set_title(s39, 'L6 results: SFFS features, inner-fold scores and best grid settings (macro-F1)')
remove_shape(s39, shp(s39, 38))
SF = [
    ['Task', 'Model', 'n (of DSF)', 'Features selected by SFFS', 'SFFS CV', 'Best grid setting', 'CV after grid'],
    ['A', 'RF', '11 of 17', 'FD1810, FD1820, FD1795, FD665, FD535, FD1075, FD755, FD1250, FD1755, CR_lam_1800_2100, CR_lam_930_1100', '0.862', 'max_features sqrt, min_samples_leaf 1', '0.862'],
    ['A', 'SVM', '10 of 17', 'FD1810, FD1820, FD1795, FD830, FD1055, FD1075, FD755, FD1250, FD1190, CR_lam_1800_2100', '0.858', 'C 10, γ 0.1', '0.859'],
    ['A', 'k-NN', '9 of 17', 'FD1810, FD1820, FD1795, FD830, FD535, FD595, FD1755, CR_lam_2100_2400, CR_lam_1800_2100', '0.833', 'k 5, uniform weights', '0.833'],
    ['A', 'PLS-DA', '13 of 17', 'FD1810, FD1820, FD1795, FD665, FD830, FD1055, FD535, FD1075, FD755, FD1250, CR_lam_2100_2400, CR_lam_1800_2100, CR_lam_930_1100', '0.736', '6 components', '0.741'],
    ['B', 'RF', '10 of 16', 'FD1810, FD1820, FD810, FD1795, FD1055, FD1455, FD595, FD1755, CR_lam_1800_2100, CR_lam_561_750', '0.413', 'max_features sqrt, min_samples_leaf 3', '0.416'],
    ['B', 'SVM', '13 of 16', 'FD1810, FD1820, FD810, FD1795, FD1055, FD535, FD1075, FD595, FD1250, FD1190, FD1755, CR_lam_1800_2100, CR_lam_561_750', '0.410', 'C 1, γ scale', '0.410'],
    ['B', 'k-NN', '6 of 16', 'FD1810, FD1820, FD810, FD1455, FD1190, CR_lam_1800_2100', '0.358', 'k 7, distance weights', '0.367'],
    ['B', 'PLS-DA', '5 of 16', 'FD1820, FD810, FD665, FD1055, FD1455', '0.225', '2 components', '0.225'],
]
add_table(s39, 0.40, 1.05, [0.50, 0.75, 0.85, 5.70, 0.75, 2.80, 1.15], SF, sz=1100, hsz=1100, name='SFFS table',
          aligns=['ctr', None, 'ctr', None, 'ctr', None, 'ctr'])
add_textbox(s39, 0.40, 5.00, 12.50, 1.05, [
    [('Settings: ', True), ('C = SVM penalty for misclassified training leaves; γ = reach of the RBF kernel; max_features = features tried at each tree split; min_samples_leaf = smallest end node; k = neighbours that vote; weights = equal or by distance. CV = inner GroupKFold(3) macro-F1.', False)],
    [('Shared features: ', True), ('FD1820 is in all eight subsets; FD1810 and CR_lam_1800_2100 in seven (not in B PLS-DA).', False)],
], size=12)
conclusion(s39, 5, 'Random forest had the best inner-fold score in both tasks (A 0.862, B 0.416) with SVM within 0.006; SFFS kept 5–13 of the 16–17 DSF features and the linear PLS-DA lagged in both tasks.')

# --- 40 networks
s = S(40)
remove_shape(s, shp(s, 5))
place(shp(s, 3), 0.40, 1.05, 6.15, 3.30)
place(shp(s, 4), 6.75, 1.05, 6.15, 3.30)
place(shp(s, 39), 0.40, 4.50)
place(shp(s, 77), 6.80, 4.50)
t = shp(s, 39).table
assert t.cell(3, 0).text == 'C'
del_row(t, 3)

# --- 41 SFFS stability
s = S(41)
remove_shape(s, shp(s, 5))
place(shp(s, 3), 0.40, 1.10, 6.15, 4.95)
place(shp(s, 4), 6.75, 1.10, 6.15, 4.95)
conclusion(s, concl_id(s),
           'FD1810 and CR_lam_1800_2100 were chosen in at least 90% of the repeated divisions in both tasks: the SWIR water features are the most stable inputs.')

# --- 42 L7 method
s = S(42)
tx = shp(s, 3)
edit(tx, 4, 'Task B: macro-F1, overall accuracy, kappa, per-grade precision, recall and F1, within-one-grade accuracy, quadratic weighted kappa', 'Task B')
edit(tx, 6, '95% confidence interval of the main metric by resampling whole test plots (2000 times); results also by stratum and for grade-1 leaves', 'Task C')
set_runs(para(shp(s, 9), 0), '0.676')
set_runs(para(shp(s, 9), 1), 'Task B quadratic weighted kappa (RF)')

# --- 43 main metric
s = S(43)
remove_shape(s, shp(s, 5))
place(shp(s, 3), 0.40, 1.10, 6.15, 4.95)
place(shp(s, 4), 6.75, 1.10, 6.15, 4.95)
conclusion(s, 7, 'Best: SVM for detection (macro-F1 0.845) and RF for the six grades (0.375); no network beat them on the 16–17 tabular features.')

# --- 47 strata
s = S(47)
remove_shape(s, shp(s, 5))
place(shp(s, 3), 0.40, 1.10, 6.15, 4.95)
place(shp(s, 4), 6.75, 1.10, 6.15, 4.95)
conclusion(s, 7, 'Detection is stable across leaf positions and varieties (macro-F1 0.83–0.87) and weakest on 11 Feb (0.67), when few leaves were diseased; grading is best for LL leaves (0.44) and on 13 Mar (0.40).')

# --- 48 low severity
t = shp(S(48), 47).table
assert t.cell(2, 0).text == 'C'
del_row(t, 2)
add_textbox(S(48), 7.80, 2.30, 5.10, 3.60, [
    [('Grade 1 ', True), ('= 1–5% of the leaf area affected, the lightest visible infection.', False)],
    [('SVM: ', True), ('86 of the 116 grade-1 test leaves detected; the 30 missed leaves are about half of the 63 diseased leaves it missed.', False)],
    [('Trade-off: ', True), ('the networks with higher grade-1 recall had lower specificity (EfficientNet-B0 0.712, ConvNeXt V2-Atto 0.782).', False)],
], size=13)

# --- 49 main findings
tx = shp(S(49), 3)
edit(tx, 4, 'Feature set: 13 first-derivative bands shared by both tasks plus SWIR water-band CR parameters.', 'Feature set')
edit(tx, 5, 'Detection (A): SVM macro-F1 0.845, AUC 0.941. Six grades (B): RF 43% exact, 80% within one grade (QWK 0.676).', 'Detection')
insert_after(para(tx, 5), 'Next steps: the same steps and test plots for the 2026-27 season; link the leaf DSF bands to canopy and UAV spectra.')

# ================================================================= new slide: normalisation and fusion
sN = new_slide(S(39), 'Normalisation (z-score) and fusion of the features in each step')
NR = [
    ['Step', 'Method', 'Scaling', 'Why', 'Constants from'],
    ['L3', 'Smoothing, first derivative, 5-nm bands', 'none', 'each leaf processed on its own', '—'],
    ['L4–L5.3', '48 indices, REP/Dr/SDr, 21 CR parameters, NDSI, RSI, WRI', 'none', 'ratios and differences of reflectance; an index of z-scores has no physical meaning', '—'],
    ['L5.1–L5.4', 'r curves, R² maps, |r| / |ρ| > 0.9 filter, JM relevance', 'none', 'r, ρ, R² and JM do not change when a feature is rescaled', '—'],
    ['L5.2', 'SHAP ranking (random forest)', 'none', 'tree splits use only the order of the values', '—'],
    ['L5.2', 'CARS–PLS', 'z-score', 'PLS weights follow variance; bands differ in scale', '1571 training leaves'],
    ['L5.4', 'ReliefF (k = 10)', 'min–max inside ReliefF', 'feature differences divided by the feature range', 'training leaves'],
    ['L5.5', 'VIF < 10', 'z-score', 'VIF value unchanged; numerically stable', '1571 training leaves'],
    ['L5.6', 'JM distance (A: healthy vs diseased; B: grade pairs)', 'z-score', 'stable covariance matrices', '1571 training leaves'],
    ['L5.7', 'PCA (correlation matrix)', 'z-score', 'bands differ in variance; descriptive only', 'all 2255 leaves'],
    ['L6', 'SVM, k-NN', 'z-score (StandardScaler in the pipeline)', 'kernel and distance need equal scales', 'training part of each fold; all 1571 for the final fit'],
    ['L6', 'PLS-DA', 'built-in autoscaling', 'PLS standardises X in every fit', 'each fit'],
    ['L6', 'Random forest', 'none', 'order-based splits', '—'],
    ['L6', 'Networks', 'z-score', 'stable gradient training', '1045 fitting leaves'],
    [[('Fusion', True)], 'DSF = FD bands (≈10⁻⁴ nm⁻¹) + CR parameters (≈2000 nm, 0–1) joined side by side', 'raw join; z-scored column by column inside each model', 'same as joining z-scores; test leaves use training constants', 'training constants of each model'],
]
add_table(sN, 0.40, 1.00, [0.85, 3.05, 2.35, 3.95, 2.30], NR, sz=1100, hsz=1150, name='normalisation table',
          aligns=['ctr', None, None, None, None])
add_conclusion(sN, S(39), 4, 5, 'No z-score at the start: indices stay physical. Scaling happens only inside scale-sensitive steps, always with training-leaf constants – test leaves never enter a mean or SD.')

# ================================================================= order, delete old 46, notes
lst = prs.slides._sldIdLst
ids = list(lst)
by_old = {i + 1: ids[i] for i in range(49)}
nC, nN = ids[49], ids[50]          # created in this order: CARS slide first, then normalisation
order = [by_old[i] for i in (1, 2, 3, 4)] + [nN] + [by_old[i] for i in range(5, 27)] + [nC] + \
        [by_old[i] for i in range(27, 46)] + [by_old[i] for i in (47, 48, 49)]
assert len(order) == 50
dead = by_old[46]
for el in ids:
    lst.remove(el)
for el in order:
    lst.append(el)
prs.part.drop_rel(dead.get(qn('r:id')))

for k, sl in enumerate(prs.slides, 1):
    for t in sl.shapes._spTree.xpath('.//a:fld[@type="slidenum"]/a:t'):
        t.text = str(k)
    ns = sl.notes_slide
    if ns.notes_text_frame is None:                     # notes slide without a body placeholder
        # the notes master has no placeholders: copy image, body and number placeholders from slide 1's notes
        tree = ns.shapes._spTree
        for sp in tree.xpath('p:sp'):
            tree.remove(sp)
        for sp in OLD_NOTES_TPL:
            tree.append(copy.deepcopy(sp))
    ns.notes_text_frame.text = NOTES[k]

prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
