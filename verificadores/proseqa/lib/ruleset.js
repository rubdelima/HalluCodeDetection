/**
 * Rubric data access. Kept separate from the engine so that other tools
 * (skills, checks, docs) can read the rules without importing the analyzer.
 */

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));

export const RULESET = JSON.parse(readFileSync(join(HERE, 'rules.json'), 'utf8'));

export function rulesFor(language) {
  return RULESET.rules.filter((rule) => rule.lang === 'any' || rule.lang === language);
}

export function categories() {
  return RULESET.categories;
}

export function checklistMarkdown(language = 'pt') {
  const byCategory = new Map();
  for (const rule of rulesFor(language)) {
    const list = byCategory.get(rule.cat) ?? [];
    list.push(rule);
    byCategory.set(rule.cat, list);
  }
  const lines = [];
  for (const [id, list] of byCategory) {
    lines.push(`### ${RULESET.categories[id].label}`);
    lines.push('');
    for (const rule of list) lines.push(`- [ ] \`${rule.id}\` — /${rule.re}/ — ${rule.advice}`);
    lines.push('');
  }
  return lines.join('\n');
}
