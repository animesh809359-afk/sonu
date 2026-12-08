"""Sheet writer in the style of the 2025-26 steps workbook (step card, captioned tables, native charts)."""
import numpy as np
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.chart import BarChart, ScatterChart, LineChart, Reference, Series
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.marker import DataPoint, Marker
from openpyxl.chart.legend import Legend, LegendEntry
from openpyxl.chart.error_bar import ErrorBars
from openpyxl.chart.data_source import NumDataSource, NumRef
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule

NAVY = '1F3864'; LAB = 'DCE6F1'; BLUE = '2C5F8A'; GOLD = 'D4A106'; GREY = '9AA7B4'
PASSF = 'C6EFCE'; FAILF = 'FFC7CE'
GC = ['1A9641', '74C476', 'D4A106', 'F4845F', 'D7301F', '7F0000']          # grades 0, 1, 3, 5, 7, 9
DCOL = ['2C7BB6', '74C476', 'FDAE61', 'D7191C']                           # four sampling dates
MC = {'SVM': '1F77B4', 'RF': '2CA02C', 'k-NN': 'FF7F0E', 'PLS': '9467BD', 'PLS-DA': '9467BD', 'DNN-F1': '8C564B', 'DT-EDNet': 'D62728',
      'EfficientNet-B0': 'E377C2', 'ResNet18': '7F7F7F', 'ConvNeXt V2-Atto': '17BECF'}
thin = Side(style='thin', color='A6A6A6'); BRD = Border(left=thin, right=thin, top=thin, bottom=thin)
F_T = Font(name='Arial', size=14, bold=True, color=NAVY)
F_CAP = Font(name='Arial', size=11, bold=True, color=NAVY)
F_H = Font(name='Arial', size=10, bold=True, color='FFFFFF')
F_B = Font(name='Arial', size=10)
F_BB = Font(name='Arial', size=10, bold=True)
F_N = Font(name='Arial', size=9, italic=True, color='404040')
FILL_H = PatternFill('solid', fgColor=NAVY); FILL_L = PatternFill('solid', fgColor=LAB)
FILL_HL = PatternFill('solid', fgColor='FFF2CC')
A_WRAP = Alignment(wrap_text=True, vertical='top'); A_HC = Alignment(wrap_text=True, vertical='center', horizontal='center')
CARD_LABELS = ['Concept (what)', 'Why (justification)', 'Position in the analysis', 'Samples used', 'Input data (values used)', 'Settings',
               'Normalisation / scaling', 'Formulas', 'What the papers did', 'How it was done with my data', 'Result', 'Output → next step',
               'Output files and sheets', 'Notes / alternatives', 'Interview question', 'References']


def num(v):
    if isinstance(v, (np.floating,)): return float(v)
    if isinstance(v, (np.integer,)): return int(v)
    if isinstance(v, np.bool_): return bool(v)
    return v


class SW:
    """Writes one sheet top to bottom; self.r = next free row."""
    def __init__(s, ws, data_col=16):
        s.ws = ws; s.r = 1; s.dc = data_col
        ws.sheet_view.showGridLines = False
        ws.column_dimensions['A'].width = 24

    # ------------------------------------------------------------------ text
    def title(s, text, sub=None):
        c = s.ws.cell(1, 1, text); c.font = F_T
        if sub: s.ws.cell(2, 1, sub).font = F_N
        s.r = 4

    def card(s, title, rows):
        ws = s.ws; c = ws.cell(s.r, 1, title); c.font = Font(name='Arial', size=12, bold=True, color='FFFFFF'); c.fill = FILL_H
        ws.cell(s.r, 2).fill = FILL_H; ws.row_dimensions[s.r].height = 20; s.r += 1
        ws.column_dimensions['B'].width = max(ws.column_dimensions['B'].width or 0, 13)
        for lab, val in rows:
            a = ws.cell(s.r, 1, lab); a.font = F_BB; a.fill = FILL_L; a.alignment = A_WRAP; a.border = BRD
            b = ws.cell(s.r, 2, val); b.font = F_B; b.alignment = A_WRAP; b.border = BRD
            ws.merge_cells(start_row=s.r, start_column=2, end_row=s.r, end_column=12)
            for k in range(3, 13): ws.cell(s.r, k).border = BRD
            n = sum(max(1, int(len(x) / 150) + 1) for x in str(val).split('\n'))
            ws.row_dimensions[s.r].height = max(15, min(409, 13.5 * n))
            s.r += 1
        s.r += 1

    def caption(s, text, col=1):
        s.ws.cell(s.r, col, text).font = F_CAP; s.r += 1

    def note(s, text, col=1):
        c = s.ws.cell(s.r, col, text); c.font = F_N; s.r += 1

    # ------------------------------------------------------------------ tables
    def table(s, caption, header, rows, fmts=None, col=1, hl=None, bold_first=False, row=None, advance=True, wrap=True):
        """Write a captioned table. fmts: list of number formats (None = General). Returns dict of positions."""
        ws = s.ws; r = s.r if row is None else row
        if caption: ws.cell(r, col, caption).font = F_CAP; r += 1
        h = r
        for j, x in enumerate(header):
            c = ws.cell(r, col + j, x); c.font = F_H; c.fill = FILL_H; c.alignment = A_HC; c.border = BRD
        r += 1; r0 = r
        for i, row_ in enumerate(rows):
            for j, v in enumerate(row_):
                c = ws.cell(r, col + j, num(v)); c.font = F_BB if (bold_first and j == 0) else F_B; c.border = BRD
                if wrap and isinstance(v, str) and len(v) > 20: c.alignment = A_WRAP
                if fmts and j < len(fmts) and fmts[j]: c.number_format = fmts[j]
                if hl and i in hl: c.fill = FILL_HL
            r += 1
        out = dict(h=h, r0=r0, r1=r - 1, c0=col, c1=col + len(header) - 1)
        if advance and row is None: s.r = r + 1
        return out

    def matrix(s, caption, rlabels, clabels, M, fmt='0.000', col=1, corner='', scale='low_good', row=None, advance=True):
        rows = [[a] + [M[i][j] for j in range(len(clabels))] for i, a in enumerate(rlabels)]
        t = s.table(caption, [corner] + list(clabels), rows, [None] + [fmt] * len(clabels), col=col, bold_first=True, row=row, advance=advance)
        rng = f'{CL(col + 1)}{t["r0"]}:{CL(col + len(clabels))}{t["r1"]}'
        if scale == 'low_good': rule = ColorScaleRule(start_type='min', start_color='F8696B', mid_type='percentile', mid_value=50, mid_color='FFEB84', end_type='max', end_color='63BE7B')
        elif scale == 'high_red': rule = ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='F8696B')
        else: rule = ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='5B9BD5')
        s.ws.conditional_formatting.add(rng, rule)
        return t

    def passfail(s, cell):
        s.ws.conditional_formatting.add(cell, CellIsRule(operator='equal', formula=['"PASS"'], fill=PatternFill('solid', fgColor=PASSF)))
        s.ws.conditional_formatting.add(cell, CellIsRule(operator='equal', formula=['"FAIL"'], fill=PatternFill('solid', fgColor=FAILF)))

    def check(s, label, formula, col=1):
        """One formula check row: label | formula result."""
        ws = s.ws; a = ws.cell(s.r, col, label); a.font = F_B; a.alignment = A_WRAP; a.border = BRD
        ws.merge_cells(start_row=s.r, start_column=col, end_row=s.r, end_column=col + 4)
        b = ws.cell(s.r, col + 5, formula); b.font = F_BB; b.border = BRD; b.alignment = A_HC
        s.passfail(b.coordinate); ref = b.coordinate; ws.row_dimensions[s.r].height = 27; s.r += 1
        return ref

    # ------------------------------------------------------------------ figures
    def figure(s, cid, caption, charts, data=None, rows=20, gap=1):
        """charts: list of (chart, width_cm). data: (header, rows, fmts) written at column P of the figure rows, or a text note."""
        ws = s.ws; ws.cell(s.r, 1, f'Figure {cid} – {caption}').font = F_CAP
        top = s.r + 1; pos = None
        if data is not None:
            if isinstance(data, str):
                c = ws.cell(s.r, s.dc, f'Chart data – {data}'); c.font = F_N
            else:
                ws.cell(s.r, s.dc, f'Chart data – {caption} ({cid}). Edit these cells to change the chart.').font = F_N
                hdr, drows, fm = data
                pos = s.table(None, hdr, drows, fm, col=s.dc, row=top, advance=False, wrap=False)
        col = 1
        anchors = []
        for ch, w in charts:
            anchors.append((ch, f'{CL(col)}{top}'))
            col += max(1, int(round(w / 2.3)))
        for ch, a in anchors: ws.add_chart(ch, a)
        end = top + rows
        if pos: end = max(end, pos['r1'] + 2)
        s.r = end + gap
        return pos


# ---------------------------------------------------------------------- chart helpers
def _axes(ch, xt=None, yt=None, ymin=None, ymax=None, xmin=None, xmax=None, yfmt=None, xfmt=None):
    ch.x_axis.delete = False; ch.y_axis.delete = False
    if xt: ch.x_axis.title = xt
    if yt: ch.y_axis.title = yt
    if ymin is not None: ch.y_axis.scaling.min = ymin
    if ymax is not None: ch.y_axis.scaling.max = ymax
    if xmin is not None: ch.x_axis.scaling.min = xmin
    if xmax is not None: ch.x_axis.scaling.max = xmax
    if yfmt: ch.y_axis.numFmt = yfmt; ch.y_axis.number_format = yfmt
    if xfmt: ch.x_axis.number_format = xfmt
    ch.y_axis.majorGridlines = ch.y_axis.majorGridlines
    return ch


def bar(ws, title, cat_ref, val_refs, names=None, colors=None, horizontal=False, point_colors=None, labels=True, fmt='0.000',
        xt=None, yt=None, ymin=None, ymax=None, w=16, h=8, legend=None, gap=60, overlap=None, err=None):
    ch = BarChart(); ch.type = 'bar' if horizontal else 'col'; ch.title = title; ch.style = 10
    ch.width = w; ch.height = h; ch.gapWidth = gap
    if overlap is not None: ch.overlap = overlap
    for k, vr in enumerate(val_refs):
        s = Series(vr, title=(names[k] if names else None)); ch.series.append(s)
        col = (colors[k] if colors else BLUE); s.graphicalProperties.solidFill = col; s.graphicalProperties.line.solidFill = col
        if point_colors and k == 0:
            for i, pc in enumerate(point_colors):
                if pc:
                    pt = DataPoint(idx=i); pt.graphicalProperties.solidFill = pc; pt.graphicalProperties.line.solidFill = pc; s.dPt.append(pt)
        if err and k < len(err) and err[k]:
            plus, minus = err[k]
            s.errBars = ErrorBars(errDir='y', errBarType='both', errValType='cust', noEndCap=False,
                                  plus=NumDataSource(numRef=NumRef(f=plus)), minus=NumDataSource(numRef=NumRef(f=minus)))
    ch.set_categories(cat_ref)
    if labels:
        ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True; ch.dataLabels.numFmt = fmt
        for x in ('showSerName', 'showCatName', 'showLegendKey', 'showPercent'): setattr(ch.dataLabels, x, False)
    if horizontal: ch.x_axis.scaling.orientation = 'maxMin'
    if legend is None: legend = bool(names) and len(val_refs) > 1
    if not legend: ch.legend = None
    else: ch.legend.position = 'b'
    _axes(ch, xt, yt, ymin, ymax)
    if fmt: ch.y_axis.number_format = fmt if fmt != '0' else '0'
    return ch


def scatter(title, series, xt=None, yt=None, w=16, h=9, lines=False, msize=3, legend='r', xmin=None, xmax=None, ymin=None, ymax=None,
            hide_legend_idx=None):
    """series: list of (xref, yref, name, color[, dash])."""
    ch = ScatterChart(); ch.title = title; ch.style = 13; ch.width = w; ch.height = h
    ch.scatterStyle = 'lineMarker'
    for it in series:
        xr, yr, name, col = it[:4]
        s = Series(yr, xr, title=name)
        if lines:
            s.marker = Marker(symbol='none'); s.graphicalProperties.line.solidFill = col; s.graphicalProperties.line.width = 19050
            if len(it) > 4 and it[4]: s.graphicalProperties.line.dashStyle = it[4]
            s.smooth = False
        else:
            s.marker = Marker(symbol='circle', size=msize)
            s.marker.graphicalProperties = GraphicalProperties(solidFill=col); s.marker.graphicalProperties.line.solidFill = col
            s.graphicalProperties.line.noFill = True
        ch.series.append(s)
    if legend: ch.legend.position = legend
    else: ch.legend = None
    if hide_legend_idx and ch.legend is not None:
        ch.legend.legendEntry = [LegendEntry(idx=i, delete=True) for i in hide_legend_idx]
    _axes(ch, xt, yt, ymin, ymax, xmin, xmax)
    return ch


def ref(ws, c0, r0, c1=None, r1=None):
    return Reference(ws, min_col=c0, min_row=r0, max_col=c1 or c0, max_row=r1 or r0)


def rng(ws, c0, r0, r1):
    return f"'{ws.title}'!${CL(c0)}${r0}:${CL(c0)}${r1}"
