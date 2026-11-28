/**
 * LaTeX-side checks: citations, labels, bibliography hygiene and log triage.
 * Pure functions on strings so they can be tested without a TeX install.
 */

import { readFileSync, existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const CITE_RE = /\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\s*\{([^}]*)\}/g;
const REF_RE = /\\(?:ref|eqref|autoref|cref|Cref|pageref)\s*\{([^}]*)\}/g;
const LABEL_RE = /\\label\s*\{([^}]*)\}/g;
const INPUT_RE = /\\(?:input|include|subfile)\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}/g;
const GRAPHICS_RE = /\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}/g;

export function stripComments(tex) {
  return tex.replace(/(^|[^\\])%.*$/gm, '$1');
}

/** Expand \input/\include recursively (one level of nesting is enough in practice). */
export function collectTex(rootPath, seen = new Set()) {
  const absolute = resolve(rootPath);
  if (seen.has(absolute)) return { tex: '', files: [] };
  seen.add(absolute);
  const base = dirname(absolute);
  const raw = readFileSync(absolute, 'utf8');
  let merged = stripComments(raw);
  const files = [absolute];
  for (const match of [...merged.matchAll(INPUT_RE)]) {
    const target = resolve(base, match[1].endsWith('.tex') ? match[1] : `${match[1]}.tex`);
    if (!existsSync(target) || seen.has(target)) continue;
    const nested = collectTex(target, seen);
    merged = merged.replace(match[0], `\n${nested.tex}\n`);
    files.push(...nested.files);
  }
  return { tex: merged, files };
}

export function extractCites(tex) {
  const counts = new Map();
  for (const match of tex.matchAll(CITE_RE)) {
    for (const rawKey of match[1].split(',')) {
      const key = rawKey.trim();
      if (!key || key === '*') continue;
      counts.set(key, (counts.get(key) ?? 0) + 1);
    }
  }
  return counts;
}

export function extractRefsAndLabels(tex) {
  const refs = new Map();
  for (const match of tex.matchAll(REF_RE)) {
    for (const rawKey of match[1].split(',')) {
      const key = rawKey.trim();
      if (!key) continue;
      refs.set(key, (refs.get(key) ?? 0) + 1);
    }
  }
  const labels = new Map();
  for (const match of tex.matchAll(LABEL_RE)) {
    const key = match[1].trim();
    labels.set(key, (labels.get(key) ?? 0) + 1);
  }
  return { refs, labels };
}

/** Minimal but tolerant BibTeX reader: enough for hygiene checks, not a compiler. */
export function parseBib(bibText) {
  const entries = [];
  const clean = stripComments(bibText);
  for (const match of clean.matchAll(/@(\w+)\s*\{\s*([^,\s}]+)\s*,/g)) {
    const type = match[1].toLowerCase();
    if (type === 'comment' || type === 'string' || type === 'preamble') continue;
    const key = match[2];
    const start = match.index + match[0].length;
    let depth = 1;
    let i = start;
    while (i < clean.length && depth > 0) {
      const ch = clean[i];
      if (ch === '{') depth += 1;
      else if (ch === '}') depth -= 1;
      i += 1;
    }
    const body = clean.slice(start, i - 1);
    const fields = {};
    for (const field of body.matchAll(/(\w+)\s*=\s*/g)) {
      const name = field[1].toLowerCase();
      let rest = body.slice(field.index + field[0].length).trimStart();
      let value = '';
      if (rest.startsWith('{')) {
        let d = 0;
        let j = 0;
        for (; j < rest.length; j += 1) {
          if (rest[j] === '{') d += 1;
          else if (rest[j] === '}') {
            d -= 1;
            if (d === 0) { j += 1; break; }
          }
        }
        value = rest.slice(1, j - 1);
      } else if (rest.startsWith('"')) {
        const end = rest.indexOf('"', 1);
        value = rest.slice(1, end < 0 ? undefined : end);
      } else {
        value = rest.split(/[,\n]/)[0];
      }
      fields[name] = value.replace(/\s+/g, ' ').trim();
    }
    entries.push({ key, type, fields });
  }
  return entries;
}

export function checkBibliography({ tex, bibText }) {
  const cites = extractCites(tex);
  const entries = bibText ? parseBib(bibText) : [];
  const entryKeys = new Set(entries.map((entry) => entry.key));
  const cited = [...cites.keys()];

  const undefinedCites = bibText ? cited.filter((key) => !entryKeys.has(key)) : [];
  const unusedEntries = bibText ? entries.filter((entry) => !cites.has(entry.key)).map((entry) => entry.key) : [];

  const missingDoi = entries
    .filter((entry) => ['article', 'inproceedings', 'book', 'misc', 'techreport', 'phdthesis'].includes(entry.type))
    .filter((entry) => !entry.fields.doi && !entry.fields.url)
    .map((entry) => entry.key);

  const missingYear = entries.filter((entry) => !entry.fields.year && !entry.fields.date).map((entry) => entry.key);
  const missingAuthor = entries.filter((entry) => !entry.fields.author && !entry.fields.editor).map((entry) => entry.key);
  const duplicateKeys = entries
    .map((entry) => entry.key)
    .filter((key, index, list) => list.indexOf(key) !== index);

  return {
    citedCount: cited.length,
    entryCount: entries.length,
    undefinedCites,
    unusedEntries,
    missingDoi,
    missingYear,
    missingAuthor,
    duplicateKeys: [...new Set(duplicateKeys)],
  };
}

export function checkStructure({ tex }) {
  const { refs, labels } = extractRefsAndLabels(tex);
  const labelKeys = new Set(labels.keys());
  const undefinedRefs = [...refs.keys()].filter((key) => !labelKeys.has(key));
  const unreferencedLabels = [...labels.keys()].filter((key) => !refs.has(key));
  const duplicateLabels = [...labels.entries()].filter(([, count]) => count > 1).map(([key]) => key);

  const figures = [...tex.matchAll(/\\begin\{figure\*?\}([\s\S]*?)\\end\{figure\*?\}/g)].map((m) => m[1]);
  const tables = [...tex.matchAll(/\\begin\{table\*?\}([\s\S]*?)\\end\{table\*?\}/g)].map((m) => m[1]);
  const figuresWithoutCaption = figures.filter((block) => !/\\caption\s*\{/.test(block)).length;
  const figuresWithoutLabel = figures.filter((block) => !/\\label\s*\{/.test(block)).length;
  const tablesWithoutCaption = tables.filter((block) => !/\\caption\s*\{/.test(block)).length;
  const tablesWithoutLabel = tables.filter((block) => !/\\label\s*\{/.test(block)).length;

  const graphics = [...tex.matchAll(GRAPHICS_RE)].map((m) => m[1]);
  const absoluteGraphics = graphics.filter((path) => /^[A-Za-z]:[\\/]/.test(path) || path.startsWith('/'));
  const graphicsWithExtension = graphics.filter((path) => /\.(png|jpg|jpeg|pdf|eps)$/i.test(path));

  const todos = [...tex.matchAll(/\\todo\b|\bTODO\b|\bFIXME\b|\bXXX\b/g)].length;
  const placeholders = [...tex.matchAll(/\b(TBD|lorem ipsum|inserir aqui|preencher aqui)\b/gi)].length;
  // Conventional rule: hyperref is loaded last among \usepackage in the preamble.
  const packages = [...tex.matchAll(/\\usepackage\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}/g)];
  const hyperrefPackage = packages.findIndex((match) => /(^|,)\s*hyperref\s*(,|$)/.test(match[1]));
  const hyperrefOrderOk = hyperrefPackage < 0
    ? null
    : packages.slice(hyperrefPackage + 1).every((match) => !/(^|,)\s*(geometry|biblatex|amsmath|graphicx)\s*(,|$)/.test(match[1]));

  return {
    refs: refs.size,
    labels: labels.size,
    undefinedRefs,
    unreferencedLabels: unreferencedLabels.filter((key) => key.length > 0),
    duplicateLabels,
    figures: { total: figures.length, withoutCaption: figuresWithoutCaption, withoutLabel: figuresWithoutLabel },
    tables: { total: tables.length, withoutCaption: tablesWithoutCaption, withoutLabel: tablesWithoutLabel },
    graphics: { total: graphics.length, absolute: absoluteGraphics, withExtension: graphicsWithExtension },
    todos,
    placeholders,
    hyperrefOrderOk,
  };
}

/** Triage a .log file produced by pdflatex/latexmk. */
export function parseLog(logText) {
  const lines = logText.split(/\r?\n/);
  const errors = lines
    .map((line, index) => ({ line, index }))
    .filter(({ line }) => /^!\s/.test(line))
    .map(({ line, index }) => ({
      message: line.replace(/^!\s*/, '').trim(),
      context: lines.slice(index + 1, index + 4).map((l) => l.trim()).filter(Boolean),
    }));

  const warnings = [
    ...collect(lines, /LaTeX Warning: (.*)/, 'latex'),
    ...collect(lines, /Package (\w+) Warning: (.*)/, 'package'),
  ];

  const undefinedRefs = [...new Set([...logText.matchAll(/Reference `([^']+)' on page/g)].map((m) => m[1]))];
  const undefinedCites = [...new Set([...logText.matchAll(/Citation `([^']+)' on page/g)].map((m) => m[1]))];
  const overfull = (logText.match(/Overfull \\[hv]box/g) ?? []).length;
  const underfull = (logText.match(/Underfull \\[hv]box/g) ?? []).length;
  const pages = Number((logText.match(/Output written on .*?\((\d+) pages?/) ?? [])[1] ?? 0);

  return { errors, warnings, undefinedRefs, undefinedCites, overfull, underfull, pages };
}

function collect(lines, pattern, kind) {
  const out = [];
  for (const line of lines) {
    const match = line.match(pattern);
    if (!match) continue;
    out.push(kind === 'latex' ? { kind, message: match[1].trim() } : { kind, package: match[1], message: match[2].trim() });
  }
  return out.slice(0, 50);
}

export function loadBibIfPresent(baseDir) {
  const candidates = ['refs.bib', 'references.bib', 'bibliografia.bib', 'bibliography.bib'];
  for (const name of candidates) {
    const path = resolve(baseDir, name);
    if (existsSync(path)) return { path, text: readFileSync(path, 'utf8') };
  }
  return null;
}
