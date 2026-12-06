# Builds 4 detailed net-house (pot study, plant level) slides in the style of the 2026-27 advisory-committee deck:
#   1 experiment, inoculation and imaging set-up   2 ground data on each date
#   3 image processing to plant features             4 analysis (Objectives 1-3) and comparison with the field
# Method details follow Part N of the methodology (v3); design values (sowing, inoculation date, 14 dates,
# physiology dates) follow deck slides 15-16. Figures 14 and 15 of the methodology docx are used as the visuals.
# Usage: python build_nethouse_slides.py <advisory_deck.pptx> <methodology_v3.docx> <output.pptx>
import sys, copy, io, zipfile, tempfile, os
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

SRC, DOCX, OUT = sys.argv[1:4]
FONT, INK, LINE, CITE = "Times New Roman", "1A1A1A", "595959", "2F5D8A"
PURPLE = ("EFE7F6", "5B2C83"); GOLD = ("FFF4D9", "8A6100"); GREEN = ("E8F3E9", "2E7D32")
BLUE = ("E3EDF7", "1F4E79"); RED = ("F9E7E7", "B03A2E"); GREYB = ("F5F7FB", "1F3864")
IN = 914400
X0, WALL = 365760, 11457432
RIGHT = X0 + WALL


def i(v):
    return int(v * IN)


# ------------------------------------------------------------------ figures from the methodology docx
tmp = tempfile.mkdtemp()
with zipfile.ZipFile(DOCX) as z:
    f14 = Image.open(io.BytesIO(z.read("word/media/image14.png"))).convert("RGB")   # Figure 14: set-up
    f15 = Image.open(io.BytesIO(z.read("word/media/image15.png"))).convert("RGB")   # Figure 15: one pot image
d = ImageDraw.Draw(f14)
fnt = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 28)
for (x0, y0, x1, y1), text in (((222, 90, 772, 135), "(a) Droplet inoculation and polythene cover"),
                               ((1260, 26, 1808, 71), "(b) Imaging the plant from above (nadir)")):
    d.rectangle((x0, y0, x1, y1), fill="white")
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, fill="black", font=fnt, anchor="mm")
f14 = f14.crop((0, 8, f14.width, 872))
f15 = f15.crop((0, 22, 2745, 718))                                   # panels 1-4; panel 5 is redrawn as a card
P14, P15 = os.path.join(tmp, "fig14.png"), os.path.join(tmp, "fig15.png")
f14.save(P14, optimize=True); f15.save(P15, optimize=True)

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


def cell(c, text, size=11, bold=False, color=INK, fill="FFFFFF", align=PP_ALIGN.LEFT):
    c.text = ""
    p = c.text_frame.paragraphs[0]; p.alignment = align
    runs(p, [(text, size, bold, False, color)])
    c.text_frame.word_wrap = True; c.vertical_anchor = MSO_ANCHOR.MIDDLE
    c.margin_left = c.margin_right = Emu(64008); c.margin_top = c.margin_bottom = Emu(18288)
    c.fill.solid(); c.fill.fore_color.rgb = rgb(fill)
    tcPr = c._tc.get_or_add_tcPr()
    fillel = tcPr.find(qn("a:solidFill"))
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = etree.Element(qn(tag), w="6350")
        sf = etree.SubElement(ln, qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr"), val="BFBFBF")
        fillel.addprevious(ln)


def table(slide, x, y, widths, rows, row_h, size=11, head_fill="1F3864"):
    gf = slide.shapes.add_table(len(rows), len(widths), Emu(x), Emu(y), Emu(sum(widths)), Emu(row_h * len(rows)))
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        tblPr.remove(sid)
    for k, w in enumerate(widths):
        tbl.columns[k].width = Emu(w)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Emu(row_h)
        for j, v in enumerate(row):
            if r == 0:
                cell(tbl.cell(r, j), v, size, True, "FFFFFF", head_fill, align=PP_ALIGN.CENTER)
            else:
                cell(tbl.cell(r, j), v, size, j == 0, "1F3864" if j == 0 else INK, "FFFFFF" if r % 2 else "F5F7FB")
    return gf


def picture(slide, path, x, y, w, alt):
    pic = slide.shapes.add_picture(path, Emu(x), Emu(y), width=Emu(w))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    pic.line.color.rgb = rgb("BFBFBF"); pic.line.width = Emu(6350)
    return pic


REF = {
    "Aasen": "Aasen, H., Honkavaara, E., Lucieer, A., Zarco-Tejada, P.J. (2018). Quantitative remote sensing at ultra-high resolution with UAV spectroscopy: a review of sensor technology, measurement procedures, and data correction workflows. Remote Sensing 10, 1091.",
    "Abdulridha": "Abdulridha, J., Batuman, O., Ampatzidis, Y. (2019). UAV-based remote sensing technique to detect citrus canker disease utilizing hyperspectral imaging and machine learning. Remote Sensing 11(11), 1373.",
    "Baranowski": "Baranowski, P., Jedryczka, M., Mazurek, W., Babula-Skowronska, D., Siedliska, A., Kaczmarek, J. (2015). Hyperspectral and thermal imaging of oilseed rape (Brassica napus) response to fungal species of the genus Alternaria. PLoS ONE 10(3), e0122913.",
    "Bijlwan": "Bijlwan, A., Ranjan, R., Singh, M., Purohit, R., Nath, A.J., Chakravarty, S. (2025). Predicting crop disease severity using real time weather variability through machine learning algorithms. Scientific Reports 15, 34767.",
    "Bohnenkamp": "Bohnenkamp, D., Behmann, J., Mahlein, A.-K. (2019). In-field detection of yellow rust in wheat on the ground canopy and UAV scale. Remote Sensing 11(21), 2495.",
    "Calderon": "Calderón, R., Navas-Cortés, J.A., Lucena, C., Zarco-Tejada, P.J. (2013). High-resolution airborne hyperspectral and thermal imagery for early detection of Verticillium wilt of olive using fluorescence, temperature and narrow-band spectral indices. Remote Sensing of Environment 139, 231–245.",
    "Chen": "Chen, H., Han, Y., Liu, Y., Liu, D., Jiang, L., Huang, K., Wang, H., Guo, L., Wang, X., Wang, J., Xue, W. (2023). Classification models for Tobacco Mosaic Virus and Potato Virus Y using hyperspectral and machine learning techniques. Frontiers in Plant Science 14, 1211617.",
    "Chou": "Chou, H.-M., Bundock, N., Rolfe, S.A., Scholes, J.D. (2000). Infection of Arabidopsis thaliana leaves with Albugo candida (white blister rust) causes a reprogramming of host metabolism. Molecular Plant Pathology 1(2), 99–113.",
    "Conn": "Conn, K.L., Tewari, J.P., Awasthi, R.P. (1990). A disease assessment key for Alternaria blackspot in rapeseed and mustard. Canadian Plant Disease Survey 70(1), 19–22.",
    "Dev": "Dev, D., Daniel, G.R., Upadhyay, P., Tewari, A.K. (2019). Pathogenicity diversity in Albugo candida isolates causing white rust disease in rapeseed-mustard. International Journal of Current Microbiology and Applied Sciences 8(12), 621–627.",
    "Fei": "Fei, S., Hassan, M.A., Xiao, Y., Su, X., Chen, Z., Cheng, Q., Duan, F., Chen, R., Ma, Y. (2023). UAV-based multi-sensor data fusion and machine learning algorithm for yield prediction in wheat. Precision Agriculture 24, 187–212.",
    "Feng": "Feng, Z., Song, L., Duan, J., He, L., Zhang, Y., Wei, Y., Feng, W. (2022). Monitoring wheat powdery mildew based on hyperspectral, thermal infrared, and RGB image data fusion. Sensors 22(1), 31.",
    "Kira": "Kira, K., Rendell, L.A. (1992). A practical approach to feature selection. Proceedings of the Ninth International Workshop on Machine Learning, 249–256.",
    "Leinonen": "Leinonen, I., Jones, H.G. (2004). Combining thermal and visible imagery for estimating canopy temperature and identifying plant stress. Journal of Experimental Botany 55(401), 1423–1431.",
    "Lin": "Lin, F., Li, B., Zhou, R., Chen, H., Zhang, J. (2024). Early detection of rice sheath blight using hyperspectral remote sensing. Remote Sensing 16, 2047.",
    "Liu": "Liu, Y., Liu, G., Sun, H., An, L., Zhao, R., Liu, M., Tang, W., Li, M., Yan, X., Ma, Y., Zhao, F. (2024). Exploring multi-features in UAV based optical and thermal infrared images to estimate disease severity of wheat powdery mildew. Computers and Electronics in Agriculture 225, 109285.",
    "Lv": "Lv, Z., Meng, R., Chen, G., Zhao, F., Xu, B., Zhao, Y., Huang, Z., Zhou, L., Zeng, L., Yan, J. (2023). Combining multiple spectral enhancement features for improving spectroscopic asymptomatic detection and symptomatic severity classification of southern corn leaf blight. Precision Agriculture 24, 1593–1618.",
    "Ma": "Ma, J., Wu, P., Guo, S., Lin, Y., Yu, F., Liu, T. (2026). Early detection of rice blast disease using a dual transformer network (DT-EDNet) based on hyperspectral imaging and multi-feature fusion. IAENG International Journal of Applied Mathematics 56(11), 5380–5398.",
    "Mahlein13": "Mahlein, A.-K., Rumpf, T., Welke, P., Dehne, H.-W., Plümer, L., Steiner, U., Oerke, E.-C. (2013). Development of spectral indices for detecting and identifying plant diseases. Remote Sensing of Environment 128, 21–30.",
    "Mahlein": "Mahlein, A.-K., Alisaac, E., Al Masri, A., Behmann, J., Dehne, H.-W., Oerke, E.-C. (2019). Comparison and combination of thermal, fluorescence, and hyperspectral imaging for monitoring fusarium head blight of wheat on spikelet scale. Sensors 19(10), 2281.",
    "Maimaitijiang": "Maimaitijiang, M., Ghulam, A., Sidike, P., Hartling, S., Maimaitiyiming, M., Peterson, K., Shavers, E., Fishman, J., Peterson, J., Kadam, S., Burken, J., Fritschi, F. (2017). Unmanned aerial system (UAS)-based phenotyping of soybean using multi-sensor data fusion and extreme learning machine. ISPRS Journal of Photogrammetry and Remote Sensing 134, 43–58.",
    "Mishra": "Mishra, K.K., Kolte, S.J., Nashaat, N.I., Awasthi, R.P. (2009). Pathological and biochemical changes in Brassica juncea (mustard) infected with Albugo candida (white rust). Plant Pathology 58(1), 80–86.",
    "Oerke": "Oerke, E.-C., Steiner, U., Dehne, H.-W., Lindenthal, M. (2006). Thermal imaging of cucumber leaves affected by downy mildew and environmental conditions. Journal of Experimental Botany 57(9), 2121–2132.",
    "Otsu": "Otsu, N. (1979). A threshold selection method from gray-level histograms. IEEE Transactions on Systems, Man, and Cybernetics 9(1), 62–66.",
    "Pandey": "Pandey, P., Tewari, A.K., Awasthi, R.P. (2013). Morphological and pathogenic variability of Albugo candida isolates causing white rust in rapeseed-mustard. The Bioscan 8(3), 835–838.",
    "Pudil": "Pudil, P., Novovičová, J., Kittler, J. (1994). Floating search methods in feature selection. Pattern Recognition Letters 15(11), 1119–1125.",
    "Shukla": "Shukla, K.K., Birah, A., Nigam, R., Kanojia, A.K., Khokhar, M.K., Bhattacharya, B.K., Chander, S. (2023). Selection of sensitive bands for assessing Alternaria blight disease severity grades in mustard crops using hyperspectral reflectance. Journal of Agrometeorology 25(2), 274–279.",
    "Terentev": "Terentev, A., Badenko, V., Shaydayuk, E., Emelyanov, D., Eremenko, D., Klabukov, D., Fedotov, A., Dolzhenko, V. (2023). Hyperspectral remote sensing for early detection of wheat leaf rust caused by Puccinia triticina. Agriculture 13(6), 1186.",
    "Tian": "Tian, L., Xue, B., Wang, Z., Li, D., Yao, X., Cao, Q., Zhu, Y., Cao, W., Cheng, T. (2021). Spectroscopic detection of rice leaf blast infection from asymptomatic to mild stages with integrated machine learning and feature selection. Remote Sensing of Environment 257, 112350.",
    "Veys": "Veys, C., Chatziavgerinos, F., AlSuwaidi, A., Hibbert, J., Hansen, M., Bernotas, G., Smith, M., Yin, H., Rolfe, S., Grieve, B. (2019). Multispectral imaging for presymptomatic analysis of light leaf spot in oilseed rape. Plant Methods 15, 4.",
    "Woebbecke": "Woebbecke, D.M., Meyer, G.E., Von Bargen, K., Mortensen, D.A. (1995). Color indices for weed identification under various soil, residue, and lighting conditions. Transactions of the ASAE 38(1), 259–269.",
    "YuH": "Yu, H., Li, X., Yu, Y., Sui, Y., Zhang, J., Zhang, L., et al. (2025). A dual-branch multimodal model for early detection of rice sheath blight: fusing spectral and physiological signatures. Computers and Electronics in Agriculture 231, 110031.",
    "Yue": "Yue, J., Yang, G., Tian, Q., Feng, H., Xu, K., Zhou, C. (2019). Estimate of winter-wheat above-ground biomass based on UAV ultrahigh-ground-resolution image textures and vegetation indices. ISPRS Journal of Photogrammetry and Remote Sensing 150, 226–244.",
    "ZhangL": "Zhang, L., Niu, Y., Zhang, H., Han, W., Li, G., Tang, J., Peng, X. (2019). Maize canopy temperature extracted from UAV thermal and RGB imagery and its application in water stress monitoring. Frontiers in Plant Science 10, 1270.",
    "ZhangX": "Zhang, X., Vinatzer, B.A., Li, S. (2024). Hyperspectral imaging analysis for early detection of tomato bacterial leaf spot disease. Scientific Reports 14, 27666.",
    "Zhu": "Zhu, H., Chu, B., Zhang, C., Liu, F., Jiang, L., He, Y. (2017). Hyperspectral imaging for presymptomatic detection of tobacco disease with successive projections algorithm and machine-learning classifiers. Scientific Reports 7, 4125.",
}


def refs(*keys):
    return "\nREFERENCES\n" + "\n".join(REF[k] for k in sorted(keys, key=lambda k: REF[k]))


# =================================================================== slide 1: experiment, inoculation and imaging set-up
s1 = new_slide("Net house – experiment, inoculation and imaging set-up", "\n".join([
    "NET HOUSE (POT STUDY, PLANT LEVEL) – EXPERIMENT, INOCULATION AND IMAGING SET-UP",
    "Why a net-house study: the three objectives of the field are repeated on single plants in pots. Moisture can be kept "
    "high after inoculation, so white rust is induced reliably; the inoculation date is exact, there is no outside inoculum and "
    "no fungicide, so the healthy and inoculated plants differ only by the inoculum. Every sample is one plant, so the sensor "
    "response to white rust is seen without field variation, and the plant results can later be compared with the canopy (UAV) "
    "and leaf (ASD) results.",
    "BOX 1 – DESIGN. 48 pots, one plant per pot (4-5 seeds sown, thinned to one plant about 2 weeks after sowing). The 12 "
    "treatments of the field (4 sowing dates D1-D4: 26 Nov, 3 Dec, 10 Dec and 17 Dec 2026 x 3 varieties: PM 26, Pusa Vijay, "
    "PM 37). 36 inoculated pots (3 replications, R1-R3) in the inoculated compartment and 12 healthy pots (one per treatment) "
    "in a separate isolation compartment, so that spores cannot reach them. Same pot size, soil mix, irrigation and fertiliser "
    "for all pots; no fungicide on any pot. Following: Mishra et al. (2009) - inoculated and uninoculated potted Brassica "
    "juncea plants with Albugo candida; Baranowski et al. (2015) - one oilseed rape plant per pot for hyperspectral and "
    "thermal imaging; Veys et al. (2019) - 18 inoculated and 5 mock-inoculated oilseed rape plants imaged in pots.",
    "BOX 2 – INOCULATION. 6 January 2027, late afternoon. Zoosporangial suspension of the Delhi isolate, 1.5 x 10^5 "
    "zoosporangia per mL (haemocytometer count), kept cool for about 4 h so that zoospores are released (Pandey et al., "
    "2013). 10-microlitre droplets on the upper (adaxial) surface of every fully expanded leaf, the same number of droplets "
    "on every leaf; the healthy plants receive droplets of sterile water in their own compartment, so handling and leaf "
    "wetness are the same. Plants covered with transparent polythene on a frame (sheet not touching the leaves) for 3 days, "
    "RH 80-90% and about 19 C; temperature and RH logged every 30 min. Mishra et al. (2009) used exactly this method on "
    "potted B. juncea (10-microlitre droplets, 80-90% RH, 19 C, 3 days; incubation period 10-13 days); Dev et al. (2019) kept "
    "inoculated plants above 90% RH for 72 h and saw symptoms 10-15 days after inoculation. If fewer than half of the "
    "inoculated plants show pustules by 19 DAI, inoculation is repeated and DAI counted from the new date.",
    "BOX 3 – DATES. 14 data dates: DAI -1 (5 Jan, baseline before inoculation); 2, 5 and 8 DAI (latent period - plants "
    "infected but without pustules); 12 DAI and then every 7 days to 75 DAI (22 Mar, post-symptomatic), the same intervals "
    "as the UAV flights. Repeated imaging of the same inoculated and healthy plants from a few days after inoculation "
    "follows Veys et al. (2019; scans 3-31 DAI) and Terentev et al. (2023; day-by-day comparison of inoculated and control "
    "plants).",
    "FIGURE (methodology Figure 14). (a) droplet inoculation under the polythene cover with the T/RH logger; (b) the imaging "
    "stand: RGB, multispectral (MX) and thermal (TIR) cameras mounted together on a boom, and the hyperspectral line "
    "scanner moved along the boom; lenses 1.0 m above the highest leaf (raised as the plant grows, measured with a ruler); "
    "(c) top view of one image: black matte cloth, reflectance panel, grey card and 4 aluminium-foil markers at the corners "
    "of a fixed square around the pot (camera footprint about 0.8 x 0.8 m).",
    "Why this scene: a fixed distance keeps the pixel size the same on all dates, so colour and texture stay comparable "
    "(texture depends on pixel size; Yue et al., 2019). The background changes measured reflectance; a black background gave "
    "the most consistent results (Zhang X. et al., 2024) and separates easily from the plant in the crop mask. The panel and "
    "grey card in every image allow radiometric calibration; the 4 markers are control points to register the cameras "
    "(Leinonen and Jones, 2004). Whole plants imaged from above as in Veys et al. (2019).",
    "SENSOR TABLE. RGB digital camera (pixel about 0.3 mm at 1.0 m; fixed exposure and white balance on all dates; grey card "
    "for colour). MicaSense RedEdge-MX, 5 bands (about 0.7 mm; reflectance panel; the downwelling light sensor is not used "
    "under the net because the net shades it unevenly). FLIR thermal camera (about 1.3 mm; switched on 15 min before the "
    "first image; emissivity 0.98; air temperature and RH recorded at canopy height - as Baranowski et al., 2015). Headwall "
    "Nano-Hyperspec line scanner 400-1000 nm (moved along the boom at constant speed, one scan per plant, panel inside the "
    "scan, dark scan with the lens covered at the start and after every 12 pots). ASD FieldSpec with the contact probe "
    "(own light source, so independent of net-house light): leaves L3, L5 and the lowest green leaf (LL), 2 readings per "
    "leaf.",
    "Session routine: leaves dry (no droplets or dew); images 11:00-13:00 h in the same pot order on every date; panel imaged "
    "alone at the start, after every 12 pots and at the end, with air temperature and RH; file names = pot, date, camera. "
    "Checks: four images per plant and date, sharp, all markers visible; lens height written down for every date.",
    "How to present: 'Each plant is a sample. 36 inoculated and 12 healthy plants, inoculated by droplets on 6 January and "
    "kept humid for 3 days. On 14 dates every plant is imaged from 1.0 m with four cameras on a fixed black scene with a "
    "panel, grey card and markers, and three leaves are read with the ASD contact probe.'",
    refs("Mishra", "Baranowski", "Veys", "Pandey", "Dev", "Terentev", "Yue", "ZhangX", "Leinonen")]))
lw = i(3.6)
c1 = [(GREEN, "Design",
       ["48 pots, one plant per pot; 12 treatments (D1–D4 × PM 26, Pusa Vijay, PM 37)",
        "36 inoculated (R1–R3) + 12 healthy in an isolation compartment; no fungicide"],
       "Mishra et al., 2009; Baranowski et al., 2015"),
      (RED, "Inoculation (6 Jan 2027)",
       ["10-µL droplets, 1.5 × 10⁵ zoosporangia mL⁻¹, upper leaf surface; healthy: water droplets",
        "polythene 3 days, RH 80–90%, ~19 °C; T/RH logger every 30 min"],
       "Mishra et al., 2009; Dev et al., 2019"),
      (PURPLE, "Dates (14)",
       ["DAI −1 (5 Jan): baseline", "2, 5, 8 DAI: latent period (no pustules)",
        "12 DAI, then every 7 days to 75 DAI"],
       "Veys et al., 2019; Terentev et al., 2023")]
ch, cg = i(1.6), i(0.075)
for k, (col, head, body, ref) in enumerate(c1):
    card(s1, X0, i(1.0) + k * (ch + cg), lw, ch, col, head, body, ref, 14, 11.5)
rx = X0 + lw + i(0.2); rw = RIGHT - rx
picture(s1, P14, rx, i(1.0), rw, "Methodology Figure 14: (a) droplet inoculation under a polythene cover; (b) imaging stand "
        "with RGB, MX, thermal and hyperspectral cameras 1.0 m above the plant; (c) top view with black cloth, panel and markers.")
pic_h = int(rw * f14.height / f14.width)
textbox(s1, rx, i(1.0) + pic_h + i(0.04), rw, i(0.42), [
    [("Same scene on every date: ", 11, True, False, "1F3864"),
     ("black cloth · reflectance panel · grey card · 4 markers · lenses 1.0 m above the highest leaf",
      11, False, False, INK)],
    [("(Veys et al., 2019; Zhang X. et al., 2024; Yue et al., 2019; Leinonen and Jones, 2004)", 10.5, False, True, CITE)]])
ty = i(1.0) + pic_h + i(0.5)
table(s1, rx, ty, [i(1.22), i(2.78), i(1.08), rw - i(5.08)],
      [["Sensor", "Instrument", "Pixel (1.0 m)", "Settings"],
       ["RGB", "digital camera", "~0.3 mm", "fixed exposure and white balance; grey card"],
       ["Multispectral", "MicaSense RedEdge-MX, 5 bands", "~0.7 mm", "reflectance panel (no sunlight sensor)"],
       ["Thermal", "FLIR", "~1.3 mm", "on 15 min before; emissivity 0.98; air T, RH"],
       ["Hyperspectral", "Headwall Nano-Hyperspec, 400–1000 nm", "line scan", "constant speed; panel in scan; dark scan"],
       ["Leaf spectra", "ASD FieldSpec, contact probe", "leaf", "L3, L5, LL; 2 readings per leaf"]],
      i(0.285), 11)
strip(s1, i(6.08), i(0.5), GREEN, "Output: ",
      "raw images of every plant from four cameras and ASD leaf spectra on 14 dates, under controlled infection.")

# =================================================================== slide 2: ground data on each date
s2 = new_slide("Net house – ground data on each date", "\n".join([
    "NET HOUSE – GROUND DATA ON EACH DATE: TIMELINE, ORDER OF WORK, GRADING, LABELS, CONFIRMATION, ASD AND PHYSIOLOGY",
    "TIMELINE (top; spacing not to scale). 14 data dates from 5 Jan (DAI -1) to 22 Mar 2027 (75 DAI). Images (RGB, MX, "
    "thermal, hyperspectral), ASD leaf spectra and visual grading on all 14 dates. Confirmation leaves on 2, 5 and 8 DAI "
    "(C). Physiology - IRGA and the biochemical parameters - on 8, 19, 40 and 61 DAI (P), as in the net-house timeline "
    "(slide 16).",
    "ORDER OF WORK ON EACH DATE (always the same, so measurements do not disturb each other): (1) 09:00-10:45 h, on "
    "physiology dates only, gas exchange with the IRGA (LI-6400) on leaf L3; (2) 11:00-13:00 h, images of every plant with "
    "the four cameras in the same pot order, leaves undisturbed; (3) ASD readings of the three leaves L3, L5, LL; (4) grading "
    "of all green leaves - leaves are turned over, so grading comes after imaging and ASD; (5) destructive leaf samples last "
    "(confirmation leaf on 2, 5, 8 DAI; 4th leaf from the top for the laboratory on physiology dates). Mahlein et al. (2019) "
    "made thermal, fluorescence and hyperspectral measurements one after another on the same day at a fixed time under "
    "controlled conditions.",
    "BOX 1 – PLANT DISEASE INDEX. Every green leaf is graded on the 0-9 scale (0, 1-5, 6-10, 11-25, 26-50, > 50% leaf area "
    "with pustules; area diagrams of Conn et al., 1990), looking at both surfaces with a 10x hand lens, because blisters can "
    "appear first on the lower surface (Chou et al., 2000). Plant DI (%) = sum(grade x number of leaves) / (9 x number of "
    "leaves graded) x 100 - the formula of Mishra et al. (2009) for white rust of B. juncea and the same as in the field, so "
    "plant and field DI are comparable.",
    "BOX 2 – LABELS. Post-symptomatic dates (12-75 DAI): Task A = healthy (DI = 0) vs diseased (DI > 0); Task B = DI class "
    "(field limits; classes with < 5% of samples merged); Task C = DI (%) as a continuous value. Pre-symptomatic dates (2, 5, "
    "8 DAI): healthy vs infected plants in the latent period. Labelling healthy and asymptomatic-infected samples follows "
    "Tian et al. (2021, rice leaf blast) and Lv et al. (2023, southern corn leaf blight), who labelled inoculated samples as "
    "infected at the asymptomatic stage and kept clean control samples as healthy.",
    "BOX 3 – CONFIRMATION OF INFECTION. On 2, 5 and 8 DAI one leaf per plant is taken and checked by microscopy or PCR. "
    "Infected (latent) = inoculated plant with a positive test and no pustules yet on that date. Healthy = plant of the "
    "healthy compartment with a negative test and no pustules on any date. Plants that do not meet either rule are not used "
    "in the pre-symptomatic set. This makes 'pre-symptomatic' mean infected but symptomless, not just inoculated. Chou et al. "
    "(2000) showed that A. candida changes the host leaf (sugars up, photosynthetic genes down) from 6 DAI, before blisters "
    "at 8 DAI; Zhang X. et al. (2024) confirmed infection in mock-controlled tomato plants by in-planta pathogen counts "
    "before relating spectra to infection.",
    "BOX 4 – ASD LEAF SPECTRA. ASD FieldSpec with the contact probe, which has its own light source, so readings do not "
    "depend on the light in the net house. Leaves L3, L5 and LL of every plant, 2 readings per leaf at fixed positions (middle "
    "of the leaf on each side of the midrib, not aimed at pustules), averaged per leaf. Pre-processing and analysis as for "
    "the field leaves (splice correction, Savitzky-Golay 11/2, 400-2400 nm, indices and continuum removal; one z-score with "
    "the training-pot leaves) - leaf-level analysis, comparable with the field leaves. Shukla et al. (2023) and Chen et al. "
    "(2023) used ASD FieldSpec 4 spectra of graded leaves (mustard Alternaria blight; tobacco viruses).",
    "BOX 5 – PLANT PARAMETERS (10). On 8, 19, 40 and 61 DAI, every plant: net photosynthetic rate, stomatal conductance and "
    "transpiration rate (IRGA, leaf L3, before imaging); chlorophyll a, chlorophyll b, carotenoids (DMSO extract), "
    "anthocyanin (pH differential), total protein (Bradford), relative water content and membrane stability index, from the "
    "4th leaf from the top (graded first, not an ASD leaf), kept cool and processed the same day. Mishra et al. (2009) "
    "related biochemical changes of white-rust-infected B. juncea to the disease index; Yu H. et al. (2025) measured gas "
    "exchange on the same plants as the spectra for early detection of rice sheath blight.",
    "How to present: 'On each date the order is fixed: IRGA, images, ASD, grading, then destructive samples. Every plant gets "
    "a DI; on 2, 5 and 8 DAI a leaf is tested by microscopy or PCR, so the pre-symptomatic group contains only plants that "
    "are really infected but still without pustules.'",
    refs("Mahlein", "Conn", "Chou", "Mishra", "Tian", "Lv", "ZhangX", "Shukla", "Chen", "YuH")]))
# ---- timeline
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
    ("images + ASD + grading on all 14 dates", 10.5, True, False, "1F3864"),
    ("  ·  C = confirmation leaf (microscopy / PCR)  ·  P = physiology (IRGA + biochemistry)", 10.5, False, False, "404040")]])
# ---- order of work
textbox(s2, X0, i(2.73), WALL, i(0.25), [[("Order of work on each date  ", 12.5, True, False, "1F3864"),
                                          ("(Mahlein et al., 2019)", 10.5, False, True, CITE)]], align=PP_ALIGN.LEFT)
ow = [("1  IRGA on L3", "09:00–10:45 (physiology dates)"), ("2  Images, 4 cameras", "11:00–13:00"),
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
# ---- five cards
w5 = (WALL - 4 * i(0.15)) // 5
x5 = [X0 + k * (w5 + i(0.15)) for k in range(5)]
yc, hc = i(3.78), i(2.17)
card(s2, x5[0], yc, w5, hc, PURPLE, "Plant disease index",
     ["every green leaf graded 0–9, both surfaces (10× lens)", "DI (%) = Σ(grade × leaves) / (9 × leaves) × 100"],
     "Mishra et al., 2009; Conn et al., 1990", 13.5, 11)
card(s2, x5[1], yc, w5, hc, GOLD, "Labels",
     ["12–75 DAI: Task A DI = 0 / > 0; Task B DI class; Task C DI (%)",
      "2, 5, 8 DAI: healthy vs infected in the latent period"],
     "Tian et al., 2021; Lv et al., 2023", 13.5, 11)
card(s2, x5[2], yc, w5, hc, RED, "Confirmation of infection",
     ["one leaf per plant on 2, 5, 8 DAI: microscopy or PCR",
      "infected = positive, no pustules yet; healthy = negative, no pustules on any date"],
     "Chou et al., 2000; Zhang X. et al., 2024", 13.5, 11)
card(s2, x5[3], yc, w5, hc, BLUE, "ASD leaf spectra",
     ["contact probe with its own light", "L3, L5, LL; 2 readings per leaf beside the midrib",
      "analysed at leaf level, as the field leaves"],
     "Shukla et al., 2023; Chen et al., 2023", 13.5, 11)
card(s2, x5[4], yc, w5, hc, GREEN, "Plant parameters (10)",
     ["8, 19, 40, 61 DAI, every plant", "IRGA on L3: Pn, gs, E",
      "4th leaf: chlorophyll a, b, carotenoids, anthocyanin, protein, RWC, MSI"],
     "Mishra et al., 2009; Yu H. et al., 2025", 13.5, 11)
strip(s2, i(6.08), i(0.5), GREEN, "Output: ",
      "plant DI and labels for every plant and date, confirmed pre-symptomatic groups, leaf spectra and plant parameters.")

# =================================================================== slide 3: image processing to plant features
s3 = new_slide("Net house – image processing: calibration to plant features", "\n".join([
    "NET HOUSE – IMAGE PROCESSING: FROM RAW IMAGES TO ONE ROW OF FEATURES PER PLANT AND DATE",
    "FIGURE (methodology Figure 15, synthetic example of one pot): (1) RGB image with white pustules on some leaves; (2) "
    "OSAVI from the calibrated MX bands; (3) Otsu crop mask - crop white, small filled holes (pustules, spots) orange; (4) "
    "thermal image with the mask moved inside by the buffer (cyan). The numbers in the figure are illustrative.",
    "STEP 1 – CALIBRATION. Multispectral: empirical line with the panel image taken closest in time (start, middle or end of "
    "the session); the MX downwelling light sensor is not used under the net. Hyperspectral: reflectance = (raw - dark) / "
    "(panel - dark) x certified panel reflectance, band by band, then Savitzky-Golay smoothing (5, 2). RGB: the three "
    "channels scaled so that the grey card is neutral grey (colour indices are ratios). Thermal: radiometric image to "
    "temperature with emissivity 0.98, the air temperature and RH of the session and 1.0 m distance. Checks: panel "
    "reflectance within +-0.02 of its certified value; leaf temperatures within air temperature +-15 C. Panel-based "
    "reflectance calibration follows Aasen et al. (2018); empirical line with reference targets, Liu et al. (2024); "
    "emissivity 0.98 and air conditions, Baranowski et al. (2015).",
    "STEP 2 – CO-REGISTRATION. The five MX lenses are a few centimetres apart, which shifts the bands by many pixels at 1 m, "
    "so the bands are aligned to the 717-nm band by feature matching (residual < 1 pixel). The centres of the 4 aluminium "
    "markers are marked in each image (bright in RGB and MX; distinct in thermal because foil has a low emissivity), and the "
    "RGB, thermal and hyperspectral images are warped to the MX image with a first-order polynomial and nearest-neighbour "
    "resampling (pixel values are not mixed); each camera keeps its own pixel size. Check: marker residual < 1 MX pixel "
    "(0.7 mm). Leinonen and Jones (2004) registered visible and thermal images of potted plants with control points, a "
    "first-order polynomial and nearest neighbour; Aasen et al. (2018) - separate sensors need co-registration.",
    "STEP 3 – CROP MASK (background removal). OSAVI = 1.16 x (R840 - R668) / (R840 + R668 + 0.16) for every MX pixel; Otsu "
    "threshold of the OSAVI histogram of each image gives the crop mask. Specks < 50 pixels removed; holes inside the mask "
    "up to 25 mm2 filled, so pustules (0.5-1.5 mm in the Delhi isolate; Pandey et al., 2013) and chlorotic spots stay in "
    "the crop while larger soil gaps stay out - pustules are white with low OSAVI and would otherwise be thrown away. From "
    "flowering, yellow flower pixels inside the plant are added (RGB hue 40-70 degrees). The mask is laid over the RGB and "
    "thermal images with an inner buffer (about 1 mm RGB, 2 mm thermal) so that mixed leaf-background edge pixels are not "
    "used. Check: mask overlay on 5 pots per date; crop pixel count recorded. Veys et al. (2019) removed the background of "
    "oilseed rape plant images with the same OSAVI + Otsu mask; Zhang L. et al. (2019) showed that mixed canopy-soil pixels "
    "of the coarser thermal camera bias canopy temperature; Otsu (1979) threshold. An RGB excess-green mask (Woebbecke et "
    "al., 1995) is used only as a check, because it removes white pustules and yellow flowers more strongly.",
    "STEP 4 – PLANT FEATURES. Every feature is computed on the crop pixels and averaged to one value per plant and date "
    "(the plant DI also describes the whole plant). Hyperspectral: mean reflectance, first derivative, red-edge parameters, "
    "continuum-removal parameters, the 48 indices and GLCM texture of the principal components. MX: 5 band means, 12 "
    "indices, 10 normalised differences and GLCM texture. RGB: colour indices, hue-saturation-value, GLCM texture. Thermal: "
    "mean, median, SD, percentiles, maximum temperature difference (MTD), CTD = Tc - Ta, CTR, NRCT and the difference from "
    "the mean Tc of the healthy pots of the same date, plus texture. One table per sensor (pot, date, DAI, treatment, labels, "
    "features). Crop-pixel means as the sample value: Ma et al. (2026) and Fei et al. (2023); MTD and normalised "
    "temperatures because air temperature and humidity also change leaf temperature: Oerke et al. (2006).",
    "STEP 5 – SPLIT AND Z-SCORE. 15 test pots fixed before the first measurement and used once at the end: the 12 R3 "
    "inoculated pots (13-24, every treatment once) + healthy pots 4 (D3V1), 5 (D1V2) and 8 (D2V3) - three sowing dates and "
    "all three varieties. Training pots = 24 inoculated + 9 healthy = 33 (about 70:30, as in the field). All dates of a pot "
    "stay on one side. Inner validation GroupKFold(3) by pot. Every feature z-scored ONCE with the mean and SD of the "
    "training pots, applied unchanged to the test pots; the pre-symptomatic set gets its own constants once after the "
    "baseline corrections; no later step scales again. 70:30 with 3-fold inner validation: Bijlwan et al. (2025); test data "
    "used once: Ma et al. (2026).",
    "SAMPLES: 48 pots x 14 dates = 672 plant-dates (462 training, 210 test). Post-symptomatic 12-75 DAI: 480 (330 / 150). "
    "Pre-symptomatic 2, 5, 8 DAI: at most 144 (99 / 45; fewer if plants fail the confirmation rule). Baseline DAI -1: 48 "
    "(33 / 15). Physiology: 192 (132 / 60).",
    "How to present: 'Calibrate, register, mask, average, split. The mask keeps the pustules inside the plant, and the whole "
    "plant becomes one row of features per date, matched to its DI.'",
    refs("Aasen", "Liu", "Baranowski", "Leinonen", "Veys", "ZhangL", "Pandey", "Otsu", "Woebbecke", "Ma", "Fei", "Oerke",
         "Bijlwan")]))
fw = i(9.25)
picture(s3, P15, X0, i(1.0), fw, "Methodology Figure 15 (synthetic): RGB image of a pot, OSAVI, Otsu crop mask with "
        "pustules filled, thermal image with the buffered mask.")
f_h = int(fw * f15.height / f15.width)
textbox(s3, X0, i(1.0) + f_h + i(0.03), fw, i(0.2), [[(
    "One pot image (synthetic example): RGB → OSAVI → Otsu mask with pustules kept → thermal with buffered mask",
    10.5, False, True, "404040")]])
card(s3, X0 + fw + i(0.18), i(1.0), RIGHT - X0 - fw - i(0.18), f_h + i(0.23), GREEN, "One row per plant and date",
     ["pot, date, DAI, treatment, DI and labels", "+ features of each camera (HS, MX, RGB, thermal)",
      "one table per sensor", "672 plant-dates = 48 pots × 14 dates"], None, 13.5, 11.5)
steps = [(BLUE, "1. Calibration", ["MX: panel, empirical line", "HS: (raw − dark) / (panel − dark)", "RGB: grey card",
                                    "thermal: ε 0.98, Ta, RH"], "Aasen et al., 2018; Liu et al., 2024"),
         (BLUE, "2. Co-registration", ["MX bands → 717 nm", "RGB, thermal, HS → MX with the 4 markers; 1st-order, "
                                       "nearest neighbour", "residual < 0.7 mm"], "Leinonen and Jones, 2004"),
         (GREEN, "3. Crop mask", ["OSAVI + Otsu per image", "holes ≤ 25 mm² filled: pustules kept",
                                  "inner buffer: RGB 1 mm, thermal 2 mm"], "Veys et al., 2019; Zhang L. et al., 2019"),
         (GREEN, "4. Plant features", ["mean of the crop pixels", "HS: bands, derivative, red edge, CR, indices",
                                       "MX, RGB: indices, colour, texture", "thermal: Tc, CTD, MTD, NRCT"],
          "Fei et al., 2023; Ma et al., 2026"),
         (GOLD, "5. Split + z-score", ["test: pots 13–24 + 4, 5, 8", "GroupKFold(3) by pot",
                                       "one z-score (training pots)", "462 / 210 plant-dates"], "Bijlwan et al., 2025")]
gap = i(0.24); sw = (WALL - 4 * gap) // 5; sy = i(1.0) + f_h + i(0.33); sh_ = i(5.96) - sy
for k, (col, head, body, ref) in enumerate(steps):
    x = X0 + k * (sw + gap)
    card(s3, x, sy, sw, sh_, col, head, body, ref, 13.5, 11)
    if k < 4:
        arrow(s3, x + sw + 18288, sy + sh_ // 2, x + sw + gap - 18288, sy + sh_ // 2)
strip(s3, i(6.08), i(0.5), GREEN, "Output: ",
      "four feature tables (HS, MX, RGB, thermal), one row per plant and date, split by pot and z-scored once.")

# =================================================================== slide 4: analysis
s4 = new_slide("Net house – analysis and comparison with the field", "\n".join([
    "NET HOUSE – ANALYSIS (OBJECTIVES 1-3), PLANT PARAMETERS AND COMPARISON WITH THE FIELD",
    "RULES (top strip). All feature selection, tuning and model choice use the 33 training pots only; the 15 test pots are "
    "used once at the end, z-scored with the stored training-pot constants. Machine learning only: deep networks are not "
    "trained on the plants, because 330 post-symptomatic training plant-dates are too few.",
    "BOX 1 – OBJECTIVE 1, CHARACTERISATION AND SELECTION. (1) Mean hyperspectral plant spectra, MX bands, colour values and "
    "temperatures of healthy and inoculated plants on each date and for each DI class, with difference curves. (2) t-test of "
    "plant means for every feature and date, with Benjamini-Hochberg correction. (3) Sensitive regions: correlation of "
    "hyperspectral plant reflectance and first derivative with DI, and continuum-removed spectra by grade; the same for the "
    "ASD leaves with the leaf grade. (4) Selection for each sensor on the z-scored training pots: relevance (|r| with DI, "
    "ReliefF; Kira and Rendell, 1992) -> redundancy filter (|r| > 0.9, keep the more relevant feature) -> VIF < 10 -> the "
    "selected features of each sensor. (5) Each physiological parameter correlated with DI and with the selected features. "
    "Papers: Shukla et al. (2023) - sensitive regions of mustard leaves from correlation and continuum removal; Mahlein et al. "
    "(2013) - disease-specific features under controlled inoculation; Lin et al. (2024) - the same |r| > 0.9 redundancy "
    "filter.",
    "BOX 2 – OBJECTIVE 2, DETECTION AND SEVERITY. Post-symptomatic plant-dates (12-75 DAI). 15 sensor sets: 4 single "
    "sensors, 6 pairs, 4 triplets and all four (HS, MX, RGB, thermal). Task A healthy vs diseased, Task B DI class, Task C DI "
    "(%). Models: SVM/SVR, random forest, k-NN and PLS-DA/PLSR, each with SFFS (at most 10 features; Pudil et al., 1994) and "
    "grid search with GroupKFold(3) by pot. Feature-level fusion: the z-scores of the selected features of the sensors in a "
    "set are joined, VIF < 10 again, no new scaling. Decision-level fusion: one model per sensor combined by majority voting, "
    "soft voting and stacking. Test once on the 15 test pots: overall accuracy, kappa, balanced accuracy, macro-F1 (Tasks A, "
    "B); R2 and RMSE (Task C); 95% intervals from 2000 bootstrap resamples of the test pots. Calendar check: a model with DAI, "
    "variety and sowing date only, reported beside the sensor models. ASD leaves modelled at leaf level as in the field. "
    "Papers: Mahlein et al. (2019) - every single sensor and combination (thermal, fluorescence, hyperspectral) compared "
    "under controlled conditions with SVM; Feng et al. (2022) - hyperspectral, thermal and RGB features fused for wheat "
    "powdery mildew; Abdulridha et al. (2019) - detection and stage classification of citrus canker under controlled "
    "conditions.",
    "BOX 3 – OBJECTIVE 3, PRE-SYMPTOMATIC DETECTION. On 2, 5 and 8 DAI, healthy plants vs infected plants in the latent "
    "period (infection confirmed by microscopy or PCR, no pustules yet). The plant is already infected; the aim is to detect "
    "it before symptoms, when management is still effective. Two baseline corrections with the DAI -1 images: version 1, "
    "healthy baseline - each value scaled by the ratio of the healthy mean at DAI -1 to the healthy mean of the date, per "
    "date and variety, from the healthy training pots (3 per variety); version 2, own baseline - change of each plant from "
    "its own DAI -1 value. Each version is z-scored once with the pre-symptomatic training-pot constants and analysed "
    "separately (same selection, 15 sensor sets and models); the better version (inner-fold AUC on the training pots) is "
    "kept, the test pots are not used for the choice. Earliest detection day of each sensor: the first DAI on which the "
    "predicted probability of being infected differs between infected and healthy test plants (Welch t-test of plant "
    "values, p < 0.05). Papers: Veys et al. (2019) - pre-symptomatic detection of a Brassica disease (light leaf spot of "
    "oilseed rape) from images of whole plants, 92% at 12 DAI, about 13 days before symptoms; Lv et al. (2023) - spectra "
    "normalised to the healthy baseline before asymptomatic detection; Terentev et al. (2023) - day-by-day classification "
    "of inoculated and healthy wheat plants (leaf rust) with SVM. Caution for the discussion: Veys et al. found that "
    "whole-plant mean spectra did not differ early, because early infection covered a small part of the leaf area, so a "
    "plant-mean signal in the latent period may be weak.",
    "BOX 4 – PLANT PARAMETERS FROM SENSORS. Samples: 48 pots x 4 dates = 192 plant-dates (132 training, 60 test; same pot "
    "split). Inputs: the selected features of each sensor (Objective 1) and the feature-level fused sets (Objective 2). "
    "Models: PLSR and random forest regression, tuned with GroupKFold(3) by pot. Test once: R2, RMSE and RMSE as % of the "
    "mean for each of the 10 parameters and input sets; table of the best input set per parameter. This shows which sensor "
    "carries information on which plant process (pigments, water status, transpiration). Papers: Maimaitijiang et al. "
    "(2017) - chlorophyll, nitrogen, LAI and biomass from fused RGB, multispectral and thermal data; Calderón et al. (2013) "
    "- canopy temperature and narrow-band indices related to physiology in Verticillium wilt; Yu H. et al. (2025) - "
    "physiological parameters linked to spectra in rice sheath blight.",
    "BOX 5 – PLANT VS FIELD VS LEAF. (1) Overlap of the selected hyperspectral plant features with the UAV hyperspectral "
    "features (within +-10 nm), and of the net-house leaf features with the field leaf features. (2) Best single sensor and "
    "best fusion for Tasks A-C: plant level vs canopy level. (3) Earliest detection day: plants vs field canopy vs field "
    "leaves. (4) Correlations of physiology with DI: plants vs field. Each level is modelled on its own data and compared, "
    "not pooled. Features that work at all levels are robust white-rust signals; differences show what field conditions "
    "change. Papers: Abdulridha et al. (2019) - the same indices detected citrus canker in the laboratory and in the orchard; "
    "Bohnenkamp et al. (2019) - yellow rust features compared across ground and UAV scales; Zhang X. et al. (2024) - models "
    "from flat detached leaves were difficult to apply to whole plants (leaf angle, distance), so levels are compared, not "
    "transferred blindly.",
    "How to present: 'The same three objectives as in the field, on plants: characterise and select, detect and grade with "
    "single and fused sensors, and detect confirmed latent infections on 2, 5 and 8 DAI. The plant results are then put "
    "beside the canopy and leaf results.'",
    refs("Kira", "Pudil", "Shukla", "Mahlein13", "Lin", "Mahlein", "Feng", "Abdulridha", "Veys", "Lv", "Terentev",
         "Maimaitijiang", "Calderon", "YuH", "Bohnenkamp", "ZhangX")]))
strip(s4, i(1.0), i(0.42), GREYB, "Rules: ",
      "selection and fitting on the 33 training pots · 15 test pots used once · machine learning only (330 training "
      "plant-dates are too few for deep networks)", pt=12)
w3 = (WALL - 2 * i(0.2)) // 3
x3 = [X0 + k * (w3 + i(0.2)) for k in range(3)]
y1, h1 = i(1.55), i(2.38)
card(s4, x3[0], y1, w3, h1, GREEN, "Objective 1 – characterise and select",
     ["healthy vs inoculated curves per sensor, date and DI class; t-tests (Benjamini–Hochberg)",
      "sensitive regions: r of reflectance and 1st derivative with DI; continuum removal by grade",
      "per sensor: relevance (|r|, ReliefF) → |r| > 0.9 → VIF < 10"],
     "Shukla et al., 2023; Mahlein et al., 2013; Lin et al., 2024", 13.5, 11)
card(s4, x3[1], y1, w3, h1, BLUE, "Objective 2 – detect and grade",
     ["12–75 DAI; Tasks A, B, C; 15 sensor sets", "SVM/SVR, RF, k-NN, PLS-DA/PLSR; SFFS ≤ 10; GroupKFold(3) by pot",
      "fusion at feature and decision level (voting, stacking)",
      "test once: accuracy, kappa, F1; R², RMSE; bootstrap 95% CI"],
     "Mahlein et al., 2019; Feng et al., 2022; Abdulridha et al., 2019", 13.5, 11)
card(s4, x3[2], y1, w3, h1, PURPLE, "Objective 3 – pre-symptomatic detection",
     ["2, 5, 8 DAI: healthy vs infected (microscopy / PCR), no pustules",
      "healthy baseline and own baseline (DAI −1), each z-scored once and analysed separately; better one kept",
      "earliest day: predicted probability, infected vs healthy test plants (Welch t, p < 0.05)"],
     "Veys et al., 2019; Lv et al., 2023; Terentev et al., 2023", 13.5, 11)
w2 = (WALL - i(0.2)) // 2
y2 = y1 + h1 + i(0.13); h2 = i(5.96) - y2
card(s4, X0, y2, w2, h2, GOLD, "Plant parameters from sensors",
     ["10 parameters × 4 dates = 192 plant-dates (132 training / 60 test)",
      "PLSR and random forest from the selected features of each sensor and the fused sets",
      "test: R², RMSE, RMSE % of mean; best sensor set per parameter"],
     "Maimaitijiang et al., 2017; Calderón et al., 2013; Yu H. et al., 2025", 13.5, 11)
card(s4, X0 + w2 + i(0.2), y2, w2, h2, RED, "Plant vs field vs leaf",
     ["selected bands (± 10 nm), best sensor and fusion per task, earliest detection day, physiology–DI correlations",
      "plant (net house) vs canopy (UAV) vs leaf (ASD): compared, not pooled"],
     "Abdulridha et al., 2019; Bohnenkamp et al., 2019; Zhang X. et al., 2024", 13.5, 11)
strip(s4, i(6.08), i(0.5), GREEN, "Output: ",
      "plant-level sensor responses under controlled infection, compared with the field (canopy) and leaf results.")

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
