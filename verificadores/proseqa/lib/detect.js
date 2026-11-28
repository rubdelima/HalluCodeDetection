/**
 * Bridge to the local AI-likeness lab (plano/lab/check_ai.py).
 *
 * Deliberately optional: if the venv or the script is missing, the caller gets
 * an explained "unavailable" answer instead of an exception. The detector is a
 * diagnostic signal, never a verdict — the report text says so out loud.
 */

import { existsSync, mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';

const PROSEQA_DIR = resolve(dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '..');

export function locateLab() {
  const roots = [
    process.env.PROSEQA_LAB_DIR,
    join(PROSEQA_DIR, '..', 'lab'),
  ].filter(Boolean).map((root) => resolve(root));

  for (const root of roots) {
    const script = join(root, 'check_ai.py');
    const pythons = [
      process.env.PROSEQA_DETECT_PYTHON,
      join(root, 'venv-detect', 'Scripts', 'python.exe'),
      join(root, 'venv-detect', 'bin', 'python'),
    ].filter(Boolean);
    const python = pythons.find((candidate) => existsSync(candidate));
    if (existsSync(script) && python) return { root, script, python };
  }
  return null;
}

export function detectorStatus() {
  const lab = locateLab();
  if (!lab) {
    return {
      available: false,
      reason: 'lab nao encontrado: esperado <workspace>/plano/lab/check_ai.py + venv-detect/. ' +
        'Defina PROSEQA_LAB_DIR ou PROSEQA_DETECT_PYTHON para apontar outro caminho.',
    };
  }
  return { available: true, ...lab };
}

export function runDetector({ text, device = 'auto', model = 'default', timeoutMs = 180_000 }) {
  const status = detectorStatus();
  if (!status.available) return { ok: false, available: false, error: status.reason };

  let sandbox = null;
  try {
    sandbox = mkdtempSync(join(tmpdir(), 'proseqa-detect-'));
    const inputPath = join(sandbox, 'input.txt');
    writeFileSync(inputPath, text, 'utf8');

    const args = [status.script, '--json', '--file', inputPath];
    if (device && device !== 'auto') args.push('--device', device);
    if (model && model !== 'default') args.push('--model', model);

    const result = spawnSync(status.python, args, {
      cwd: status.root,
      encoding: 'utf8',
      timeout: timeoutMs,
      windowsHide: true,
      env: { ...process.env, PYTHONIOENCODING: 'utf-8', PYTHONUTF8: '1' },
    });

    const stdout = `${result.stdout ?? ''}`.trim();
    if (!stdout) {
      return {
        ok: false,
        available: true,
        error: `check_ai.py nao retornou JSON (status ${result.status}): ${`${result.stderr ?? ''}`.trim().split('\n').slice(-3).join(' ')}`,
      };
    }

    const parsed = JSON.parse(stdout);
    const sample = Array.isArray(parsed) ? parsed[0] : parsed;
    const slop = sample?.heuristic?.slop ?? {};
    const hitList = Array.isArray(slop.hits) ? slop.hits : [];

    return {
      ok: true,
      available: true,
      model: {
        name: sample?.model?.model ?? null,
        probability: sample?.model?.available ? round(sample.model.ai_prob, 3) : null,
        maxChunk: sample?.model?.available ? round(sample.model.ai_prob_max_chunk, 3) : null,
        device: sample?.model?.device ?? null,
        deviceName: sample?.model?.device_name ?? null,
        elapsedMs: sample?.model?.elapsed_s != null ? Math.round(sample.model.elapsed_s * 1000) : null,
        error: sample?.model?.error ?? null,
      },
      heuristic: {
        weightedHits: slop.weighted_hits ?? null,
        densityPer100Words: slop.density_per_100w != null ? round(slop.density_per_100w, 2) : null,
        band: slop.banda ?? null,
        triggers: hitList.reduce((total, hit) => total + (hit.n ?? 1), 0),
        top: hitList.slice(0, 8).map((hit) => ({
          label: hit.label,
          category: hit.categoria,
          weight: hit.peso,
          count: hit.n,
          examples: (hit.exemplos ?? []).slice(0, 3),
        })),
      },
      metrics: sample?.heuristic?.metrics ?? null,
      signal: sample?.signal ?? null,
      words: sample?.heuristic?.n_words ?? null,
      language: sample?.lang ?? null,
    };
  } catch (error) {
    return { ok: false, available: true, error: `falha ao executar o detector: ${error.message}` };
  } finally {
    if (sandbox) rmSync(sandbox, { recursive: true, force: true });
  }
}

export function formatDetector(result) {
  if (!result.ok) {
    return result.available === false
      ? `[proseqa detect] indisponivel — ${result.error}\nSem o laboratorio, use apenas a rubrica do ProseQA (heuristica local).`
      : `[proseqa detect] erro — ${result.error}`;
  }
  const lines = [];
  lines.push('=== ProseQA detect — sinal de AI-likeness (informativo, nao veredito) ===');
  lines.push(`idioma=${result.language}  palavras=${result.words}`);
  if (result.model.probability != null) {
    lines.push(`modelo: ${result.model.name} → P(IA)=${result.model.probability} ` +
      `(max/tracho ${result.model.maxChunk}) · ${result.model.device}${result.model.deviceName ? ` (${result.model.deviceName})` : ''} · ${result.model.elapsedMs} ms`);
  } else {
    lines.push(`modelo: indisponivel (${result.model.error ?? 'desligado'})`);
  }
  lines.push(`heuristica: ${result.heuristic.triggers} gatilhos · densidade ${result.heuristic.densityPer100Words}/100 palavras · banda ${result.heuristic.band}`);
  for (const hit of result.heuristic.top) {
    const examples = hit.examples.length ? ` — ex.: ${hit.examples.join(', ')}` : '';
    lines.push(`  [${hit.category}, peso ${hit.weight}] ${hit.label} x${hit.count}${examples}`);
  }
  if (result.signal) lines.push(`leitura: ${result.signal}`);
  lines.push('');
  lines.push('Regra: use para revisar prosa, nunca para acusar autor nem para "passar" em detector.');
  lines.push('Se o modelo e a heuristica divergirem, a heuristica costuma estar mais perto da verdade em PT (o modelo treinado em EN inverte o sinal em portugues).');
  return lines.join('\n');
}

function round(value, digits = 3) {
  const factor = 10 ** digits;
  return Math.round(value * factor) / factor;
}

export { readFileSync as _readFileSync };
