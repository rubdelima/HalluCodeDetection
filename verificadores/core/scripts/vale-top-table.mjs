#!/usr/bin/env node
// Emite as linhas markdown da tabela "top N" do Vale: um alerta representativo
// por regra (preferindo corpo do texto, nao o resumo/abstract), ordenado por
// severidade e frequencia; completa com ocorrencias adicionais ate N.
//
// Uso: node vale-top-table.mjs <vale.json> <manuscript.txt> [--top N]

import { readFileSync } from 'node:fs';

const [valePath, textPath] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const i = process.argv.indexOf('--top');
const topN = i > -1 ? Number(process.argv[i + 1]) : 20;

const raw = JSON.parse(readFileSync(valePath, 'utf8'));
const alerts = Object.entries(raw)
  .filter(([, v]) => Array.isArray(v))
  .flatMap(([, list]) => list);
const lines = readFileSync(textPath, 'utf8').split(/\r?\n/);

const SEV = { error: 0, warning: 1, suggestion: 2 };
const cell = (s) => String(s).replace(/\|/g, '\\|').replace(/\s+/g, ' ').trim();

function sentenceFor(a) {
  const line = lines[a.Line - 1] ?? '';
  const [start] = a.Span;
  const before = line.slice(0, start);
  const startIdx =
    Math.max(before.lastIndexOf('. '), before.lastIndexOf('? '), before.lastIndexOf('! '), -1) + 1;
  const after = line.slice(start);
  const m = after.match(/[.?!](\s|$)/);
  const endIdx = m ? start + m.index + 1 : line.length;
  return line.slice(startIdx, endIdx).trim();
}

const byRule = new Map();
for (const a of alerts) {
  if (!byRule.has(a.Check)) byRule.set(a.Check, []);
  byRule.get(a.Check).push(a);
}

// Escolhe representante do corpo (> linha 20) para evitar vies do abstract.
const reps = [];
for (const [rule, list] of byRule) {
  const body = list.find((a) => a.Line > 20) ?? list[0];
  reps.push({ rule, n: list.length, sev: body.Severity, alert: body });
}
reps.sort((x, y) => SEV[x.sev] - SEV[y.sev] || y.n - x.n);

const chosen = reps.slice(0, topN);
// Preenche com ocorrencias extras das regras mais frequentes, se sobrarem vagas.
const rest = alerts
  .filter((a) => a.Line > 20 && !chosen.some((c) => c.alert === a))
  .sort((a, b) => SEV[a.Severity] - SEV[b.Severity] || b.Check.length - a.Check.length);
while (chosen.length < topN && rest.length) {
  const a = rest.shift();
  chosen.push({ rule: a.Check, n: byRule.get(a.Check).length, sev: a.Severity, alert: a });
}

const out = chosen.map(({ rule, n, sev, alert }) => {
  const sug = (alert.Suggestions ?? []).filter(Boolean).slice(0, 2).join('; ');
  return `| L${alert.Line} | \`${rule}\` (${n}×) | ${sev} | ${cell(sentenceFor(alert)).slice(0, 150)} | ${cell(sug) || cell(alert.Message)} |`;
});
console.log(out.join('\n'));
