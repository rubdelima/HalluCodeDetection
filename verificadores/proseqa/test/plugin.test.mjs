import { test } from 'node:test';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { mkdtempSync, copyFileSync, rmSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';

import { apply, inject, name } from '../index.js';

const HERE = dirname(fileURLToPath(import.meta.url));

function fakeContext() {
  const registered = new Map();
  const sections = [];
  return {
    registered,
    sections,
    ctx: {
      tools: { register: (tool) => registered.set(tool.name, tool) },
      systemPrompt: { section: (section) => sections.push(section) },
    },
  };
}

test('plugin registers the five proseqa tools and a system-prompt section', () => {
  const { registered, ctx, sections } = fakeContext();
  apply(ctx);
  assert.equal(name, 'proseqa');
  assert.deepEqual(inject, ['tools']);
  assert.deepEqual([...registered.keys()].sort(), ['proseqa_audit', 'proseqa_detect', 'proseqa_gates', 'proseqa_rules', 'proseqa_tex']);
  assert.equal(sections.length, 1);
  assert.match(sections[0].text, /proseqa_audit/);
});

test('proseqa_detect answers with a report or an explained unavailability', async () => {
  const { registered, ctx } = fakeContext();
  apply(ctx);
  const tool = registered.get('proseqa_detect');
  const result = await tool.execute({ text: 'It is important to note that AI plays a crucial role in todays landscape.' }, { workingDirectory: HERE });
  assert.match(result.report, /AI-likeness|indisponivel|erro/);
  if (result.ok) {
    assert.ok(result.probability >= 0 && result.probability <= 1, `probabilidade fora de faixa: ${result.probability}`);
    assert.ok(['alta', 'media', 'baixa'].includes(result.band), `banda inesperada: ${result.band}`);
    assert.match(result.report, /nunca para acusar autor/);
  }
});

test('proseqa_audit renders a report and honours failOver', async () => {
  const { registered, ctx } = fakeContext();
  apply(ctx);
  const tool = registered.get('proseqa_audit');

  const good = await tool.execute({ text: 'A amostra foi de 24 unidades (n = 24), com desvio de 0,8 %.' }, { workingDirectory: HERE });
  assert.equal(good.ok, true);
  assert.match(good.report, /score \d+\/100/);
  const rendered = tool.output.render({}, good);
  assert.equal(rendered[0].type, 'text');

  const bad = await tool.execute({
    text: 'É importante notar que isso desempenha um papel crucial no cenário atual. Além disso, diversos estudos mostram que é robusto.',
    failOver: 10,
  }, { workingDirectory: HERE });
  assert.equal(bad.ok, false);
  assert.match(bad.report, /\[gate\] FALHOU/);
});

test('proseqa_audit reads a file path relative to the working directory', async () => {
  const { registered, ctx } = fakeContext();
  apply(ctx);
  const tool = registered.get('proseqa_audit');
  const result = await tool.execute({ path: 'fixtures/human-pt.md' }, { workingDirectory: join(HERE) });
  assert.equal(result.ok, true);
  assert.ok(result.words > 100);
});

test('proseqa_tex reports the structural problems of the fixture paper', async () => {
  const { registered, ctx } = fakeContext();
  apply(ctx);
  const tool = registered.get('proseqa_tex');
  const result = await tool.execute({ path: join(HERE, 'fixtures', 'paper', 'main.tex') }, { workingDirectory: HERE });
  assert.equal(result.ok, true);
  const problems = result.problems.join('\n');
  assert.match(problems, /\\ref sem \\label/);
  assert.match(problems, /\\cite sem entrada no \.bib/);
  assert.match(problems, /caminho absoluto/);
  assert.match(problems, /figura\(s\) sem \\caption/);
});

test('proseqa_rules lists rules and can emit a checklist', async () => {
  const { registered, ctx } = fakeContext();
  apply(ctx);
  const tool = registered.get('proseqa_rules');
  const list = await tool.execute({ language: 'pt' });
  assert.ok(list.count > 20);
  assert.match(list.report, /rubrica proseqa/);
  const checklist = await tool.execute({ language: 'en', checklist: true });
  assert.match(checklist.report, /- \[ \]/);
});

test('proseqa_gates degrades gracefully and never mutates the author file', async () => {
  const { registered, ctx } = fakeContext();
  apply(ctx);
  const tool = registered.get('proseqa_gates');
  // run in a throwaway copy so the gate's .log/.aux/.bcf artifacts never touch the fixture
  const sandbox = mkdtempSync(join(tmpdir(), 'proseqa-gates-'));
  try {
    copyFileSync(join(HERE, 'fixtures', 'paper', 'main.tex'), join(sandbox, 'main.tex'));
    copyFileSync(join(HERE, 'fixtures', 'paper', 'refs.bib'), join(sandbox, 'refs.bib'));
    const before = readFileSync(join(sandbox, 'main.tex'), 'utf8');
    const result = await tool.execute({ path: sandbox, skip: ['latexindent'] }, { workingDirectory: sandbox });
    assert.match(result.report, /proseqa gates/);
    assert.ok(Array.isArray(result.failed));
    assert.equal(readFileSync(join(sandbox, 'main.tex'), 'utf8'), before, 'o gate nao pode reescrever main.tex');
  } finally {
    rmSync(sandbox, { recursive: true, force: true });
  }
});
