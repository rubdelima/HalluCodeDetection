/**
 * LaTeX gate runner: compile + lint + bibliography + formatting, with a
 * per-gate verdict. Missing tools are reported, never treated as a failure,
 * so the same code works on a bare machine and on a full MiKTeX install.
 */

import { existsSync, statSync, readFileSync } from 'node:fs';
import { basename, dirname, join, resolve, isAbsolute } from 'node:path';
import { spawnSync } from 'node:child_process';
import { parseLog } from './latex.js';

const GATE_ORDER = ['compile', 'chktex', 'lacheck', 'biber', 'checkcites', 'latexindent'];

/**
 * Tool discovery that survives a stale PATH: DSH's own process keeps the
 * environment it was started with, so a TeX install performed mid-session is
 * invisible to plain `where`. We therefore merge the registry PATH (HKCU +
 * HKLM), the current process PATH, and the usual TeX install locations.
 */
const KNOWN_BIN_DIRS = [
  '%LOCALAPPDATA%\\Programs\\MiKTeX\\miktex\\bin\\x64',
  '%PROGRAMFILES%\\MiKTeX\\miktex\\bin\\x64',
  '%APPDATA%\\MiKTeX\\miktex\\bin\\x64',
  '%USERPROFILE%\\AppData\\Local\\TinyTeX\\bin\\windows',
  '%LOCALAPPDATA%\\Programs\\TinyTeX\\bin\\windows',
  'C:\\Strawberry\\perl\\bin',
  'C:\\texlive\\2025\\bin\\windows',
  'C:\\ProgramData\\chocolatey\\bin',
];

function expandWindowsVars(value) {
  return value.replace(/%([^%]+)%/g, (match, name) => process.env[name] ?? process.env[name.toUpperCase()] ?? match);
}

function registryPath() {
  if (process.platform !== 'win32') return [];
  const keys = [
    ['HKCU', 'HKCU\\Environment'],
    ['HKLM', 'HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Environment'],
  ];
  const values = [];
  for (const [, key] of keys) {
    const result = spawnSync('reg', ['query', key, '/v', 'Path'], { encoding: 'utf8', windowsHide: true });
    if (result.status !== 0) continue;
    const match = `${result.stdout ?? ''}`.match(/Path\s+REG_(?:EXPAND_)?SZ\s+(.+)/i);
    if (match) values.push(...expandWindowsVars(match[1].trim()).split(';'));
  }
  return values.map((value) => value.trim()).filter(Boolean);
}

let cachedPath = null;

export function effectivePath() {
  if (cachedPath) return cachedPath;
  const parts = [
    ...(process.env.PATH ?? '').split(';'),
    ...registryPath(),
    ...KNOWN_BIN_DIRS.map(expandWindowsVars),
  ].map((part) => part.trim()).filter(Boolean);
  cachedPath = [...new Set(parts)].join(';');
  return cachedPath;
}

export function toolEnv() {
  return { ...process.env, PATH: effectivePath(), Path: effectivePath() };
}

function which(command) {
  const probe = spawnSync(
    process.platform === 'win32' ? 'where' : 'which',
    [command],
    { encoding: 'utf8', env: toolEnv(), windowsHide: true, shell: false },
  );
  if (probe.status !== 0) {
    // last resort: probe the known directories directly
    const exts = process.platform === 'win32' ? ['.exe', '.bat', '.cmd'] : [''];
    for (const dir of KNOWN_BIN_DIRS.map(expandWindowsVars)) {
      for (const ext of exts) {
        const candidate = join(dir, `${command}${ext}`);
        if (existsSync(candidate)) return candidate;
      }
    }
    return null;
  }
  const first = `${probe.stdout ?? ''}`.split(/\r?\n/).map((line) => line.trim()).filter(Boolean)[0];
  return first ?? null;
}

function runCommand(command, args, cwd, timeoutMs) {
  const started = Date.now();
  const result = spawnSync(command, args, {
    cwd,
    encoding: 'utf8',
    timeout: timeoutMs,
    shell: false,
    windowsHide: true,
    env: toolEnv(),
  });
  return {
    command: `${command} ${args.join(' ')}`.trim(),
    status: result.status,
    ok: result.status === 0,
    timedOut: result.error?.code === 'ETIMEDOUT' || result.signal === 'SIGTERM',
    ms: Date.now() - started,
    stdout: `${result.stdout ?? ''}`,
    tail: `${result.stdout ?? ''}${result.stderr ?? ''}`.trim().split(/\r?\n/).slice(-30).join('\n'),
  };
}

export function resolveProject({ cwd, target, mainFile }) {
  const absolute = isAbsolute(target) ? target : resolve(cwd, target);
  if (!existsSync(absolute)) throw new Error(`caminho nao encontrado: ${absolute}`);
  const isDir = statSync(absolute).isDirectory();
  const dir = isDir ? absolute : dirname(absolute);
  const main = isDir ? (mainFile ?? 'main.tex') : basename(absolute);
  const mainPath = join(dir, main);
  if (!existsSync(mainPath)) throw new Error(`arquivo principal nao encontrado: ${mainPath}`);
  return { dir, main, mainPath };
}

export function runGates({ cwd = process.cwd(), target = '.', mainFile, skip = [], timeoutMs = 180_000 } = {}) {
  const { dir, main, mainPath } = resolveProject({ cwd, target, mainFile });
  const base = basename(main, '.tex');
  const skipped = new Set(skip);

  const tools = {
    latexmk: which('latexmk'),
    pdflatex: which('pdflatex'),
    chktex: which('chktex'),
    lacheck: which('lacheck'),
    biber: which('biber'),
    checkcites: which('checkcites'),
    latexindent: which('latexindent'),
  };

  const steps = [];
  const push = (id, result) => steps.push({ id, ...result });

  if (!skipped.has('compile')) {
    if (tools.latexmk) {
      push('compile', runCommand('latexmk', ['-pdf', '-interaction=nonstopmode', '-halt-on-error', main], dir, timeoutMs));
    } else if (tools.pdflatex) {
      push('compile', runCommand('pdflatex', ['-interaction=nonstopmode', '-halt-on-error', main], dir, timeoutMs));
    }
  }
  if (tools.chktex && !skipped.has('chktex')) {
    push('chktex', runCommand('chktex', ['-q', '-o', 'chktex.log', main], dir, Math.min(timeoutMs, 60_000)));
  }
  if (tools.lacheck && !skipped.has('lacheck')) {
    push('lacheck', runCommand('lacheck', [main], dir, Math.min(timeoutMs, 60_000)));
  }
  if (tools.biber && !skipped.has('biber')) {
    const bcf = join(dir, `${base}.bcf`);
    if (existsSync(bcf)) push('biber', runCommand('biber', ['--validate-datamodel', bcf], dir, Math.min(timeoutMs, 60_000)));
    else push('biber', { command: 'biber --validate-datamodel', status: 0, ok: true, ms: 0, tail: `${base}.bcf ausente: rode a compilacao primeiro (biblatex so gera .bcf depois de 1 passada).` });
  }
  if (tools.checkcites && !skipped.has('checkcites')) {
    const aux = join(dir, `${base}.aux`);
    if (existsSync(aux)) push('checkcites', runCommand('checkcites', [aux], dir, Math.min(timeoutMs, 60_000)));
  }
  if (tools.latexindent && !skipped.has('latexindent')) {
    // Non-destructive check: format to stdout and compare, never rewrite the
    // author's file behind their back (that would race with editors/agents).
    const formatted = runCommand('latexindent', ['-m', main], dir, Math.min(timeoutMs, 120_000));
    const current = readFileSync(mainPath, 'utf8');
    const normalize = (value) => value.replace(/\r\n?/g, '\n').replace(/\s+$/,'');
    const differs = formatted.ok && normalize(formatted.stdout ?? '') !== normalize(current);
    push('latexindent', {
      ...formatted,
      ok: formatted.ok && !differs,
      status: formatted.ok ? (differs ? 'warn' : 0) : formatted.status,
      note: differs ? 'formatação divergente — rode `latexindent -w -m main.tex` se quiser aplicar' : 'formatação estável',
    });
  }

  const logPath = join(dir, `${base}.log`);
  const log = existsSync(logPath) ? parseLog(readFileSync(logPath, 'utf8')) : null;
  const pdfPath = join(dir, `${base}.pdf`);
  const pdfBytes = existsSync(pdfPath) ? statSync(pdfPath).size : 0;

  const missing = Object.entries(tools).filter(([, path]) => !path).map(([toolName]) => toolName);
  // chktex and lacheck use exit code 2 for "found issues", which is a review item,
  // not a broken tool. Only other non-zero codes are failures.
  const TOLERANT = new Set(['chktex', 'lacheck']);
  for (const step of steps) {
    if (step.status === 'warn') continue;
    if (step.ok) { step.status = 'pass'; continue; }
    if (TOLERANT.has(step.id) && step.status === 2) { step.status = 'warn'; continue; }
    step.status = 'fail';
  }
  const chktexLog = join(dir, 'chktex.log');
  const chktexFindings = TOLERANT.has('chktex') && existsSync(chktexLog)
    ? (readFileSync(chktexLog, 'utf8').match(/^(Warning|Error) \d+ in /gm) ?? []).length
    : 0;
  const failed = steps.filter((step) => step.status === 'fail').map((step) => step.id);
  const warned = steps.filter((step) => step.status === 'warn').map((step) => step.id);

  const lines = [];
  lines.push(`=== proseqa gates: ${dir} / ${main} ===`);
  if (missing.length) lines.push(`ferramentas ausentes: ${missing.join(', ')} (gate parcial — instale para cobertura completa)`);
  for (const id of GATE_ORDER) {
    const step = steps.find((candidate) => candidate.id === id);
    if (!step) {
      if (!skipped.has(id) && !missing.includes(id)) lines.push(`  SKIP  ${id} (pre-requisito ausente)`);
      continue;
    }
    const label = step.status === 'pass' ? 'PASS' : step.status === 'warn' ? 'WARN' : 'FAIL';
    const extra = id === 'chktex' && chktexFindings ? ` — ${chktexFindings} aviso(s) em chktex.log` : '';
    lines.push(`  ${label}  ${id}: ${step.command} (${step.ms} ms)${extra}`);
    if (step.status === 'fail' && step.tail) lines.push(`        ${step.tail.split('\n').slice(-4).join('\n        ')}`);
  }
  if (log) {
    lines.push(`  log: ${log.pages} pagina(s), ${log.errors.length} erro(s), ${log.undefinedRefs.length} ref indefinida, ${log.undefinedCites.length} cite indefinida, ${log.overfull} overfull`);
    for (const error of log.errors.slice(0, 5)) lines.push(`    ! ${error.message}`);
  }
  lines.push(`  pdf: ${pdfBytes ? `${(pdfBytes / 1024).toFixed(1)} KB` : 'ausente'}`);
  if (failed.length) lines.push(`\nveredito: FAIL em ${failed.join(', ')}`);
  else if (warned.length) lines.push(`\nveredito: PASS com avisos (${warned.join(', ')})`);
  else lines.push('\nveredito: PASS');

  return {
    ok: failed.length === 0,
    dir,
    main,
    steps,
    failed,
    warned,
    chktexFindings,
    missing,
    log: log ? { pages: log.pages, errors: log.errors, undefinedRefs: log.undefinedRefs, undefinedCites: log.undefinedCites, overfull: log.overfull } : null,
    pdfBytes,
    report: lines.join('\n'),
  };
}
