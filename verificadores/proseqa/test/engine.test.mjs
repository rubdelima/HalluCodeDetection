import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import {
  analyze, stripLatex, stripMarkdown, splitSentences, detectLanguage, gradeFor, formatReport,
} from '../lib/engine.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const fixture = (name) => readFileSync(join(HERE, 'fixtures', name), 'utf8');

test('stripLatex keeps prose and drops math, comments and tables', () => {
  const tex = [
    '\\section{Intro}',
    '% comentario removido',
    'A massa foi \\SI{2.5}{kg} e $x^2$ fica fora.',
    '\\begin{tabular}{cc}1&2\\end{tabular}',
  ].join('\n');
  const prose = stripLatex(tex);
  assert.match(prose, /A massa foi/);
  assert.match(prose, /Intro/);
  assert.doesNotMatch(prose, /comentario/);
  assert.doesNotMatch(prose, /1&2/);
  assert.doesNotMatch(prose, /SI\{/);
});

test('stripMarkdown removes heading markers, link targets and code fences', () => {
  const md = '# Titulo\n\nVeja [o paper](http://x) e `code`.\n\n```js\nnada\n```\n';
  const prose = stripMarkdown(md);
  assert.doesNotMatch(prose, /#/);
  assert.match(prose, /Veja o paper/);
  assert.doesNotMatch(prose, /nada/);
  assert.doesNotMatch(prose, /http/);
});

test('splitSentences respects abbreviations and decimals', () => {
  const sentences = splitSentences('Silva et al. mediram 3.5 V. O erro foi menor. Fim e.g. aqui.');
  assert.ok(sentences.length >= 3, `esperado >=3, veio ${JSON.stringify(sentences)}`);
  assert.ok(sentences.some((s) => s.includes('Silva et al. mediram')));
});

test('detectLanguage distinguishes pt and en', () => {
  assert.equal(detectLanguage('Os dados foram coletados e analisados para o estudo de caso.'), 'pt');
  assert.equal(detectLanguage('The data were collected and analyzed for this study.'), 'en');
});

test('slop fixture scores clearly worse than the evidence-grounded fixture', () => {
  const slop = analyze(fixture('slop-pt.md'), { format: 'md' });
  const human = analyze(fixture('human-pt.md'), { format: 'md' });
  assert.ok(slop.ok && human.ok);
  assert.ok(human.score <= 12, `texto com evidencia deveria pontuar baixo, veio ${human.score}`);
  assert.ok(slop.score >= 40, `texto de enchimento deveria pontuar alto, veio ${slop.score}`);
  assert.ok(slop.score > human.score + 25);
});

test('slop fixture is flagged with the expected rule families', () => {
  const slop = analyze(fixture('slop-pt.md'), { format: 'md' });
  const ids = new Set(slop.hits.map((hit) => hit.rule));
  for (const expected of ['pt-e-importante-notar', 'pt-papel-crucial', 'pt-cenario-atual', 'pt-diversos-estudos', 'pt-neste-sentido']) {
    assert.ok(ids.has(expected), `regra ausente: ${expected}; veio ${[...ids].join(', ')}`);
  }
});

test('every hit points at a sentence that contains the match', () => {
  const slop = analyze(fixture('slop-pt.md'), { format: 'md' });
  for (const hit of slop.hits) {
    if (!hit.sentence) continue;
    const haystack = hit.sentence.toLowerCase();
    const needle = hit.match.toLowerCase().slice(0, 12);
    assert.ok(haystack.includes(needle), `match "${hit.match}" nao esta na frase "${hit.sentence}"`);
  }
});

test('unbacked claims exclude sentences that carry a number or citation', () => {
  const report = analyze(fixture('human-pt.md'), { format: 'md' });
  assert.equal(report.evidence.unbacked.length, 0);
  assert.ok(report.metrics.numericTokens >= 10);
});

test('grade and verdict are monotonic in score', () => {
  const scores = [0, 5, 10, 20, 30, 40, 50, 60, 80, 100];
  const grades = scores.map(gradeFor);
  const rank = { A: 0, B: 1, C: 2, D: 3, E: 4, F: 5 };
  for (let i = 1; i < grades.length; i += 1) {
    assert.ok(rank[grades[i]] >= rank[grades[i - 1]], `grade nao monotono em ${scores[i]}`);
  }
});

test('empty input reports no-prose instead of scoring zero', () => {
  const report = analyze('   \n\n  ', { format: 'txt' });
  assert.equal(report.ok, false);
  assert.equal(report.error, 'no-prose');
});

test('formatReport mentions the score and the verdict', () => {
  const text = formatReport(analyze(fixture('slop-pt.md'), { format: 'md' }));
  assert.match(text, /score \d+\/100/);
  assert.match(text, /Lembrete/);
});

test('short snippets are not over-penalised by the word-count normalisation', () => {
  const short = analyze('A amostra foi de 24 unidades (n = 24), com desvio de 0,8 %.', { format: 'txt' });
  assert.ok(short.score <= 20, `snippet com evidencia veio com score ${short.score}`);
});

test('english rubric fires on english slop', () => {
  const text = 'It is important to note that AI plays a crucial role in todays fast-paced world. Moreover, we delve into a robust framework that leverages cutting-edge models.';
  const report = analyze(text, { format: 'txt', language: 'en' });
  const ids = new Set(report.hits.map((hit) => hit.rule));
  assert.ok(ids.has('en-important-to-note'));
  assert.ok(ids.has('en-delve') || ids.has('en-leverage'));
  assert.ok(report.score >= 40);
});
