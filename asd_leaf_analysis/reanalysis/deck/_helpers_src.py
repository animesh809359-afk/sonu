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


