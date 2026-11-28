#!/usr/bin/env node
/**
 * proseqa CLI — the same engine the DSH plugin exposes, usable from any shell.
 *
 *   node cli.mjs audit  <file|->            [--json] [--lang pt|en] [--format tex|md|txt] [--max-hits N] [--fail-over N]
 *   node cli.mjs tex    <main.tex>          [--bib refs.bib] [--log main.log] [--json]
 *   node cli.mjs bib    <main.tex>          [--bib refs.bib] [--json]
 *   node cli.mjs gates  <main.tex|dir>      [--json] [--no-compile]
 *   node cli.mjs diff   <old> <new>         [--json]
 *   node cli.mjs rules  [--category X] [--json]
 */

import { readFileSync, existsSync, writeFileSync, statSync } from 'node:fs';
import { resolve, dirname, join, basename } from 'node:path';
import { spawnSync } from 'node:child_process';
import { analyze, formatReport, meta, gradeFor } from './lib/engine.js';
import {
  collectTex, checkBibliography, checkStructure, parseLog, loadBibIfPresent, stripComments,
} from './lib/latex.js';
import { RULESET } from './lib/ruleset.js';
import { runGates } from './lib/gates.js';
import { runDetector, formatDetector, detectorStatus } from './lib/detect.js';

/* ------------------------------- args ------------------------------- */

function parseArgs(argv) {
  const positional = [];
  const flags = {};
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg.startsWith('--')) {
      const [rawKey, inline] = arg.slice(2).split('=');
      const key = rawKey.replace(/-([a-z])/g, (_, c) => c.toUpperCase());
      if (inline !== undefined) flags[key] = inline;
      else if (argv[i + 1] !== undefined && !argv[i + 1].startsWith('--')) { flags[key] = argv[i + 1]; i += 1; }
      else flags[key] = true;
    } else {
      positional.push(arg);
    }
  }
  return { positional, flags };
}

function readInput(target) {
  if (!target || target === '-') return readFileSync(0, 'utf8');
  if (!existsSync(target)) throw new Error(`arquivo nao encontrado: ${target}`);
  return readFileSync(target, 'utf8');
}

function inferFormat(target, explicit) {
  if (explicit) return explicit;
  if (!target || target === '-') return 'auto';
  if (/\.(tex|latex|ltx)$/i.test(target)) return 'tex';
  if (/\.(md|markdown|mdx)$/i.test(target)) return 'md';
  return 'auto';
}

const ok = (value) => process.stdout.write(`${value}\n`);
const json = (value) => process.stdout.write(`${JSON.stringify(value, null, 2)}\n`);

/* ------------------------------ commands ---------------------------- */

function cmdAudit({ positional, flags }) {
  const target = positional[0];
  const source = readInput(target);
  const report = analyze(source, {
    format: inferFormat(target, flags.format),
    language: flags.lang ?? 'auto',
    targetWords: flags.words ? Number(flags.words) : undefined,
  });

  if (!report.ok) {
    if (flags.json) json(report);
    else ok(`[proseqa] ${report.message}`);
    process.exitCode = 2;
    return;
  }

  if (flags.out) {
    writeFileSync(flags.out, formatMarkdownReport(report, target ?? 'stdin'), 'utf8');
    ok(`[proseqa] relatorio escrito em ${flags.out}`);
  }

  if (flags.json) json(report);
  else ok(formatReport(report, { maxHits: Number(flags.maxHits ?? 25) }));

  const failOver = flags.failOver ?? flags['fail-over'];
  if (failOver !== undefined && report.score > Number(failOver)) {
    ok(`[proseqa] GATE FALHOU: score ${report.score} > ${failOver}`);
    process.exitCode = 1;
  }
}

function cmdTex({ positional, flags }) {
  const mainPath = positional[0];
  if (!mainPath) throw new Error('uso: proseqa tex <main.tex>');
  const absolute = resolve(mainPath);
  const { tex, files } = collectTex(absolute);
  const bib = flags.bib ? { path: resolve(flags.bib), text: readFileSync(resolve(flags.bib), 'utf8') } : loadBibIfPresent(dirname(absolute));
  const structure = checkStructure({ tex });
  const bibliography = bib ? checkBibliography({ tex, bibText: bib.text }) : null;
  const report = analyze(tex, { format: 'tex', language: flags.lang ?? 'auto' });
  const logPath = flags.log ? resolve(flags.log) : join(dirname(absolute), `${basename(absolute, '.tex')}.log`);
  const log = existsSync(logPath) ? parseLog(readFileSync(logPath, 'utf8')) : null;

  const result = {
    ok: true,
    main: absolute,
    inputs: files,
    prose: report.ok ? { score: report.score, grade: report.grade, verdict: report.verdict, metrics: report.metrics } : null,
    structure,
    bibliography,
    log: log ? { pages: log.pages, errors: log.errors.length, warnings: log.warnings.length, undefinedRefs: log.undefinedRefs, undefinedCites: log.undefinedCites, overfull: log.overfull } : null,
    problems: [],
    styleReport: report,
  };

  const problems = result.problems;
  if (structure.undefinedRefs.length) problems.push(`${structure.undefinedRefs.length} \\ref sem \\label: ${structure.undefinedRefs.slice(0, 6).join(', ')}`);
  if (structure.duplicateLabels.length) problems.push(`labels duplicados: ${structure.duplicateLabels.join(', ')}`);
  if (structure.figures.withoutCaption) problems.push(`${structure.figures.withoutCaption} figura(s) sem caption`);
  if (structure.tables.withoutCaption) problems.push(`${structure.tables.withoutCaption} tabela(s) sem caption`);
  if (structure.graphics.absolute.length) problems.push(`${structure.graphics.absolute.length} \\includegraphics com caminho absoluto (quebra reprodutibilidade)`);
  if (structure.todos) problems.push(`${structure.todos} marcador(es) TODO/FIXME no texto`);
  if (structure.placeholders) problems.push(`${structure.placeholders} placeholder(s) tipo TBD/lorem`);
  if (structure.hyperrefOrderOk === false) problems.push('hyperref nao esta entre os ultimos pacotes do preambulo');
  if (bibliography?.undefinedCites.length) problems.push(`${bibliography.undefinedCites.length} \\cite sem entrada no .bib: ${bibliography.undefinedCites.slice(0, 6).join(', ')}`);
  if (bibliography?.missingDoi.length) problems.push(`${bibliography.missingDoi.length} entrada(s) sem DOI/URL`);
  if (log?.errors.length) problems.push(`${log.errors.length} erro(s) no log`);

  if (flags.json) { json(result); return; }

  ok(`=== proseqa tex: ${absolute} ===`);
  ok(`${files.length} arquivo(s) LaTeX, ${structure.refs} \\ref, ${structure.labels} \\label, ${structure.figures.total} figura(s), ${structure.tables.total} tabela(s)`);
  if (report.ok) {
    ok(`prosa: score ${report.score}/100 (${report.grade}) — ${report.verdict}`);
    ok(`  ${report.metrics.words} palavras, ${report.metrics.sentences} frases, CV de frase ${report.metrics.sentenceLengthCv}, ${report.evidence.unbacked.length} afirmacao(oes) sem evidencia`);
  }
  if (bibliography) {
    ok(`bibliografia: ${bibliography.citedCount} chaves citadas / ${bibliography.entryCount} entradas`);
    if (bibliography.unusedEntries.length) ok(`  nao citadas: ${bibliography.unusedEntries.slice(0, 8).join(', ')}${bibliography.unusedEntries.length > 8 ? ` (+${bibliography.unusedEntries.length - 8})` : ''}`);
  }
  if (log) ok(`log: ${log.pages} pagina(s), ${log.errors.length} erro(s), ${log.overfull} overfull`);
  ok('');
  if (problems.length === 0) ok('nenhum problema estrutural encontrado.');
  else {
    ok('problemas:');
    for (const problem of problems) ok(`  - ${problem}`);
  }
  ok('');
  ok(formatReport(report, { maxHits: Number(flags.maxHits ?? 15), showComponents: Boolean(flags.components) }));
}

function cmdBib({ positional, flags }) {
  const mainPath = positional[0];
  if (!mainPath) throw new Error('uso: proseqa bib <main.tex> [--bib refs.bib]');
  const absolute = resolve(mainPath);
  const { tex } = collectTex(absolute);
  const bib = flags.bib ? { path: resolve(flags.bib), text: readFileSync(resolve(flags.bib), 'utf8') } : loadBibIfPresent(dirname(absolute));
  if (!bib) throw new Error('nenhum .bib encontrado; passe --bib');
  const result = checkBibliography({ tex, bibText: bib.text });
  if (flags.json) { json({ ok: true, bib: bib.path, ...result }); return; }
  ok(`=== bibliografia (${bib.path}) ===`);
  ok(`citadas: ${result.citedCount} | entradas: ${result.entryCount}`);
  const line = (label, list) => ok(`${label}: ${list.length ? list.join(', ') : '—'}`);
  line('cite sem entrada', result.undefinedCites);
  line('entrada nao citada', result.unusedEntries);
  line('sem DOI/URL', result.missingDoi);
  line('sem ano', result.missingYear);
  line('sem autor', result.missingAuthor);
  line('chave duplicada', result.duplicateKeys);
}

function cmdGates({ positional, flags }) {
  const target = positional[0] ?? '.';
  const result = runGates({
    cwd: process.cwd(),
    target,
    mainFile: flags.mainFile,
    skip: flags.skip ? String(flags.skip).split(',').map((value) => value.trim()).filter(Boolean) : [],
    timeoutMs: flags.timeoutMs ? Number(flags.timeoutMs) : undefined,
  });
  if (flags.json) { json(result); return; }
  ok(result.report);
  if (!result.ok) process.exitCode = 1;
}

function sentencesOf(text) {
  return text.split(/(?<=[.!?])\s+/).map((s) => s.replace(/\s+/g, ' ').trim()).filter((s) => s.length > 20);
}

function cmdDiff({ positional, flags }) {
  const [oldPath, newPath] = positional;
  if (!oldPath || !newPath) throw new Error('uso: proseqa diff <old> <new>');
  const oldText = stripComments(readFileSync(resolve(oldPath), 'utf8'));
  const newText = stripComments(readFileSync(resolve(newPath), 'utf8'));
  const oldSentences = new Set(sentencesOf(oldText));
  const newSentences = new Set(sentencesOf(newText));
  const added = [...newSentences].filter((s) => !oldSentences.has(s));
  const removed = [...oldSentences].filter((s) => !newSentences.has(s));
  const result = {
    ok: true,
    addedCount: added.length,
    removedCount: removed.length,
    added,
    removed,
    netWords: (newText.match(/\S+/g) ?? []).length - (oldText.match(/\S+/g) ?? []).length,
  };
  if (flags.json) { json(result); return; }
  ok(`=== diff: ${basename(oldPath)} -> ${basename(newPath)} ===`);
  ok(`+${added.length} frases / -${removed.length} frases / saldo de palavras: ${result.netWords > 0 ? '+' : ''}${result.netWords}`);
  for (const s of added.slice(0, 20)) ok(`  + ${s}`);
  for (const s of removed.slice(0, 20)) ok(`  - ${s}`);
}

function cmdDetect({ positional, flags }) {
  const target = positional[0];
  const text = readInput(target);
  if (!text.trim()) throw new Error('texto vazio');
  const result = runDetector({
    text,
    device: flags.device ?? 'auto',
    model: flags.model ?? 'default',
  });
  if (flags.json) {
    json(result);
    if (!result.ok) process.exitCode = 1;
    return;
  }
  ok(formatDetector(result));
  if (!result.ok) process.exitCode = 1;
}

function cmdRules({ flags }) {  const categories = RULESET.categories;
  const rules = RULESET.rules.filter((rule) => !flags.category || rule.cat === flags.category);
  if (flags.json) { json({ ok: true, version: RULESET.version, rules }); return; }
  ok(`=== proseqa rules v${RULESET.version} — ${rules.length} regras ===`);
  for (const [id, category] of Object.entries(categories)) {
    const list = rules.filter((rule) => rule.cat === id);
    if (!list.length) continue;
    ok(`\n[${id}] ${category.label}`);
    for (const rule of list) ok(`  (${rule.lang}/sev${rule.sev}) ${rule.id}: ${rule.advice}`);
  }
}

function formatMarkdownReport(report, sourceLabel) {
  const lines = [
    `# Relatorio ProseQA — ${sourceLabel}`,
    '',
    `- score: **${report.score}/100** (${report.grade})`,
    `- idioma: ${report.language} | palavras: ${report.metrics.words} | frases: ${report.metrics.sentences} | paragrafos: ${report.metrics.paragraphs}`,
    `- veredito: ${report.verdict}`,
    '',
    '## Componentes',
    '',
    '| componente | valor | penalidade | leitura |',
    '| --- | --- | --- | --- |',
    ...report.components
      .filter((c) => c.penalty > 0)
      .sort((a, b) => b.penalty - a.penalty)
      .map((c) => `| ${c.label} | ${c.value} ${c.unit} | ${c.penalty} | ${c.explanation} |`),
    '',
    '## Frases sinalizadas',
    '',
  ];
  for (const hit of report.hits) {
    lines.push(`- **${hit.rule}** (${hit.category}, sev ${hit.severity}): "${hit.match}"`);
    if (hit.sentence) lines.push(`  - frase: ${hit.sentence}`);
    lines.push(`  - acao: ${hit.advice}`);
  }
  if (report.evidence.unbacked.length) {
    lines.push('', '## Afirmacoes sem evidencia', '');
    for (const item of report.evidence.unbacked) lines.push(`- ${item.sentence}`);
  }
  lines.push('', '## Nota', '', ...report.notes.map((note) => `- ${note}`));
  return `${lines.join('\n')}\n`;
}

/* -------------------------------- main ------------------------------ */

function main() {
  const argv = process.argv.slice(2);
  const command = argv[0];
  const { positional, flags } = parseArgs(argv.slice(1));
  try {
    switch (command) {
      case 'audit': return cmdAudit({ positional, flags });
      case 'tex': return cmdTex({ positional, flags });
      case 'bib': return cmdBib({ positional, flags });
      case 'gates': return cmdGates({ positional, flags });
      case 'diff': return cmdDiff({ positional, flags });
      case 'detect': return cmdDetect({ positional, flags });
      case 'rules': return cmdRules({ flags });
      case 'version': return ok(`proseqa ${meta.version} (${meta.ruleCount} regras)`);
      case 'help':
      case undefined:
      case '--help':
      case '-h':
        return ok(helpText());
      default:
        process.stderr.write(`comando desconhecido: ${command}\n\n${helpText()}`);
        process.exitCode = 2;
    }
  } catch (error) {
    process.stderr.write(`[proseqa] ${error.message}\n`);
    process.exitCode = 1;
  }
}

function helpText() {
  return `proseqa ${meta.version} — QA deterministico de prosa academica (${meta.ruleCount} regras PT/EN)

  node cli.mjs audit <arquivo|->  audita prosa (md/tex/txt)
      --json --lang pt|en --format tex|md|txt --max-hits N --fail-over N --out relatorio.md
  node cli.mjs tex <main.tex>     estrutura + bib + prosa + log   [--bib refs.bib] [--log main.log]
  node cli.mjs bib <main.tex>     cite sem entrada, entrada nao citada, DOI/ano/autor
  node cli.mjs gates <path>       latexmk/chktex/lacheck/biber/checkcites/latexindent
  node cli.mjs diff <old> <new>   frases adicionadas/removidas entre versoes
  node cli.mjs detect <arq|->     sinal de AI-likeness (modelo local + heuristica)
      --device auto|cuda|cpu  --model default|desklib
  node cli.mjs rules              lista a rubrica
  node cli.mjs version | help

Exemplos:
  node cli.mjs audit artigo.tex --max-hits 40
  node cli.mjs audit - --json < secao.md
  node cli.mjs tex paper/main.tex --json
  node cli.mjs gates paper/ --json`;
}

main();
