# Thesis chapters: source files

These files rebuild `Thesis_Introduction_and_Review_of_Literature.docx`.

- `ch1.txt` is Chapter 1 (Introduction). `ch2a.txt` to `ch2d.txt` are Chapter 2 (Review of Literature).
- Markup:
  - `## ` and `### ` are headings.
  - `- ` is a bullet and `1) ` is a numbered item.
  - `TABLE|caption|widths` ... `ENDTABLE` is a table.
  - `[key; key2]` is a parenthetical citation, and `@key` is a narrative citation.
  - `*text*` is italic.
- `refs.py` maps each citation key to a DOI, or to a full entry where no DOI exists.
- `meta.json` is the cached Crossref metadata.
- `bib.py` formats in-text citations and the APA-style bibliography.

Rebuild:

```bash
python3 build_json.py ch1.txt ch2a.txt ch2b.txt ch2c.txt ch2d.txt all.json
node build_docx.js all.json all.docx pages.json
```

If the text changes, convert the docx to PDF and run `python3 pages.py all.pdf all.json pages.json`. Then rebuild once more so that the page numbers on the contents page and the list of tables are updated.
