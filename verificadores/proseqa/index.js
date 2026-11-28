/**
 * ProseQA — local writing-QA server for DeepSeek Harness.
 *
 * Registers four deterministic tools (the DSH equivalent of a local MCP
 * writing server). No network, no model calls: every finding points at a span
 * of text the author can inspect.
 *
 *   proseqa_audit  — slop/evidence/rhythm audit of a text or file
 *   proseqa_tex    — LaTeX manuscript check (structure, bib, prose, log)
 *   proseqa_gates  — run latexmk/chktex/biber/... and triage the result
 *   proseqa_rules  — print the rubric
 */

import { readFileSync, existsSync, statSync, writeFileSync } from 'node:fs';
import { resolve, dirname, basename, join, isAbsolute } from 'node:path';
import { analyze, formatReport, meta } from './lib/engine.js';
import {
  collectTex, checkBibliography, checkStructure, parseLog, loadBibIfPresent,
} from './lib/latex.js';
import { RULESET, checklistMarkdown } from './lib/ruleset.js';
import { runGates } from './lib/gates.js';
import { runDetector, formatDetector, detectorStatus } from './lib/detect.js';

export const name = 'proseqa';

export const inject = ['tools', 'systemPrompt'];

/** Resolve the session working directory the same way core tools do. */
function currentDir(exec, ctx) {
  try {
    if (exec?.workspaceDir) return exec.workspaceDir;
    if (exec?.workingDirectory) return exec.workingDirectory;
    if (ctx?.workingDirectory?.get) {
      const session = exec?.agent?.session;
      const dir = session ? ctx.workingDirectory.get(session) : ctx.workingDirectory.get();
      if (dir) return dir;
    }
  } catch {
    /* fall through to process.cwd() */
  }
  return process.cwd();
}
/* --------------------------------- text ----------------------------- */

function readTarget(target, cwd) {
  if (/^https?:\/\//i.test(target)) throw new Error('URL nao suportada; salve o texto em arquivo ou passe o conteudo direto.');
  const absolute = isAbsolute(target) ? target : resolve(cwd ?? process.cwd(), target);
  if (!existsSync(absolute)) throw new Error(`arquivo nao encontrado: ${absolute}`);
  return { path: absolute, text: readFileSync(absolute, 'utf8') };
}

function inferFormat(target) {
  if (/\.(tex|latex|ltx)$/i.test(target)) return 'tex';
  if (/\.(md|markdown|mdx)$/i.test(target)) return 'md';
  return 'auto';
}

/* -------------------------------- tools ----------------------------- */

function auditTool(ctx) {
  return {
    name: 'proseqa_audit',
    description:
      'Audita prosa academica (PT/EN) contra uma rubrica deterministica de AI-slop e contrato de evidencia: ' +
      'score 0-100, frases sinalizadas com a regra violada e a acao, afirmacoes de resultado sem numero/estatistica/citacao, ' +
      'ritmo de frase (CV), diversidade lexical e densidade de hedges/conectivos. ' +
      'Aceita texto puro ou caminho de arquivo (.tex/.md/.txt). Use ANTES de entregar qualquer texto academico e depois de cada reescrita.',
    parameters: {
      type: 'object',
      properties: {
        text: { type: 'string', description: 'Texto a auditar. Ignorado se path for dado.' },
        path: { type: 'string', description: 'Arquivo .tex/.md/.txt a auditar (relativo ao workspace ou absoluto).' },
        format: { type: 'string', enum: ['auto', 'tex', 'md', 'txt'], description: 'Formato. Default: inferido.' },
        language: { type: 'string', enum: ['auto', 'pt', 'en'], description: 'Idioma da rubrica. Default: auto.' },
        maxHits: { type: 'number', description: 'Maximo de ocorrencias listadas (default 25).' },
        failOver: { type: 'number', description: 'Se o score passar deste valor, ok=false (gate para CI).' },
        reportPath: { type: 'string', description: 'Opcional: grava um relatorio markdown nesse caminho.' },
      },
      required: [],
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          ok: { type: 'boolean' },
          score: { type: 'number' },
          grade: { type: 'string' },
          verdict: { type: 'string' },
          words: { type: 'number' },
          unbacked: { type: 'number' },
          topRules: { type: 'array', items: { type: 'string' } },
          report: { type: 'string' },
        },
        required: ['ok', 'report'],
      },
      render: (_args, value) => [{ type: 'text', text: value.report }],
    },
    async execute(args, exec) {
      const cwd = currentDir(exec, ctx);
      const source = args.path
        ? readTarget(args.path, cwd).text
        : (args.text ?? '');
      if (!source.trim()) throw new Error('passe `text` ou `path`.');

      const report = analyze(source, {
        format: args.format ?? (args.path ? inferFormat(args.path) : 'auto'),
        language: args.language ?? 'auto',
      });

      if (!report.ok) {
        return { ok: false, report: `[proseqa] ${report.message}` };
      }

      if (args.reportPath) {
        const out = isAbsolute(args.reportPath) ? args.reportPath : resolve(cwd, args.reportPath);
        writeFileSync(out, toMarkdown(report, args.path ?? 'inline'), 'utf8');
      }

      const text = formatReport(report, { maxHits: args.maxHits ?? 25 });
      const topRules = [...report.hits.reduce((map, hit) => map.set(hit.rule, (map.get(hit.rule) ?? 0) + 1), new Map()).entries()]
        .sort((a, b) => b[1] - a[1])
        .slice(0, 5)
        .map(([rule, count]) => `${rule} x${count}`);

      const gateFailed = args.failOver !== undefined && report.score > args.failOver;
      return {
        ok: !gateFailed,
        score: report.score,
        grade: report.grade,
        verdict: report.verdict,
        words: report.metrics.words,
        unbacked: report.evidence.unbacked.length,
        topRules,
        report: gateFailed ? `${text}\n\n[gate] FALHOU: score ${report.score} > ${args.failOver}` : text,
      };
    },
  };
}

function texTool(ctx) {
  return {
    name: 'proseqa_tex',
    description:
      'Checa um manuscrito LaTeX de ponta a ponta: expande \\input/\\include, audita a prosa extraida, valida estrutura ' +
      '(\\ref sem \\label, labels duplicados, figura/tabela sem caption, caminho absoluto em \\includegraphics, TODO/lorem, ordem do hyperref), ' +
      'conferir .bib (citacao sem entrada, entrada nao citada, sem DOI/ano/autor) e triagem do .log. ' +
      'Retorna problemas acionaveis + score de prosa.',
    parameters: {
      type: 'object',
      properties: {
        path: { type: 'string', description: 'Caminho do main.tex.' },
        bib: { type: 'string', description: 'Caminho do .bib (default: procura refs.bib/references.bib na pasta).' },
        log: { type: 'string', description: 'Caminho do .log (default: main.log ao lado do main.tex).' },
        language: { type: 'string', enum: ['auto', 'pt', 'en'], description: 'Idioma da rubrica (default auto).' },
        maxHits: { type: 'number', description: 'Maximo de ocorrencias de slop (default 15).' },
      },
      required: ['path'],
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          ok: { type: 'boolean' },
          problems: { type: 'array', items: { type: 'string' } },
          score: { type: 'number' },
          report: { type: 'string' },
        },
        required: ['ok', 'report'],
      },
      render: (_args, value) => [{ type: 'text', text: value.report }],
    },
    async execute(args, exec) {
      const cwd = currentDir(exec, ctx);
      const absolute = isAbsolute(args.path) ? args.path : resolve(cwd, args.path);
      if (!existsSync(absolute)) throw new Error(`arquivo nao encontrado: ${absolute}`);

      const { tex, files } = collectTex(absolute);
      const bib = args.bib
        ? { path: isAbsolute(args.bib) ? args.bib : resolve(cwd, args.bib), text: readFileSync(isAbsolute(args.bib) ? args.bib : resolve(cwd, args.bib), 'utf8') }
        : loadBibIfPresent(dirname(absolute));
      const structure = checkStructure({ tex });
      const bibliography = bib ? checkBibliography({ tex, bibText: bib.text }) : null;
      const prose = analyze(tex, { format: 'tex', language: args.language ?? 'auto' });
      const logPath = args.log
        ? (isAbsolute(args.log) ? args.log : resolve(cwd, args.log))
        : join(dirname(absolute), `${basename(absolute, '.tex')}.log`);
      const log = existsSync(logPath) ? parseLog(readFileSync(logPath, 'utf8')) : null;

      const problems = [];
      if (structure.undefinedRefs.length) problems.push(`${structure.undefinedRefs.length} \\ref sem \\label: ${structure.undefinedRefs.slice(0, 6).join(', ')}`);
      if (structure.duplicateLabels.length) problems.push(`labels duplicados: ${structure.duplicateLabels.join(', ')}`);
      if (structure.unreferencedLabels.length) problems.push(`${structure.unreferencedLabels.length} \\label nunca referenciado (figure/table flutuando sem chamada no texto?)`);
      if (structure.figures.withoutCaption) problems.push(`${structure.figures.withoutCaption} figura(s) sem \\caption`);
      if (structure.tables.withoutCaption) problems.push(`${structure.tables.withoutCaption} tabela(s) sem \\caption`);
      if (structure.graphics.absolute.length) problems.push(`${structure.graphics.absolute.length} \\includegraphics com caminho absoluto: ${structure.graphics.absolute.slice(0, 3).join(', ')}`);
      if (structure.todos) problems.push(`${structure.todos} marcador(es) TODO/FIXME`);
      if (structure.placeholders) problems.push(`${structure.placeholders} placeholder(s) TBD/lorem`);
      if (structure.hyperrefOrderOk === false) problems.push('hyperref nao esta entre os ultimos pacotes do preambulo');
      if (bibliography?.undefinedCites.length) problems.push(`${bibliography.undefinedCites.length} \\cite sem entrada no .bib: ${bibliography.undefinedCites.slice(0, 6).join(', ')}`);
      if (bibliography?.missingDoi.length) problems.push(`${bibliography.missingDoi.length} entrada(s) sem DOI/URL: ${bibliography.missingDoi.slice(0, 5).join(', ')}`);
      if (log?.errors.length) problems.push(`${log.errors.length} erro(s) no log (rode proseqa_gates)`);

      const lines = [];
      lines.push(`=== proseqa tex: ${absolute} ===`);
      lines.push(`${files.length} arquivo(s): ${files.map((f) => basename(f)).join(', ')}`);
      lines.push(`estrutura: ${structure.refs} \\ref, ${structure.labels} \\label, ${structure.figures.total} figura(s), ${structure.tables.total} tabela(s), ${structure.graphics.total} grafico(s)`);
      if (prose.ok) lines.push(`prosa: score ${prose.score}/100 (${prose.grade}) — ${prose.verdict} | ${prose.metrics.words} palavras, CV de frase ${prose.metrics.sentenceLengthCv}, ${prose.evidence.unbacked.length} afirmacao(oes) sem evidencia`);
      if (bibliography) lines.push(`bibliografia: ${bibliography.citedCount} citadas / ${bibliography.entryCount} entradas${bibliography.unusedEntries.length ? `, ${bibliography.unusedEntries.length} nao citada(s)` : ''}`);
      if (log) lines.push(`log: ${log.pages} pagina(s), ${log.errors.length} erro(s), ${log.undefinedRefs.length} ref indefinida, ${log.overfull} overfull`);
      lines.push('');
      lines.push(problems.length ? 'problemas:' : 'nenhum problema estrutural encontrado.');
      for (const problem of problems) lines.push(`  - ${problem}`);
      if (prose.ok) {
        lines.push('');
        lines.push(formatReport(prose, { maxHits: args.maxHits ?? 15, showComponents: false }));
      }

      return { ok: true, problems, score: prose.ok ? prose.score : 0, report: lines.join('\n') };
    },
  };
}

function gatesTool(ctx) {
  return {
    name: 'proseqa_gates',
    description:
      'Roda os gates de compilacao/revisao de um projeto LaTeX e devolve veredito por gate: latexmk (compile), chktex, lacheck, ' +
      'biber --validate-datamodel, checkcites e latexindent, mais triagem do .log e tamanho do PDF. ' +
      'Ferramentas ausentes sao listadas (nao falham o gate). Use antes de submeter.',
    parameters: {
      type: 'object',
      properties: {
        path: { type: 'string', description: 'main.tex ou diretorio do projeto.' },
        mainFile: { type: 'string', description: 'Nome do arquivo principal quando path e diretorio (default main.tex).' },
        skip: { type: 'array', items: { type: 'string' }, description: 'Gates a pular: compile, chktex, lacheck, biber, checkcites, latexindent.' },
        timeoutMs: { type: 'number', description: 'Timeout por comando (default 180000).' },
      },
      required: ['path'],
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          ok: { type: 'boolean' },
          failed: { type: 'array', items: { type: 'string' } },
          report: { type: 'string' },
        },
        required: ['ok', 'report'],
      },
      render: (_args, value) => [{ type: 'text', text: value.report }],
    },
    async execute(args, exec) {
      const cwd = currentDir(exec, ctx);
      const result = runGates({
        cwd,
        target: args.path,
        mainFile: args.mainFile,
        skip: args.skip ?? [],
        timeoutMs: args.timeoutMs ?? 180_000,
      });
      return { ok: result.failed.length === 0, failed: result.failed, report: result.report };
    },
  };
}

function detectTool(ctx) {
  return {
    name: 'proseqa_detect',
    description:
      'Mede sinal de AI-likeness de um texto: classificador local (MayZhou/e5-small-lora, roda em CUDA se houver GPU) ' +
      'mais heuristica lexical PT/EN (densidade de gatilhos, banda alta/baixa, metricas de ritmo). ' +
      'INFORMATIVO, nunca veredito de autoria: RAID 2024 mostra que parafrase derruba detector e Liang 2023 mediu 61% de ' +
      'falso positivo em nao-nativos. O modelo e treinado em ingles e INVERTE o sinal em portugues — em PT confie na heuristica.',
    parameters: {
      type: 'object',
      properties: {
        text: { type: 'string', description: 'Texto a analisar. Ignorado se path for dado.' },
        path: { type: 'string', description: 'Arquivo .tex/.md/.txt (relativo ao workspace ou absoluto).' },
        device: { type: 'string', enum: ['auto', 'cuda', 'cpu'], description: 'Dispositivo do modelo (default auto).' },
        model: { type: 'string', description: 'Modelo do laboratorio: default (33M) ou desklib (DeBERTa-large).' },
      },
      required: [],
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          ok: { type: 'boolean' },
          probability: { type: 'number' },
          band: { type: 'string' },
          report: { type: 'string' },
        },
        required: ['ok', 'report'],
      },
      render: (_args, value) => [{ type: 'text', text: value.report }],
    },
    async execute(args, exec) {
      const cwd = currentDir(exec, ctx);
      const source = args.path ? readTarget(args.path, cwd).text : (args.text ?? '');
      if (!source.trim()) throw new Error('passe `text` ou `path`.');

      const result = runDetector({
        text: source,
        device: args.device ?? 'auto',
        model: args.model ?? 'default',
      });
      if (!result.ok) {
        return { ok: false, report: formatDetector(result) };
      }
      return {
        ok: true,
        probability: result.model.probability ?? -1,
        band: result.heuristic.band ?? 'desconhecida',
        report: formatDetector(result),
      };
    },
  };
}

function rulesTool() {
  return {
    name: 'proseqa_rules',
    description:
      'Lista a rubrica anti-slop (regras PT/EN com regex, severidade e acao) ou gera um checklist markdown. ' +
      'Use quando precisar justificar uma correcao ou revisar manualmente sem rodar o score.',
    parameters: {
      type: 'object',
      properties: {
        language: { type: 'string', enum: ['pt', 'en'], description: 'Idioma das regras (default pt).' },
        category: { type: 'string', description: 'Categoria: hype, framing, vague, connective, meta, empty, hedge, cliche, structure, translation.' },
        checklist: { type: 'boolean', description: 'Se true, devolve checklist markdown em vez da lista.' },
      },
      required: [],
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          ok: { type: 'boolean' },
          count: { type: 'number' },
          report: { type: 'string' },
        },
        required: ['ok', 'report'],
      },
      render: (_args, value) => [{ type: 'text', text: value.report }],
    },
    async execute(args) {
      const language = args.language ?? 'pt';
      const rules = RULESET.rules.filter((rule) => (rule.lang === 'any' || rule.lang === language) && (!args.category || rule.cat === args.category));
      if (args.checklist) {
        return { ok: true, count: rules.length, report: checklistMarkdown(language) };
      }
      const lines = [`=== rubrica proseqa v${RULESET.version} — ${rules.length} regras (${language}) ===`];
      const byCategory = new Map();
      for (const rule of rules) {
        const list = byCategory.get(rule.cat) ?? [];
        list.push(rule);
        byCategory.set(rule.cat, list);
      }
      for (const [id, list] of byCategory) {
        lines.push('');
        lines.push(`[${id}] ${RULESET.categories[id].label}`);
        for (const rule of list) lines.push(`  sev${rule.sev} ${rule.id} — ${rule.advice}`);
      }
      return { ok: true, count: rules.length, report: lines.join('\n') };
    },
  };
}

function toMarkdown(report, label) {
  const lines = [
    `# Relatorio ProseQA — ${label}`,
    '',
    `- score: **${report.score}/100** (${report.grade}) — ${report.verdict}`,
    `- idioma: ${report.language} | ${report.metrics.words} palavras | ${report.metrics.sentences} frases | ${report.metrics.paragraphs} paragrafos`,
    '',
    '| componente | valor | penalidade | leitura |',
    '| --- | --- | --- | --- |',
    ...report.components.filter((c) => c.penalty > 0).sort((a, b) => b.penalty - a.penalty)
      .map((c) => `| ${c.label} | ${c.value} ${c.unit} | ${c.penalty} | ${c.explanation} |`),
    '',
    '## Ocorrencias',
    '',
  ];
  for (const hit of report.hits) lines.push(`- **${hit.rule}** (sev ${hit.severity}): "${hit.match}" — ${hit.advice}`);
  if (report.evidence.unbacked.length) {
    lines.push('', '## Afirmacoes sem evidencia', '');
    for (const item of report.evidence.unbacked) lines.push(`- ${item.sentence}`);
  }
  return `${lines.join('\n')}\n`;
}

/* -------------------------------- apply ----------------------------- */

export function apply(ctx) {
  const tools = [auditTool(ctx), texTool(ctx), gatesTool(ctx), rulesTool(), detectTool(ctx)];
  for (const tool of tools) {
    try {
      ctx.tools.register(tool);
    } catch (error) {
      ctx.logger?.warn?.(`proseqa: falha ao registrar ${tool.name}: ${error.message}`);
    }
  }

  if (ctx.systemPrompt?.section) {
    try {
      ctx.systemPrompt.section({
        name: 'tool:proseqa',
        order: ctx.systemPrompt.getSectionOrder?.('TOOLS') ?? 500,
        text:
          'ProseQA tools (local, deterministic) are available. Run proseqa_audit on any academic paragraph before delivering it, ' +
          'and proseqa_tex/proseqa_gates before submitting a LaTeX manuscript. Treat the score as a diagnostic: the fix is to add ' +
          'evidence (number, statistic, citation, condition) or delete the sentence, never to chase a detector. Report the score and the ' +
          'flagged sentences you actually rewrote.',
      });
    } catch {
      /* optional hook */
    }
  }
}
