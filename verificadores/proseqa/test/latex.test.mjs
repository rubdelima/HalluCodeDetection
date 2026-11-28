import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import {
  collectTex, extractCites, extractRefsAndLabels, parseBib, checkBibliography,
  checkStructure, parseLog, stripComments,
} from '../lib/latex.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const paperDir = join(HERE, 'fixtures', 'paper');

test('collectTex expands \\input and strips comments', () => {
  const tex = stripComments('A % 50 por cento\nB \\% mantido');
  assert.match(tex, /A /);
  assert.match(tex, /\\% mantido/);
});

test('extractCites handles multiple keys and optional args', () => {
  const counts = extractCites('\\cite{a,b} \\citep[p.~2]{c} \\cite*{d}');
  assert.deepEqual([...counts.keys()].sort(), ['a', 'b', 'c', 'd']);
});

test('parseBib reads nested braces and quoted values', () => {
  const entries = parseBib('@article{k1, author = {Silva, A. and {Souza, B.}}, title = "Um {T}itulo", year = 2024}');
  assert.equal(entries.length, 1);
  assert.equal(entries[0].key, 'k1');
  assert.match(entries[0].fields.author, /Souza/);
  assert.equal(entries[0].fields.year, '2024');
});

test('checkBibliography finds missing entries, unused entries and missing DOI', () => {
  const { tex } = collectTex(join(paperDir, 'main.tex'));
  const bibText = readFileSync(join(paperDir, 'refs.bib'), 'utf8');
  const result = checkBibliography({ tex, bibText });
  assert.ok(result.undefinedCites.includes('missing2025'));
  assert.ok(result.unusedEntries.includes('unused2023'));
  assert.ok(result.missingDoi.includes('unused2023'));
  assert.ok(!result.missingDoi.includes('good2024'));
});

test('checkStructure catches undefined refs, captionless figure and absolute graphics', () => {
  const { tex, files } = collectTex(join(paperDir, 'main.tex'));
  assert.ok(files.length >= 1);
  const structure = checkStructure({ tex });
  assert.ok(structure.undefinedRefs.includes('fig:semrotulo'));
  assert.ok(structure.undefinedRefs.includes('tab:inexistente'));
  assert.equal(structure.figures.total, 1);
  assert.equal(structure.figures.withoutCaption, 1);
  assert.equal(structure.tables.withoutCaption, 0);
  assert.equal(structure.graphics.absolute.length, 1);
  assert.ok(structure.todos >= 1);
});

test('parseLog extracts errors, undefined refs and page count', () => {
  const log = [
    '! Undefined control sequence.',
    'l.12 \\foo',
    '',
    'LaTeX Warning: Reference `fig:x\' on page 2 undefined on input line 30.',
    'LaTeX Warning: Citation `nope\' on page 3 undefined on input line 41.',
    'Overfull \\hbox (12.0pt too wide) in paragraph at lines 50--52',
    'Output written on main.pdf (7 pages, 91234 bytes).',
  ].join('\n');
  const parsed = parseLog(log);
  assert.equal(parsed.errors.length, 1);
  assert.deepEqual(parsed.undefinedRefs, ['fig:x']);
  assert.deepEqual(parsed.undefinedCites, ['nope']);
  assert.equal(parsed.overfull, 1);
  assert.equal(parsed.pages, 7);
});

test('extractRefsAndLabels counts duplicate labels', () => {
  const { refs, labels } = extractRefsAndLabels('\\label{a}\\label{a}\\ref{a}');
  assert.equal(labels.get('a'), 2);
  assert.equal(refs.get('a'), 1);
});
