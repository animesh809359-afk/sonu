const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType,
  HeadingLevel, PageBreak, Footer, PageNumber, NumberFormat, BorderStyle, ShadingType, TabStopType,
  LevelFormat, VerticalAlign, TableLayoutType } = require('docx');
const [,, inJson, outDocx, pagesJson] = process.argv;
const D = JSON.parse(fs.readFileSync(inJson, 'utf8'));
const PAGES = pagesJson && fs.existsSync(pagesJson) ? JSON.parse(fs.readFileSync(pagesJson, 'utf8')) : {};
const FONT = 'Times New Roman';
const TITLE = 'AI based multimodal UAV sensing of white rust in mustard';
const LINE = 360; // 1.5 spacing
const TEXTW = 11906 - 2160 - 1440; // A4 width minus margins
const r = (runs, extra = {}) => runs.map(([t, it]) => new TextRun({ text: t, italics: it, font: FONT, ...extra }));
const body = [], front = [];
const tocEntries = [], lotEntries = [];
let tableNo = 0;
for (const b of D.blocks) {
  if (b.t === 'chapter') {
    body.push(new Paragraph({ children: [new PageBreak()] }));
    body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: b.a, font: FONT, bold: true, size: 28 }), new TextRun({ text: b.b, font: FONT, bold: true, size: 28, break: 1 })] }));
    tocEntries.push({ lvl: 0, text: `${b.a}  ${b.b}`, key: b.a });
  } else if (b.t === 'h2') {
    body.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: b.text, font: FONT, bold: true, size: 24 })] }));
    tocEntries.push({ lvl: 1, text: b.text, key: b.text });
  } else if (b.t === 'h3') {
    body.push(new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun({ text: b.text, font: FONT, bold: true, italics: true, size: 24 })] }));
    tocEntries.push({ lvl: 2, text: b.text, key: b.text });
  } else if (b.t === 'p') {
    body.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: LINE, after: 120 }, children: r(b.runs, { size: 24 }) }));
  } else if (b.t === 'bullet') {
    body.push(new Paragraph({ numbering: { reference: 'bul', level: 0 }, alignment: AlignmentType.JUSTIFIED, spacing: { line: LINE, after: 80 }, children: r(b.runs, { size: 24 }) }));
  } else if (b.t === 'num') {
    body.push(new Paragraph({ numbering: { reference: 'obj', level: 0 }, alignment: AlignmentType.JUSTIFIED, spacing: { line: LINE, after: 80 }, children: r(b.runs, { size: 24 }) }));
  } else if (b.t === 'table') {
    tableNo++;
    const sum = b.widths.reduce((a, c) => a + c, 0);
    const cw = b.widths.map(w => Math.floor(TEXTW * w / sum));
    cw[cw.length - 1] += TEXTW - cw.reduce((a, c) => a + c, 0);
    const capM = b.caption.match(/^(Table \S+)\s+(.*)$/);
    body.push(new Paragraph({ keepNext: true, spacing: { before: 200, after: 100 }, alignment: AlignmentType.LEFT,
      children: [new TextRun({ text: capM[1] + ' ', bold: true, font: FONT, size: 22 }), new TextRun({ text: capM[2], font: FONT, size: 22 })] }));
    lotEntries.push({ text: b.caption, key: capM[1] });
    const border = { style: BorderStyle.SINGLE, size: 4, color: '808080' };
    const borders = { top: border, bottom: border, left: border, right: border };
    const rows = b.rows.map((row, ri) => new TableRow({ tableHeader: ri === 0, cantSplit: true,
      children: row.map((cell, ci) => new TableCell({ width: { size: cw[ci], type: WidthType.DXA }, borders,
        margins: { top: 50, bottom: 50, left: 90, right: 90 },
        shading: ri === 0 ? { fill: 'D9E2F3', type: ShadingType.CLEAR, color: 'auto' } : undefined,
        children: [new Paragraph({ spacing: { line: 240, after: 0 }, children: r(cell, { size: 20, bold: ri === 0 }) })] })) }));
    body.push(new Table({ width: { size: TEXTW, type: WidthType.DXA }, columnWidths: cw, layout: TableLayoutType.FIXED, rows }));
    body.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
  }
}
// bibliography
body.push(new Paragraph({ children: [new PageBreak()] }));
body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'BIBLIOGRAPHY', font: FONT, bold: true, size: 28 })] }));
tocEntries.push({ lvl: 0, text: 'BIBLIOGRAPHY', key: 'BIBLIOGRAPHY' });
for (const e of D.bib) {
  body.push(new Paragraph({ alignment: AlignmentType.LEFT, indent: { left: 567, hanging: 567 }, spacing: { line: 276, after: 120 }, children: r(e, { size: 24 }) }));
}
// front matter: title, contents, list of tables
front.push(new Paragraph({ spacing: { before: 2400, after: 400 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: TITLE.toUpperCase(), font: FONT, bold: true, size: 32 })] }));
front.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: 'Chapter 1: Introduction', font: FONT, size: 26 })] }));
front.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: 'Chapter 2: Review of Literature', font: FONT, size: 26 })] }));
front.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: 'Bibliography', font: FONT, size: 26 })] }));
front.push(new Paragraph({ children: [new PageBreak()] }));
front.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [new TextRun({ text: 'CONTENTS', font: FONT, bold: true, size: 28 })] }));
const tabs = [{ type: TabStopType.RIGHT, position: TEXTW, leader: 'dot' }];
for (const t of tocEntries) {
  const pg = PAGES[t.key] !== undefined ? String(PAGES[t.key]) : '0';
  front.push(new Paragraph({ tabStops: tabs, indent: { left: 360 * t.lvl, hanging: 0 }, spacing: { after: t.lvl === 0 ? 100 : 40, before: t.lvl === 0 ? 120 : 0 },
    children: [new TextRun({ text: t.text, font: FONT, size: 22, bold: t.lvl === 0 }), new TextRun({ text: '\t' + pg, font: FONT, size: 22, bold: t.lvl === 0 })] }));
}
front.push(new Paragraph({ children: [new PageBreak()] }));
front.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [new TextRun({ text: 'LIST OF TABLES', font: FONT, bold: true, size: 28 })] }));
for (const t of lotEntries) {
  const pg = PAGES[t.key] !== undefined ? String(PAGES[t.key]) : '0';
  front.push(new Paragraph({ tabStops: tabs, indent: { left: 1080, hanging: 1080 }, spacing: { after: 100 },
    children: [new TextRun({ text: t.text, font: FONT, size: 22 }), new TextRun({ text: '\t' + pg, font: FONT, size: 22 })] }));
}
const footer = (fmt) => new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 22 })] })] });
const page = (fmt) => ({ size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 2160, right: 1440, footer: 720 }, pageNumbers: { start: 1, formatType: fmt } });
const doc = new Document({
  creator: 'Thesis draft', title: TITLE,
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 0, after: 360 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 24, bold: true, italics: true }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, keepLines: true, outlineLevel: 2 } },
    ] },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    { reference: 'obj', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] } ] },
  sections: [
    { properties: { page: page(NumberFormat.LOWER_ROMAN) }, footers: { default: footer() }, children: front },
    { properties: { page: page(NumberFormat.DECIMAL) }, footers: { default: footer() }, children: body.slice(1) },
  ] });
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(outDocx, buf); console.log('written', outDocx); });
