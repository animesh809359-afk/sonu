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

import os
SRC, OUT = sys.argv[1], sys.argv[2]
prs = Presentation(SRC)
OLD = list(prs.slides)          # OLD[i-1] = slide i of the 50-slide deck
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
_tpl = shp(S(46), 43)._element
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




# ================================================================= re-analysis results (Tasks A and B only)
from pptx.enum.chart import XL_MARKER_STYLE, XL_LEGEND_POSITION
from PIL import Image
RERUN = os.environ.get('RERUN', '/tmp/claude-0/s/456182216175/scratchpad/rerun')
OLDNOTES = os.environ.get('OLDNOTES', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'deck_update'))
sys.path.insert(0, RERUN)
sys.path.insert(0, OLDNOTES)
import numpy as np
import res
from notes_asd import NOTES as OLD_NOTE_TEXT

E = res.ev()
TA, TB = E['A']['table'], E['B']['table']
ca, cb = E['A']['best'], E['B']['best']                      # chosen models: highest inner score
LEAF = res.LEAF
TEST = LEAF[LEAF.split == 'TEST']
NAME = {'PLS': 'PLS-DA'}
MC = {'SVM': '1F77B4', 'RF': '2CA02C', 'k-NN': 'FF7F0E', 'PLS': '9467BD', 'DNN-F1': '8C564B', 'DT-EDNet': 'D62728',
      'EfficientNet-B0': 'E377C2', 'ResNet18': '7F7F7F', 'ConvNeXt V2-Atto': '17BECF'}
GRADES = [0, 1, 3, 5, 7, 9]
VI = res.VI
DSF = res.DSF


def nm(m):
    return NAME.get(m, m)


def models(T):
    return [m for m in res.ML + res.NN if m in T.index]


def base(T):
    return T.loc[[i for i in T.index if str(i).startswith('Baseline')][0]]


def top(T, k='macro_F1'):
    return T.loc[models(T), k].idxmax()


def lerp(c1, c2, f):
    f = min(max(f, 0), 1)
    a = [int(c1[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(c2[i:i + 2], 16) for i in (0, 2, 4)]
    return ''.join(f'{round(x + (y - x) * f):02X}' for x, y in zip(a, b))


def fam(f):
    if f.startswith('FD'):
        return 'FD'
    if f.startswith('CR_'):
        return 'CR'
    if f in ('REP', 'Dr', 'SDr'):
        return 'RE'
    if f in ('NDSI_best', 'RSI_best', 'WRI'):
        return 'BS'
    return 'VI48'


# ---------------------------------------------------------------- extra helpers
def cell_text(tbl, r, c, text, bold=None, size=None):
    tf = tbl.cell(r, c).text_frame
    for extra in tf.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    p = tf.paragraphs[0]
    if not p.runs:
        p.add_run()
    set_runs(p, text)
    if bold is not None:
        p.runs[0].font.bold = bold
    if size is not None:
        p.runs[0].font.size = Pt(size)


def set_fill(tc, hexcol):
    tcPr = tc.get_or_add_tcPr()
    old = tcPr.find(qn('a:solidFill'))
    new = etree.Element(qn('a:solidFill'))
    etree.SubElement(new, qn('a:srgbClr')).set('val', hexcol)
    if old is not None:
        old.addprevious(new)
        tcPr.remove(old)
    else:
        nf = tcPr.find(qn('a:noFill'))
        if nf is not None:
            nf.addprevious(new)
            tcPr.remove(nf)
        else:
            tcPr.append(new)


def set_font_color(cell, hexcol):
    for p in cell.text_frame.paragraphs:
        for r in p.runs:
            r.font.color.rgb = RGBColor.from_string(hexcol)


def recolor(chart, names, color=ORANGE):
    ser = chart.plots[0].series[0]
    for d in ser._element.findall(qn('c:dPt')):
        ser._element.remove(d)
    for i, c in enumerate(chart.plots[0].categories):
        if c in names:
            pt = ser.points[i]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = RGBColor.from_string(color)


def free_axes(chart):
    for sc in chart._chartSpace.xpath('.//c:valAx/c:scaling'):
        for t in ('c:max', 'c:min'):
            e = sc.find(qn(t))
            if e is not None:
                sc.remove(e)
    for t in chart._chartSpace.xpath('.//c:valAx/c:majorUnit'):
        t.getparent().remove(t)


def val_axis_title(chart, text):
    ts = chart._chartSpace.xpath('c:chart/c:plotArea/c:valAx/c:title//a:t')
    if ts:
        ts[0].text = text
        for t in ts[1:]:
            t.getparent().getparent().remove(t.getparent())


def xy_titles(chart, xt, yt):
    axes = chart._chartSpace.xpath('c:chart/c:plotArea/c:valAx')
    for ax, txt in zip(axes, (xt, yt)):
        ts = ax.xpath('c:title//a:t')
        if ts:
            ts[0].text = txt
            for t in ts[1:]:
                t.getparent().getparent().remove(t.getparent())


def bold_items(cell, names):
    p = cell.text_frame.paragraphs[0]
    items = p.text.split(', ')
    r0 = copy.deepcopy(p.runs[0]._r)
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    end = p._p.find(qn('a:endParaRPr'))
    for k, it in enumerate(items):
        for txt, b in ((it, it in names), (', ' if k < len(items) - 1 else '', False)):
            if not txt:
                continue
            r = copy.deepcopy(r0)
            r.find(qn('a:t')).text = txt
            rpr = r.find(qn('a:rPr'))
            if b:
                rpr.set('b', '1')
            elif 'b' in rpr.attrib:
                del rpr.attrib['b']
            (end.addprevious(r) if end is not None else p._p.append(r))


def para_runs(p, label, text):
    """paragraph with a bold label run and a text run (both runs must exist)."""
    set_runs(p, label, text)


def add_para_like(p, label, text):
    new = copy.deepcopy(p._p)
    p._p.addnext(new)
    q = _Paragraph(new, p._parent)
    set_runs(q, label, text)
    return q


def cite_after(p, text, like):
    q = insert_after(p, '\xa0' * 5 + text, like=like)
    return q


def size_all(sh, pt, start=0):
    for p in sh.text_frame.paragraphs[start:]:
        for r in p.runs:
            r.font.size = Pt(pt)


def shade_cm(tbl, cm):
    for i in range(len(cm)):
        rs = cm[i].sum()
        for j in range(len(cm)):
            f = cm[i][j] / rs if rs else 0
            cell_text(tbl, i + 1, j + 1, str(int(cm[i][j])))
            set_fill(tbl.cell(i + 1, j + 1)._tc, lerp('FFFFFF', '2C5F8A', f * 1.4))
            set_font_color(tbl.cell(i + 1, j + 1), 'FFFFFF' if f > 0.45 else '1A1A1A')


def errbars(ser_el, plus, minus):
    eb = etree.Element(qn('c:errBars'))
    etree.SubElement(eb, qn('c:errBarType')).set('val', 'both')
    etree.SubElement(eb, qn('c:errValType')).set('val', 'cust')
    etree.SubElement(eb, qn('c:noEndCap')).set('val', '0')
    for tag, vals in (('c:plus', plus), ('c:minus', minus)):
        w = etree.SubElement(eb, qn(tag))
        nl = etree.SubElement(w, qn('c:numLit'))
        etree.SubElement(nl, qn('c:formatCode')).text = 'General'
        etree.SubElement(nl, qn('c:ptCount')).set('val', str(len(vals)))
        for i, v in enumerate(vals):
            pt = etree.SubElement(nl, qn('c:pt'))
            pt.set('idx', str(i))
            etree.SubElement(pt, qn('c:v')).text = f'{max(v, 0):.6f}'
    sp = etree.SubElement(eb, qn('c:spPr'))
    ln = etree.SubElement(sp, qn('a:ln'))
    ln.set('w', '12700')
    sf = etree.SubElement(ln, qn('a:solidFill'))
    etree.SubElement(sf, qn('a:srgbClr')).set('val', '333333')
    ser_el.find(qn('c:cat')).addprevious(eb)


def label_fmt(chart, fmt='0', size=None, pos=None, color=None, bold=None):
    for dl in chart._chartSpace.xpath('.//c:ser/c:dLbls | .//c:plotArea/*/c:dLbls'):
        nf = dl.find(qn('c:numFmt'))
        if nf is None:
            nf = etree.Element(qn('c:numFmt'))
            first = [c for c in dl if c.tag != qn('c:dLbl')]
            (first[0].addprevious(nf) if first else dl.append(nf))
        nf.set('formatCode', fmt)
        nf.set('sourceLinked', '0')


def axes_at_min(chart):
    for ax in chart._chartSpace.xpath('c:chart/c:plotArea/c:valAx'):
        for t in ('c:crosses', 'c:crossesAt'):
            e = ax.find(qn(t))
            if e is not None:
                new = etree.Element(qn('c:crosses'))
                new.set('val', 'min')
                e.addprevious(new)
                ax.remove(e)


def axis_range(chart, lo, hi, which=None):
    axes = chart._chartSpace.xpath('c:chart/c:plotArea/c:valAx')
    for k, ax in enumerate(axes):
        if which is not None and k not in which:
            continue
        sc = ax.find(qn('c:scaling'))
        for t in ('c:max', 'c:min'):
            e = sc.find(qn(t))
            if e is not None:
                sc.remove(e)
        mx = etree.SubElement(sc, qn('c:max'))
        mx.set('val', str(hi))
        mn = etree.SubElement(sc, qn('c:min'))
        mn.set('val', str(lo))


def no_labels(ser_el):
    for d in ser_el.findall(qn('c:dLbls')):
        ser_el.remove(d)
    dl = etree.Element(qn('c:dLbls'))
    etree.SubElement(dl, qn('c:delete')).set('val', '1')
    ser_el.find(qn('c:cat')).addprevious(dl)


def rebuild_table(slide, sid, x, y, widths, rows, sz, hsz, name, aligns=None):
    remove_shape(slide, shp(slide, sid))
    return add_table(slide, x, y, widths, rows, sz=sz, hsz=hsz, name=name, aligns=aligns)


f3 = lambda v: f'{v:.3f}'
f2 = lambda v: f'{v:.2f}'
ra, rb = TA.loc[ca], TB.loc[cb]
bA, bB = base(TA), base(TB)
tA, tB = top(TA), top(TB)
nA, wA = res.class_w('A', 'train')
nB, wB = res.class_w('B', 'train')
JMA = {k: v['JM'] for k, v in res.JMA.items()}
JM = res.JM
nbr = [JM[i, i + 1] for i in range(1, 5)]
S_ = res.SEP
SD = res.SEPD
ms, mc = S_['ms'], S_['mc']
wd = np.diag(SD['sam']).mean()
bd = SD['sam'][~np.eye(4, dtype=bool)].mean()
wg = np.diag(ms).mean()
bg = ms[~np.eye(6, dtype=bool)].mean()
shared = sorted(set(c for c in DSF['A'] if c.startswith('FD')) & set(c for c in DSF['B'] if c.startswith('FD')), key=lambda s: int(s[2:]))
nremA, nremB = len(res.V['A']['rounds']) - 1, len(res.V['B']['rounds']) - 1
ML = {(t, m): res.mlres(t, m) for t in 'AB' for m in res.ML}
NNR = {(t, m): res.nnres(t, m) for t in 'AB' for m in res.NN}
STAB = {t: res.stab(t) for t in 'AB'}
yA_te, pA = E['A']['y'], E['A']['R'][ca]['pred']
g_te = TEST.grade.values
g1 = g_te == 1
det1 = int((pA[g1] == 1).sum())
missed_all = int(((yA_te == 1) & (pA == 0)).sum())
DATES = ['2026-02-11', '2026-02-24', '2026-03-03', '2026-03-13']
DLAB = {'2026-02-11': '11 Feb', '2026-02-24': '24 Feb', '2026-03-03': '3 Mar', '2026-03-13': '13 Mar'}

# ================================================================= slide edits (numbering of the 50-slide deck)
# --- 1 title
set_runs(para(shp(S(1), 3), 0), 'White rust of Indian mustard – re-analysis: top-10% ReliefF indices, spectral separability and class-balanced leaf models (Tasks A and B)')

# --- 2 at a glance
s = S(2)
t = shp(s, 11).table
for c, h in enumerate(['Task', 'Chosen model (inner score)', 'Main test metric (95% CI)', 'Other test metrics']):
    cell_text(t, 0, c, h)
cell_text(t, 1, 1, ca)
cell_text(t, 1, 2, f'macro-F1 {f3(ra.macro_F1)} ({f3(ra.CI_low)}–{f3(ra.CI_high)})')
cell_text(t, 1, 3, f'BA {f3(ra.BA)}; MCC {f3(ra.MCC)}; sensitivity {f3(ra.sensitivity)}; specificity {f3(ra.specificity)}; AUC {f3(ra.AUC)}')
cell_text(t, 2, 1, cb)
cell_text(t, 2, 2, f'macro-F1 {f3(rb.macro_F1)} ({f3(rb.CI_low)}–{f3(rb.CI_high)})')
cell_text(t, 2, 3, f'BA {f3(rb.BA)}; MCC {f3(rb.MCC)}; within one grade {f3(rb.within1)}; QWK {f3(rb.QWK)}')
tb = shp(s, 26)
p0, p1 = para(tb, 0), para(tb, 1)
para_runs(p0, 'Grades: ', 'six ordered classes; within-one-grade accuracy and quadratic weighted kappa credit near misses. Regression only ranks bands inside feature selection.')
para_runs(p1, 'Class imbalance: ', 'class weights (SVM, RF), oversampling of the training part (k-NN, PLS-DA), class-weighted loss (networks); class-balanced test metrics (slide 43).')
q = add_para_like(p1, 'Model choice: ', f'fixed before the test by the highest inner score; highest test macro-F1, for information only: {tA} {f3(TA.loc[tA, "macro_F1"])} (A), {nm(tB)} {f3(TB.loc[tB, "macro_F1"])} (B).')
add_para_like(q, 'Normalisation: ', 'z-score only inside scale-sensitive steps and models, with training-leaf constants (slide 5).')
size_all(tb, 12)
place(tb, 0.50, 4.25, 12.30, 1.85)
conclusion(s, 13, f'A single leaf spectrum detects white rust well (macro-F1 {f2(ra.macro_F1)}, BA {f2(ra.BA)}), but neighbouring grades overlap: exact grading reaches {rb.OA * 100:.0f}%, within one grade {rb.within1 * 100:.0f}%.')

# --- 4 order of the steps
s = S(4)
set_runs(para(shp(s, 16), 1), 'leaf VI (top 10%: 3 per task)')
set_runs(para(shp(s, 24), 1), 'JM; PCA, t-SNE, UMAP, cosine, SAM')
set_runs(para(shp(s, 26), 1), 'ML + networks, class-balanced')

# --- 5 normalisation
s = S(5)
gf = shp(s, 26)
t = gf.table
assert t.cell(9, 0).text == 'L5.7' and t.cell(10, 1).text.startswith('SVM')
cell_text(t, 9, 1, 'PCA (correlation matrix); t-SNE, UMAP on the first 30 PC scores')
new_tr = copy.deepcopy(t._tbl.tr_lst[9])
t._tbl.tr_lst[9].addnext(new_tr)
for c, v in enumerate(['L5.7', 'Cosine similarity, SAM', 'none (must not)', 'both compare only the shape (angle) of two spectra; a z-score would change the angle', '—']):
    cell_text(t, 10, c, v)
for c, v in enumerate(['L6', 'SVM; k-NN (with oversampling)', 'z-score (StandardScaler)', 'kernel and distance need equal scales; scaler fitted on the real leaves before oversampled copies are drawn', 'training part of each fold; all 1571 for the final fit']):
    cell_text(t, 11, c, v)
for c, v in enumerate(['L6', 'PLS-DA (with oversampling)', 'z-score (StandardScaler); PLS scaling off', 'PLS weights follow variance; scaler fitted before oversampling', 'training part of each fold; all 1571 for the final fit']):
    cell_text(t, 12, c, v)
cell_text(t, 14, 1, 'Networks (class-weighted loss)')
stripe = [copy.deepcopy(t._tbl.tr_lst[k].tc_lst[1].tcPr.find(qn('a:solidFill'))) for k in (1, 2)]
for i, tr in enumerate(t._tbl.tr_lst[1:], 1):
    for tc in tr.tc_lst:
        f = tc.tcPr.find(qn('a:solidFill'))
        if f is not None and stripe[(i - 1) % 2] is not None:
            f.addprevious(copy.deepcopy(stripe[(i - 1) % 2]))
            tc.tcPr.remove(f)
for tr in t._tbl.tr_lst:
    for tc in tr.tc_lst:
        for r in tc.iter(qn('a:rPr')):
            r.set('sz', '1000')
        for r in tc.iter(qn('a:endParaRPr')):
            r.set('sz', '1000')
gf.height = Inches(4.9)

# --- 31 L5.4 method
s = S(31)
tx = shp(s, 3)
edit(tx, 4, 'ReliefF, k = 10 (features min–max scaled inside the algorithm); top 10% of each ranking = leaf vegetation-index set (VI): 10% of 29–31 features = 3 per task', 'ReliefF')
edit(tx, 5, '(Kira and Rendell, 1992; Robnik-Šikonja and Kononenko, 2003; Lv et al., 2023)')
conclusion(s, 6, 'Leaf VI: three features per task (top 10% of the ReliefF ranking) → L5.5.')
recolor(shp(s, 26).chart, VI['A'])

# --- 32 ReliefF weights
s = S(32)
for sid, tk, n in ((3, 'A', 29), (4, 'B', 31)):
    ch = shp(s, sid).chart
    recolor(ch, VI[tk])
    chart_title(ch, f'ReliefF weights, task {tk}: all {n} features kept by the filter (orange = VI, top 10%)')
gf = shp(s, 26)
assert gf.table.cell(3, 1).text == 'WRI' and gf.table.cell(3, 3).text == 'CR_lam_1800_2100'
del_row(gf.table, 5)
del_row(gf.table, 4)
gf.height = Inches(1.15)
place(shp(s, 27), 9.25, 2.45, 3.65, 3.60)
para_runs(para(shp(s, 27), 0), 'Read: ', 'bars = ReliefF weight of every feature kept by the |r| > 0.9 filter; orange = top 10% (three features, the VI). Table: relevance used by the filter – JM healthy vs diseased (A, 0–2) and |r| with the grade (B).')
crA, crB = sum(fam(f) == 'CR' for f in VI['A']), sum(fam(f) == 'CR' for f in VI['B'])
conclusion(s, 8, f'CR wavelengths rank high in ReliefF: they fill {crA} (A) and {crB} (B) of the three VI places, and the 1940-nm water-band wavelength (CR_lam_1800_2100) is in both VIs.')

# --- 33 selection summary
s = S(33)
set_title(s, 'Feature selection of the indices: 75 features → three-feature VI → DSF')
set_runs(para(shp(s, 33), 0), '3 / 3')
set_runs(para(shp(s, 33), 1), 'ReliefF top 10% = VI')
set_runs(para(shp(s, 33), 2), 'ReliefF, k = 10; 10% of 29–31')
set_runs(para(shp(s, 36), 0), f'{len(DSF["A"])} / {len(DSF["B"])}')
t = shp(s, 38).table


def cnt(feats, f, label=True):
    xs = [x for x in feats if fam(x) == f]
    if not xs:
        return '0'
    return f'{len(xs)} ({", ".join(xs)})' if label and f in ('RE', 'BS', 'VI48') else str(len(xs))


for r, f in ((1, 'VI48'), (2, 'RE'), (3, 'CR'), (4, 'BS')):
    cell_text(t, r, 4, cnt(VI['A'], f))
    cell_text(t, r, 5, cnt(VI['B'], f))
    cell_text(t, r, 6, cnt(DSF['A'], f))
    cell_text(t, r, 7, cnt(DSF['B'], f))
nfd = {k: sum(fam(f) == 'FD' for f in DSF[k]) for k in 'AB'}
cell_text(t, 5, 4, '3', bold=True)
cell_text(t, 5, 5, '3', bold=True)
cell_text(t, 5, 6, f'{len(DSF["A"]) - nfd["A"]} + {nfd["A"]} FD', bold=True)
cell_text(t, 5, 7, f'{len(DSF["B"]) - nfd["B"]} + {nfd["B"]} FD', bold=True)
conclusion(s, 40, f'Of the 48 published indices, 13 (A) and 16 (B) pass the redundancy filter but none reaches the top-10% VI; the final DSF holds {nfd["A"]} (A) or {nfd["B"]} (B) first-derivative bands plus two VI features each ({", ".join(x for x in DSF["A"] if fam(x) != "FD")}; {", ".join(x for x in DSF["B"] if fam(x) != "FD")}).')

# --- 34 redundancy filter: bold = kept feature in the VI
s = S(34)
ta, tb_ = shp(s, 27).table, shp(s, 29).table
assert ta.cell(5, 1).text == 'HI' and tb_.cell(2, 1).text == 'RVSI'
for cell in (ta.cell(5, 1), tb_.cell(2, 1)):
    for p in cell.text_frame.paragraphs:
        for r in p.runs:
            r.font.bold = False
assert ta.cell(13, 1).text.startswith('Kept, no near copy') and tb_.cell(16, 1).text.startswith('Kept, no near copy')
bold_items(ta.cell(13, 2), VI['A'])
bold_items(tb_.cell(16, 2), VI['B'])
conclusion(s, 31, 'The NDVI/SR/PSSR family collapses into one feature (WI/NDVI in A, PSSRb in B) and seven water/SWIR indices into NWI-2. Bold = kept feature that entered the VI (top 10%) of that task.')

# --- 35 VIF method
s = S(35)
tx = shp(s, 3)
edit(tx, 1, 'Pool the 38 optimal wavelengths and the 3 VI features of each task (41 features)', 'Pool')
edit(tx, 2, f'On z-scored features (training-leaf mean and SD), remove the feature with the largest variance inflation factor, recompute, repeat until all VIF < 10 (A: {nremA} removed, B: {nremB} removed)', 'On z-scored')
set_runs(para(shp(s, 5), 0), f'41 → {len(DSF["A"])}')
set_runs(para(shp(s, 7), 0), f'41 → {len(DSF["B"])}')
set_runs(para(shp(s, 9), 0), str(len(shared)))

# --- 36 DSF table and VIF chart
s = S(36)
t = shp(s, 33).table
for r, k in ((1, 'A'), (2, 'B')):
    cell_text(t, r, 1, str(len(DSF[k])))
    cell_text(t, r, 2, ', '.join(DSF[k]))
vb = sorted(res.V['B']['vif'].items(), key=lambda z: z[1])
cd = CategoryChartData()
cd.categories = [k for k, _ in vb]
cd.add_series('VIF', [round(float(v), 3) for _, v in vb])
ch = shp(s, 4).chart
ch.replace_data(cd)
chart_title(ch, f'VIF of the {len(DSF["B"])} features of the task-B DSF (all < 10)')
va = sorted(res.V['A']['vif'].items(), key=lambda z: z[1])
cd = CategoryChartData()
cd.categories = [k for k, _ in va]
cd.add_series('VIF', [round(float(v), 3) for _, v in va])
gfa = clone_chart(s, ch._chartSpace, XL_CHART_TYPE.BAR_CLUSTERED, 0.40, 2.45, 7.40, 3.65, cd)
chart_title(gfa.chart, f'VIF of the {len(DSF["A"])} features of the task-A DSF (all < 10)')
for c_ in (gfa.chart, ch):
    axis_range(c_, 0, 10)
    cat = c_._chartSpace.find('.//' + qn('c:catAx'))
    for e in cat.findall(qn('c:tickLblSkip')):
        cat.remove(e)
    sk = etree.Element(qn('c:tickLblSkip'))
    sk.set('val', '1')
    cat.find(qn('c:lblOffset')).addnext(sk)
    font_sz(c_._chartSpace, './/c:catAx/c:txPr//a:defRPr', 800)
onlyA = [x for x in DSF['A'] if x not in DSF['B']]
onlyB = [x for x in DSF['B'] if x not in DSF['A']]
conclusion(s, 6, f'{len(shared)} first-derivative bands are shared by both tasks (green–red 535–665 nm, red-edge shoulder 755 nm, NIR 1055–1075 nm, SWIR 1190–1820 nm) and CR_lam_1800_2100 is in both sets; DSF-A adds {" and ".join(onlyA)}, DSF-B adds {" and ".join(onlyB)}. Largest VIF {max(res.V["A"]["vif"].values()):.2f} (A) and {max(res.V["B"]["vif"].values()):.2f} (B).')

# --- 37 L5.6-L5.7 method
s = S(37)
set_title(s, 'Steps L5.6–L5.7 – JM distance and spectral separability')
tx = shp(s, 3)
edit(tx, 4, 'L5.7: PCA of the z-scored 5-nm reflectance of all 2255 leaves; t-SNE (perplexity 30) and UMAP (15 neighbours, minimum distance 0.1) on the first 30 PC scores; cosine-similarity and spectral-angle (SAM) matrices of all leaf pairs on the unscaled reflectance', 'L5.7')
p5 = para(tx, 5)
set_runs(p5, '(Selvaprakash et al., 2026; Jolliffe and Cadima, 2016; van der Maaten and Hinton, 2008; McInnes et al., 2018; Kruse et al., 1993)')
p5._p.get_or_add_pPr().set('marL', '203200')
edit(tx, 6, 'Shows: the main directions of variation, whether the leaves group by grade or by date, and how alike the spectral shapes are; unsupervised, not used for selection', 'Shows')
for k in (1, 3, 4, 6):
    for r in para(tx, k).runs:
        r.font.size = Pt(14)
set_runs(para(shp(s, 7), 0), '2255 × 2255')
set_runs(para(shp(s, 7), 1), 'leaf pairs in the cosine and SAM matrices (401 bands)')
conclusion(s, 9, 'JM distances and the PCA, t-SNE, UMAP, cosine and SAM results → interpretation of L6–L7.')

# --- 38 JM results
s = S(38)
set_runs(para(shp(s, 3), 0), f'Task B: JM matrix of the grades ({len(DSF["B"])} DSF-B features)')
t = shp(s, 35).table
for i in range(6):
    for j in range(6):
        v = JM[i, j]
        cell_text(t, i + 1, j + 1, f'{v:.2f}')
        set_fill(t.cell(i + 1, j + 1)._tc, lerp('FFFFFF', 'C0392B', v / 2))
        set_font_color(t.cell(i + 1, j + 1), 'FFFFFF' if v > 1.15 else '1A1A1A')
cd = CategoryChartData()
pairs = [(i, j) for i in range(6) for j in range(i + 1, 6)]
cd.categories = [f'{GRADES[i]} vs {GRADES[j]}' for i, j in pairs]
cd.add_series('JM', [round(float(JM[i, j]), 3) for i, j in pairs])
shp(s, 5).chart.replace_data(cd)
set_runs(para(shp(s, 36), 0), f'Task A: JM on the {len(DSF["A"])} DSF-A features (healthy vs diseased)')
t = shp(s, 37).table
for c, k in enumerate(['healthy vs diseased', '0 vs 1', '0 vs 3', '0 vs 5', '0 vs 7', '0 vs 9'], 1):
    cell_text(t, 1, c, f'{JMA[k]:.2f}')
conclusion(s, 7, f'Task A: healthy and diseased leaves are well separated on the DSF-A features (JM {JMA["healthy vs diseased"]:.2f}; {JMA["0 vs 1"]:.2f} against grade 1). Task B: only grade 0 vs 9 is nearly separable ({JM[0, 5]:.2f}); neighbouring diseased grades overlap ({min(nbr):.2f}–{max(nbr):.2f}).')

# --- 39 PCA
set_title(S(39), 'L5.7 results: PCA – variance, loadings and scores')

# --- new: t-SNE and UMAP
sP = new_slide(S(45), 'L5.7 results: t-SNE and UMAP projections of all 2255 leaves')
pca_part = shp(S(39), 5).chart_part
gcol = []
for ser_el in pca_part._element.xpath('.//c:ser'):
    c = ser_el.xpath('c:marker/c:spPr/a:solidFill/a:srgbClr/@val')
    if c and ser_el.xpath('c:tx//c:v/text()')[0].startswith('Grade') and 'ellipse' not in ser_el.xpath('c:tx//c:v/text()')[0]:
        gcol.append(c[0])
assert len(gcol) == 6, gcol
DCOL = ['2C7BB6', '74C476', 'FDAE61', 'D7191C']        # same date colours as the report figure
gr = LEAF.grade.values
dt = LEAF.date.values
for k, (emb, lab, by, x, y) in enumerate([(S_['ts'], 't-SNE', 'grade', 0.40, 1.00), (S_['um'], 'UMAP', 'grade', 6.75, 1.00),
                                          (S_['ts'], 't-SNE', 'date', 0.40, 3.60), (S_['um'], 'UMAP', 'date', 6.75, 3.60)]):
    cd = XyChartData()
    groups = [(f'Grade {g}', gr == g, gcol[i]) for i, g in enumerate(GRADES)] if by == 'grade' else \
             [(DLAB[d], dt == d, DCOL[i]) for i, d in enumerate(DATES)]
    NCH = 8                                   # each group drawn in 8 random chunks, interleaved (like a shuffled scatter)
    rng = np.random.default_rng(7)
    chunks = {}
    for gi, (name, m, _) in enumerate(groups):
        idx = rng.permutation(np.flatnonzero(m))
        chunks[gi] = np.array_split(idx, NCH)
    ser_cols = []
    for r_ in range(NCH):
        for gi, (name, m, col) in enumerate(groups):
            se = cd.add_series(name if r_ == 0 else f'{name} ({r_ + 1})')
            ser_cols.append(col)
            for a, b in emb[chunks[gi][r_]]:
                se.add_data_point(round(float(a), 3), round(float(b), 3))
    gfp = clone_chart(sP, pca_part._element, XL_CHART_TYPE.XY_SCATTER, x, y, 6.15, 2.50, cd)
    ch = gfp.chart
    chart_title(ch, f'{lab} of the leaf spectra, coloured by {by}')
    xy_titles(ch, f'{lab} 1', f'{lab} 2')
    free_axes(ch)
    for ser, col in zip(ch.plots[0].series, ser_cols):
        ser.marker.style = XL_MARKER_STYLE.CIRCLE
        ser.marker.size = 3
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = RGBColor.from_string(col)
        ser.marker.format.line.fill.background()
        ser.format.line.fill.background()
        a = etree.SubElement(ser._element.xpath('c:marker/c:spPr/a:solidFill/a:srgbClr')[0], qn('a:alpha'))
        a.set('val', '65000')
    axes_at_min(ch)
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.RIGHT
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(8)
    leg = ch._chartSpace.find('.//' + qn('c:legend'))
    pos_el = leg.find(qn('c:legendPos'))
    for i_ in range(len(groups), len(ser_cols)):
        le = etree.Element(qn('c:legendEntry'))
        etree.SubElement(le, qn('c:idx')).set('val', str(i_))
        etree.SubElement(le, qn('c:delete')).set('val', '1')
        pos_el.addnext(le)
add_conclusion(sP, S(45), 6, 7, 'Both projections group the leaves first by date (13 Mar forms its own cluster); within a date the grades overlap and shift gradually – the grade is not the main source of spectral variation.')

# --- new: cosine similarity and SAM
sQ = new_slide(S(45), 'L5.7 results: cosine similarity and spectral angle (SAM)')
src_png = os.path.join(RERUN, 'fig', 'sep_cos_sam.png')
small = os.path.join(os.path.dirname(os.path.abspath(OUT)), '_sep_cos_sam_small.png')
im = Image.open(src_png).convert('RGB')
im.resize((1800, round(1800 * im.size[1] / im.size[0])), Image.LANCZOS).save(small, optimize=True)
pic = sQ.shapes.add_picture(small, Inches(0.40), Inches(1.00), width=Inches(7.55))
pic.name = 'leaf x leaf cosine and SAM matrices'
pic._element.find('.//' + qn('p:cNvPr')).set('descr', 'Cosine similarity and spectral angle (SAM) of every pair of the 2255 leaves, sorted by grade and date')
os.remove(small)
add_textbox(sQ, 0.40, 4.45, 7.55, 1.65, [
    [('Within vs between: ', True), (f'mean SAM within a date {wd:.3f} rad, between dates {bd:.3f}; within a grade {wg:.3f}, between grades {bg:.3f}.', False)],
    [('Grades: ', True), (f'grade 0 vs 9 {ms[0, 5]:.3f} rad (grade 0 vs 0 {ms[0, 0]:.3f}); mean cosine similarity ≥ {mc.min():.3f} for every grade pair.', False)],
    [('Selvaprakash et al. (2026): ', True), ('rice blast – cosine > 0.95 within two tight clusters, SAM < 0.06 rad within clusters. Here the clusters follow the date, not the grade.', False)],
], size=12)
lab1 = add_textbox(sQ, 8.20, 1.00, 4.70, 0.30, [[('Mean SAM between the leaves of two grades (rad)', True)]], size=11)
rows = [[''] + [f'G{g}' for g in GRADES]] + [[[(f'G{GRADES[i]}', True)]] + [f'{ms[i, j]:.3f}' for j in range(6)] for i in range(6)]
gfq = add_table(sQ, 8.20, 1.32, [0.55] + [0.69] * 6, rows, sz=1000, hsz=1000, name='SAM by grade', aligns=['ctr'] * 7)
lo, hi = ms.min(), ms.max()
tq = sQ.shapes[-1].table
for i in range(6):
    for j in range(6):
        f = (ms[i, j] - lo) / (hi - lo)
        set_fill(tq.cell(i + 1, j + 1)._tc, lerp('FFFFFF', 'C0392B', f))
        set_font_color(tq.cell(i + 1, j + 1), 'FFFFFF' if f > 0.6 else '1A1A1A')
add_textbox(sQ, 8.20, 3.55, 4.70, 0.30, [[('Mean SAM between the leaves of two dates (rad)', True)]], size=11)
sm = SD['sam']
rows = [[''] + [DLAB[d] for d in DATES]] + [[[(DLAB[DATES[i]], True)]] + [f'{sm[i, j]:.3f}' for j in range(4)] for i in range(4)]
add_table(sQ, 8.20, 3.87, [0.90] + [0.95] * 4, rows, sz=1000, hsz=1000, name='SAM by date', aligns=['ctr'] * 5)
tq = sQ.shapes[-1].table
lo, hi = sm.min(), sm.max()
for i in range(4):
    for j in range(4):
        f = (sm[i, j] - lo) / (hi - lo)
        set_fill(tq.cell(i + 1, j + 1)._tc, lerp('FFFFFF', 'C0392B', f))
        set_font_color(tq.cell(i + 1, j + 1), 'FFFFFF' if f > 0.6 else '1A1A1A')
add_conclusion(sQ, S(45), 6, 7, f'Leaves of one date are more alike in shape ({wd:.3f} rad) than leaves of different dates ({bd:.3f}); grades differ less ({wg:.3f} within vs {bg:.3f} between) – the spectra are very similar and change only slightly with the grade.')

# --- 40 L6 method
s = S(40)
tx = shp(s, 3)
edit(tx, 1, f'Input: the leaf DSF of each task ({len(DSF["A"])} features A, {len(DSF["B"])} B) – raw values of the selected first-derivative bands, CR parameters and RSI_best joined side by side, then z-scored column by column inside each scale-sensitive model', 'Input')
edit(tx, 2, 'Machine learning: SVM, random forest, k-NN, PLS-DA; feature subset by SFFS, then grid search, both scored by the macro-F1 of the pooled out-of-fold predictions of GroupKFold(3) by plot; class imbalance handled inside each model (slide 43)', 'Machine learning')
edit(tx, 3, '(Pudil et al., 1994; Tian et al., 2021; Forman and Scholz, 2010)')
edit(tx, 4, 'Networks: DNN-F1 on the feature vector; DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto on 4 × 4 pseudo-images (enlarged to 32 × 32 for the three image networks); z-scored with the 1045 fitting leaves; class-weighted loss; epoch with the highest validation macro-F1', 'Networks')
edit(tx, 6, 'Stability: SFFS of the best machine-learning model of each task repeated over random GroupKFold(3) divisions', 'Stability')
q = insert_after(para(tx, 7), 'Model choice: the highest inner score (pooled out-of-fold macro-F1 for ML, validation macro-F1 for networks), fixed before the test', like=para(tx, 6))
cite_after(q, '(Cawley and Talbot, 2010)', like=para(tx, 7))
for k in (1, 2, 4, 6, 8):
    for r in para(tx, k).runs:
        r.font.size = Pt(15)
conclusion(s, 5, 'Fitted machine-learning models and networks; the chosen model of each task (highest inner score) → predicted once on the test leaves (L7).')

# --- new: class imbalance
sI = new_slide(S(45), 'L6 – Class imbalance: class sizes and how each model handles them')
cd = CategoryChartData()
cd.categories = [f'Grade {g}' for g in GRADES]
cd.add_series('Training leaves', [int(v) for v in nB])
gfi = clone_chart(sI, shp(S(45), 3).chart_part._element, XL_CHART_TYPE.COLUMN_CLUSTERED, 0.40, 1.00, 5.30, 3.05, cd)
ch = gfi.chart
chart_title(ch, 'Training leaves per grade (1571 leaves, 33 plots)')
free_axes(ch)
val_axis_title(ch, 'Leaves')
ser = ch.plots[0].series[0]
for i in range(6):
    pt = ser.points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = RGBColor.from_string(gcol[i])
label_fmt(ch, '0')
add_table(sI, 0.40, 4.12, [1.55] + [0.62] * 6, [
    [''] + [f'G{g}' for g in GRADES],
    [[('Training leaves', True)]] + [str(int(v)) for v in nB],
    [[('Weight, Task B', True)]] + [f'{v:.3f}' for v in wB],
], sz=1000, hsz=1000, name='class weights', aligns=['ctr'] * 7)
add_textbox(sI, 0.40, 5.15, 5.30, 0.95, [
    [('Task A: ', True), (f'healthy {nA[0]} (w = {wA[0]:.3f}), diseased {nA[1]} (w = {wA[1]:.3f}). w = N/(K·n): N leaves, K classes, n leaves of the class; networks use the 1045 fitting leaves.', False)],
], size=11)
add_table(sI, 5.95, 1.00, [1.50, 3.45, 2.00], [
    ['Where', 'How the imbalance is handled', 'Reference'],
    [[('SVM, random forest', True)], 'balanced class weights w = N/(K·n)', 'Nguyen et al. (2023)'],
    [[('k-NN, PLS-DA', True)], 'random oversampling of the training part only, after the scaler is fitted on the real leaves; test leaves stay real', 'Batista et al. (2004); Cuenca-Romero et al. (2024)'],
    [[('Networks', True)], 'class-weighted cross-entropy', 'Ojo and Zahid (2023); Menon et al. (2013)'],
    [[('SFFS, grid search', True)], 'macro-F1 of the pooled out-of-fold predictions (not the mean of fold scores)', 'Forman and Scholz (2010)'],
    [[('Model choice', True)], 'highest inner score, fixed before the test', 'Cawley and Talbot (2010)'],
    [[('Test', True)], 'class-balanced metrics (macro-F1, BA, MCC, AMAE) and a majority-class baseline', 'Brodersen et al. (2010); Chicco and Jurman (2020); Baccianella et al. (2009)'],
], sz=1150, hsz=1150, name='imbalance handling')
add_conclusion(sI, S(45), 6, 7, f'Grade 9 has {nB[5]} training leaves against {nB[0]} healthy ones ({nB[0] / nB[5]:.1f}×); every model counters this inside its own training data, and the class-balanced metrics show whether the rare grades are found.')

# --- 41 SFFS table
s = S(41)
set_title(s, 'L6 results: SFFS features, out-of-fold macro-F1 and grid settings')


def gset(m, p):
    if m == 'SVM':
        return f'C {p["C"]}, γ {p["gamma"]}'
    if m == 'RF':
        return f'max_features {p["max_features"]}, min_samples_leaf {p["min_samples_leaf"]}'
    if m == 'k-NN':
        return f'k {p["n_neighbors"]}, {p["weights"]} weights'
    return f'{p["n_components"]} components'


SF = [['Task', 'Model', 'n (of DSF)', 'Features selected by SFFS', 'SFFS OOF', 'Best grid setting', 'OOF after grid']]
for tk in 'AB':
    for m in sorted(res.ML, key=lambda m: -ML[(tk, m)]['grid_cv']):
        o = ML[(tk, m)]
        SF.append([tk, nm(m), f'{len(o["sub"])} of {len(DSF[tk])}', ', '.join(o['sub']), f3(o['sffs_cv']), gset(m, o['grid_best']), f3(o['grid_cv'])])
rebuild_table(s, 26, 0.40, 1.05, [0.55, 0.85, 0.95, 5.85, 0.85, 2.55, 0.90], SF, 1050, 1050, 'SFFS table', aligns=['ctr', None, 'ctr', None, 'ctr', None, 'ctr'])
allsub = [set(ML[k]['sub']) for k in ML]
common = sorted(set.intersection(*allsub))
in7 = sorted(f for f in set.union(*allsub) if sum(f in x for x in allsub) == 7)
tb = shp(s, 27)
ps = tb.text_frame.paragraphs
para_runs(ps[0], 'Settings: ', 'C = SVM penalty for misclassified training leaves; γ = reach of the RBF kernel; max_features = features tried at each tree split; min_samples_leaf = smallest end node; k = neighbours that vote; weights = equal or by distance.')
lastp = ps[-1]
if len(lastp.runs) >= 2:
    para_runs(lastp, 'Shared features: ', f'{", ".join(common) or "none"} in all eight subsets' + (f'; {", ".join(in7)} in seven.' if in7 else '.'))
else:
    set_runs(lastp, f'Shared features: {", ".join(common) or "none"} in all eight subsets' + (f'; {", ".join(in7)} in seven.' if in7 else '.'))
add_para_like(lastp, 'OOF: ', 'macro-F1 of the pooled out-of-fold predictions of the three inner folds (1571 training leaves, GroupKFold by plot).') if len(lastp.runs) >= 2 else insert_after(lastp, 'OOF: macro-F1 of the pooled out-of-fold predictions of the three inner folds (1571 training leaves, GroupKFold by plot).')
place(tb, 0.40, 4.15, 12.50, 1.45)
bA_ml = max(res.ML, key=lambda m: ML[('A', m)]['grid_cv'])
bB_ml = max(res.ML, key=lambda m: ML[('B', m)]['grid_cv'])
conclusion(s, 5, f'Best inner score among the ML models: {nm(bA_ml)} for detection ({f3(ML[("A", bA_ml)]["grid_cv"])}) and {nm(bB_ml)} for the grades ({f3(ML[("B", bB_ml)]["grid_cv"])}); SFFS kept {min(len(o["sub"]) for o in ML.values())}–{max(len(o["sub"]) for o in ML.values())} of the {len(DSF["B"])}–{len(DSF["A"])} DSF features and PLS-DA lagged in both tasks.')

# --- 42 networks
s = S(42)
for sid, tk in ((3, 'A'), (4, 'B')):
    cd = XyChartData()
    for m in res.NN:
        o = NNR[(tk, m)]
        se = cd.add_series(m)
        if o:
            for ep, sc, _ in o['hist']:
                se.add_data_point(ep, round(float(sc), 4))
        else:
            se.add_data_point(1, 0)
    ch = shp(s, sid).chart
    ch.replace_data(cd)
    chart_title(ch, f'Network validation macro-F1 by epoch, Task {tk} (526 validation leaves)')
    free_axes(ch)
    xy_titles(ch, 'Epoch', 'Validation macro-F1')
for sid, tk in ((39, 'A'), (77, 'B')):
    t = shp(s, sid).table
    cell_text(t, 0, 4, 'Best validation macro-F1')
    for i, m in enumerate(res.NN, 1):
        o = NNR[(tk, m)]
        assert t.cell(i, 1).text == m
        cell_text(t, i, 2, str(o['epochs_run']) if o else '—')
        cell_text(t, i, 3, str(o['best_epoch']) if o else '—')
        cell_text(t, i, 4, f3(o['best_val']) if o else '—')
vals = {tk: [NNR[(tk, m)]['best_val'] for m in res.NN if NNR[(tk, m)]] for tk in 'AB'}
eps = [NNR[k]['best_epoch'] for k in NNR if NNR[k]]
conclusion(s, 9, f'Validation macro-F1 peaked at epochs {min(eps)}–{max(eps)}: {min(vals["A"]):.3f}–{max(vals["A"]):.3f} for detection and {min(vals["B"]):.3f}–{max(vals["B"]):.3f} for the six grades; each run stopped 60 epochs after its best epoch, whose weights were kept.')

# --- 43 SFFS stability
s = S(43)
hi = {}
for sid, tk in ((3, 'A'), (4, 'B')):
    st = STAB[tk]
    ch = shp(s, sid).chart
    if st is None:
        chart_title(ch, f'SFFS stability, Task {tk}: run not finished')
        continue
    fr = sorted(st['freq'].items(), key=lambda z: z[1])
    cd = CategoryChartData()
    cd.categories = [k for k, _ in fr]
    cd.add_series('frequency', [round(float(v), 3) for _, v in fr])
    ch.replace_data(cd)
    chart_title(ch, f'SFFS stability, Task {tk} ({nm(st["model"])}, {st["N"]} divisions{", 100 trees" if st["model"] == "RF" else ""}): selection frequency')
    hi[tk] = {k for k, v in st['freq'].items() if v >= 0.9}
if len(hi) == 2:
    both = sorted(hi['A'] & hi['B'])
    conclusion(s, 7, f'{", ".join(both)} were chosen in at least 90% of the repeated divisions in both tasks: these features do not depend on which plots fall into a fold.')

# --- 44 L7 method
s = S(44)
tx = shp(s, 3)
edit(tx, 2, 'Task A: macro-F1 (main), balanced accuracy (BA), MCC, overall accuracy, kappa, sensitivity, specificity, AUC; baseline = always "diseased"', 'Task A')
edit(tx, 3, '(Sokolova and Lapalme, 2009; Brodersen et al., 2010; Chicco and Jurman, 2020)')
edit(tx, 4, 'Task B: macro-F1 (main), BA, multi-class MCC, within-one-grade accuracy, quadratic weighted kappa, MAE and AMAE in grade steps, per-grade F1; baseline = always grade 0', 'Task B')
edit(tx, 5, '(Gorodkin, 2004; Cohen, 1968; Baccianella et al., 2009; Cross et al., 2024)')
edit(tx, 6, '95% confidence interval of the main metric by resampling whole test plots (2000 times); the chosen model (highest inner score) is reported first; results also by stratum and for grade-1 leaves', '95%')
edit(tx, 7, '(Efron and Tibshirani, 1993; Cawley and Talbot, 2010)')
for k in (1, 2, 4, 6):
    for r in para(tx, k).runs:
        r.font.size = Pt(15)
set_runs(para(shp(s, 5), 0), f3(ra.macro_F1))
set_runs(para(shp(s, 5), 1), f'Task A macro-F1 ({ca}; baseline {f3(bA.macro_F1)})')
set_runs(para(shp(s, 7), 0), f3(rb.within1))
set_runs(para(shp(s, 7), 1), f'Task B within one grade ({cb})')
set_runs(para(shp(s, 9), 0), f3(rb.QWK))
set_runs(para(shp(s, 9), 1), f'Task B quadratic weighted kappa ({cb})')

# --- 45 main metric: inner score and test macro-F1 with 95% CI
s = S(45)
tmpl = shp(s, 3).chart_part._element
for sid, tk, T, chosen, bl, x in ((3, 'A', TA, ca, bA, 0.40), (4, 'B', TB, cb, bB, 6.75)):
    ms_ = models(T)
    remove_shape(s, shp(s, sid))
    cd = CategoryChartData()
    cd.categories = [nm(m) + (' ★' if m == chosen else '') for m in ms_]
    cd.add_series('Inner score', [round(float(T.loc[m, 'inner']), 3) for m in ms_])
    cd.add_series('Test macro-F1 (95% CI)', [round(float(T.loc[m, 'macro_F1']), 3) for m in ms_])
    gfm = clone_chart(s, tmpl, XL_CHART_TYPE.COLUMN_CLUSTERED, x, 1.10, 6.15, 4.95, cd)
    ch = gfm.chart
    chart_title(ch, f'Task {tk}: inner score and test macro-F1 of every model (★ = chosen; baseline {f3(bl.macro_F1)})')
    free_axes(ch)
    s0, s1 = ch.plots[0].series
    s0.format.fill.solid()
    s0.format.fill.fore_color.rgb = RGBColor.from_string('C9CED6')
    for i, m in enumerate(ms_):
        pt = s1.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(MC[m])
    no_labels(s0._element)
    dl = s1._element.find(qn('c:dLbls'))
    if dl is not None:
        for t in ('c:dLblPos',):
            for e in dl.findall(qn(t)):
                dl.remove(e)
        pos = etree.Element(qn('c:dLblPos'))
        pos.set('val', 'inBase')
        sl_ = dl.find(qn('c:showLegendKey'))
        sl_.addprevious(pos)
        for d in dl.xpath('.//a:defRPr'):
            d.set('sz', '750')
            d.set('b', '1')
            for c in d.xpath('a:solidFill'):
                d.remove(c)
            f = etree.SubElement(d, qn('a:solidFill'))
            etree.SubElement(f, qn('a:srgbClr')).set('val', 'FFFFFF')
            d.insert(0, f)
    label_fmt(ch, '0.000')
    val_axis_title(ch, 'macro-F1')
    errbars(s1._element, [T.loc[m, 'CI_high'] - T.loc[m, 'macro_F1'] for m in ms_], [T.loc[m, 'macro_F1'] - T.loc[m, 'CI_low'] for m in ms_])
    ch.plots[0].gap_width = 60
    ch.plots[0].overlap = 0
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(9)
conclusion(s, 7, f'Chosen before the test: {ca} (A, {f3(ra.macro_F1)}) and {cb} (B, {f3(rb.macro_F1)}). Highest on the test: {tA} ({f3(TA.loc[tA, "macro_F1"])}) and {nm(tB)} ({f3(TB.loc[tB, "macro_F1"])}) – inside the confidence intervals; every model is far above the baseline.')

# --- 46 Task A
s = S(46)
mA = models(TA)
rows = [['model', 'OA', 'BA', 'macro-F1', 'MCC', 'kappa', 'sens.', 'spec.', 'AUC']]
for m in mA + [None]:
    r_ = TA.loc[m] if m else bA
    lab = (nm(m) + (' ★' if m == ca else '')) if m else 'Baseline'
    rows.append([[(lab, m == ca)]] + [f3(r_[k]) if r_[k] == r_[k] else '—' for k in ('OA', 'BA', 'macro_F1', 'MCC', 'kappa', 'sensitivity', 'specificity', 'AUC')])
rebuild_table(s, 43, 0.40, 1.10, [1.48] + [0.69] * 8, rows, 900, 950, 'Task A metrics', aligns=[None] + ['ctr'] * 8)
place(shp(s, 4), 0.60, 4.15)
place(shp(s, 85), 0.60, 4.50)
set_runs(para(shp(s, 4), 0), f'Confusion matrix ({ca}, chosen)')
shade_cm(shp(s, 85).table, np.asarray(E['A']['cm'][ca]))
fpr, tpr, *_ = E['A']['roc'][ca]
cd = XyChartData()
se = cd.add_series(f'{ca} (AUC {f3(ra.AUC)})')
for a, b in zip(fpr, tpr):
    se.add_data_point(round(float(a), 4), round(float(b), 4))
se = cd.add_series('Chance')
se.add_data_point(0, 0)
se.add_data_point(1, 1)
ch = shp(s, 6).chart
ch.replace_data(cd)
chart_title(ch, f'ROC curve of the chosen task-A model ({ca})')
axis_range(ch, 0, 1)
cmA = np.asarray(E['A']['cm'][ca])
conclusion(s, 8, f'{ca} detects diseased leaves of new plots with sensitivity {f3(ra.sensitivity)} and specificity {f3(ra.specificity)} (BA {f3(ra.BA)}, MCC {f3(ra.MCC)}, AUC {f3(ra.AUC)}); {tA} reached the highest test macro-F1 ({f3(TA.loc[tA, "macro_F1"])}) but was not the inner-score choice.')

# --- 47 Task B
s = S(47)
mB = models(TB)
rows = [['model', 'OA', 'BA', 'macro-F1', 'MCC', 'within-one', 'QWK', 'AMAE']]
for m in mB + [None]:
    r_ = TB.loc[m] if m else bB
    lab = (nm(m) + (' ★' if m == cb else '')) if m else 'Baseline'
    rows.append([[(lab, m == cb)]] + [f3(r_[k]) if k != 'AMAE' else f2(r_[k]) for k in ('OA', 'BA', 'macro_F1', 'MCC', 'within1', 'QWK', 'AMAE')])
rebuild_table(s, 44, 0.40, 1.10, [1.48] + [0.62] * 7, rows, 900, 950, 'Task B metrics', aligns=[None] + ['ctr'] * 7)
place(shp(s, 4), 0.50, 3.95)
place(shp(s, 87), 0.50, 4.28)
set_runs(para(shp(s, 4), 0), f'Confusion matrix ({cb}, chosen)')
shade_cm(shp(s, 87).table, np.asarray(E['B']['cm'][cb]))
pc = E['B']['per_class'][cb]
cd = CategoryChartData()
cd.categories = [f'Grade {g}' for g in GRADES]
for k, lab in (('precision', 'Precision'), ('recall', 'Recall'), ('F1', 'F1')):
    cd.add_series(lab, [round(float(v), 3) for v in pc[k].values])
ch = shp(s, 6).chart
ch.replace_data(cd)
chart_title(ch, f'Task B: precision, recall and F1 of each grade ({cb}, chosen)')
cmB = np.asarray(E['B']['cm'][cb])
conclusion(s, 8, f'The exact grade is right for {rb.OA * 100:.0f}% of leaves but within one grade for {rb.within1 * 100:.0f}% (QWK {f3(rb.QWK)}, AMAE {f2(rb.AMAE)} grade steps): most errors are between neighbouring grades, as Cross et al. (2024) reported.')

# --- 48 strata
s = S(48)
order = [('Leaf position', ['L3', 'L5', 'LL'], 'Leaf'), ('Stage', ['Vegetative', 'Flowering', 'Pod formation'], 'Stage'),
         ('Date', DATES, 'Date'), ('Variety', ['V1', 'V2', 'V3'], 'Variety')]
for sid, tk, key, lab, chosen in ((3, 'A', 'BA', 'Balanced accuracy', ca), (4, 'B', 'macro_F1', 'macro-F1', cb)):
    St = E[tk]['strata'].set_index(['stratum', 'level'])
    cd = CategoryChartData()
    cats, vals_ = [], []
    for st_, levels, short in order:
        for l in levels:
            cats.append(f'{short}: {DLAB.get(l, l)}')
            vals_.append(round(float(St.loc[(st_, l), key]), 3))
    cd.categories = cats
    cd.add_series('value', vals_)
    ch = shp(s, sid).chart
    ch.replace_data(cd)
    chart_title(ch, f'{lab} of the chosen model ({chosen}) within each stratum, Task {tk}')
    val_axis_title(ch, lab)
    if tk == 'A':
        axis_range(ch, 0, 1)
SA = E['A']['strata'].set_index(['stratum', 'level'])
SB = E['B']['strata'].set_index(['stratum', 'level'])
dA = {d: SA.loc[('Date', d), 'BA'] for d in DATES}
lowd = min(dA, key=dA.get)
conclusion(s, 7, f'Detection is stable across leaf positions and varieties (BA {min(SA.loc[(x, l), "BA"] for x, ls, _ in order if x in ("Leaf position", "Variety") for l in ls):.2f}–{max(SA.loc[(x, l), "BA"] for x, ls, _ in order if x in ("Leaf position", "Variety") for l in ls):.2f}) and weakest on {DLAB[lowd]} (BA {dA[lowd]:.2f}, sensitivity {SA.loc[("Date", lowd), "sensitivity"]:.2f}), when {int(((TEST.date == lowd) & (TEST.grade == 1)).sum())} of its {int(((TEST.date == lowd) & (TEST.grade > 0)).sum())} diseased test leaves were grade 1; grading stays at macro-F1 {SB.loc[[k for k in SB.index if k[0] != "Spray"], "macro_F1"].min():.2f}–{SB.loc[[k for k in SB.index if k[0] != "Spray"], "macro_F1"].max():.2f} in every stratum.')

# --- 49 low severity
s = S(49)
LS = E['A']['lowsev'].set_index('model')
mL = [m for m in res.ML + res.NN if m in LS.index]
cd = CategoryChartData()
cd.categories = [nm(m) + (' ★' if m == ca else '') for m in mL]
cd.add_series('value', [round(float(LS.loc[m, 'value']), 3) for m in mL])
ch = shp(s, 3).chart
ch.replace_data(cd)
chart_title(ch, 'Low-severity check: share of the 116 grade-1 test leaves detected as diseased (Task A; ★ = chosen)')
t = shp(s, 47).table
cell_text(t, 1, 1, f'{ca} (chosen)')
cell_text(t, 1, 4, f3(LS.loc[ca, 'value']))
hiL = [m for m in mL if LS.loc[m, 'value'] > LS.loc[ca, 'value'] + 0.02]
tb = shp(s, 48)
para_runs(para(tb, 0), 'Grade 1 ', '= 1–5% of the leaf area affected, the lightest visible infection.')
para_runs(para(tb, 1), f'{ca}: ', f'{det1} of the {int(g1.sum())} grade-1 test leaves detected; the {int(g1.sum()) - det1} missed are {100 * (int(g1.sum()) - det1) / missed_all:.0f}% of the {missed_all} diseased leaves it missed.')
para_runs(para(tb, 2), 'Trade-off: ', 'models with higher grade-1 recall had lower specificity (' + ', '.join(f'{nm(m)} {f3(TA.loc[m, "specificity"])}' for m in hiL if TA.loc[m, 'specificity'] < ra.specificity) + f'; {ca} {f3(ra.specificity)}).')
best1 = max(mL, key=lambda m: LS.loc[m, 'value'])
conclusion(s, 6, f'{LS.loc[ca, "value"] * 100:.0f}% of grade-1 test leaves were detected as diseased by {ca} (up to {LS.loc[best1, "value"] * 100:.0f}% by {nm(best1)}), against {ra.sensitivity * 100:.0f}% of all diseased leaves: light infection is the hardest to detect.')

# --- 50 main findings
s = S(50)
tx = shp(s, 3)
set_runs(para(tx, 2), f'Continuum removal: every absorption band becomes shallower; CR parameters fill {crA} (A) and {crB} (B) of the three VI places (top 10% of ReliefF).')
set_runs(para(tx, 4), f'Feature set: {len(shared)} first-derivative bands shared by both tasks + CR_lam_1800_2100; spectra group by date more than by grade (SAM {wd:.3f} within vs {bd:.3f} rad between dates).')
set_runs(para(tx, 5), f'Detection (A): {ca} macro-F1 {f3(ra.macro_F1)}, BA {f3(ra.BA)}, AUC {f3(ra.AUC)}. Six grades (B): {cb} {rb.OA * 100:.0f}% exact, {rb.within1 * 100:.0f}% within one grade (QWK {f3(rb.QWK)}); class imbalance handled in every model.')
conclusion(s, 5, f'A leaf-clip spectrum detects white rust reliably; exact grades remain difficult because neighbouring grades overlap spectrally (JM {min(nbr):.2f}–{max(nbr):.2f}) and the sampling date shapes the spectrum more than the grade.')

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
