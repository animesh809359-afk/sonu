// Build the Word guide for the 50-slide ASD 2025-26 leaf deck.
// Usage: node build_guide.js data/notes.json data/titles.json thumbs_dir out.docx [references.txt]
// thumbs_dir holds s-01.jpg … s-50.jpg: the 50-slide deck rendered to PDF (soffice) and then pdftoppm -jpeg -scale-to-x 900.
// references.txt is the References sheet of the methodology Excel, one entry per line after a header line.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, WidthType, ShadingType,
  BorderStyle, AlignmentType, HeadingLevel, LevelFormat, Footer, PageNumber, TabStopType, VerticalAlign,
} = require('docx');
const C = require('./content');

const [notesPath, titlesPath, thumbsDir, outPath, refsPath] = process.argv.slice(2);
const NOTES = JSON.parse(fs.readFileSync(notesPath, 'utf8'));
const TITLES = JSON.parse(fs.readFileSync(titlesPath, 'utf8'));

const NAVY = '1F3864';
const PAGE_W = 11906, MARGIN = 1080, CONTENT_W = PAGE_W - 2 * MARGIN; // A4, 0.75 in margins → 9746 DXA
const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
const borders = { top: border, bottom: border, left: border, right: border };

// ---------------------------------------------------------------- small builders
const run = (text, o = {}) => new TextRun({ text, ...o });
const para = (children, o = {}) => new Paragraph({ children: Array.isArray(children) ? children : [children], spacing: { after: 80 }, ...o });

function cellParas(value, size, bold, color) {
  const parts = Array.isArray(value) ? value : [[String(value), bold]];
  return [new Paragraph({ spacing: { after: 0 }, children: parts.map(([t, b]) => run(t, { size, bold: b || bold, color })) })];
}

function table(widths, rows, { size = 19, header = true } = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: total, type: WidthType.DXA },
    columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: header && i === 0,
      cantSplit: true,
      children: r.map((v, j) => new TableCell({
        borders,
        width: { size: widths[j], type: WidthType.DXA },
        margins: { top: 40, bottom: 40, left: 80, right: 80 },
        verticalAlign: VerticalAlign.CENTER,
        shading: header && i === 0 ? { fill: NAVY, type: ShadingType.CLEAR, color: 'auto' }
          : (i % 2 === 0 ? { fill: 'F2F2F2', type: ShadingType.CLEAR, color: 'auto' } : undefined),
        children: cellParas(v, size, header && i === 0, header && i === 0 ? 'FFFFFF' : undefined),
      })),
    })),
  });
}

const ACR = new Set(['JM', 'PCA', 'VIF', 'SFFS', 'SG', 'FD', 'CR', 'OW', 'DSF', 'VI', 'ML', 'NDSI', 'RSI', 'WRI', 'SHAP',
  'CARS', 'PLS', 'PLS-DA', 'MCCV', 'RMSE', 'SVM', 'RF', 'REP', 'MBD', 'A', 'B', 'R²', 'OA', 'ROC', 'AUC', 'QWK', 'CI', 'CARS–PLS']);

function fmtLabel(label) {
  const words = label.split(' ');
  const out = words.map((w, i) => {
    const bare = w.replace(/[(),:]/g, '');
    if (ACR.has(bare) || /\d/.test(bare)) return w;
    const low = w.toLowerCase();
    return i === 0 || (i === 1 && /^\(\d\)$/.test(words[0])) ? low.charAt(0).toUpperCase() + low.slice(1) : low;
  });
  return out.join(' ');
}

function isLabel(prefix) {
  const head = prefix.replace(/^\(\d\)\s*/, '').split('(')[0];
  const letters = head.replace(/[^A-Za-z]/g, '');
  if (letters.length < 2) return false;
  const upper = letters.replace(/[^A-Z]/g, '').length;
  return upper / letters.length >= 0.75;
}

// One note → paragraphs with bold lead-in labels.
function noteParas(note) {
  const out = [];
  for (const block of note.split('\n\n')) {
    block.split('\n').forEach((line, k) => {
      if (!line.trim()) return;
      if (line.startsWith('– ')) {
        out.push(new Paragraph({ numbering: { reference: 'dash', level: 0 }, spacing: { after: 40 }, children: [run(line.slice(2))] }));
        return;
      }
      const m = line.match(/^(.{2,70}?) – (.*)$/);
      if (m && isLabel(m[1])) {
        out.push(para([run(fmtLabel(m[1]) + ': ', { bold: true, color: NAVY }), run(m[2])], { spacing: { before: k === 0 ? 60 : 0, after: 60 } }));
      } else {
        out.push(para([run(line)], { spacing: { after: 60 } }));
      }
    });
  }
  return out;
}

function glanceTable(n) {
  const [step, input, output, key] = C.GLANCE[n];
  const img = fs.readFileSync(path.join(thumbsDir, `s-${String(n).padStart(2, '0')}.jpg`));
  const W = [3750, CONTENT_W - 3750];
  const line = (lab, txt) => new Paragraph({ spacing: { after: 50 }, children: [run(lab + ': ', { bold: true, color: NAVY, size: 20 }), run(txt, { size: 20 })] });
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: W,
    rows: [new TableRow({
      cantSplit: true,
      children: [
        new TableCell({
          borders, width: { size: W[0], type: WidthType.DXA }, margins: { top: 60, bottom: 60, left: 60, right: 60 },
          children: [new Paragraph({ spacing: { after: 0 }, children: [new ImageRun({ type: 'jpg', data: img, transformation: { width: 238, height: 134 }, altText: { title: `Slide ${n}`, description: `Thumbnail of slide ${n}`, name: `slide${n}` } })] })],
        }),
        new TableCell({
          borders, width: { size: W[1], type: WidthType.DXA }, margins: { top: 80, bottom: 60, left: 140, right: 100 },
          verticalAlign: VerticalAlign.CENTER,
          shading: { fill: 'EAF1F8', type: ShadingType.CLEAR, color: 'auto' },
          children: [line('Step', step), line('Input', input), line('Output', output), line('Key result', key)],
        }),
      ],
    })],
  });
}

function extras(n) {
  const e = C.EXTRAS[n];
  if (!e) return [];
  const out = [para([run(e.title, { bold: true, color: NAVY })], { spacing: { before: 100, after: 60 }, keepNext: true })];
  if (e.before) out.push(para([run(e.before)]));
  if (e.rows) out.push(table(e.widths, e.rows, { size: 19 }));
  if (e.paras) e.paras.forEach(([lab, txt]) => out.push(para([run(lab, { bold: true }), run(txt)])));
  if (e.after) out.push(para([run(e.after)], { spacing: { before: 80, after: 80 } }));
  return out;
}

// ---------------------------------------------------------------- document body
const body = [];
const H1 = (t, o = {}) => body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [run(t)], ...o }));
const H2 = (t, o = {}) => body.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [run(t)], ...o }));

body.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [run('Leaf-level analysis of the 2025-26 ASD spectra – presentation guide')] }));
body.push(para([run('White rust of Indian mustard · 50-slide deck, Tasks A (healthy vs diseased) and B (six grades) · ICAR-IARI', { italics: true, color: '404040' })], { spacing: { after: 160 } }));
body.push(para([run('How to use this guide. ', { bold: true, color: NAVY }), run('Part 1 gives the background you need for any slide: the study, the order of the steps with their inputs and outputs, every abbreviation with its full form and why it is used, the full names of the published indices, and points to check before the talk. Part 2 follows the deck slide by slide: a thumbnail, the step, its input and output and the key number, then what the slide shows, how it was done, why, how to read each figure or table, the interpretation and the studies followed. A method or study is explained in full where it first appears; later slides refer back to it. The same text is in the speaker notes of the deck.')]));

H1('Part 1 – Background for the talk');
H2('1.1 The study in brief');
body.push(table([2600, CONTENT_W - 2600], C.STUDY.map(([a, b]) => [[[a, true]], b]), { header: false, size: 20 }));
H2('1.2 Steps, inputs and outputs');
body.push(table([800, 3000, 2200, 2946, 800], [['Step', 'What is done', 'Input', 'Output', 'Slides'], ...C.FLOW], { size: 18 }));
H2('1.3 Abbreviations and terms');
body.push(table([1900, 3500, 3446, 900], [['Term', 'Full form', 'Why it is used', 'Slide'], ...C.GLOSSARY], { size: 18 }));
H2('1.4 Full forms of the published indices (formulas on slides 12–13)');
body.push(table([2000, 4300, 3446], [['Index', 'Full form', 'What it measures'], ...C.INDICES], { size: 18 }));
H2('1.5 Points to check before the talk');
C.CAUTIONS.forEach(t => body.push(new Paragraph({ numbering: { reference: 'bullet', level: 0 }, spacing: { after: 60 }, children: [run(t)] })));

H1('Part 2 – Slide by slide', { pageBreakBefore: true });
for (let n = 1; n <= 50; n++) {
  const title = TITLES[String(n)].replace(/\s+/g, ' ');
  H2(`Slide ${n} – ${title}`);
  body.push(glanceTable(n));
  noteParas(NOTES[String(n)]).forEach(p => body.push(p));
  extras(n).forEach(p => body.push(p));
}

if (refsPath) {
  H1('References', { pageBreakBefore: true });
  fs.readFileSync(refsPath, 'utf8').split('\n').slice(1).filter(Boolean).forEach(r =>
    body.push(new Paragraph({ spacing: { after: 40 }, indent: { left: 284, hanging: 284 }, children: [run(r, { size: 18 })] })));
}

// ---------------------------------------------------------------- document
const doc = new Document({
  creator: 'ASD leaf analysis',
  title: 'ASD 2025-26 leaf analysis – presentation guide',
  styles: {
    default: { document: { run: { font: 'Calibri', size: 22 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal', run: { font: 'Cambria', size: 40, bold: true, color: NAVY }, paragraph: { spacing: { before: 0, after: 80 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Cambria', size: 32, bold: true, color: NAVY }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Cambria', size: 25, bold: true, color: NAVY }, paragraph: { spacing: { before: 260, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      { reference: 'bullet', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] },
      { reference: 'dash', levels: [{ level: 0, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] },
    ],
  },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          tabStops: [{ type: TabStopType.RIGHT, position: CONTENT_W }],
          children: [run('ASD 2025-26 leaf analysis – presentation guide', { size: 16, color: '7F7F7F' }), run('\tPage ', { size: 16, color: '7F7F7F' }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: '7F7F7F' })],
        })],
      }),
    },
    children: body,
  }],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(outPath, buf); console.log('saved', outPath); });
