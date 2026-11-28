/**
 * ProseQA engine — deterministic, explainable audit of academic prose.
 *
 * Design rule: every number this module reports must be traceable to a span of
 * text the author can look at. No fake model scores, no black box.
 *
 * Exports:
 *   analyze(text, options) -> report
 *   formatReport(report)   -> string (human)
 */

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));
const RULES = JSON.parse(readFileSync(join(HERE, 'rules.json'), 'utf8'));

/* ------------------------------------------------------------------ *
 * Text normalisation and segmentation
 * ------------------------------------------------------------------ */

const ABBREVIATIONS = [
  'et al', 'e.g', 'i.e', 'cf', 'vs', 'Fig', 'Figs', 'Tab', 'Eq', 'Eqs', 'Sec',
  'Dr', 'Dra', 'Prof', 'Sr', 'Sra', 'Mr', 'Ms', 'No', 'Vol', 'pp', 'p', 'ch',
  'apud', 'ibid', 'op', 'cit', 'etc', 'esp', 'ex', 'approx', 'ca', 'resp',
  'Coord', 'Org', 'Univ', 'Dept', 'Inst', 'Ref', 'Refs', 'Cap', 'Tabela', 'Figura',
];

/** Remove LaTeX markup, keeping the prose a human reads in the PDF. */
export function stripLatex(source) {
  let text = source.replace(/\r\n?/g, '\n');

  // comments (but not escaped \%)
  text = text.replace(/(^|[^\\])%.*$/gm, '$1');

  // document body only
  const begin = text.match(/\\begin\{document\}/);
  if (begin) text = text.slice(begin.index + begin[0].length);
  const end = text.search(/\\end\{document\}/);
  if (end >= 0) text = text.slice(0, end);

  // drop environments whose content is not prose
  const dropEnv = [
    'equation', 'equation\\*', 'align', 'align\\*', 'gather', 'gather\\*', 'multline',
    'eqnarray', 'eqnarray\\*', 'displaymath', 'math', 'tikzpicture', 'tabular',
    'tabularx', 'longtable', 'table', 'figure', 'lstlisting', 'verbatim',
    'algorithm', 'algorithmic', 'comment', 'thebibliography',
  ].join('|');
  text = text.replace(
    new RegExp(`\\\\begin\\{(${dropEnv})\\}([\\s\\S]*?)\\\\end\\{\\1\\}`, 'g'),
    (m) => (/\{table\*?\}|\{figure\*?\}/.test(m) ? extractCaptions(m) : '\n\n'),
  );


  // inline math -> placeholder token (kept so metrics see a "number-ish" slot)
  text = text.replace(/\$\$[\s\S]*?\$\$/g, ' MATH ').replace(/\$[^$\n]*\$/g, ' MATH ');
  text = text.replace(/\\\[[\s\S]*?\\\]/g, ' MATH ').replace(/\\\([\s\S]*?\\\)/g, ' MATH ');

  // sectioning -> paragraph break with heading text kept
  text = text.replace(/\\(part|chapter|section|subsection|subsubsection|paragraph)\*?\{([^{}]*)\}/g, '\n\n$2\n\n');
  text = text.replace(/\\(title|author|date|abstract|keywords)\{/g, '\n\n');

  // citations become a compact token so we can count them
  text = text.replace(/\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*/g, (m) => ` ${m} `.replace(/\}\\citation/g, ''));

  // references/cross-refs/urls/labels
  text = text.replace(/\\(ref|eqref|autoref|cref|Cref|pageref|label|url|href)\{([^{}]*)\}/g, (m, cmd, arg) => (cmd === 'href' || cmd === 'url' ? ` ${arg} ` : ` ${arg} `));
  text = text.replace(/\\(footnote|thanks|marginpar)\{([^{}]*)\}/g, ' $2 ');
  text = text.replace(/\\(item|endhead|midrule|toprule|bottomrule|hline)\b/g, '\n');
  text = text.replace(/\\(begin|end)\{[^{}]*\}/g, '\n');

  // accents -> ascii-ish (metrics only care about words)
  text = text.replace(/\\(['`^"~=.])\{?([A-Za-z])\}?/g, '$2');
  text = text.replace(/\\[a-zA-Z@]+ ?/g, ' '); // remaining commands
  text = text.replace(/[{}]/g, '');

  return collapseSpace(text);
}

function extractCaptions(block) {
  const out = [];
  const re = /\\caption(?:\[[^\]]*\])?\{((?:[^{}]|\{[^{}]*\})*)\}/g;
  let m;
  while ((m = re.exec(block)) !== null) out.push(m[1]);
  return out.length ? `\n\n${out.join('\n\n')}\n\n` : '\n\n';
}

/** Remove Markdown syntax, keeping prose. */
export function stripMarkdown(source) {
  let text = source.replace(/\r\n?/g, '\n');
  text = text.replace(/^---\n[\s\S]*?\n---\n/, '');           // YAML front matter
  text = text.replace(/```[\s\S]*?```/g, '\n');               // fences
  text = text.replace(/`([^`]*)`/g, '$1');
  text = text.replace(/!\[[^\]]*\]\([^)]*\)/g, ' ');           // images
  text = text.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1');         // links
  text = text.replace(/^\s{0,3}#{1,6}\s+/gm, '\n\n');          // headings
  text = text.replace(/^\s*>\s?/gm, '');                       // quotes
  text = text.replace(/^\s*[-*+]\s+/gm, '\n');                 // bullets
  text = text.replace(/^\s*\d+\.\s+/gm, '\n');                 // ordered
  text = text.replace(/(\*\*|__)(.*?)\1/g, '$2');
  text = text.replace(/(\*|_)(.*?)\1/g, '$2');
  text = text.replace(/^\s*\|.*\|\s*$/gm, '\n');               // tables
  return collapseSpace(text);
}

function collapseSpace(text) {
  return text
    .replace(/[ \t\u00a0]+/g, ' ')
    .replace(/\n{3,}/g, '\n\n')
    .split('\n')
    .map((line) => line.trim())
    .join('\n')
    .trim();
}

export function splitParagraphs(text) {
  return text
    .split(/\n\s*\n+/)
    .map((p) => p.replace(/\s+/g, ' ').trim())
    .filter((p) => p.length > 0);
}

export function splitSentences(paragraph) {
  // protect abbreviations and decimals, then split on terminal punctuation
  let protectedText = paragraph;
  for (const abbr of ABBREVIATIONS) {
    protectedText = protectedText.replace(new RegExp(`\\b${abbr.replace(/\./g, '\\.')}\\.`, 'gi'), abbr.replace(/\./g, '\u0001') + '\u0002');
  }
  protectedText = protectedText.replace(/(\d)\.(\d)/g, '$1\u0001$2');

  const raw = protectedText.split(/(?<=[.!?])\s+(?=[A-ZÀ-Ýa-zà-ý"(])|\n/);
  return raw
    .map((s) => s
      .replace(/\u0002/g, '.')
      .replace(/\u0001/g, '.')
      .replace(/\s+/g, ' ')
      .trim())
    .filter((s) => s.length > 0);
}

function words(text) {
  return text.match(/[\p{L}\p{N}][\p{L}\p{N}'’\-]*/gu) ?? [];
}

function countMatches(text, pattern) {
  const global = pattern.flags.includes('g') ? pattern : new RegExp(pattern.source, pattern.flags + 'g');
  let count = 0;
  while (global.exec(text) !== null) {
    count += 1;
    if (global.lastIndex === 0) break;
  }
  global.lastIndex = 0;
  return count;
}

/* ------------------------------------------------------------------ *
 * Language guess + rule selection
 * ------------------------------------------------------------------ */

const PT_HINTS = /\b(que|para|com|não|nao|dos|das|uma|também|tambem|é|são|sao|foi|foram|pelo|pela|como|mais|entre|sobre|estudo|dados|análise|analise)\b/gi;
const EN_HINTS = /\b(the|and|of|that|with|this|which|from|were|was|are|is|study|data|results|analysis|between)\b/gi;
const META_SENTENCE = /^\s*(nesta|neste|n[ao]\s+se[çc][ãa]o|na\s+se[çc][ãa]o|este\s+trabalho|o\s+presente|a\s+seguir|this\s+(section|paper|study)|in\s+this\s+(section|paper|study)|the\s+following)\b/i;

export function detectLanguage(text) {
  const pt = countMatches(text, PT_HINTS);
  const en = countMatches(text, EN_HINTS);
  if (pt === 0 && en === 0) return 'en';
  return pt >= en ? 'pt' : 'en';
}

function compileRules(lang) {
  return RULES.rules
    .filter((rule) => rule.lang === 'any' || rule.lang === lang)
    .map((rule) => {
      const flags = rule.flags ?? 'gi';
      return { ...rule, regex: new RegExp(rule.re, flags.includes('g') ? flags : flags + 'g') };
    });
}

/* ------------------------------------------------------------------ *
 * Analysis
 * ------------------------------------------------------------------ */

export function analyze(sourceText, options = {}) {
  const {
    format = 'auto',
    language = 'auto',
    targetWords,
    paragraphFloor = 1,
  } = options;

  const stripped = format === 'tex' || (format === 'auto' && /\\begin\{document\}|\\section\{|\\documentclass/.test(sourceText))
    ? stripLatex(sourceText)
    : format === 'md' || (format === 'auto' && /^#{1,6}\s/m.test(sourceText))
      ? stripMarkdown(sourceText)
      : collapseSpace(sourceText);

  const paragraphs = splitParagraphs(stripped);
  const allSentences = [];
  paragraphs.forEach((paragraph, pIndex) => {
    const sentences = splitSentences(paragraph);
    sentences.forEach((sentence, sIndex) => {
      allSentences.push({ text: sentence, paragraph: pIndex, index: sIndex });
    });
  });

  const proseText = paragraphs.join('\n\n');
  const wordList = words(proseText);
  const wordCount = wordList.length;
  const lang = language === 'auto' ? detectLanguage(proseText) : language;

  if (wordCount === 0) {
    return {
      ok: false,
      error: 'no-prose',
      message: 'Nenhuma prosa detectada (o arquivo pode ser só código LaTeX/markdown ou está vazio).',
    };
  }

  /* ---- lexicon hits ------------------------------------------------ */
  const rules = compileRules(lang);
  const hits = [];
  for (const rule of rules) {
    rule.regex.lastIndex = 0;
    let match;
    while ((match = rule.regex.exec(proseText)) !== null) {
      if (match.index === rule.regex.lastIndex) rule.regex.lastIndex += 1;
      const start = match.index;
      const end = start + match[0].length;
      const sentence = locate(allSentences, proseText, start);
      hits.push({
        rule: rule.id,
        category: rule.cat,
        severity: rule.sev,
        advice: rule.advice,
        match: match[0].trim(),
        sentence: sentence?.text ?? null,
        paragraph: sentence?.paragraph ?? null,
        offset: start,
      });
    }
  }

  const hitsBySentence = new Map();
  for (const hit of hits) {
    const key = `${hit.paragraph}:${hit.sentence}`;
    const list = hitsBySentence.get(key) ?? [];
    list.push(hit);
    hitsBySentence.set(key, list);
  }

  /* ---- sentence and paragraph statistics --------------------------- */
  const sentenceLengths = allSentences.map((s) => words(s.text).length).filter((n) => n > 1);
  const paragraphLengths = paragraphs.map((p) => words(p).length);
  const meanSentence = mean(sentenceLengths);
  const sdSentence = stdev(sentenceLengths);
  const cvSentence = meanSentence > 0 ? sdSentence / meanSentence : 0;
  const meanParagraph = mean(paragraphLengths);
  const sdParagraph = stdev(paragraphLengths);

  const inWindow = sentenceLengths.length >= 5
    ? maxShareWithin(sentenceLengths, meanSentence, 3)
    : 0;

  /* ---- evidence contract ------------------------------------------- */
  const statRe = new RegExp(RULES.signals.statMarkers, 'gi');
  const citeRe = /\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])?\{[^}]*\}/g;
  const numericRe = /\b\d+([.,]\d+)?\b/g;

  const claimVerbs = [
    ...new Set([
      ...(RULES.signals.claimVerbs[lang] ?? RULES.signals.claimVerbs.en),
      ...RULES.signals.claimVerbs.en,
    ]),
  ];
  // Word-boundary matching: "resulta" must not fire inside "resultado".
  const claimRes = claimVerbs.map((verb) => new RegExp(`(^|[^\\p{L}])${escapeRegex(verb)}(?=$|[^\\p{L}])`, 'iu'));

  const evidence = allSentences.map((sentence) => {
    const s = sentence.text;
    const hasStat = statRe.test(s); statRe.lastIndex = 0;
    const hasCite = citeRe.test(s); citeRe.lastIndex = 0;
    const hasNumber = numericRe.test(s); numericRe.lastIndex = 0;
    const isMeta = META_SENTENCE.test(s);
    const isClaim = !isMeta && claimRes.some((re) => re.test(s));
    const isResultClaim = isClaim && !hasStat && !hasCite && !hasNumber;
    return { sentence: s, paragraph: sentence.paragraph, hasStat, hasCite, hasNumber, isClaim, unbacked: isResultClaim };
  });

  const claimCount = evidence.filter((e) => e.isClaim).length;
  const unbackedClaims = evidence.filter((e) => e.unbacked);

  /* ---- lexical diversity and repetition ---------------------------- */
  const lowerWords = wordList.map((w) => w.toLowerCase());
  const ttr = new Set(lowerWords).size / Math.max(1, wordCount);
  const mattr = movingTtr(lowerWords, 50);
  const repeatedPhrases = ngramRepeats(lowerWords, 4, 3);

  /* ---- signal densities per 1000 words ----------------------------- */
  // Scoring normalises against at least 350 words so that a 120-word snippet is
  // not punished for the same absolute number of hits a full section would have.
  const scaleWords = Math.max(wordCount, 350);
  const per1k = (count) => (count * 1000) / scaleWords;
  const per1kRaw = (count) => (count * 1000) / Math.max(1, wordCount);
  const hedgeWords = RULES.signals.hedges[lang] ?? RULES.signals.hedges.en;
  const hedgeCount = hedgeWords.reduce((total, hedge) => total + countMatches(lowerWords.join(' '), new RegExp(`\\b${escapeRegex(hedge)}\\b`, 'gi')), 0);
  const boosterWords = RULES.signals.boosterVague[lang] ?? RULES.signals.boosterVague.en;
  const boosterCount = boosterWords.reduce((total, booster) => total + countMatches(lowerWords.join(' '), new RegExp(`\\b${escapeRegex(booster)}\\b`, 'gi')), 0);

  const emDash = countMatches(proseText, /—|–/g);
  const parentheticals = countMatches(proseText, /\([^)]{8,120}\)/g);
  const triads = countMatches(proseText, /\b\p{L}+,\s+\p{L}+,\s+(and|e)\s+\p{L}+\b/giu);
  const listItems = countMatches(proseText, /^\s*([-*+•]|\d+[.)]|[a-z]\))\s+/gm);
  const bulletRatio = listItems / Math.max(1, paragraphs.length);

  /* ---- scoring ----------------------------------------------------- */
  const severityWeight = hits.reduce((total, hit) => total + (RULES.categories[hit.cat]?.weight ?? 2), 0);
  const lexiconDensity = per1k(severityWeight);
  const components = [];

  components.push({
    id: 'lexicon',
    label: 'Léxico de slop (peso por severidade)',
    value: round(lexiconDensity),
    unit: 'pts/1k palavras',
    penalty: clamp(lexiconDensity * 2.2, 0, 38),
    explanation: `${hits.length} ocorrências em ${wordCount} palavras.`,
  });

  components.push({
    id: 'evidence',
    label: 'Afirmações empíricas sem evidência',
    value: unbackedClaims.length,
    unit: 'frases',
    penalty: clamp((unbackedClaims.length / Math.max(1, allSentences.length)) * 100 * 0.9, 0, 22),
    explanation: `${unbackedClaims.length} de ${claimCount} afirmações com verbo de resultado não trazem número, estatística nem \\cite.`,
  });

  const burstPenalty = cvSentence >= 0.35 ? 0 : clamp((0.35 - cvSentence) * 70, 0, 12);
  components.push({
    id: 'burstiness',
    label: 'Uniformidade de comprimento de frase',
    value: round(cvSentence),
    unit: 'coef. de variacao',
    penalty: burstPenalty,
    explanation: `média ${round(meanSentence, 1)} palavras, desvio ${round(sdSentence, 1)}. Texto humano varia; CV abaixo de ~0,35 soa uniforme.`,
  });

  const uniformPenalty = inWindow > 0.55 ? clamp((inWindow - 0.55) * 55, 0, 8) : 0;
  components.push({
    id: 'sentence-rhythm',
    label: 'Frases quase do mesmo tamanho',
    value: round(inWindow * 100, 1),
    unit: '% de frases a ±3 palavras da média',
    penalty: uniformPenalty,
    explanation: 'Acima de ~55% o parágrafo vira metrônomo.',
  });

  const connectorHits = hits.filter((hit) => hit.category === 'connective');
  components.push({
    id: 'connectives',
    label: 'Densidade de conectivos',
    value: round(per1k(connectorHits.length)),
    unit: 'por 1k palavras',
    penalty: clamp(Math.max(0, per1k(connectorHits.length) - 8) * 1.5, 0, 10),
    explanation: 'Conectivo só quando a relação lógica não estiver óbvia. ~1 a cada 120 palavras é o teto saudável.',
  });

  components.push({
    id: 'hedges',
    label: 'Hedges',
    value: round(per1k(hedgeCount)),
    unit: 'por 1k palavras',
    penalty: clamp(Math.max(0, per1k(hedgeCount) - 12) * 0.8, 0, 8),
    explanation: `Hedge é legítimo com escopo ("em n=40, sob X"). Acima de ~12/1k vira ruído.`,
  });

  components.push({
    id: 'boosters',
    label: 'Intensificadores vazios',
    value: round(per1k(boosterCount)),
    unit: 'por 1k palavras',
    penalty: clamp(Math.max(0, per1k(boosterCount) - 6) * 0.9, 0, 8),
    explanation: '"muito/extremamente/highly" sem métrica ao lado.',
  });

  const triadsPenalty = clamp(Math.max(0, per1k(triads) - 1.5) * 4, 0, 8);
  components.push({
    id: 'rule-of-three',
    label: 'Tríades retóricas',
    value: round(per1k(triads)),
    unit: 'por 1k palavras',
    penalty: triadsPenalty,
    explanation: 'Listas de três itens só quando os três carregam dado.',
  });

  const dashPenalty = clamp(Math.max(0, per1k(emDash) - 4) * 2.2, 0, 8);
  components.push({
    id: 'em-dash',
    label: 'Travessões e parentéticos',
    value: round(per1k(emDash + parentheticals)),
    unit: 'por 1k palavras',
    penalty: dashPenalty,
    explanation: 'Uso excessivo de travessão/parentético é marca estilística de LLM em texto acadêmico.',
  });

  const paraPenalty = paragraphLengths.length >= 4 && meanParagraph > 0
    ? clamp((0.25 - clamp(sdParagraph / Math.max(1, meanParagraph), 0, 1)) * 30, 0, 8)
    : 0;
  components.push({
    id: 'paragraph-uniformity',
    label: 'Parágrafos uniformes',
    value: round(sdParagraph / Math.max(1, meanParagraph)),
    unit: 'coef. de variacao',
    penalty: paraPenalty,
    explanation: 'Parágrafos todos com o mesmo tamanho indicam enchimento mecânico.',
  });

  const listPenalty = clamp(Math.max(0, bulletRatio - 1) * 3, 0, 6);
  components.push({
    id: 'list-decoration',
    label: 'Listas decorativas',
    value: round(bulletRatio, 2),
    unit: 'itens por paragrafo',
    penalty: listPenalty,
    explanation: 'Cada item de lista deve carregar dado ou decisão; caso contrário, prosa.',
  });

  const rawPenalty = components.reduce((total, c) => total + c.penalty, 0);
  const score = Math.round(clamp(rawPenalty, 0, 100));

  return {
    ok: true,
    language: lang,
    format: format === 'auto' ? 'detected' : format,
    metrics: {
      words: wordCount,
      sentences: allSentences.length,
      paragraphs: paragraphs.length,
      avgSentenceLength: round(meanSentence, 2),
      sentenceLengthSd: round(sdSentence, 2),
      sentenceLengthCv: round(cvSentence, 3),
      avgParagraphWords: round(meanParagraph, 2),
      paragraphLengthSd: round(sdParagraph, 2),
      typeTokenRatio: round(ttr, 3),
      movingTypeTokenRatio: round(mattr, 3),
      hedgesPer1k: round(per1kRaw(hedgeCount), 1),
      boostersPer1k: round(per1kRaw(boosterCount), 1),
      citations: countMatches(proseText, citeRe),
      numericTokens: countMatches(proseText, numericRe),
    },
    score,
    grade: gradeFor(score),
    verdict: verdictFor(score),
    components: components.map((c) => ({ ...c, penalty: round(c.penalty, 2) })),
    hits,
    evidence: {
      claims: claimCount,
      unbacked: unbackedClaims.map((e) => ({ sentence: e.sentence, paragraph: e.paragraph })),
      coverage: claimCount === 0 ? null : round(1 - unbackedClaims.length / claimCount, 3),
    },
    rhythm: {
      mean: round(meanSentence, 1),
      sd: round(sdSentence, 1),
      shareWithinThree: round(inWindow * 100, 1),
      longestSentences: [...allSentences]
        .map((s) => ({ sentence: s.text, length: words(s.text).length }))
        .sort((a, b) => b.length - a.length)
        .slice(0, 3),
      repeatedPhrases,
    },
    budget: targetWords
      ? { targetWords, currentWords: wordCount, delta: wordCount - targetWords }
      : null,
    notes: [
      RULES.gamingNote,
      'Detection heuristics are diagnostics, not verdicts: RAID 2024 shows paraphrase breaks detectors, and Liang et al. 2023 found 61% false positives on non-native writers. Never rewrite to beat a detector; rewrite to add evidence.',
    ],
  };
}

/* ------------------------------------------------------------------ *
 * Helpers
 * ------------------------------------------------------------------ */

function locate(sentences, proseText, offset) {
  // sentences are in reading order; walk offsets
  let cursor = 0;
  for (const sentence of sentences) {
    const idx = proseText.indexOf(sentence.text, cursor);
    if (idx < 0) continue;
    if (offset >= idx && offset <= idx + sentence.text.length) return sentence;
    cursor = idx;
  }
  return null;
}

function escapeRegex(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function mean(values) {
  if (values.length === 0) return 0;
  return values.reduce((a, b) => a + b, 0) / values.length;
}

function stdev(values) {
  if (values.length < 2) return 0;
  const m = mean(values);
  return Math.sqrt(values.reduce((total, v) => total + (v - m) ** 2, 0) / (values.length - 1));
}

function maxShareWithin(values, center, band) {
  const inside = values.filter((v) => Math.abs(v - center) <= band).length;
  return inside / values.length;
}

function movingTtr(wordList, window) {
  if (wordList.length <= window) return new Set(wordList).size / Math.max(1, wordList.length);
  const scores = [];
  for (let i = 0; i + window <= wordList.length; i += Math.max(1, Math.floor(window / 2))) {
    const slice = wordList.slice(i, i + window);
    scores.push(new Set(slice).size / slice.length);
  }
  return mean(scores);
}

function ngramRepeats(wordList, n, minCount) {
  const counts = new Map();
  for (let i = 0; i + n <= wordList.length; i += 1) {
    const gram = wordList.slice(i, i + n).join(' ');
    counts.set(gram, (counts.get(gram) ?? 0) + 1);
  }
  return [...counts.entries()]
    .filter(([, count]) => count >= minCount)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([phrase, count]) => ({ phrase, count }));
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

function round(value, digits = 2) {
  const f = 10 ** digits;
  return Math.round(value * f) / f;
}

export function gradeFor(score) {
  if (score <= 8) return 'A';
  if (score <= 18) return 'B';
  if (score <= 32) return 'C';
  if (score <= 48) return 'D';
  if (score <= 65) return 'E';
  return 'F';
}

export function verdictFor(score) {
  if (score <= 8) return 'Prosa com evidência; nenhum sinal forte de enchimento.';
  if (score <= 18) return 'Aceitável; há molduras/enfeites pontuais a cortar.';
  if (score <= 32) return 'Sinais claros de enchimento; reescreva as frases sinalizadas.';
  if (score <= 48) return 'Texto com cara de LLM; vários parágrafos precisam de evidência e voz própria.';
  if (score <= 65) return 'Alto risco: o texto comunica forma, não resultado.';
  return 'Inutilizável como texto acadêmico: reescreva a partir dos dados, não do rascunho.';
}

/** Human-readable report. */
export function formatReport(report, options = {}) {
  if (!report.ok) return `[proseqa] ${report.message}`;
  const { maxHits = 25, showComponents = true } = options;
  const l = [];
  l.push(`=== ProseQA audit (${report.language.toUpperCase()}, ${report.metrics.words} palavras, ${report.metrics.sentences} frases, ${report.metrics.paragraphs} paragrafos) ===`);
  l.push(`score ${report.score}/100  grade ${report.grade}  — ${report.verdict}`);
  l.push('');
  if (showComponents) {
    l.push('Componentes (penalidade / valor):');
    for (const c of [...report.components].sort((a, b) => b.penalty - a.penalty)) {
      if (c.penalty <= 0 && c.id !== 'evidence') continue;
      l.push(`  - ${c.penalty.toString().padStart(5)} pts  ${c.label}: ${c.value} ${c.unit}`);
      l.push(`             ${c.explanation}`);
    }
    l.push('');
  }
  l.push('Métricas:');
  l.push(`  frases: média ${report.metrics.avgSentenceLength} palavras, desvio ${report.metrics.sentenceLengthSd}, CV ${report.metrics.sentenceLengthCv}`);
  l.push(`  diversidade lexical: TTR ${report.metrics.typeTokenRatio} / MATTR-50 ${report.metrics.movingTypeTokenRatio}`);
  l.push(`  hedges ${report.metrics.hedgesPer1k}/1k, intensificadores ${report.metrics.boostersPer1k}/1k, citacoes ${report.metrics.citations}, numeros ${report.metrics.numericTokens}`);
  l.push(`  evidência: ${report.evidence.claims} afirmações de resultado, ${report.evidence.unbacked.length} sem número/estatística/citação`);
  l.push('');

  if (report.hits.length > 0) {
    l.push(`Léxico sinalizado (${report.hits.length} ocorrências, mostrando ${Math.min(maxHits, report.hits.length)}):`);
    for (const hit of report.hits.slice(0, maxHits)) {
      l.push(`  [${hit.severity}] ${hit.rule}  "${truncate(hit.match, 60)}"`);
      l.push(`       frase: "${truncate(hit.sentence ?? '', 150)}"`);
      l.push(`       ação : ${hit.advice}`);
    }
    if (report.hits.length > maxHits) l.push(`  ... e mais ${report.hits.length - maxHits}. Use --json para a lista completa.`);
    l.push('');
  }

  if (report.evidence.unbacked.length > 0) {
    l.push('Afirmações sem evidência (ordem de risco):');
    for (const item of report.evidence.unbacked.slice(0, 12)) {
      l.push(`  - "${truncate(item.sentence, 170)}"`);
    }
    l.push('');
  }

  if (report.rhythm.repeatedPhrases.length > 0) {
    l.push('Frases repetidas (4-gramas):');
    for (const item of report.rhythm.repeatedPhrases) l.push(`  - ${item.count}x "${item.phrase}"`);
    l.push('');
  }

  l.push('Lembrete: o score é diagnóstico lexical, não veredito de autoria. Reescreva para adicionar evidência, não para zerar contador.');
  return l.join('\n');
}

function truncate(value, size) {
  if (!value) return '';
  const clean = value.replace(/\s+/g, ' ').trim();
  return clean.length <= size ? clean : `${clean.slice(0, size - 1)}…`;
}

export const meta = { version: RULES.version, ruleCount: RULES.rules.length, categories: Object.keys(RULES.categories) };
