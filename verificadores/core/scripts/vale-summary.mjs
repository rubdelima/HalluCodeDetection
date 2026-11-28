#!/usr/bin/env node
// Agrega a saida JSON do Vale (--output=JSON) em contagens por estilo/regra
// e uma lista dos N alertas com mais contexto de frase.
//
// Uso:
//   node vale-summary.mjs <vale.json> <manuscript.txt> [--top N] [--out resumo.json]

import { readFileSync, writeFileSync } from 'node:fs';
import { basename } from 'node:path';

const [valePath, textPath] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const arg = (name, def) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 ? process.argv[i + 1] : def;
};
const topN = Number(arg('top', '20'));
const outPath = arg('out', null);

const raw = JSON.parse(readFileSync(valePath, 'utf8'));
// Vale devolve um mapa arquivo -> alertas.
const files = Object.entries(raw).filter(([, v]) => Array.isArray(v));
const alerts = files.flatMap(([file, list]) => list.map((a) => ({ ...a, file })));

// Texto por linha para reconstruir a frase em volta do alerta.
const lines = readFileSync(textPath, 'utf8').split(/\r?\n/);

function sentenceFor(alert) {
  const line = lines[alert.Line - 1] ?? '';
  const [start] = alert.Span;
  // Janela de frase: recua ate um terminador e avanca ate o proximo.
  const before = line.slice(0, start);
  const startIdx = Math.max(before.lastIndexOf('. '), before.lastIndexOf('? '), before.lastIndexOf('! '), -1) + 1;
  const after = line.slice(start);
  const m = after.match(/[.?!](\s|$)/);
  const endIdx = m ? start + m.index + 1 : line.length;
  return line.slice(startIdx, endIdx).trim().replace(/\s+/g, ' ');
}

const byCheck = new Map();
const byStyle = new Map();
for (const a of alerts) {
  const check = a.Check ?? 'unknown';
  const style = check.split('.')[0];
  byCheck.set(check, (byCheck.get(check) ?? 0) + 1);
  byStyle.set(style, (byStyle.get(style) ?? 0) + 1);
}
const desc = (v) => Object.fromEntries([...v.entries()].sort((x, y) => y[1] - x[1]));

const sorted = [...alerts].sort((a, b) => a.Line - b.Line || a.Span[0] - b.Span[0]);
const top = sorted.slice(0, topN).map((a) => ({
  line: a.Line,
  check: a.Check,
  severity: a.Severity,
  message: a.Message,
  sentence: sentenceFor(a),
  suggestions: (a.Suggestions ?? []).slice(0, 5),
  match: (lines[a.Line - 1] ?? '').slice(a.Span[0], a.Span[1]),
}));

const summary = {
  vale: { file: basename(valePath), files: files.length, totalAlerts: alerts.length },
  byStyle: desc(byStyle),
  byCheck: desc(byCheck),
  severity: (() => {
    const m = new Map();
    for (const a of alerts) m.set(a.Severity, (m.get(a.Severity) ?? 0) + 1);
    return desc(m);
  })(),
  top,
};

if (outPath) writeFileSync(outPath, `${JSON.stringify(summary, null, 2)}\n`, 'utf8');
console.log(JSON.stringify({ total: alerts.length, byStyle: summary.byStyle, byCheck: summary.byCheck, severity: summary.severity }, null, 2));
