# Builds 4 detailed net-house (pot study, plant level) slides in the style of the 2026-27 advisory-committee deck:
#   1 experiment, inoculation and imaging set-up   2 ground data on each date
#   3 image processing to plant features             4 analysis (Objectives 1-3) and comparison with the field
# Sensors in the net house: RGB, MicaSense RedEdge-MX and FLIR thermal cameras; hyperspectral data come only from the
# ASD FieldSpec 4 leaf clip (no hyperspectral camera). No temperature/RH logger is used.
# Every step carries short citations in the boxes; what each paper did and the full references are in the notes.
# Design values (sowing, inoculation date, 14 dates, physiology dates) follow deck slides 15-16; the set-up figure is
# methodology Figure 14, edited (logger and HS camera removed); the pot-processing figure is drawn synthetically.
# Usage: python build_nethouse_slides.py <advisory_deck.pptx> <methodology_v3.docx> <output.pptx>
import sys, copy, tempfile, os
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nethouse_figures import setup_figure, pot_processing_figure

SRC, DOCX, OUT = sys.argv[1:4]
FONT, INK, LINE, CITE = "Times New Roman", "1A1A1A", "595959", "2F5D8A"
PURPLE = ("EFE7F6", "5B2C83"); GOLD = ("FFF4D9", "8A6100"); GREEN = ("E8F3E9", "2E7D32")
BLUE = ("E3EDF7", "1F4E79"); RED = ("F9E7E7", "B03A2E"); GREYB = ("F5F7FB", "1F3864")
IN = 914400
X0, WALL = 365760, 11457432
RIGHT = X0 + WALL


def i(v):
    return int(v * IN)


# ------------------------------------------------------------------ figures
tmp = tempfile.mkdtemp()
P14, P15 = os.path.join(tmp, "fig_setup.png"), os.path.join(tmp, "fig_pot.png")
S14 = setup_figure(DOCX, P14)            # methodology Figure 14 without the logger and the HS camera
S15 = pot_processing_figure(P15)         # synthetic pot: RGB, OSAVI, Otsu mask, thermal with buffered mask

# ------------------------------------------------------------------ deck
prs = Presentation(SRC)
model = prs.slides[42]                                   # slide 43 (net-house analysis, in short)
layout = model.slide_layout
sldnum = copy.deepcopy(next(sp for sp in model.shapes if sp.is_placeholder and sp.placeholder_format.type == 13)._element)
notes_body = copy.deepcopy(next(sp for sp in model.notes_slide.shapes
                                if sp.is_placeholder and sp.placeholder_format.type == 2)._element)
lst = prs.slides._sldIdLst
for sid in list(lst):
    prs.part.drop_rel(sid.get(qn("r:id")))
    lst.remove(sid)


def rgb(h):
    return RGBColor.from_string(h)


def new_slide(title, notes):
    s = prs.slides.add_slide(layout)
    for ph in list(s.placeholders):
        if ph.placeholder_format.type in (1, 3):           # title
            ph.text_frame.text = ""
            r = ph.text_frame.paragraphs[0].add_run(); r.text = title
            r.font.name, r.font.size, r.font.bold = FONT, Pt(26), True; r.font.color.rgb = rgb("1F3864")
            ph.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        else:
            ph._element.getparent().remove(ph._element)
    s.shapes._spTree.append(copy.deepcopy(sldnum))
    ns = s.notes_slide
    if ns.notes_placeholder is None:
        ns.shapes._spTree.append(copy.deepcopy(notes_body))
    ns.notes_text_frame.text = notes
    return s


def runs(p, parts):
    for t, size, bold, italic, color in parts:
        r = p.add_run(); r.text = t
        r.font.name, r.font.size, r.font.bold, r.font.italic = FONT, Pt(size), bold, italic
        r.font.color.rgb = rgb(color)


def card(slide, x, y, w, h, colors, head, body, ref=None, head_pt=14, body_pt=11.5, align=PP_ALIGN.CENTER,
         name="card", anchor=MSO_ANCHOR.MIDDLE):
    fill, line = colors
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    sh.name = name; sh.adjustments[0] = 0.05
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(line); sh.line.width = Emu(15875); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(73152); tf.margin_top = tf.margin_bottom = Emu(45720)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    runs(p, [(head, head_pt, True, False, line)])
    for t in body:
        q = tf.add_paragraph(); q.alignment = align; q.space_before = Pt(3)
        runs(q, [(t, body_pt, False, False, INK)])
    if ref:
        q = tf.add_paragraph(); q.alignment = PP_ALIGN.CENTER; q.space_before = Pt(4)
        runs(q, [(f"({ref})", 10.5, False, True, CITE)])
    return sh


def textbox(slide, x, y, w, h, paras, align=PP_ALIGN.CENTER, name="text"):
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h)); tb.name = name
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0); tf.margin_top = tf.margin_bottom = Emu(0)
    for k, parts in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); p.alignment = align
        runs(p, parts)
    return tb


def arrow(slide, x1, y1, x2, y2, color=LINE):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(x1), Emu(y1), Emu(x2), Emu(y2))
    c.line.color.rgb = rgb(color); c.line.width = Emu(19050)
    etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"), type="triangle", w="med", len="med")


def line(slide, x1, y1, x2, y2, color, width=19050):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(x1), Emu(y1), Emu(x2), Emu(y2))
    c.line.color.rgb = rgb(color); c.line.width = Emu(width)
    return c


def shape(slide, kind, x, y, w, h, fill, outline=None, text=None, pt=10, bold=True, color="FFFFFF"):
    sh = slide.shapes.add_shape(kind, Emu(x), Emu(y), Emu(w), Emu(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill); sh.shadow.inherit = False
    if outline:
        sh.line.color.rgb = rgb(outline); sh.line.width = Emu(9525)
    else:
        sh.line.fill.background()
    if text is not None:
        tf = sh.text_frame; tf.word_wrap = False; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Emu(0)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        runs(p, [(text, pt, bold, False, color)])
    return sh


def strip(slide, y, h, colors, label, text, pt=13, name="strip"):
    fill, ln = colors
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(X0), Emu(y), Emu(WALL), Emu(h))
    sh.name = name; sh.adjustments[0] = 0.12
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(ln); sh.line.width = Emu(9525); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Emu(137160)
    runs(tf.paragraphs[0], [(label, pt, True, False, ln), (text, pt, False, False, INK)])


def cell(c, text, size=11, bold=False, color=INK, fill="FFFFFF", align=PP_ALIGN.LEFT, italic=False):
    c.text = ""
    p = c.text_frame.paragraphs[0]; p.alignment = align
    runs(p, [(text, size, bold, italic, color)])
    c.text_frame.word_wrap = True; c.vertical_anchor = MSO_ANCHOR.MIDDLE
    c.margin_left = c.margin_right = Emu(64008); c.margin_top = c.margin_bottom = Emu(18288)
    c.fill.solid(); c.fill.fore_color.rgb = rgb(fill)
    tcPr = c._tc.get_or_add_tcPr()
    fillel = tcPr.find(qn("a:solidFill"))
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = etree.Element(qn(tag), w="6350")
        sf = etree.SubElement(ln, qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr"), val="BFBFBF")
        fillel.addprevious(ln)


def table(slide, x, y, widths, rows, row_h, size=11, head_fill="1F3864", head_h=None, cite_col=None):
    head_h = head_h or row_h
    gf = slide.shapes.add_table(len(rows), len(widths), Emu(x), Emu(y), Emu(sum(widths)),
                                Emu(head_h + row_h * (len(rows) - 1)))
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        tblPr.remove(sid)
    for k, w in enumerate(widths):
        tbl.columns[k].width = Emu(w)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Emu(head_h if r == 0 else row_h)
        for j, v in enumerate(row):
            if r == 0:
                cell(tbl.cell(r, j), v, size, True, "FFFFFF", head_fill, align=PP_ALIGN.CENTER)
            elif j == cite_col:
                cell(tbl.cell(r, j), v, size - 0.5, False, CITE, "FFFFFF" if r % 2 else "F5F7FB", italic=True)
            else:
                cell(tbl.cell(r, j), v, size, j == 0, "1F3864" if j == 0 else INK, "FFFFFF" if r % 2 else "F5F7FB")
    return gf


def picture(slide, path, x, y, w, alt):
    pic = slide.shapes.add_picture(path, Emu(x), Emu(y), width=Emu(w))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    pic.line.color.rgb = rgb("BFBFBF"); pic.line.width = Emu(6350)
    return pic


# ------------------------------------------------------------------ references (checked against the PDFs)
REF = {
    "Aasen": "Aasen, H., Honkavaara, E., Lucieer, A., Zarco-Tejada, P.J. (2018). Quantitative remote sensing at ultra-high resolution with UAV spectroscopy: a review of sensor technology, measurement procedures, and data correction workflows. Remote Sensing 10(7), 1091. https://doi.org/10.3390/rs10071091",
    "Abdulridha": "Abdulridha, J., Batuman, O., Ampatzidis, Y. (2019). UAV-based remote sensing technique to detect citrus canker disease utilizing hyperspectral imaging and machine learning. Remote Sensing 11(11), 1373. https://doi.org/10.3390/rs11111373",
    "Baranowski": "Baranowski, P., Jedryczka, M., Mazurek, W., Babula-Skowronska, D., Siedliska, A., Kaczmarek, J. (2015). Hyperspectral and thermal imaging of oilseed rape (Brassica napus) response to fungal species of the genus Alternaria. PLoS ONE 10(3), e0122913. https://doi.org/10.1371/journal.pone.0122913",
    "Dev": "Dev, D., Daniel, G.R., Upadhyay, P., Tewari, A.K. (2019). Pathogenicity diversity in Albugo candida isolates causing white rust disease in rapeseed-mustard. International Journal of Current Microbiology and Applied Sciences 8(12), 621–627. https://doi.org/10.20546/ijcmas.2019.812.081",
    "Fei": "Fei, S., Hassan, M.A., Xiao, Y., Su, X., Chen, Z., Cheng, Q., Duan, F., Chen, R., Ma, Y. (2023). UAV-based multi-sensor data fusion and machine learning algorithm for yield prediction in wheat. Precision Agriculture 24, 187–212. https://doi.org/10.1007/s11119-022-09938-8",
    "Feng": "Feng, Z., Song, L., Duan, J., He, L., Zhang, Y., Wei, Y., Feng, W. (2022). Monitoring wheat powdery mildew based on hyperspectral, thermal infrared, and RGB image data fusion. Sensors 22(1), 31. https://doi.org/10.3390/s22010031",
    "Kira": "Kira, K., Rendell, L.A. (1992). A practical approach to feature selection. Proceedings of the Ninth International Workshop on Machine Learning, 249–256. [method origin; not in the uploaded PDFs]",
    "Leinonen": "Leinonen, I., Jones, H.G. (2004). Combining thermal and visible imagery for estimating canopy temperature and identifying plant stress. Journal of Experimental Botany 55(401), 1423–1431. https://doi.org/10.1093/jxb/erh146",
    "Lin": "Lin, F., Li, B., Zhou, R., Chen, H., Zhang, J. (2024). Early detection of rice sheath blight using hyperspectral remote sensing. Remote Sensing 16(12), 2047. https://doi.org/10.3390/rs16122047",
    "Luo": "Luo, P., Yang, Y., Zhang, H., Yi, M., Zhou, X., Yang, Y., Chen, H., Yan, M., Jiang, C. (2026). Identification of tobacco leaf diseases using hyperspectral imaging and machine learning with SHAP interpretability analysis. Frontiers in Plant Science 16, 1711972. https://doi.org/10.3389/fpls.2025.1711972",
    "Lv": "Lv, Z., Meng, R., Chen, G., Zhao, F., Xu, B., Zhao, Y., Huang, Z., Zhou, L., Zeng, L., Yan, J. (2023). Combining multiple spectral enhancement features for improving spectroscopic asymptomatic detection and symptomatic severity classification of southern corn leaf blight. Precision Agriculture 24, 1593–1618. https://doi.org/10.1007/s11119-023-10010-2",
    "Mahlein13": "Mahlein, A.-K., Rumpf, T., Welke, P., Dehne, H.-W., Plümer, L., Steiner, U., Oerke, E.-C. (2013). Development of spectral indices for detecting and identifying plant diseases. Remote Sensing of Environment 128, 21–30. https://doi.org/10.1016/j.rse.2012.09.019",
    "Mahlein": "Mahlein, A.-K., Alisaac, E., Al Masri, A., Behmann, J., Dehne, H.-W., Oerke, E.-C. (2019). Comparison and combination of thermal, fluorescence, and hyperspectral imaging for monitoring fusarium head blight of wheat on spikelet scale. Sensors 19(10), 2281. https://doi.org/10.3390/s19102281",
    "Maimaitijiang": "Maimaitijiang, M., Ghulam, A., Sidike, P., Hartling, S., Maimaitiyiming, M., Peterson, K., Shavers, E., Fishman, J., Peterson, J., Kadam, S., Burken, J., Fritschi, F. (2017). Unmanned aerial system (UAS)-based phenotyping of soybean using multi-sensor data fusion and extreme learning machine. ISPRS Journal of Photogrammetry and Remote Sensing 134, 43–58. https://doi.org/10.1016/j.isprsjprs.2017.10.011",
    "Mishra": "Mishra, K.K., Kolte, S.J., Nashaat, N.I., Awasthi, R.P. (2009). Pathological and biochemical changes in Brassica juncea (mustard) infected with Albugo candida (white rust). Plant Pathology 58(1), 80–86. https://doi.org/10.1111/j.1365-3059.2008.01939.x",
    "Mustafa": "Mustafa, G., Zheng, H., Li, W., Yin, Y., Wang, Y., Zhou, M., Liu, P., Bilal, M., Jia, H., Li, G., Cheng, T., Tian, Y., Cao, W., Zhu, Y., Yao, X. (2023). Fusarium head blight monitoring in wheat ears using machine learning and multimodal data from asymptomatic to symptomatic periods. Frontiers in Plant Science 13, 1102341. https://doi.org/10.3389/fpls.2022.1102341",
    "Otsu": "Otsu, N. (1979). A threshold selection method from gray-level histograms. IEEE Transactions on Systems, Man, and Cybernetics 9(1), 62–66. [method origin, cited by Veys et al. (2019)]",
    "Pandey": "Pandey, P., Tewari, A.K., Awasthi, R.P. (2013). Morphological and pathogenic variability of Albugo candida isolates causing white rust in rapeseed-mustard. The Bioscan 8(3), 835–838.",
    "Pudil": "Pudil, P., Novovičová, J., Kittler, J. (1994). Floating search methods in feature selection. Pattern Recognition Letters 15(11), 1119–1125. [method origin; not in the uploaded PDFs]",
    "Rondeaux": "Rondeaux, G., Steven, M., Baret, F. (1996). Optimization of soil-adjusted vegetation indices. Remote Sensing of Environment 55(2), 95–107. [OSAVI definition, cited by Veys et al. (2019)]",
    "Shukla": "Shukla, K.K., Birah, A., Nigam, R., Kanojia, A.K., Khokhar, M.K., Bhattacharya, B.K., Chander, S. (2023). Selection of sensitive bands for assessing Alternaria blight disease severity grades in mustard crops using hyperspectral reflectance. Journal of Agrometeorology 25(2), 274–279. https://doi.org/10.54386/jam.v25i2.2057",
    "Terentev": "Terentev, A., Badenko, V., Shaydayuk, E., Emelyanov, D., Eremenko, D., Klabukov, D., Fedotov, A., Dolzhenko, V. (2023). Hyperspectral remote sensing for early detection of wheat leaf rust caused by Puccinia triticina. Agriculture 13(6), 1186. https://doi.org/10.3390/agriculture13061186",
    "Tian": "Tian, L., Xue, B., Wang, Z., Li, D., Yao, X., Cao, Q., Zhu, Y., Cao, W., Cheng, T. (2021). Spectroscopic detection of rice leaf blast infection from asymptomatic to mild stages with integrated machine learning and feature selection. Remote Sensing of Environment 257, 112350. https://doi.org/10.1016/j.rse.2021.112350",
    "Veys": "Veys, C., Chatziavgerinos, F., AlSuwaidi, A., Hibbert, J., Hansen, M., Bernotas, G., Smith, M., Yin, H., Rolfe, S., Grieve, B. (2019). Multispectral imaging for presymptomatic analysis of light leaf spot in oilseed rape. Plant Methods 15, 4. https://doi.org/10.1186/s13007-019-0389-9",
    "YuH": "Yu, H., Li, X., Yu, Y., Sui, Y., Zhang, J., Zhang, L., Qi, J., Zhang, N., Jiang, R. (2025). A dual-branch multimodal model for early detection of rice sheath blight: fusing spectral and physiological signatures. Computers and Electronics in Agriculture 231, 110031. https://doi.org/10.1016/j.compag.2025.110031",
    "ZhangL": "Zhang, L., Niu, Y., Zhang, H., Han, W., Li, G., Tang, J., Peng, X. (2019). Maize canopy temperature extracted from UAV thermal and RGB imagery and its application in water stress monitoring. Frontiers in Plant Science 10, 1270. https://doi.org/10.3389/fpls.2019.01270",
    "ZhangX": "Zhang, X., Vinatzer, B.A., Li, S. (2024). Hyperspectral imaging analysis for early detection of tomato bacterial leaf spot disease. Scientific Reports 14, 27666. https://doi.org/10.1038/s41598-024-78650-6",
}


def refs(*keys):
    return "\nREFERENCES (full)\n" + "\n".join(REF[k] for k in sorted(set(keys), key=lambda k: REF[k]))


# =================================================================== slide 1: experiment, inoculation and imaging set-up
s1 = new_slide("Net house – experiment, inoculation and imaging set-up", "\n".join([
    "NET HOUSE (POT STUDY, PLANT LEVEL) – EXPERIMENT, INOCULATION AND IMAGING SET-UP",
    "Why a net-house study: the three objectives of the field are repeated on single plants in pots. Humidity can be kept "
    "high after inoculation, so white rust is induced reliably; the inoculation date is exact, there is no outside inoculum "
    "and no fungicide, so healthy and inoculated plants differ only by the inoculum. Each plant is one sample.",
    "BOX 1 – DESIGN. Net house of the Division of Plant Pathology, ICAR-IARI, New Delhi. 48 pots, one plant per pot (4-5 seeds sown, thinned to one plant). 12 treatments = 4 sowing dates "
    "(D1-D4: 26 Nov, 3 Dec, 10 Dec, 17 Dec 2026) x 3 varieties (PM 26, Pusa Vijay, PM 37). 36 inoculated pots (R1-R3) in "
    "the inoculated compartment; 12 healthy pots (one per treatment) in a separate isolation compartment. Same pot, soil, "
    "irrigation and fertiliser; no fungicide. What the papers did: Mishra et al. (2009) grew Brassica juncea seedlings in "
    "pots, inoculated them with Albugo candida and kept a set of uninoculated control plants separately in isolation. "
    "Baranowski et al. (2015) grew oilseed rape in 7 x 7 cm pots, one plant per pot (four replicates of 14 pots), and "
    "sprinkled the control plants with water. Terentev et al. (2023) divided 152 pots of wheat into two equal groups, "
    "control and inoculated (leaf rust).",
    "BOX 2 – INOCULATION. 6 January 2027. Delhi isolate, 1.5 x 10^5 zoosporangia per mL, suspension kept cool so that "
    "zoospores are released. 10-microlitre droplets on the upper (adaxial) surface of the fully expanded leaves; the healthy "
    "plants receive droplets of sterile water in their own compartment (same handling and leaf wetness). Polythene cover on "
    "a frame for 3 days, RH 80-90%, about 19 C. What the papers did: Mishra et al. (2009) pipetted 10-microlitre droplets of "
    "1.44 x 10^5 zoosporangia per mL onto the adaxial surface of B. juncea cotyledons (suspension at 15 C for 4 h to release "
    "zoospores) and kept the plants in a humid chamber at 80-90% RH and 19 C for 3 days; note that they sprayed true leaves "
    "to run-off, so droplets on true leaves follow their cotyledon method. Dev et al. (2019) put 10 microlitres on each "
    "cotyledon lobe of B. juncea (2.5 x 10^5 zoosporangia per mL), kept the plants in a propagator box in the dark for 72 h "
    "at > 90% RH and about 18 C, and saw symptoms 10-15 days after inoculation. Baranowski et al. (2015) raised RH to 85% for "
    "72 h by covering oilseed rape plants with plastic hoods. Veys et al. (2019) covered inoculated oilseed rape with plastic "
    "lids for 48 h (RH > 90%) and inoculated the controls with sterile water + Tween 20 (mock).",
    "BOX 3 – DATES. 14 data dates: DAI -1 (5 Jan, baseline before inoculation); 2, 5 and 8 DAI (latent period: infected, "
    "no pustules); 12 DAI and then every 7 days to 75 DAI (22 Mar). What the papers did: Lv et al. (2023) measured the same "
    "marked leaves from 1 day before inoculation to 6 DAI, so the pre-inoculation baseline was available; Veys et al. "
    "(2019) imaged the same plants at 3, 6, 9 ... 31 DAI; Terentev et al. (2023) imaged control and inoculated material "
    "every day from 4 to 7 DAI.",
    "FIGURE (methodology Figure 14, edited). (a) droplet inoculation under the polythene cover - no temperature/RH logger. "
    "(b) stand with boom carrying the RGB, multispectral (MS) and thermal (TIR) cameras, lenses 1.0 m above the highest leaf "
    "(raised as the plant grows) - there is no hyperspectral camera; hyperspectral data come only from the ASD. (c) top view: "
    "black matte cloth, reflectance panel, grey card and 4 aluminium markers.",
    "SCENE (caption under the figure). Luo et al. (2026) imaged leaves on a black non-woven fabric background; Zhang X. et "
    "al. (2024) found that the background material changes measured leaf reflectance in the visible-NIR, and that edge "
    "pixels are confused because a black cloth still reflects some NIR - one reason the mask is moved inward (slide 3). "
    "Veys et al. (2019) calibrated their images with a barium sulphate white tile; Baranowski et al. (2015) kept the thermal "
    "camera at a fixed distance and perpendicular to the leaves; Leinonen and Jones (2004) used ground control points to "
    "overlay visible and thermal images of potted plants - here the 4 markers.",
    "SENSOR TABLE (reference in the last column). RGB: fixed exposure and white balance on all dates - Zhang L. et al. (2019) "
    "fixed ISO, white balance and shutter; grey card for colour - Aasen et al. (2018) describe the empirical line with grey "
    "panels, also for consumer RGB cameras. Multispectral (MicaSense RedEdge-MX): reflectance panel in every image - Veys et "
    "al. (2019) white tile; Aasen et al. (2018) panel-based reflectance. Thermal (FLIR): fixed distance, nadir, emissivity "
    "0.98 - Baranowski et al. (2015) used a FLIR SC620 at a fixed distance with emissivity 0.98. Hyperspectral = ASD "
    "FieldSpec 4 with the leaf clip (own lamp, so net-house light does not matter; same accessory as in the field): leaves L3, L5 and LL, 2 "
    "readings per leaf - Mahlein et al. (2013) measured glasshouse sugar-beet leaves in pots with an ASD plant probe and "
    "leaf clip every day to 21 DAI; Tian et al. (2021) measured pot-grown rice leaves with an ASD FieldSpec 4 and leaf clip.",
    "Pixel sizes at 1.0 m: about 0.3 mm (RGB), 0.7 mm (MS), 1.3 mm (thermal). Images 11:00-13:00 h, leaves dry, same pot "
    "order on every date; panel imaged at the start, middle and end of the session.",
    "How to present: '36 inoculated and 12 healthy plants, one per pot; droplet inoculation on 6 January and 3 days under "
    "polythene. On 14 dates each plant is imaged from 1.0 m by three cameras on a fixed black scene, and three leaves are "
    "read with the ASD leaf clip, which is our only hyperspectral sensor in the net house.'",
    refs("Mishra", "Baranowski", "Terentev", "Dev", "Veys", "Lv", "Luo", "ZhangX", "Leinonen", "ZhangL", "Aasen",
         "Mahlein13", "Tian")]))
lw = i(3.6)
c1 = [(GREEN, "Design",
       ["Net house, Division of Plant Pathology, IARI",
        "48 pots, one plant each; 12 treatments (4 sowing dates × 3 varieties)",
        "36 inoculated (R1–R3) + 12 healthy in isolation; no fungicide"],
       "Mishra et al., 2009; Baranowski et al., 2015; Terentev et al., 2023"),
      (RED, "Inoculation (6 Jan 2027)",
       ["10-µL droplets, 1.5 × 10⁵ zoosporangia mL⁻¹, upper leaf surface; healthy: water droplets",
        "polythene cover 3 days, RH 80–90%, ~19 °C"],
       "Mishra et al., 2009; Dev et al., 2019; Baranowski et al., 2015"),
      (PURPLE, "Dates (14)",
       ["DAI −1 (5 Jan): baseline", "2, 5, 8 DAI: latent period (no pustules)",
        "12 DAI, then every 7 days to 75 DAI"],
       "Lv et al., 2023; Veys et al., 2019; Terentev et al., 2023")]
hs, cg = [i(1.85), i(1.6), i(1.35)], i(0.075)          # design card taller, dates card shorter
yk = i(1.0)
for k, (col, head, body, ref) in enumerate(c1):
    card(s1, X0, yk, lw, hs[k], col, head, body, ref, 14, 11.5)
    yk += hs[k] + cg
rx = X0 + lw + i(0.2); rw = RIGHT - rx
picture(s1, P14, rx, i(1.0), rw, "Net-house set-up: (a) droplet inoculation under a polythene cover; (b) stand with RGB, "
        "multispectral and thermal cameras 1.0 m above the plant; (c) top view with black cloth, panel and markers.")
pic_h = int(rw * S14[1] / S14[0])
textbox(s1, rx, i(1.0) + pic_h + i(0.04), rw, i(0.42), [
    [("Same scene on every date: ", 11, True, False, "1F3864"),
     ("black cloth · reflectance panel · grey card · 4 markers · lenses 1.0 m above the highest leaf",
      11, False, False, INK)],
    [("(Luo et al., 2026; Zhang X. et al., 2024; Baranowski et al., 2015; Leinonen and Jones, 2004)", 10.5, False, True,
      CITE)]])
ty = i(1.0) + pic_h + i(0.5)
table(s1, rx, ty, [i(1.2), i(2.05), i(0.82), i(2.78), rw - i(6.85)],
      [["Sensor", "Instrument", "Pixel", "Settings", "Reference"],
       ["RGB", "digital camera", "~0.3 mm", "fixed exposure and white balance; grey card",
        "Zhang L. et al., 2019; Aasen et al., 2018"],
       ["Multispectral", "MicaSense RedEdge-MX, 5 bands", "~0.7 mm", "reflectance panel in every image",
        "Veys et al., 2019; Aasen et al., 2018"],
       ["Thermal", "FLIR", "~1.3 mm", "fixed distance, nadir; emissivity 0.98", "Baranowski et al., 2015"],
       ["Hyperspectral", "ASD FieldSpec 4, leaf clip", "leaf", "L3, L5, LL; 2 readings per leaf; own lamp",
        "Mahlein et al., 2013; Tian et al., 2021"]],
      i(0.39), 10.5, head_h=i(0.29), cite_col=4)
strip(s1, i(6.08), i(0.5), GREEN, "Output: ",
      "images of every plant from three cameras and ASD hyperspectral leaf spectra on 14 dates, under controlled infection.")

# =================================================================== slide 2: ground data on each date
s2 = new_slide("Net house – ground data on each date", "\n".join([
    "NET HOUSE – GROUND DATA ON EACH DATE: TIMELINE, ORDER OF WORK, GRADING, LABELS, CONFIRMATION, ASD AND PHYSIOLOGY",
    "TIMELINE (spacing not to scale). 14 data dates from 5 Jan (DAI -1) to 22 Mar 2027 (75 DAI). Images (RGB, MS, thermal), "
    "ASD leaf spectra and grading on all 14 dates; confirmation leaves on 2, 5, 8 DAI (C); physiology on 8, 19, 40 and 61 "
    "DAI (P), as in the net-house timeline (slide 16).",
    "ORDER OF WORK (same on every date): (1) on physiology dates, gas exchange with the IRGA (LI-6400) on leaf L3, 09:00-10:45 h; (2) "
    "images of every plant with the three cameras, 11:00-13:00 h, leaves undisturbed; (3) ASD readings of L3, L5, LL; (4) "
    "grading of all green leaves on both surfaces - leaves are turned over, so grading comes after imaging and ASD; (5) "
    "destructive leaf samples last. Mahlein et al. (2019) measured wheat in pots in the greenhouse with three sensors one "
    "after another on the same day (thermal imaging 8:00-9:30 am, then fluorescence and hyperspectral imaging).",
    "BOX 1 – PLANT DISEASE INDEX. Every green leaf graded 0-9 (same grade limits as the field), looking at both surfaces, "
    "because white rust pustules form mainly on the lower (abaxial) surface. Plant DI (%) = sum(grade x leaves) / (9 x "
    "leaves graded) x 100. Mishra et al. (2009): DI = sum of all numerical ratings x 100 / (maximum grade x number of leaves "
    "examined); their 0-9 scale for B. juncea describes pustules first on the lower surface and few or none on the upper "
    "surface. Dev et al. (2019): in local infection the symptoms of white rust appear primarily on the lower surface of the "
    "leaves.",
    "BOX 2 – LABELS. Post-symptomatic dates (12-75 DAI): Task A healthy (DI = 0) vs diseased (DI > 0); Task B DI class; Task "
    "C DI (%). Pre-symptomatic dates (2, 5, 8 DAI): healthy vs infected plants in the latent period. Tian et al. (2021) "
    "inoculated pot-grown rice and labelled leaves as infected at the asymptomatic stage, when spots were invisible to the "
    "naked eye; Lv et al. (2023) labelled inoculated maize leaves as infected and kept control leaves that stayed clean as "
    "healthy.",
    "BOX 3 – CONFIRMATION OF INFECTION. On 2, 5 and 8 DAI one leaf per plant is checked by microscopy or PCR. Infected "
    "(latent) = inoculated plant, positive test, no pustules yet; healthy = healthy-compartment plant, negative test, no "
    "pustules on any date; other plants are not used in the pre-symptomatic set. Zhang X. et al. (2024) confirmed infection "
    "of the inoculated tomato plants by measuring in-planta pathogen populations on every imaging day, before relating the "
    "spectra to infection; Veys et al. (2019) show x40 microscopy of infected oilseed rape tissue beside the spectral "
    "results.",
    "BOX 4 – ASD (HYPERSPECTRAL) LEAF SPECTRA. The ASD is the only hyperspectral sensor in the net house. ASD FieldSpec "
    "with the leaf clip (own halogen lamp, so net-house light does not matter), white reference as in the field. "
    "Leaves L3, L5 and LL, 2 readings per leaf (middle of the leaf on each side of the midrib), averaged per leaf. Each leaf "
    "is a sample of the leaf-level analysis; the mean of the three leaves is the plant spectrum used with the camera "
    "features. Mahlein et al. (2013) measured glasshouse sugar beet with an ASD plant probe and leaf clip daily to 21 DAI; "
    "Tian et al. (2021) used an ASD FieldSpec 4 with a leaf clip on pot-grown rice; Lv et al. (2023) used a leaf-clip "
    "spectroradiometer with its own halogen lamp on greenhouse maize.",
    "BOX 5 – PLANT PARAMETERS (10). On 8, 19, 40, 61 DAI, every plant: net photosynthetic rate, stomatal conductance and "
    "transpiration rate (LI-6400 IRGA, leaf L3); chlorophyll a, chlorophyll b, carotenoids, anthocyanin, protein, relative water "
    "content and membrane stability index (4th leaf from the top). Tian et al. (2021) measured chlorophyll, carotenoid, "
    "anthocyanin and water contents of the same infected and healthy rice leaves; Yu H. et al. (2025) measured net "
    "photosynthetic rate, transpiration rate and stomatal conductance (LI-6800) beside ASD spectra in pots; Mishra et al. "
    "(2009) measured protein, phenols and sugars of white-rust-infected B. juncea.",
    "How to present: 'Order is fixed: IRGA, images, ASD, grading, destructive samples. Grading looks at both surfaces "
    "because pustules form underneath. On 2, 5, 8 DAI a leaf is tested, so the pre-symptomatic group has only plants that "
    "are really infected but still without pustules.'",
    refs("Mahlein", "Mishra", "Dev", "Tian", "Lv", "ZhangX", "Veys", "Mahlein13", "YuH")]))
dai = ["−1", "0", "2", "5", "8", "12", "19", "26", "33", "40", "47", "54", "61", "68", "75"]
dates = ["5 Jan", "6 Jan", "8 Jan", "11 Jan", "14 Jan", "18 Jan", "25 Jan", "1 Feb", "8 Feb", "15 Feb", "22 Feb",
         "1 Mar", "8 Mar", "15 Mar", "22 Mar"]
x_first, x_last = X0 + i(0.45), RIGHT - i(0.45)
step = (x_last - x_first) / (len(dai) - 1)
px = [int(x_first + k * step) for k in range(len(dai))]
stage = {0: BLUE[1], 1: RED[1], 2: PURPLE[1], 3: PURPLE[1], 4: PURPLE[1]}
y_lab, y_bar, y_dot, y_dai, y_date, y_sym = i(1.0), i(1.29), i(1.5), i(1.74), i(1.95), i(2.17)
for (a, b, colr, text) in ((0, 0, BLUE[1], "baseline"), (1, 1, RED[1], "inoculation"),
                           (2, 4, PURPLE[1], "latent period (pre-symptomatic)"),
                           (5, 14, GREEN[1], "post-symptomatic (10 dates)")):
    xa, xb = px[a] - i(0.28), px[b] + i(0.28)
    textbox(s2, xa - i(0.2), y_lab, xb - xa + i(0.4), i(0.25), [[(text, 11.5, True, False, colr)]], name="stage")
    shape(s2, MSO_SHAPE.RECTANGLE, xa, y_bar, xb - xa, i(0.06), colr)
line(s2, px[0], y_dot + i(0.1), px[-1], y_dot + i(0.1), "A6A6A6", 12700)
for k in range(len(dai)):
    colr = stage.get(k, GREEN[1])
    if k == 1:
        shape(s2, MSO_SHAPE.ISOSCELES_TRIANGLE, px[k] - i(0.11), y_dot, i(0.22), i(0.2), colr)
    else:
        shape(s2, MSO_SHAPE.OVAL, px[k] - i(0.1), y_dot, i(0.2), i(0.2), colr)
    textbox(s2, px[k] - i(0.4), y_dai, i(0.8), i(0.2), [[(dai[k], 11.5, True, False, colr)]], name="dai")
    textbox(s2, px[k] - i(0.4), y_date, i(0.8), i(0.2), [[(dates[k], 9.5, False, False, "404040")]], name="date")
for k in (2, 3, 4):
    shape(s2, MSO_SHAPE.RECTANGLE, px[k] - i(0.11) - (i(0.13) if k == 4 else 0), y_sym, i(0.22), i(0.2), RED[1],
          text="C", pt=10)
for k in (4, 6, 9, 12):
    shape(s2, MSO_SHAPE.DIAMOND, px[k] - i(0.12) + (i(0.13) if k == 4 else 0), y_sym - i(0.01), i(0.24), i(0.22),
          GOLD[1], text="P", pt=9.5)
textbox(s2, X0, i(2.42), WALL, i(0.22), [[
    ("DAI and date (spacing not to scale) · ", 10.5, False, False, "404040"),
    ("images (3 cameras) + ASD + grading on all 14 dates", 10.5, True, False, "1F3864"),
    ("  ·  C = confirmation leaf (microscopy / PCR)  ·  P = physiology (IRGA + biochemistry)", 10.5, False, False, "404040")]])
textbox(s2, X0, i(2.73), WALL, i(0.25), [[("Order of work on each date  ", 12.5, True, False, "1F3864"),
                                          ("(Mahlein et al., 2019)", 10.5, False, True, CITE)]], align=PP_ALIGN.LEFT)
ow = [("1  IRGA on L3", "09:00–10:45 (physiology dates)"), ("2  Images, 3 cameras", "11:00–13:00"),
      ("3  ASD: L3, L5, LL", "2 readings per leaf"), ("4  Grading", "all green leaves, both surfaces"),
      ("5  Leaf samples", "confirmation · laboratory (last)")]
cw_ = (WALL + 4 * i(0.05)) // 5
for k, (a, b) in enumerate(ow):
    kind = MSO_SHAPE.PENTAGON if k == 0 else MSO_SHAPE.CHEVRON
    sh = s2.shapes.add_shape(kind, Emu(X0 + k * (cw_ - i(0.05))), Emu(i(3.0)), Emu(cw_), Emu(i(0.62)))
    sh.adjustments[0] = 0.28
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(BLUE[0] if k % 2 == 0 else GREYB[0])
    sh.line.color.rgb = rgb(BLUE[1]); sh.line.width = Emu(9525); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Emu(i(0.22) if k else i(0.08)); tf.margin_right = Emu(i(0.12))
    tf.margin_top = tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    runs(p, [(a, 12, True, False, BLUE[1])])
    q = tf.add_paragraph(); q.alignment = PP_ALIGN.CENTER
    runs(q, [(b, 10.5, False, False, INK)])
w5 = (WALL - 4 * i(0.15)) // 5
x5 = [X0 + k * (w5 + i(0.15)) for k in range(5)]
yc, hc = i(3.78), i(2.17)
card(s2, x5[0], yc, w5, hc, PURPLE, "Plant disease index",
     ["every green leaf graded 0–9, both surfaces: pustules form on the lower surface",
      "DI (%) = Σ(grade × leaves) / (9 × leaves) × 100"],
     "Mishra et al., 2009; Dev et al., 2019", 13.5, 11)
card(s2, x5[1], yc, w5, hc, GOLD, "Labels",
     ["12–75 DAI: Task A DI = 0 / > 0; Task B DI class; Task C DI (%)",
      "2, 5, 8 DAI: healthy vs infected in the latent period"],
     "Tian et al., 2021; Lv et al., 2023", 13.5, 11)
card(s2, x5[2], yc, w5, hc, RED, "Confirmation of infection",
     ["one leaf per plant on 2, 5, 8 DAI: microscopy or PCR",
      "infected = positive, no pustules yet; healthy = negative, no pustules on any date"],
     "Zhang X. et al., 2024; Veys et al., 2019", 13.5, 11)
card(s2, x5[3], yc, w5, hc, BLUE, "ASD hyperspectral",
     ["leaf clip, own lamp: L3, L5, LL; 2 readings per leaf",
      "leaf-level samples; mean of 3 leaves = plant spectrum"],
     "Mahlein et al., 2013; Tian et al., 2021; Lv et al., 2023", 13.5, 11)
card(s2, x5[4], yc, w5, hc, GREEN, "Plant parameters (10)",
     ["8, 19, 40, 61 DAI, every plant", "IRGA (LI-6400) on L3: Pn, gs, E",
      "4th leaf: chlorophyll a, b, carotenoids, anthocyanin, protein, RWC, MSI"],
     "Tian et al., 2021; Yu H. et al., 2025; Mishra et al., 2009", 13.5, 11)
strip(s2, i(6.08), i(0.5), GREEN, "Output: ",
      "plant DI and labels for every plant and date, confirmed pre-symptomatic groups, ASD spectra and plant parameters.")

# =================================================================== slide 3: image processing to plant features
s3 = new_slide("Net house – image processing: calibration to plant features", "\n".join([
    "NET HOUSE – IMAGE PROCESSING: FROM RAW IMAGES TO ONE ROW OF FEATURES PER PLANT AND DATE",
    "FIGURE (synthetic example of one pot): (1) RGB view of the upper leaf surface - only chlorotic patches are seen, because "
    "the white pustules form on the lower surface; (2) OSAVI from the calibrated MS bands; (3) crop mask - Otsu threshold "
    "computed from each image's own histogram; (4) thermal image on its own coarser pixels with the crop mask moved onto it; the edge pixels removed by the inner buffer are cyan and the faded pixels outside the mask are not used.",
    "WHY THE WHOLE PLANT (red box). White rust pustules form mainly on the lower (abaxial) leaf surface (Mishra et al., "
    "2009, disease scale; Dev et al., 2019), while the cameras look down at the upper surface. So the images record the "
    "overall change of the plant - colour, pigments, water and temperature of the whole canopy - and not the pustules "
    "themselves. White rust changes leaf biochemistry (protein, phenols, sugars; Mishra et al., 2009), and infected leaves "
    "lose chlorophyll and carotenoids before or with symptoms (Tian et al., 2021), which the plant-mean signal can show. "
    "Caution for the discussion: Veys et al. (2019) found that the mean spectrum of all plant tissue of oilseed rape did not "
    "change significantly early, because early infection covered about 15% of the leaf surface; the plant-mean signal in the "
    "latent period may therefore be weak.",
    "STEP 1 – CALIBRATION. MS: reflectance from the panel imaged in the session (empirical line; Aasen et al., 2018 - "
    "reference panels and the empirical line method; Veys et al., 2019 - white tile). RGB: fixed exposure and white balance "
    "(Zhang L. et al., 2019), channels scaled with the grey card (empirical line with grey panels for RGB cameras; Aasen et "
    "al., 2018). Thermal: radiometric image to temperature with emissivity 0.98 at the fixed distance (Baranowski et al., "
    "2015). ASD: reflectance relative to the white reference after dark-current correction, the same principle as R = (raw "
    "- dark) / (white - dark) of Luo et al. (2026).",
    "STEP 2 – CO-REGISTRATION. The five MS bands are aligned to each other. The 4 aluminium markers are found in the MS, RGB "
    "and thermal images and give a first-order polynomial transform between each pair of images. As in the field (Step B10.1, "
    "mask transfer), every image keeps its own pixels: it is the crop mask that is moved onto the RGB and the "
    "thermal pixel grids, with nearest neighbour, so no reflectance or temperature value is resampled or mixed. Leinonen and "
    "Jones (2004) overlaid visible and thermal images of potted plants with manually chosen control points (four were "
    "generally enough), a first-order polynomial warp and nearest-neighbour resampling onto the thermal image; Aasen et al. "
    "(2018) - images from separate sensors need co-registration.",
    "STEP 3 – CROP MASK, AND HOW THE THERMAL IMAGE IS MASKED. (a) Mask on the MS image: OSAVI (Rondeaux et al., 1996) from "
    "the calibrated 840 and 668 nm bands, then an Otsu threshold (Otsu, 1979) computed automatically from each image's own "
    "histogram; the largest connected region (the plant) is kept and small gaps are closed. Cloth, soil, pot rim, markers "
    "and panel fall outside the mask. Which crop? Veys et al. (2019) used OSAVI corrected by Otsu thresholding to remove the "
    "background of oilseed rape (Brassica napus, light leaf spot) plants imaged in a growth chamber - a Brassica crop, but "
    "not mustard white rust. No threshold value is taken from that paper: the Otsu threshold is found separately for every "
    "mustard image. Luo et al. (2026) removed the background of tobacco leaf images by thresholding, connected-component "
    "analysis (largest region kept) and morphological closing. (b) Mask moved onto the thermal image: the thermal image is "
    "first converted to temperature (Step 1). The MS mask is transferred onto the thermal pixel grid with the marker "
    "transform and nearest neighbour (Step 2); one thermal pixel (about 1.3 mm) covers about 2 x 2 MS pixels (about 0.7 mm). "
    "The mask and the temperature image are then multiplied, so only plant pixels keep a temperature. Zhang L. et al. (2019) "
    "did exactly this for maize: crop mask from an RGB index with Otsu, resampled to the thermal resolution with nearest "
    "neighbour (which produces no mixed pixels), then multiplied with the thermal image to give canopy temperature. "
    "They explain why the thermal image is not thresholded on its own: mixed pixels in the coarser thermal image bias "
    "canopy temperature, and a co-registered RGB or multispectral image masks non-canopy features better. (c) Inner "
    "buffer: thermal pixels on the leaf edge contain both leaf and the warmer cloth, soil or pot rim, and a small "
    "registration error moves the edge further, so the transferred mask is shrunk inward (morphological erosion) and "
    "these edge pixels are dropped. The buffer follows the field rule (Step B10.1: half a thermal-pixel diagonal plus the "
    "registration error), so it is a geometric rule of this study, not a value from another crop. Leinonen and Jones "
    "(2004) noted that the leaf pixels missed by their classification were mainly edge pixels mixed with the background; "
    "Zhang X. et al. (2024) found edge pixels the most confused because the black cloth reflects NIR through thin leaf "
    "edges. (d) Checks on every date: the mask outline is overlaid on the RGB and thermal images of a few pots, and the "
    "temperature histograms of pixels inside and outside the buffered mask are compared (plant cooler than the cloth and "
    "soil around midday), as in the field check of Step B10.1. The RGB image uses the same transferred mask.",
    "STEP 4 – PLANT FEATURES. One value per feature, plant and date = mean over the crop pixels (for thermal, the buffered crop pixels). MS: band means, indices, "
    "texture. RGB: colour indices, hue-saturation-value, texture. Thermal: mean, median, SD and percentiles of the crop "
    "pixels, maximum temperature difference (MTD), and the difference from the mean temperature of the healthy pots imaged "
    "in the same session (no T/RH logger is used, so the healthy pots are the reference for the day). ASD: plant spectrum = "
    "mean of the three leaves; bands, first derivative, red-edge parameters, continuum removal and indices. Papers: "
    "Baranowski et al. (2015) analysed the distribution of all pixel temperatures of leaves (mean, median and other "
    "statistics) against control leaves; Fei et al. (2023) used the average of all extracted pixel values of each plot for "
    "RGB, multispectral and thermal features; Mustafa et al. (2023) combined ASD FieldSpec 4 spectra with image-based "
    "traits of the same wheat ears.",
    "STEP 5 – SPLIT AND Z-SCORE. 15 test pots fixed before the first measurement: the 12 R3 inoculated pots (13-24, every "
    "treatment once) + healthy pots 4, 5 and 8; 33 training pots. All dates of a pot stay on one side; inner validation "
    "GroupKFold(3) by pot. Every feature z-scored once with the mean and SD of the training pots, applied unchanged to the "
    "test pots. Luo et al. (2026) split their data at leaf level before pixel sampling so that pixels of one leaf never fell "
    "in two subsets (leakage), and computed the z-score from the training set only, then applied it to validation and test.",
    "SAMPLES: 48 pots x 14 dates = 672 plant-dates (462 training, 210 test); post-symptomatic 480 (330/150); "
    "pre-symptomatic at most 144 (99/45); baseline 48 (33/15); physiology 192 (132/60).",
    "How to present: 'Calibrate, register, mask, average, split. The cameras see the upper surface, and white rust "
    "pustules are underneath, so we measure the overall change of the whole plant, one row per plant and date.'",
    refs("Mishra", "Dev", "Tian", "Veys", "Aasen", "ZhangL", "Baranowski", "Luo", "Leinonen", "Rondeaux", "Otsu",
         "ZhangX", "Fei", "Mustafa")]))
fw = i(9.25)
picture(s3, P15, X0, i(1.0), fw, "Synthetic pot image: RGB upper surface with chlorotic patches, OSAVI, Otsu crop mask, "
        "thermal image with the crop mask moved onto its pixels and the edge pixels dropped.")
f_h = int(fw * S15[1] / S15[0])
textbox(s3, X0, i(1.0) + f_h + i(0.04), fw, i(0.2), [[(
    "One pot (synthetic example): RGB → OSAVI → crop mask (Otsu, set per image) → mask on the thermal pixels, edge pixels out",
    10.5, False, True, "404040")]])
card(s3, X0 + fw + i(0.18), i(1.0), RIGHT - X0 - fw - i(0.18), f_h + i(0.26), RED, "Why the whole plant?",
     ["white pustules form on the lower leaf surface; the cameras see the upper surface",
      "so the overall change of the plant (colour, pigments, water, temperature) is detected"],
     "Mishra et al., 2009; Dev et al., 2019", 13.5, 11.5)
steps = [(BLUE, "1. Calibration", ["MS: reflectance panel", "RGB: grey card", "thermal: emissivity 0.98",
                                   "ASD: white reference, dark current"],
          "Aasen et al., 2018; Baranowski et al., 2015; Luo et al., 2026"),
         (BLUE, "2. Co-registration", ["MS bands aligned", "4 markers: 1st-order transform to RGB and thermal",
                                       "mask moved to each image (nearest neighbour); values not resampled"],
          "Leinonen and Jones, 2004; Zhang L. et al., 2019"),
         (GREEN, "3. Crop mask", ["MS: OSAVI + Otsu, set per image (used for oilseed rape)",
                                  "largest region kept; gaps closed", "thermal: mask × temperature; mask shrunk inward, edge pixels out"],
          "Veys et al., 2019; Luo et al., 2026; Zhang L. et al., 2019"),
         (GREEN, "4. Plant features", ["mean of the crop pixels", "MS, RGB: indices, colour, texture",
                                       "thermal: statistics, MTD, ΔT to healthy pots", "ASD: mean of 3 leaves"],
          "Baranowski et al., 2015; Fei et al., 2023; Mustafa et al., 2023"),
         (GOLD, "5. Split + z-score", ["test pots 13–24 + 4, 5, 8", "GroupKFold(3) by pot",
                                       "one z-score (training pots)", "462 / 210 plant-dates"], "Luo et al., 2026")]
gap = i(0.24); sw = (WALL - 4 * gap) // 5; sy = i(1.0) + f_h + i(0.38); sh_ = i(5.96) - sy
for k, (col, head, body, ref) in enumerate(steps):
    x = X0 + k * (sw + gap)
    card(s3, x, sy, sw, sh_, col, head, body, ref, 13.5, 11)
    if k < 4:
        arrow(s3, x + sw + 18288, sy + sh_ // 2, x + sw + gap - 18288, sy + sh_ // 2)
strip(s3, i(6.08), i(0.5), GREEN, "Output: ",
      "four feature tables (RGB, MS, thermal, ASD), one row per plant and date, split by pot and z-scored once.")

# =================================================================== slide 4: analysis
s4 = new_slide("Net house – analysis and comparison with the field", "\n".join([
    "NET HOUSE – ANALYSIS (OBJECTIVES 1-3), PLANT PARAMETERS AND COMPARISON WITH THE FIELD",
    "RULES. All selection, tuning and model choice on the 33 training pots; the 15 test pots used once, z-scored with the "
    "stored training constants (Luo et al., 2026: split by the true sampling unit before sampling, scaling from the "
    "training set only). Machine learning only: 330 post-symptomatic training plant-dates are too few for deep networks.",
    "BOX 1 – OBJECTIVE 1. (1) Mean responses of healthy and inoculated plants for every sensor by date and DI class, with "
    "t-tests per feature and date. (2) Sensitive ASD regions: correlation of reflectance and first derivative with DI, and "
    "continuum-removed spectra by grade. (3) Selection per sensor on the training pots: relevance (|r| with DI, ReliefF; "
    "Kira and Rendell, 1992) -> redundancy filter |r| > 0.9 -> VIF < 10. (4) Physiology related to DI and to the selected "
    "features. Papers: Mahlein et al. (2013) - disease-specific indices from RELIEF-F-weighted bands of ASD spectra of "
    "glasshouse sugar beet in pots; Tian et al. (2021) - disease-specific spectral features of pot-grown rice by t-test, "
    "then SFFS; Lin et al. (2024) - a feature was removed when its Pearson correlation with a better feature was > 0.9; "
    "Shukla et al. (2023) - sensitive bands of mustard leaves from correlation of reflectance and derivatives with the grade "
    "and from continuum removal.",
    "BOX 2 – OBJECTIVE 2. Post-symptomatic plant-dates. 15 sensor sets = every combination of the four sources: RGB, MS, "
    "thermal and ASD (plant spectrum). Tasks A, B, C. SVM/SVR, random forest, k-NN, PLS-DA/PLSR, each with SFFS (<= 10 "
    "features; Pudil et al., 1994) and GroupKFold(3) by pot. Feature-level fusion (join the z-scores of the selected "
    "features, VIF < 10 again) and decision-level fusion (voting, stacking). Test once on the test pots: accuracy, kappa, "
    "macro-F1; R2, RMSE; bootstrap 95% intervals. SHAP of the best model per task (as field Step 2.8). Papers: Mahlein et al. "
    "(2019) - thermal, fluorescence and hyperspectral imaging of wheat in pots, each sensor and each combination classified "
    "by SVM; Mustafa et al. (2023) - ASD hyperspectral, fluorescence and image traits of pot-grown wheat fused, ML-SFFS for "
    "the best combination; Feng et al. (2022) - hyperspectral indices, thermal and texture features fused with PLSR, random "
    "forest and SVR; Luo et al. (2026) - SHAP to explain the contribution of the selected wavelengths.",
    "BOX 3 – OBJECTIVE 3. On 2, 5, 8 DAI, healthy plants vs infected plants in the latent period (confirmed by microscopy or "
    "PCR, no pustules). Two baseline corrections with DAI -1: healthy baseline (ratio of the healthy means at DAI -1 and on "
    "the date, per variety, healthy training pots) and own baseline (change from the plant's own DAI -1 value); each "
    "z-scored once and analysed separately; the better one (inner-fold AUC) is kept. Earliest detection day: first DAI on "
    "which the predicted probability differs between infected and healthy test plants (Welch t-test, p < 0.05). Papers: "
    "Veys et al. (2019) - light leaf spot detected in whole oilseed rape plants imaged from above, 92% at 12 DAI, 13 days "
    "before symptoms; Lv et al. (2023) - spectra of each date divided by the baseline ratio of the healthy means before "
    "asymptomatic detection; Terentev et al. (2023) - inoculated and control wheat classified day by day with SVM, 97-100% "
    "from the fourth DAI; Tian et al. (2021) - SFFS model for each DAI from the asymptomatic stage.",
    "BOX 4 – PLANT PARAMETERS FROM SENSORS. 10 parameters x 4 dates = 192 plant-dates (132 / 60). PLSR and random forest "
    "from the selected features of each sensor and the fused sets; R2, RMSE and RMSE % on the test pots. Papers: "
    "Maimaitijiang et al. (2017) - chlorophyll, nitrogen, LAI and biomass of soybean estimated from fused RGB, "
    "multispectral and thermal data; Tian et al. (2021) - leaf pigments and water related to spectra of infected rice; Yu "
    "H. et al. (2025) - photosynthetic parameters measured with ASD spectra and used together for early detection.",
    "BOX 5 – PLANT VS FIELD VS LEAF. Selected bands (within +-10 nm), best sensor and fusion, earliest detection day and "
    "physiology-DI correlations compared between plants (net house), canopy (UAV) and leaves (ASD) - compared, not "
    "pooled. Papers: Abdulridha et al. (2019) - the water index and ARI/TCARI 1 detected citrus canker both in the "
    "laboratory and in the grove; Mahlein et al. (2013) - indices developed on glasshouse leaves were applied to field "
    "canopy data and to hyperspectral images; Zhang X. et al. (2024) - models from detached leaves did poorly on whole "
    "plants (leaf angle and distance), so levels are compared rather than transferred.",
    "How to present: 'Same three objectives as the field, on plants: select, detect and grade with single and fused "
    "sensors, and detect confirmed latent infections on 2, 5, 8 DAI; then compare with canopy and leaf results.'",
    refs("Luo", "Kira", "Mahlein13", "Tian", "Lin", "Shukla", "Pudil", "Mahlein", "Mustafa", "Feng", "Veys", "Lv",
         "Terentev", "Maimaitijiang", "YuH", "Abdulridha", "ZhangX")]))
strip(s4, i(1.0), i(0.42), GREYB, "Rules: ",
      "selection and fitting on the 33 training pots · 15 test pots used once · machine learning only (Luo et al., 2026)",
      pt=12)
w3 = (WALL - 2 * i(0.2)) // 3
x3 = [X0 + k * (w3 + i(0.2)) for k in range(3)]
y1, h1 = i(1.55), i(2.38)
card(s4, x3[0], y1, w3, h1, GREEN, "Objective 1 – characterise and select",
     ["healthy vs inoculated responses per sensor, date and DI class; t-tests",
      "sensitive ASD regions: r of reflectance and 1st derivative with DI; continuum removal",
      "per sensor: relevance (|r|, ReliefF) → |r| > 0.9 → VIF < 10"],
     "Mahlein et al., 2013; Tian et al., 2021; Lin et al., 2024; Shukla et al., 2023", 13.5, 11)
card(s4, x3[1], y1, w3, h1, BLUE, "Objective 2 – detect and grade",
     ["12–75 DAI; Tasks A, B, C; 15 sets of RGB, MS, thermal, ASD",
      "SVM/SVR, RF, k-NN, PLS; SFFS ≤ 10; GroupKFold(3) by pot",
      "feature- and decision-level fusion; SHAP of the best model",
      "test once: accuracy, kappa, F1; R², RMSE"],
     "Mahlein et al., 2019; Mustafa et al., 2023; Feng et al., 2022; Luo et al., 2026", 13.5, 11)
card(s4, x3[2], y1, w3, h1, PURPLE, "Objective 3 – pre-symptomatic detection",
     ["2, 5, 8 DAI: healthy vs infected (microscopy / PCR), no pustules",
      "healthy and own baseline (DAI −1), each z-scored once and analysed separately; better one kept",
      "earliest day: predicted probability, infected vs healthy test plants (Welch t, p < 0.05)"],
     "Veys et al., 2019; Lv et al., 2023; Terentev et al., 2023; Tian et al., 2021", 13.5, 11)
w2 = (WALL - i(0.2)) // 2
y2 = y1 + h1 + i(0.13); h2 = i(5.96) - y2
card(s4, X0, y2, w2, h2, GOLD, "Plant parameters from sensors",
     ["10 parameters × 4 dates = 192 plant-dates (132 training / 60 test)",
      "PLSR and random forest from the selected features of each sensor and the fused sets",
      "test: R², RMSE, RMSE % of mean; best sensor set per parameter"],
     "Maimaitijiang et al., 2017; Tian et al., 2021; Yu H. et al., 2025", 13.5, 11)
card(s4, X0 + w2 + i(0.2), y2, w2, h2, RED, "Plant vs field vs leaf",
     ["selected bands (± 10 nm), best sensor and fusion per task, earliest detection day, physiology–DI correlations",
      "plant (net house) vs canopy (UAV) vs leaf (ASD): compared, not pooled"],
     "Abdulridha et al., 2019; Mahlein et al., 2013; Zhang X. et al., 2024", 13.5, 11)
strip(s4, i(6.08), i(0.5), GREEN, "Output: ",
      "plant-level sensor responses under controlled infection, compared with the field (canopy) and leaf results.")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
