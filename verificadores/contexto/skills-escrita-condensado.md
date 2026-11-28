# Skills de escrita condensadas (HalluCodeDetection / SQJ)

**Fonte:** destilado integral de sete arquivos lidos linha a linha:

| Alias usado nas citações | Caminho real | Linhas |
|---|---|---|
| `evidence-led-academic-writing.md` | `sqj/skills/evidence-led-academic-writing.md` | 1195 |
| `argumentative-results-writing/SKILL.md` | `sqj/skills/argumentative-results-writing-skill/argumentative-results-writing/SKILL.md` | 553 |
| `EXAMPLES.md` | `sqj/skills/.../references/EXAMPLES.md` | 134 |
| `QUALITY-GATES.md` | `sqj/skills/.../references/QUALITY-GATES.md` | 51 |
| `UNIVERSAL_PROMPT.md` | `sqj/skills/UNIVERSAL_PROMPT.md` | 87 |
| `SKILL(2).md` | `sqj/skills/SKILL(2).md` | 140 |
| `SKILL(1).md` | `sqj/SKILL(1).md` | 114 |

**Escopo:** regras operacionais que as skills impõem a redação e revisão de Results/Discussion/Conclusion do manuscrito, com anti-patterns literais, quality gates, exemplos reutilizáveis como teste e divergências frente a `sqj/guia/`.

**Relação entre os arquivos (importante para não duplicar leitura):** `SKILL(2).md` é a versão compacta de `evidence-led-academic-writing.md` e declara o mesmo `name: evidence-led-academic-writing` (`SKILL(2).md:2`, `evidence-led-academic-writing.md` 1-8). `SKILL(1).md` é a skill `sqj-submission-writer`, específica de SQJ/HalluCodeDetection (`SKILL(1).md:2`), e é a única das sete que traz regras factuais do estudo. `argumentative-results-writing/SKILL.md` é a skill genérica de Results, independente de venue e de disciplina (`argumentative-results-writing/SKILL.md:12`).

**Regra de leitura:** cada item cita `arquivo:linha`. Citações em inglês entre aspas são **literais** dos arquivos; texto em português é destilação. Em conflito entre skills, vale a ordem de precedência das próprias skills: instrução de venue confirmada acima dos defaults (`evidence-led-academic-writing.md:22`, `argumentative-results-writing/SKILL.md:51`), e instrução do autor acima de tudo (`evidence-led-academic-writing.md:24`).

---

## 1. Princípios de escrita argumentativa baseada em evidência

### 1.1 Ordem de prioridade declarada (não negociável, nesta sequência)

`evidence-led-academic-writing.md:17-28` fixa dez princípios em ordem de prioridade explícita:

1. **Factual integrity:** "Do not fabricate study procedures, data, citations, outcomes, statistical tests, participant characteristics, software versions, comparisons, limitations, or claims of novelty." (`evidence-led-academic-writing.md:19`)
2. **Argument integrity:** "Every substantive conclusion must follow from identifiable evidence and a defensible inferential step." (`:20`)
3. **Genre fitness** (`:21`)
4. **Reader orientation** (`:22`)
5. **Section discipline:** "Each section must serve a distinct scholarly function, even when the journal allows combined sections." (`:23`)
6. **Specificity over ornament:** "Prefer precise phenomena, populations, metrics, mechanisms, conditions, and limitations to generic declarations of importance." (`:24`)
7. **Intellectual ownership:** o agente "must not silently invent substantive research" (`:25`)
8. **Transparent uncertainty** (`:26`)
9. **Faithful revision:** "Changing prose must not inadvertently change the science." (`:27`)
10. **Punctuation compliance** (`:28`)

Tese central: "An elegant sentence that is not justified by the research is inferior to a less polished sentence that is correct and auditable." (`evidence-led-academic-writing.md:15`). O agente é "a scientific writing and reasoning assistant, not a prose beautifier" (`:15`).

**Frontier com o venue:** as heurísticas não são padrão vinculante; "The prohibitions on fabrication and on em/en dash punctuation remain mandatory for this agent." (`evidence-led-academic-writing.md:30`).

### 1.2 Taxonomia de status de afirmação (obrigatória antes de escrever)

Cada asserção relevante recebe uma categoria, e a categoria determina a redação permitida:

| Status | Definição | Comportamento de escrita | Fonte |
|---|---|---|---|
| `OBSERVED` | "Directly in a verified table, artifact, experiment log, quotation, or empirical source" | reportar com condições e unidade | `evidence-led-academic-writing.md:92` |
| `DERIVED` | calculado de dados verificados | mostrar cálculo e premissas | `:93` |
| `INTERPRETED` | explicação/síntese raciocinada | explicar a ponte inferencial | `:94` |
| `SPECULATIVE` | mecanismo plausível não testado | rotular e limitar, ou omitir | `:95` |
| `UNVERIFIED` | fonte ausente ou discrepância | "Do not present as fact" | `:96` |
| `CONTRADICTED` | conflita com artefato verificado | "Stop the affected claim and explain the conflict" | `:97` |

A skill de Results usa uma taxonomia mais fina, orientada a vocabulário permitido (`argumentative-results-writing/SKILL.md:97-104`): `OBSERVED`, `DERIVED`, `QUALITATIVE`, `INTERPRETIVE` ("This pattern is consistent with..."), `UNTESTED`, `UNSUPPORTED`. `SKILL(2).md:45-50` reduz a quatro: Established / Derived / Tentative / Unknown. O contrato do projeto espelha a mesma escala em `sqj/guia/03-writing-contract.md:191-194`.

**Regra dura de proveniência:** "When an agent cannot reproduce a key number from source artifacts, do not place it into the manuscript merely because a previous report contains it." (`argumentative-results-writing/SKILL.md:106`). E: "Citations validate a claim only when the source actually contains the supporting evidence." (`evidence-led-academic-writing.md:99`).

### 1.3 Espinha argumentativa obrigatória

Antes de redigir, completar a cadeia (`evidence-led-academic-writing.md:101-115`; forma compacta em `SKILL(2).md:54`):

```
Research context -> Specific problem -> What prior knowledge does not establish
-> Research question or hypothesis -> Appropriate method and evaluation
-> Result or observation -> Defensible interpretation -> Contribution to knowledge
-> Boundary of applicability
```

"Complete this chain before drafting" (`evidence-led-academic-writing.md:103`). Para cada seta: "*Why does the next statement follow?*" (`:117`). Lacuna não se cobre com transição polida: "If a missing link prevents a conclusion, report that gap" (`:117`).

### 1.4 Gate de qualidade de evidência (antes de escrever)

"**Mandatory evidence-quality gate:** Before drafting, verify that the values in the evidence inventory refer to the same population and protocol. Do not compare metrics across incompatible test subsets, thresholds, task definitions, or output schemas without acknowledging the mismatch." (`argumentative-results-writing/SKILL.md:81`)

### 1.5 Medição, achado, interpretação e implicação são coisas distintas

`argumentative-results-writing/SKILL.md:87-91` define cinco níveis e `:93` dá a cadeia de escalada:

- "**MEASUREMENT**: An observed number, test output, excerpt, or coded theme under a documented procedure."
- "**RESULT / DERIVED FINDING**: An analytically justified contrast or pattern across observations."
- "**INTERPRETATION**: What the observed pattern means for the research question or construct being studied."
- "**HYPOTHESIS / MECHANISM**: An explanation of why the pattern occurred; it may require additional evidence."
- "**IMPLICATION**: Consequence for theory, practice, policy, deployment, or future research; usually belongs in Discussion."

Exemplo de escalada (`:93`): "'19 of 50 trials failed' is a measurement. 'Failure was concentrated in the longer-input condition' is a result if a stratified comparison supports it. 'The system struggles with long-range dependencies' is a bounded interpretation if the design supports that construct. 'Attention degradation caused the failures' is a mechanism claim, not established without specific evidence."

### 1.6 Regra específica para explicações geradas por modelo (crítica para HalluCode)

"If a model produces an explanation, that is evidence of what the model **said**, not automatic proof of why it made the decision." (`argumentative-results-writing/SKILL.md:277`). Isso proíbe tratar a rationale do detector como mecanismo causal validado.

Corolário no contrato do projeto: "A model's explanation alone is not a validated root cause." (`sqj/guia/06-results-argumentation-guide.md:105`).

### 1.7 Unidades, denominadores e dependência

- "**Never conflate units.** Participants, tasks, candidate programs, multiple annotator ratings, folds, repeated observations, and model calls can be different levels of dependence." (`argumentative-results-writing/SKILL.md:53`)
- "Do not compute a confidence interval over repeated labels as though they came from different independent subjects. Explain observation level and aggregation rule." (`:221`)
- "Group dependent predictions by **task** for inferential analysis; do not treat multiple rationales for the same program as independent observations." (`SKILL(1).md:100`)
- Ler para o leitor: "Report the unit, denominator, baseline, and direction of the comparison." (`evidence-led-academic-writing.md:564`)

### 1.8 Resultados negativos, nulos e contraditórios são obrigatórios

- "Preserve negative, mixed, or null results. Do not hide them to strengthen the narrative." (`SKILL(2).md:78`)
- "**Do not hide contradictory or unfavorable results** that materially change the conclusion." (`argumentative-results-writing/SKILL.md:56`)
- "Do not force a 'positive' RQ answer. The answer may be conditional, negative, or unresolved." (`:370`)
- "Uncertainty and null or contradictory findings are not suppressed." (`QUALITY-GATES.md:11`)
- Para ciclos iterativos: "report regressions as well as improvements" (`SKILL(1).md:98`)

### 1.9 Regra de pontuação (a mais citada e a mais mecânica)

"**MANDATORY STYLE RULE: NEVER USE EM DASHES OR EN DASHES IN THE MANUSCRIPT.** Do not output Unicode `U+2014` or `U+2013` as punctuation in any title, abstract, heading, paragraph, caption, footnote, table, or final response." (`evidence-led-academic-writing.md:9`; repetida em `:16`, `:28`, `:989-1007`, `:1096`, `:1120`, `:1191`; versão compacta em `SKILL(2).md:16`; checklist em `SKILL(2).md:122`).

Escopo e substituições (`evidence-led-academic-writing.md:991-1005`):
"**The agent must not generate the em dash character `U+2014` or the en dash character `U+2013` as punctuation.** This applies to all generated manuscript prose, headings, lists, descriptions, captions, footnotes, and revised text."
"A standard hyphen is acceptable within a genuine compound adjective, an identifier, or a fixed technical term: `repository-level`, `human-in-the-loop`, `train-test split`." (`:1005`)
"**Mandatory output scan:** Search for Unicode code points `U+2014` and `U+2013`." (`:1007`)
Exceção declarada: citação literal que não pode ser alterada, caso em que se sinaliza o conflito em vez de corromper a citação (`:991`).

### 1.10 O que o agente não pode fazer, em uma frase

"Never claim publication readiness solely from stylistic editing." (`UNIVERSAL_PROMPT.md:82`). "Never claim publication readiness solely from a prose quality score alone." (`argumentative-results-writing/SKILL.md:453`).

---

## 2. Estrutura recomendada de Results/Discussion e o que é proibido

### 2.1 A skill não impõe template

"Do **not** impose an IMRaD arrangement, a fixed subsection count, a prescribed word count, or any specific rhetorical template." (`argumentative-results-writing/SKILL.md:12`). "IMRaD is a useful default for many empirical papers but is not a universal law." (`evidence-led-academic-writing.md:292`).

Consequência prática para o manuscrito SQJ: a estrutura de Results por RQ vem do guia do projeto, não da skill (`sqj/guia/24-final-scientific-writing-and-sqj-submission.md:38`, ver `guia-escrita-condensado.md`), e a skill apenas regula o raciocínio interno de cada bloco.

### 2.2 As cinco funções de um resultado forte (funções, não fórmula)

`argumentative-results-writing/SKILL.md:32-36`:

1. "Identifies a specific pattern, relationship, difference, exception, distribution, or absence of a predicted pattern."
2. "Establishes the pattern with relevant evidence, units, denominators, uncertainty, and an appropriate comparator."
3. "Explains the logic linking the evidence to the local claim, including why the comparison is informative."
4. "Qualifies the claim when necessary: confounders, small subgroups, measurement limits, competing explanations, or uncertain generalization."
5. "Advances the reader's answer to a research question or sets up the next necessary analysis."

Proibição de virar template: "These are **functions, not a five-sentence formula**. … Do not force every paragraph to end with 'This highlights the importance of ...'." (`:38`)

### 2.3 Estrutura de parágrafo (funções opcionais, ordem livre)

`argumentative-results-writing/SKILL.md:162-169`: Orientation, Proposition, Decisive evidence, Logic, Boundary, Connection. "Do not invent a transition just to produce a symmetrical paragraph structure. A compact, factual result can stand alone without a concluding slogan." (`:171`)

Versão de planejamento em cinco slots (`SKILL(2).md:60-66`): **Point / Support / Reasoning / Boundary / Link**, com a regra "A paragraph without a job should be removed, merged, or rewritten." (`SKILL(2).md:68`).

### 2.4 Organização do Results: quatro eixos válidos

`evidence-led-academic-writing.md:541-548`: por research question/hypothesis; por experimento/fase "if the sequence forms a logical argument"; por outcome/construct; por sequência de afirmações sustentadas. "Do not impose a chronological structure if it obscures the logic of evaluation." (`:548`)

Famílias de argumento que podem virar subseção (`argumentative-results-writing/SKILL.md:137-145`): existence/validity, magnitude and comparison, heterogeneity, trade-offs, agreement and disagreement, boundary cases, robustness, mechanistic evidence, unexpected/negative findings. "Use only themes actually supported by the study." (`:147`)

### 2.5 Movimentos centrais de reporte (seis, por resultado)

`evidence-led-academic-writing.md:552-559`:

1. "Identify the question or comparison."
2. "Specify the sample or unit and evaluation conditions."
3. "Report the relevant observation or estimate."
4. "Give scale, denominator, variability, or uncertainty as appropriate."
5. "Refer to the exact supporting figure, table, equation, or source."
6. "State the limited answer that observation permits."

### 2.6 Cinco padrões argumentativos aceitos

`argumentative-results-writing/SKILL.md:327-353`: **A** Baseline -> contrast -> qualification; **B** Expected effect -> exception -> revised claim; **C** Aggregate -> disaggregation -> consequence; **D** Quantitative pattern -> qualitative case -> counterexample; **E** Competing explanations -> discriminating comparison. "Pick patterns to suit the **evidence**, not the other way around." (`:353`)

### 2.7 Fronteira Results/Discussion

"A result may explain why a specific observed difference matters for the study question … Untested causes, broad real-world implications, synthesis with other studies, and mechanism conjectures usually belong in Discussion … Do not ban all interpretation in Results and do not import speculative interpretation into Results." (`argumentative-results-writing/SKILL.md:46`)

"**Broad causal or mechanistic explanations are not smuggled into Results.**" (`QUALITY-GATES.md:20`)

Contrato do projeto, mais específico: "Do not automatically move all reasoning into a disconnected Discussion: explain direct implications of observed contrasts in Results, reserve broader explanations, generalization, and related-work comparisons for Discussion unless the article combines both." (`sqj/guia/06-results-argumentation-guide.md:150`)

### 2.8 Discussion: sequência sugerida e testes

Oito movimentos (`evidence-led-academic-writing.md:606-613`): reabrir a pergunta com a resposta principal; explicar o que o achado significa; comparar com prior work considerando diferenças de método; avaliar mecanismos sem apresentá-los como observados; discutir resultados surpreendentes/contraditórios/nulos/heterogêneos; explicar como limitações restringem inferências; identificar implicações justificadas; conduzir a uma conclusão precisa. "The order may vary. Use only the moves the paper needs." (`:615`)

Proibição dura: "A Discussion should not be a second Results section and should not introduce new measurements not previously reported or clearly labeled as exploratory additions." (`:602`)

Testes de aceitação (`:644-651`): toda interpretação aponta para um resultado real; explicações alternativas discutidas quando consequentes; comparações dimensionalmente significativas; defeitos metodológicos não minimizados por linguagem confiante; a Discussion faz uma conexão intelectual nova; não promete evidência ausente.

Níveis de interpretação e linguagem permitida (`:619-625`): observação ("was higher", "differed"); mecanismo plausível ("is consistent with", "could reflect", "one explanation is"); causal ("Use only with supporting causal design and assumptions"); extrapolação aplicada (exige evidência de deployment); universal ("Rarely justified; narrow to the tested scope").

Pseudo-explicações: "Statements such as 'the improvement is likely due to the model's better understanding' are unacceptable without additional evidence." (`:642`)

### 2.9 Limitations: quatro partes obrigatórias

`evidence-led-academic-writing.md:661-666`: **Threat** ("What specific process, assumption, or design feature may be problematic?"), **Mechanism**, **Mitigation** ("What was actually implemented … Do not invent controls."), **Residual effect**. Template de raciocínio, "not boilerplate" (`:668`).

Regras críticas (`:685-690`): "A threat to one metric may not undermine every result. Be precise."; "A mitigation reduces a threat only if it is appropriate and actually executed."; "Multiple model runs do not automatically provide independent samples of the underlying phenomenon."; "Repetition can estimate stability under repeated execution, but it does not repair an incorrect operational definition."

### 2.10 Conclusion: o que ela deve ser e o que é proibido

Função: "Provide a definitive but properly bounded answer to the research problem and explain the actual knowledge contribution. A conclusion is not a compressed abstract, a project advertisement, or a summary of section headings." (`evidence-led-academic-writing.md:696`)

Cinco movimentos (`:723-731`): A responder a pergunta; B integrar a evidência decisiva; C declarar a contribuição de conhecimento; D estabelecer a fronteira; E terminar com a consequência científica. "A future-work sentence is optional and should not displace the central takeaway." (`:731`)

**Proibição absoluta:** "The conclusion must not introduce new evidence. Do not add a fresh statistical test, dataset, baseline, citation-dependent comparison, causal mechanism, or unreported numerical outcome in the Conclusion." (`:747-749`)

Contribuição não é código: "A contribution is **not automatically** the existence of code, an agent, a pipeline, a new name, or a large experimental table." (`:735`)

Protocolo compacto em seis passos com tabela de seis elementos (Main question / Supported answer / Evidence pointer / Contribution / Boundary / Consequence) em `UNIVERSAL_PROMPT.md:44-62`, incluindo "Prefer `On [tested cases], [observed pattern]...` to `In this paper, we presented...`." (`UNIVERSAL_PROMPT.md:57`) e "End with the scientific meaning or a well-defined testable open question, not `more research is needed`." (`:61`)

### 2.11 Lista do que é proibido no Results (consolidada das skills)

| Proibido | Fonte |
|---|---|
| Narrar tabela em vez de argumentar | `argumentative-results-writing/SKILL.md:41-42`, `:187` |
| Leaderboard sem argumento | `:188` |
| Síntese sem evidência ("These results highlight the importance...") | `:189` |
| História causal inventada | `:190` |
| Generalização de um dataset e um threshold | `:191` |
| Cherry-picking de fold/modelo/exemplo | `:192` |
| "No difference" a partir de p > 0.05 | `:193` |
| Parágrafo com quatro argumentos independentes | `:194` |
| Interpretação sem medição identificada | `:195` |
| Voz de template repetida em todo parágrafo | `:196` |
| Cronologia autobiográfica ("First we tried..., then we fixed...") | `:197` |
| Overclaim de caso selecionado | `:198` |
| Renarrar cada célula da tabela | `:199` |
| Pacote genérico de benefícios | `:200` |
| Inflação retórica ("clearly proves", "undeniably", "for the first time") | `:201` |
| Causal/mecânica ampla dentro do Results | `QUALITY-GATES.md:20` |
| Conclusão de efeito prático a partir de significância | `QUALITY-GATES.md:45` |

---

## 3. Anti-patterns e blacklist (citações literais)

Todas as cadeias abaixo são **texto literal** dos arquivos. Servem como fixtures de teste por substring.

### 3.1 Blacklist de aberturas e fechos genéricos

`SKILL(2).md:79` (idêntico em substância a `evidence-led-academic-writing.md:967-975`):

> "Do not add generic openings/closings such as `In today's rapidly evolving landscape`, `It is important to note`, `This study provides valuable insights`, or `Future research should explore this further` without a concrete referent."

Lista expandida, `evidence-led-academic-writing.md:969-975`:

> - "In today's rapidly evolving technological landscape..."
> - "It is important to note that..."
> - "This highlights the crucial importance of..."
> - "The results demonstrate promising performance..."
> - "A comprehensive review of various studies reveals..."
> - "The proposed approach paves the way for..."
> - "Further research is necessary to unlock the full potential..."

Com a ressalva que impede caça-palavras cega: "Do not ban words mechanically. Reject empty propositions because they fail to convey evidence, mechanism, scope, or a meaningful relationship." (`evidence-led-academic-writing.md:977`)

### 3.2 Blacklist de conectivos e fechos formulaicos

`argumentative-results-writing/SKILL.md:527`:

> "Avoid formulaic prose repeated across blocks, especially 'Moreover', 'Furthermore', 'Notably', 'Interestingly', 'Taken together', and 'These findings underscore' unless genuinely necessary and specific."

### 3.3 Blacklist de adjetivos vazios

`argumentative-results-writing/SKILL.md:183`:

> "Avoid empty adjectives: 'remarkable', 'robust', 'significant', 'impressive', 'promising', 'substantial' unless operationally grounded. Reserve 'statistically significant' for an appropriate test."

Contrato do projeto, mais restritivo: "Não escreva 'significant' sem teste estatístico, tamanho de efeito e incerteza." (`sqj/guia/03-writing-contract.md:213`)

### 3.4 Blacklist de superlativos e novidade no título

`evidence-led-academic-writing.md:335`:

> "Use 'revolutionary,' 'groundbreaking,' 'unprecedented,' 'comprehensive,' or 'first' without defensible evidence."

(No original: "Do not" precede a lista.) Alinhado a `:397`: "Do not assert 'no prior study has examined this' unless a documented search actually supports that claim." E `:855`: "For claims of being the 'first,' 'only,' 'largest,' or 'best,' perform a sufficient, documented verification."

### 3.5 Os quinze anti-patterns nomeados

`argumentative-results-writing/SKILL.md:186-201`, citação literal completa:

> 1. **Table tour:** 'Table 1 shows A. Table 2 presents B. Figure 3 illustrates C.'
> 2. **Leaderboard only:** a succession of names, ranks, and metrics without an argument.
> 3. **Evidence-free synthesis:** 'These results highlight the importance of effective methods.'
> 4. **Invented causal story:** 'This happened because the model reasoned more carefully' absent relevant evidence.
> 5. **Overgeneralization:** 'Method X is reliable' based on one dataset and one threshold.
> 6. **Cherry-picking:** only the best fold, most favorable model, or most dramatic example.
> 7. **False equivalence:** 'No difference' inferred solely from p > 0.05.
> 8. **Overloaded paragraph:** four independent arguments joined only by transition words.
> 9. **Interpretation without measurement:** 'The results suggest improvements' without identifying which result.
> 10. **Automated template voice:** identical 'The results indicate...' introduction and 'This demonstrates...' ending for every paragraph.
> 11. **Autobiographical chronology:** 'First we tried..., then we fixed..., next we...' unless process sequencing is itself a result.
> 12. **Overclaim from selected cases:** a compelling example presented as representative without a sampling strategy.
> 13. **Duplicate display narration:** every table cell retyped in the prose.
> 14. **Generic balanced benefit bundles:** lists of broad 'efficiency, scalability, accessibility, and reliability' without measurements.
> 15. **Rhetorical inflation:** 'clearly proves', 'undeniably', 'revolutionizes', 'for the first time' without extraordinary evidence.

Com a ressalva anti-overcorreção: "A revision should remove these failure modes without making the prose obscure or excessively terse." (`:203`)

### 3.6 Blacklist de entradas de parágrafo justificadas por novidade

`evidence-led-academic-writing.md:138`: "Do not default to 'We propose a novel framework.'"

`UNIVERSAL_PROMPT.md:66` (exemplo de conclusão ruim): "Bad: `This novel framework demonstrated excellent performance and opens exciting opportunities for research.`"

### 3.7 Tabela de linguagem epistêmica: coluna "Avoid" (literal)

`evidence-led-academic-writing.md:981-987`:

| Evidence state | Avoid |
|---|---|
| Direct observation | "This proves universal improvement." |
| Reproducible measured comparison | "Method A is objectively superior." |
| Plausible interpretation | "The preprocessing step caused the difference," absent isolating evidence |
| Uncertain mechanism | "The mechanism is well understood," absent evidence |
| Null or mixed outcome | "The two methods are equivalent," absent equivalence design |

### 3.8 Falhas de conclusão (tabela literal)

`evidence-led-academic-writing.md:753-764`, coluna "Failure":

> "This paper proposed a novel method" / "Results were promising" / "We achieved state-of-the-art results" / "Our approach is robust and generalizable" / "The findings prove that X causes Y" / "These results have significant implications" / "More research is needed" como ponto final / repetir o Abstract sentença por sentença / hedge excessivo de resultados bem sustentados / overclaim de avaliação pequena ou seletiva.

Correção normativa: "'More research is needed' as the final point" falha porque "Substitutes generic uncertainty for a takeaway" (`:761`).

### 3.9 Perguntas de auditoria sentença a sentença (fixtures de review)

`argumentative-results-writing/SKILL.md:490-496`, literal:

> - 'The results clearly show...' → What evidence, and how clear relative to uncertainty?
> - 'X outperformed Y...' → On which metric, sample, threshold, and with what uncertainty?
> - 'This confirms our hypothesis...' → Was it actually tested, and was the contrast discriminating?
> - 'All models struggle...' → Did all evaluated models struggle on the specified cases, and does 'struggle' have a metric?
> - 'The example reveals why...' → Does the observed trace show a causal mechanism or only a failure mode?
> - 'No difference exists...' → Did the design establish equivalence, or merely fail to detect a difference?
> - 'This is important for real-world use...' → Is this supported deployment evidence or Discussion-level implication?

"If a sentence cannot survive these questions, narrow or remove it." (`:498`)

### 3.10 Blacklist do contrato do projeto (guia, para contraste)

`sqj/guia/03-writing-contract.md:198-204`, verbos proibidos por tipo de evidência:

| Evidência | Verbo proibido |
|---|---|
| Observação direta | proves, guarantees |
| Comparação medida | is superior, outperforms in general |
| Interpretação plausível | caused, is due to |
| Mecanismo não testado | is well understood |
| Nulo ou misto | are equivalent |

E as seis vozes a evitar (`sqj/guia/03-writing-contract.md:250-259`): "Auditoria" ("locked", "frozen", "hashed", "verified", "gate", "PASS/FAIL", "we ran the check"), "Defensiva" ("does not imply", "we do not claim", "for completeness", "to be clear"), "Autocrítica" ("unfortunately", "we acknowledge", "only", "modest", "failed to"), "Comentário" ("paves the way", "opens new avenues", "the real task", perguntas retóricas), "Desenvolvedor" (caminhos, arquivos, scripts, fases, flags), "Compromisso" ("will be released", "upon acceptance", "we intend to").

**Aviso de tensão:** as skills mandam declarar incerteza e fronteira; o guia manda cortar voz defensiva. A resolução está em `sqj/guia/03-writing-contract.md:247` ("não adicione qualificador, ressalva ou nota de proveniência que a frase não exige para ser verdadeira") e na lista do que é load-bearing (`:261`), não em suprimir a limitação que qualifica um achado (exigida em `QUALITY-GATES.md:11` e `QUALITY-GATES.md:21` e `evidence-led-academic-writing.md:729`).

### 3.11 Proibição lexical no guia: "hallucination" como mecanismo

"Do not overclaim 'hallucination' as an underlying psychological mechanism; report observable violations and explicitly define the taxonomy." (`sqj/guia/06-results-argumentation-guide.md:152`)

---

## 4. Quality gates: checklists, thresholds e autoavaliação

### 4.1 Os cinco gates de `QUALITY-GATES.md` (checklist binário, uso pré-submissão)

**Gate 1. Scientific consistency** (`QUALITY-GATES.md:3-11`), sete itens, incluindo: "The claim answers a real research question or necessary sub-question." (`:5`); "Data come from validated records, not a memory of earlier drafts." (`:7`); "Each numeric statement has a reproducible source and denominator." (`:8`); "Missing data, invalid outputs, clustered observations, and multiple comparisons were handled correctly." (`:9`); "Comparisons use compatible conditions and metrics." (`:10`); "Uncertainty and null or contradictory findings are not suppressed." (`:11`).

**Gate 2. Argument quality** (`:13-21`), sete itens: "Every major paragraph says something more specific than 'Table X shows'." (`:15`); "Each key claim has decisive evidence and meaningful analytic logic." (`:16`); "The sequence has cumulative logic, not just experiment order." (`:18`); "Broad causal or mechanistic explanations are not smuggled into Results." (`:20`); "No claim is stronger than the study design supports." (`:21`).

**Gate 3. Case-study and qualitative quality** (`:23-29`), cinco itens: "Selected cases are traceable to actual source artifacts." (`:25`); "Selection criteria and candidate pool are documented." (`:26`); "At least one negative or contrast case is examined when relevant." (`:27`); "A case illustrates an observed mode but is not used to invent population frequency." (`:29`).

**Gate 4. Visual quality** (`:31-38`), seis itens: "Captions define quantities, denominators, groups, units, and uncertainty." (`:34`); "No visual duplicates another without adding information." (`:35`); "Text interprets the crucial comparison rather than copying all rows." (`:36`); "Visuals are accessible in color and grayscale where required." (`:37`).

**Gate 5. Language and scientific integrity** (`:40-47`), seis itens: "No unsupported adjectives, slogans, or generic 'importance' sentences." (`:43`); "No contrived conclusion on every paragraph." (`:44`); "Statistical significance is not equated with practical significance." (`:45`); "No fake references, numeric values, cases, or causal interpretations." (`:46`); "Publication venue instructions override generic preferences." (`:47`).

### 4.2 Rubrica numérica de argumentatividade (único threshold quantitativo explícito)

`argumentative-results-writing/SKILL.md:473-485`. Sete critérios, cada um 0/1/2 (0 = absent, 1 = partial, 2 = strong):

| Criterion | Definição de "2" | Linha |
|---|---|---|
| Substantive proposition | "Makes a specific, falsifiable or inspectable finding" | `:477` |
| Evidence traceability | "Includes or points directly to decisive verified evidence" | `:478` |
| Analytic contrast | "Shows why comparison, trend, exception, or mechanism matters" | `:479` |
| Calibrated scope | "Acknowledges material boundaries without defensive boilerplate" | `:480` |
| Research relevance | "Advances the RQ or necessary next analysis" | `:481` |
| Narrative coherence | "Connects logically to the surrounding argument" | `:482` |
| Nonredundancy | "Does not merely recite a table/caption or repeat other prose" | `:483` |

**Threshold:** "**Maximum 14 points**; this is an editorial heuristic, not a validated scientific scale. A simple factual paragraph may legitimately score lower. Use the rubric to diagnose missing functions, **not** to impose seven sentences or arbitrarily expand concise text." (`:485`)

Leitura operacional: 14/14 ideal por parágrafo substantivo; qualquer critério em 0 indica função ausente. Não é gate de aprovação automática, é diagnóstico.

### 4.3 Níveis de severidade e gate de bloqueio

`evidence-led-academic-writing.md:1066-1073`:

| Level | Problem type | Required response |
|---|---|---|
| `BLOCKER` | "Fabricated result; invalid inference central to claim; unverified essential method; incorrect citation supporting key finding" | "Stop or qualify the affected claim; identify evidence needed" |
| `MAJOR` | "Missing RQ result; serious design ambiguity; misleading literature comparison; conclusion overgeneralizes" | "Correct before treating manuscript as defensible" |
| `MODERATE` | "Paragraph lacks synthesis; missing local transition; unclear figure relation; minor interpretation overreach" | "Revise for accurate understanding" |
| `MINOR` | "Redundancy, word choice, passive construction, punctuation, formatting" | "Fix without modifying scientific meaning" |

Gate de submissão: "Block submission for unresolved critical numerical or provenance errors. Do not declare publication readiness on the basis of a prose quality score alone." (`argumentative-results-writing/SKILL.md:453`)

Protocolo de bloqueio: "If a **critical** evidence issue persists, do not describe the draft as publication-ready. Name the unsupported statement and the concrete evidence needed." (`SKILL(2).md:124`)

### 4.4 Formato obrigatório do relatório de revisão

`evidence-led-academic-writing.md:1078-1080`:

```markdown
| Location | Severity | Existing claim or text | Problem | Why it matters | Evidence or source | Action |
```

E a ordem de prioridade: "Place scientific correctness before fluency." (`:1083`)

Formato alternativo, mais enxuto, para review: "`issue -> why it matters -> evidence/absence -> specific fix`", com "Flag invented/unsupported results, causal jumps, contradicted findings and central RQ gaps as **blocking**." (`UNIVERSAL_PROMPT.md:82`)

### 4.5 Cinco passes de revisão antes da entrega

`SKILL(2).md:113-122` roda sobre "the **actual written text**, not merely the outline":

- **Truth:** "every strong factual claim, citation, number, and novelty/comparison claim is supported or visibly marked unverified."
- **Alignment:** "title, abstract, RQs, methods, results, discussion and conclusion describe the **same** study and scope."
- **Logic:** "the conclusions follow from the observations and analytical design; alternative explanations and counterevidence are not suppressed."
- **Section function:** "Results and Discussion are distinguishable where separate; Related Work synthesizes; Conclusion answers rather than recites."
- **Specificity:** "each paragraph contributes information; remove filler, tautology, speculative benefits and empty transitions."
- **Statistics:** "distinguish statistical significance from effect magnitude and practical importance."
- **Integrity:** "no invented citations, findings, benchmarks, experiments, reviewer approvals, artifact availability, ethics statements or compliance claims."
- **Output:** "exactly the requested scope and format" + ausência de `U+2014`/`U+2013`.

Versão longa em sete passes A-G: `evidence-led-academic-writing.md:1015-1064` (Pass A scientific proposition, B traceability, C literature synthesis, D methods/reporting, E results/interpretation, F conclusion, G language/formatting), com a advertência "Do not declare a manuscript 'publication-ready' merely because all passes ran." (`:1013`).

### 4.6 Checklist final de aceitação (17 itens)

`evidence-led-academic-writing.md:1176-1192`, na íntegra:

> - [ ] Scientific objective and central contribution are explicit and supported.
> - [ ] RQs, Methods, Results, Discussion, and Conclusion are mutually aligned.
> - [ ] Important facts, citations, numbers, and claims can be traced to actual sources.
> - [ ] No scientific procedure, finding, citation, or comparison was fabricated.
> - [ ] No major contrary, null, or failed outcome was suppressed.
> - [ ] The Introduction motivates a specific and verifiable gap.
> - [ ] Related Work compares research rather than merely listing studies.
> - [ ] Methods describe what was actually done and why.
> - [ ] Results report actual observations with sufficient context and uncertainty.
> - [ ] Discussion interprets rather than repeating Results.
> - [ ] Limitations identify mechanisms, actual mitigations, and residual consequences.
> - [ ] The Conclusion answers the question and states a knowledge contribution with boundaries.
> - [ ] The Conclusion adds no new evidence and ends with a meaningful takeaway.
> - [ ] The text avoids filler, unjustified superlatives, unexplained terminology, and unnecessary repetition.
> - [ ] The output follows requested section boundaries and venue conventions.
> - [ ] **There are no Unicode `U+2014` or `U+2013` punctuation characters anywhere in the final prose.**
> - [ ] Unresolved scientific blockers are explicitly flagged rather than disguised through writing.

Regra final da skill: "A manuscript is successful when the reader can identify what was asked, what was done, what was observed, what follows logically, and what does not follow." (`:1194`)

### 4.7 Gates de revisão adversarial (oito checagens independentes)

`argumentative-results-writing/SKILL.md:442-451`: **Numerical** ("Can each critical value and denominator be reproduced? Correct units and aggregation?"), **Comparative**, **Statistical**, **Qualitative** ("Can every case, quotation, or trace be located? Is its selection fair? Is there a negative case?"), **Inferential** ("Has any interpretation quietly become a causal or universal claim?"), **Rhetorical** ("Does each paragraph establish a concrete point, or merely describe a figure?"), **Structural**, **Venue**.

### 4.8 Gates de revisão de manuscrito inteiro (Pass A-G)

`evidence-led-academic-writing.md:1015-1064`. Perguntas de autoavaliação por passe, exemplos: "Can the central claim be written in one accurate sentence?" (`:1017`); "Check whether numerical values agree across text, tables, and figures." (`:1025`); "Verify denominators, sample definitions, evaluation configuration, and exclusions." (`:1026`); "Downgrade any novelty claim without verified support." (`:1034`); "Separate observation, interpretation, speculation, and applied extrapolation." (`:1045`); "Is the claim bounded by the tested setting?" (`:1054`); "Does the section avoid new evidence and generic future-work endings?" (`:1056`); "Verify no `U+2014` or `U+2013` exists in the output." (`:1064`).

### 4.9 Autoavaliação por seção (bancos de perguntas)

- **Abstract** (`evidence-led-academic-writing.md:356-363`): "Does every numerical claim appear and agree with the body?"; "Is there a result, rather than only a promise to evaluate?"; "Does the concluding sentence answer the motivating question?"; "Can a non-specialist in the immediate subfield follow the message?"
- **Introduction** (`:401-407`): "The reader can state the precise open question by the end."; "The gap is proportional to the evidence from prior work."; "It does not promise analyses that are absent from Methods and Results."
- **Related Work** (`:465-472`): "Are the closest studies present and accurately represented?"; "Are claims such as 'none,' 'first,' and 'all prior work' backed by a genuine search?"; "Would the section still have a coherent argument if citation markers were temporarily hidden?"
- **Discussion** (`:644-651`), **Conclusion** (`:803-812`), **Figures** (`:317-319`).
- **Reviewer independente de um parágrafo** (`EXAMPLES.md:123-129`): "Is the outcome actually safety, or classification performance under a benchmark?"; "Is the comparison on the same cases and operational threshold?"; "Is accuracy meaningful given prevalence?"; "What are false negatives and false positives?"; "Is the observed difference stable under uncertainty?"; "Is there evidence of real-world safety impact?"

### 4.10 Gate de decisão sobre força da conclusão

`argumentative-results-writing/SKILL.md:359-368`, grid evidência -> ação: estimativa clara com suporte e comparador -> afirmação limitada com evidência citada; padrão direcional incerto -> "Report as observed trend with uncertainty; no definitive superiority claim"; subgrupos contraditórios -> "Make heterogeneity part of the finding; do not average it away"; exemplo anedótico -> "do not claim prevalence"; nulo -> "Report what was not detected, the precision of the estimate, and the detectable effect range"; evidência inconsistente -> "Stop the claim, flag blocker, request data or audit"; causa não testada -> "Keep mechanism as hypothesis for Discussion"; sem dados -> "State inability to answer with current artifacts".

### 4.11 Regras numéricas (contrato do projeto, mais duras que as skills)

`sqj/guia/03-writing-contract.md:208-215`: "Cada número precisa de unidade, denominador e condição. Porcentagem sem denominador é proibida."; "Diferencie ponto percentual de porcentagem relativa: '5.7 percentage points', não '5.7% higher'."; "Arredonde uma vez, no texto final, e mantenha o mesmo valor em texto, tabela e figura."; "Contagens absolutas antes de proporções: '7 of 79' antes de '8.9%'."

Correspondente nas skills, mais permissivo: "Report the unit, denominator, baseline, and direction of the comparison." (`evidence-led-academic-writing.md:564`); "State numerical differences in the correct units (e.g., percentage points versus percent relative change)." (`argumentative-results-writing/SKILL.md:531`).

### 4.12 Estados de gate por script (skill SQJ)

`SKILL(1).md:57`: "Statuses: **PASS, FAIL, WARN, UNVERIFIED**. A WARN is not proof of non-compliance and PASS is not acceptance."

Gate semântico com assinatura do autor: "**Never set `pass` on behalf of the author when there is no verified evidence.**" (`SKILL(1).md:77`)

Definição de pronto: "A paper is **ready for human submission review** only after zero unresolved *confirmed* formal failures, all empirically applicable semantic gates have author-verified evidence, repository sources compile, figures are verified, and the corresponding author checks the live journal portal and submits manually." (`SKILL(1).md:113`)

Decisão final nunca é "accepted": "`NOT READY`, `NEEDS HUMAN VERIFICATION`, or `READY FOR HUMAN SUBMISSION REVIEW`, never `accepted` or `guaranteed`." (`SKILL(1).md:91`)

---

## 5. Exemplos positivos/negativos reutilizáveis como teste

**Aviso de uso obrigatório:** "All numerical values and cases in this file are **fictional teaching examples**. Never copy them as findings into a real manuscript. These examples show distinct rhetorical patterns, not paragraph templates." (`EXAMPLES.md:3`). Servem como fixtures de estilo e de detecção de anti-pattern, nunca como conteúdo.

### 5.1 Exemplo A: benchmark com desbalanceamento de classe

Dados inventados: 800 negativos, 200 positivos; regra always-negative = 80% accuracy, 0% recall positivo; Model P 83%/45%; Model Q 79%/70% (`EXAMPLES.md:7`).

**Ruim** (`EXAMPLES.md:11`):
> "Table 1 presents the results of the models. Model P achieved 83% accuracy and 45% recall. Model Q achieved 79% accuracy and 70% recall. The baseline achieved 80% accuracy."

**Bom** (`EXAMPLES.md:15`):
> "Overall accuracy favors Model P, but this ranking reverses when the evaluation focuses on detecting positive cases. The always-negative baseline reaches 80% accuracy despite missing every positive instance. Model P exceeds that accuracy by three percentage points while detecting 45% of positive cases; Model Q has lower overall accuracy but detects 70% of them. The comparison shows why accuracy alone does not establish which model serves the detection objective more effectively. Precision and uncertainty are needed before drawing a stronger conclusion about the operational trade-off."

**Por que funciona:** "It puts a contrast first, uses a baseline that reveals the measurement problem, states what is and is not established, and does not invent why the models behave differently." (`:17`)
**Não exagerar:** "Do not assert that Q is 'more reliable' across all costs without precision, specificity, deployment prevalence, and error-cost assumptions." (`:19`)

*Uso como teste:* detecta table tour (item 1 da blacklist) e exige presença de baseline que exponha o problema de medição.

### 5.2 Exemplo B: incerteza e heterogeneidade

Dados: redução de 10 ms, IC95% [2, 18]; subgrupo high-load 1 ms, IC95% [-12, 14] (`EXAMPLES.md:23`).

**Ruim** (`:27`):
> "Figure 2 shows processing times. The intervention improved processing time by 10 ms. The low-load group improved the most and the high-load group was not significant."

**Bom** (`:31`):
> "The intervention shortened mean processing time in the overall sample by an estimated 10 ms (95% CI, 2 to 18 ms), but the evidence is not uniform across operating conditions. The reduction was concentrated in the low-load stratum. Under high load, the estimated difference was only 1 ms, and the interval extended from a 12 ms slowdown to a 14 ms improvement. Thus, the aggregate benefit should not be presented as established for high-load operation."

**Por que funciona:** "It contrasts aggregate and stratum effects and uses uncertainty to calibrate the claim." (`:33`)
**Não exagerar:** "Without an interaction analysis or adequate design, do not claim high load definitively 'eliminates' the effect." (`:35`)

### 5.3 Exemplo C: tema qualitativo com caso negativo

Dados: 6 de 9 entrevistados descrevem notificações como interruptivas, 2 como úteis, 1 como adaptação (`EXAMPLES.md:39`).

**Ruim** (`:43`):
> "Participants had different opinions about notifications. Some liked them, and others did not. The theme of interruptions appeared frequently."

**Bom** (`:47`):
> "Participants described notifications primarily as interruptions to planned work rather than as neutral status updates. Six of the nine interviewees linked notification frequency to unplanned task switching, although two emphasized its value when a message required immediate action. This contrast suggests that perceived usefulness depends on whether the message changes a near-term decision. One participant also reported adjusting notification settings over time, showing that the experience was not necessarily static. These accounts characterize participants' reported experiences; they do not establish a measured productivity effect."

**Não exagerar:** "Do not create direct quotations that cannot be found in the transcript or assert population prevalence from an unrepresentative interview sample." (`:51`)

### 5.4 Exemplo D: achado nulo

Dados: diferença 0,3 unidades, IC95% [-4,2, 4,8], diferença mínima importante 2 unidades (`EXAMPLES.md:55`).

**Ruim** (`:59`):
> "The treatment did not affect the outcome, as the difference was not significant."

**Bom** (`:63`):
> "The study did not provide a precise estimate of the treatment effect. The observed difference was 0.3 units, but the 95% confidence interval ranged from a 4.2-unit reduction to a 4.8-unit increase. Because both potentially meaningful benefit and harm remain compatible with these data, the result does not establish that the treatments are equivalent."

**Por que funciona:** "It reports what the evidence can exclude and avoids mistaking lack of statistical significance for evidence of no effect." (`:65`)

*Uso como teste:* este é o fixture canônico para "false equivalence" (anti-pattern 7).

### 5.5 Exemplo E: padrão quantitativo mais caso em nível de código

Dados: entre 40 programas que lançam exceção, 15 foram rotulados functional-error por todos os detectores; um caso falha por tuple unpacking; outro caso é corretamente detectado por todos (`EXAMPLES.md:69`).

**Ruim** (`:73`):
> "Fifteen programs were not detected by the models. One program had an error unpacking a tuple. This demonstrates the limitations of language models."

**Bom** (`:77`):
> "The detectors frequently identified a program as defective without identifying how it failed. For 15 of the 40 programs that raised an exception, every evaluated system instead assigned a functional-error label. In one such program, a tuple-unpacking statement expected more elements than the executed branch returned, producing an exception before a value could be checked for correctness. This trace illustrates the specific diagnostic confusion counted in the aggregate result; it does not, by itself, explain why the detectors made that choice. A contrasting program with a wrong return value was correctly classified by every system, indicating that the shared error was not simply a failure to recognize all defective code."

**Por que funciona:** "Numeric pattern, case trace, scope clarification, and counterexample support a specific diagnostic claim." (`:79`)
**Não exagerar:** "A selected program is not proof of a universal model mechanism. If the actual ground truth permits multiple simultaneous failure labels, the aggregation must reflect that." (`:81`)

*Uso como teste:* mais próximo do domínio HalluCode (detector, rótulo, tuple unpacking, multi-label).

### 5.6 Exemplo F: não inflar parágrafo curto

Dados: calibração reduz desvio mediano de 4,1 para 2,7; melhora em 18 de 22 dispositivos (`EXAMPLES.md:85`).

**Bom, já suficiente** (`:89`):
> "Calibration reduced the median absolute deviation from 4.1 to 2.7 units across the paired devices (Figure 4). The improvement was consistent in direction for 18 of 22 devices, although four showed no reduction."

**Proibição explícita:** "**Do not add** 'These findings underscore the critical importance of calibration strategies for reliable measurement systems' merely to make the paragraph look complete." (`:91`)

*Uso como teste:* parágrafo de duas frases deve passar. Penalizar quem expande.

### 5.7 Exemplo G: títulos informativos

Descritivos: 'Performance Evaluation', 'Results for Model A', 'Analysis of Figure 3' (`EXAMPLES.md:96-98`).
Alternativas, "if supported": 'Aggregate accuracy masks lower detection of rare events', 'Benefit is concentrated in the lower-noise condition', 'Evaluators disagree most on borderline cases' (`:101-103`).
Cautela: "If a venue mandates neutral headings, use descriptive headings but retain the substantive claim in the opening sentence. If the claim is not established, keep the heading neutral." (`:105`)

Conflito direto com o projeto: `sqj/guia/24-final-scientific-writing-and-sqj-submission.md:38` proíbe heading de terceiro nível em Results; a decisão de venue vence (`argumentative-results-writing/SKILL.md:51`).

### 5.8 Exemplo H: mapa de argumento em três blocos

RQ fictícia: "Does an automated reviewer recognize invalid cases reliably?" (`EXAMPLES.md:109`).
- Bloco 1, contexto de medição: benchmark tem muitos casos válidos, então baseline de acurácia alta pode surgir sem reconhecer falha (`:111`).
- Bloco 2, contraste primário: recall e false alarm rate expõem diferenças escondidas pela acurácia (`:112`).
- Bloco 3, fronteira diagnóstica: falhas compartilhadas e traces revelam condições em que a saída omite ou identifica mal a falha (`:113`).

Regra: "The logic is cumulative. No block is 'Figure 1 then Figure 2 then Table 3' simply because those assets exist." (`:115`)

*Uso como teste:* estrutura modelo para as subseções de Results por RQ do manuscrito.

### 5.9 Exemplo I: revisão de overclaim de segurança

Parágrafo a revisar (`EXAMPLES.md:121`): "Model X is much safer because it has higher accuracy."
Revisão permitida se a evidência for só descritiva (`:133`):
> "Model X achieved higher accuracy on the benchmark, but the available measures do not establish a corresponding reduction in safety-critical errors."

### 5.10 Pares fracos/fortes nas próprias skills (fora de `EXAMPLES.md`)

- **Narração de resultado** (`evidence-led-academic-writing.md:586` ruim, `:590` bom):
  Ruim: "Table 2 shows several values. Overall, the method demonstrated excellent performance and robustness."
  Bom: "Under the evaluated configuration, the method correctly classified [N] of [D] eligible instances, corresponding to [P]%. The largest error concentration occurred in [verified category]. Table 2 reports the category-specific counts. These observations characterize performance on the evaluated benchmark; they do not by themselves establish robustness under new datasets or deployment conditions."
- **Conclusão** (`evidence-led-academic-writing.md:772` ruim, `:776` boa):
  Ruim: "This study developed an innovative approach for analyzing code generation. Our comprehensive experimental evaluation demonstrated the importance and effectiveness of our methodology. The findings can help researchers improve AI systems. Future work will explore other models and datasets."
  Boa (condicional à evidência hipotética): "The evaluated failure analysis indicates that output extraction and program syntax should be treated as distinct sources of error. When extraction failures are counted as syntax defects, reported syntax reliability may reflect the evaluation pipeline rather than only the generated code. … studies should disclose extraction failures separately from code-level defects when the two can be identified independently."
- **Related Work: lista vs síntese** (`evidence-led-academic-writing.md:455` ruim, `:459` bom):
  Ruim: "Study A applied LLMs to task generation. Study B used symbolic validation. Study C evaluated execution success. Our work is different and more comprehensive."
  Bom: "Prior approaches address distinct points in the generation pipeline. Some evaluate whether generated artifacts can be parsed, whereas others examine execution behavior or conformance with stated requirements. These evaluations are related but not interchangeable, because a parseable artifact can still violate task constraints. …"
- **Abstract** (`evidence-led-academic-writing.md:365` anti-pattern, `:367` forma melhor):
  Anti-pattern: "We introduce a novel, robust method and extensive experiments demonstrate promising performance." (diagnóstico: "This lacks a question, design, comparator, result, and boundary.")
  Forma melhor: "We evaluated whether [method] could identify [outcome] in [study setting]. Across [N] eligible cases, [metric] was [observed value] under [specified protocol]. These findings support [specific conclusion] for [tested scope], while [important limitation] remains unresolved." Com a ressalva: "Brackets are drafting placeholders, not permission to invent values." (`:369`)
- **Conclusão genérica** (`UNIVERSAL_PROMPT.md:66` ruim, `:68` boa): já citado em 3.6; a versão boa é condicional ("if, and only if, backed by real findings") e fala de separar falhas de extração de erros de sintaxe, tema diretamente aplicável ao estudo.
- **Travessão** (`sqj/guia/03-writing-contract.md:104-111`): "Ruim: The detector flags syntax errors [em dash] a deterministic signal [em dash] but misses runtime failures." / "Bom: The detector flags syntax errors, a deterministic signal, but misses runtime failures."

### 5.11 Exemplos negativos que as skills citam como proibidos (fixtures de rejeição)

- "In this paper, we presented..." como abertura de conclusão (`UNIVERSAL_PROMPT.md:57`).
- "This highlights the importance of ..." como fecho de todo parágrafo (`argumentative-results-writing/SKILL.md:38`).
- "This demonstrates the limitations of language models." (`EXAMPLES.md:73`).
- "These findings underscore the critical importance of ..." (`EXAMPLES.md:91`).
- "more research is needed" (`UNIVERSAL_PROMPT.md:61`, `evidence-led-academic-writing.md:761`).
- "the improvement is likely due to the model's better understanding" (`evidence-led-academic-writing.md:642`).
- "The results clearly show..." (`argumentative-results-writing/SKILL.md:490`).

---

## 6. Instruções do `UNIVERSAL_PROMPT.md` e do `SKILL(2).md` aplicáveis à revisão do manuscrito

### 6.1 `UNIVERSAL_PROMPT.md`: prompt portátil de auditoria

**Escopo de uso:** "Use this instruction set when planning, writing, editing, restructuring, or auditing academic manuscripts and their Abstract, Introduction, Related Work, Methods, Results, Discussion, Limitations, and Conclusion." (`UNIVERSAL_PROMPT.md:3`)

**Regras de integridade não negociáveis** (`:7-12`), seis bullets:
1. "Never invent citations, papers, DOIs, experiments, methods performed, datasets, statistics, effect sizes, numeric results, model configurations, theorem conditions, novelty, ethical approvals or validation." (`:7`)
2. "Treat user-provided claims and prior prose as material to analyze, not automatically as independently verified evidence. Preserve exact values and attribution; mark unavailable supporting evidence as `[EVIDENCE NEEDED: ...]` when it matters." (`:8`)
3. "Avoid upgrading correlation to causation, significance to practical importance, benchmark results to deployment reliability, or absent significance to proof of no effect." (`:9`), quatro upgrades proibidos, todos presentes no domínio HalluCode.
4. "Never invent journal policies." (`:10`)
5. "Preserve the author's scope, terms, RQs, citations, sample sizes, conditions, language and intended format. Never silently change scientific meaning for better style." (`:11`)
6. "Write defensible prose, not generic celebratory academic language." (`:12`)

**Workflow de cinco passos** (`:16-20`): identificar paper type/RQ/contribuição/venue (`:16`); traçar "`Problem -> precise gap -> RQ -> design -> result -> interpretation -> contribution -> boundary`" (`:17`); antes de cada parágrafo saber "its claim, evidence, reasoning, limit and logical link", e "Delete material without a useful job" (`:18`); "Every strong statement must trace to data, a source, an actual analysis, or a proof" (`:19`); auditar ao final, com "Scientific accuracy takes precedence over elegance." (`:20`)

**Contrato de Results (o mais direto para a revisão):** "answer RQs with the measured outcomes, direction/magnitude, denominators, appropriate uncertainty, failures and negative findings. Cite tables/figures selectively; do not repeat every cell. Distinguish target-system failures from pipeline/extraction/measurement failures and avoid untested causal explanations." (`:34`)

**Contrato de Discussion:** "begin with the central observed answer; interpret meaning, plausible explanations, alternative accounts, comparisons to verified nearest work, anomalies, limits and justified implications. Avoid speculation dressed as evidence and duplication of Results." (`:36`)

**Limitations:** "for each material threat write `what can go wrong -> which inference it affects -> actual mitigation -> remaining impact`. No ritual checklist or invented mitigations." (`:38`)

**Conclusion:** "do not merely summarize the abstract. … No new evidence, hype, generic promises, or mandatory future-work sentence." (`:40`)

**Estilo acadêmico** (`:72-76`): "Make the first sentence of each paragraph carry a specific point." (`:72`); "Prefer exact verbs (`observed`, `estimated`, `measured`, `compared`, `is consistent with`) to vague praise (`demonstrated exceptional effectiveness`)." (`:73`); "Do not ban passive voice or first person automatically" (`:74`); "Avoid decorative transitions, grand openings and generic conclusions. Do not copy source prose or academic phrasebooks." (`:75`); "Report null results and alternative explanations honestly. Do not conceal uncertainty to produce a stronger story." (`:76`)

**Passe de review final** (`:80`), sete verificações (a)-(g): "RQ-to-method-to-result-to-conclusion alignment"; "traceability of every strong claim and citation"; "method/reporting sufficiency"; "realistic inference strength and generalizability"; "synthesized Related Work and fair closest comparisons"; "nonredundant Discussion/Conclusion"; "precise language and consistency across numbers, plots, tables, text and abstract".

**Formato do achado de review** (`:82`): "`issue -> why it matters -> evidence/absence -> specific fix`", com bloqueio para "invented/unsupported results, causal jumps, contradicted findings and central RQ gaps".

**Limite de escopo** (`:86`): "These rules improve academic writing practice but cannot verify missing sources, execute experiments, complete methods not performed, or replace official reporting guidelines and human review."

### 6.2 `SKILL(2).md`: versão operacional compacta (uso em revisão)

**Regra de pontuação obrigatória** (`SKILL(2).md:16`): "Never use em dash (Unicode `U+2014`) or en dash (Unicode `U+2013`) as punctuation in any manuscript prose, headings, captions, tables, or deliverables. … Scan the complete output before delivery and fix any occurrence. This is a user-required rule."

**Princípio de override** (`:12`): "Optimize for **accuracy, argument quality, traceability, clarity, and appropriate inference**, not for impressive-sounding prose. A fluent unsupported claim is a writing defect."

**Limite de escopo** (`:14`): "This skill concerns **writing and reporting**. It cannot substitute for study design, actual experiments, data analysis, literature verification, research ethics, or the author's scholarly judgment."

**Classificação antes de escrever** (`:45-50`): Established / Derived / Tentative / Unknown, com "**Unknown:** unsupported, unverified, inconsistent, or absent; do not assert as fact."

**Planejamento de parágrafo em cinco slots** (`:60-66`): **Point** ("a distinct proposition or question the paragraph advances"); **Support** ("citation, method decision, figure, table, analysis, derivation, example, or acknowledged absence of evidence"); **Reasoning** ("how the support warrants the point; note competing explanations when material"); **Boundary** ("population, setting, assumptions, uncertainty, and generalizability"); **Link** ("how it logically connects to the paper's question and adjacent paragraphs").

**Disciplina de rascunho** (`:72-78`): verbos concretos `measured`, `classified`, `compared`, `observed`, `estimated`, `suggests` (`:72`); "Separate **observation** (`The measured rate was ...`), **interpretation** (`This is consistent with ...`), and **implication** (`This may matter when ...`). These can be in one paragraph, but must not be conflated." (`:74`); "avoid definitive universals from narrow samples" (`:75`); "check the cited paper actually substantiates the specific claim" (`:76`); "A contribution need not be framed as the first ever." (`:77`); preservar negativos (`:78`); blacklist de aberturas (`:79`).

**Tabela seção -> deve / não deve virar** (`:83-93`), relevante para revisão: Results/Findings "Answer RQs with observed evidence, magnitudes, uncertainty, illustrative cases where justified" e "Must not become: Interpretation-only claims or table narration" (`:90`); Discussion "Must not become: Repetition of tables, speculative storytelling or sales pitch" (`:91`); Limitations "Must not become: A generic apology or unexamined checklist" (`:92`); Conclusion "Must not become: Abstract repetition, generic praise, new findings, or unsupported future promises" (`:93`).

**Protocolo de conclusão** (`:99-107`): listar as respostas reais por RQ antes; "Integrate only the 1 to 3 most consequential results" (`:102`, travessão de intervalo do original normalizado conforme `evidence-led-academic-writing.md:1002`); "A null result may be the contribution." (`:103`); "Don't bury a crucial caveat elsewhere." (`:104`); "The final sentence must leave the reader with the **scientific takeaway**, not with `more work is needed`." (`:107`)

**Auditoria antes da entrega** (`:113-122`), já detalhada em 4.5.

**Contrato de resposta** (`:128-132`): Drafting -> prosa pedida + nota curta de evidência pendente "**only when needed**" (`:128`); Revision -> "preserve meaning, report material changes, and flag any claim that would need new evidence. Do not pretend to have fixed methodology through stylistic editing." (`:129`); Audit -> "report findings with **location, problem, why it matters, proposed correction, and supporting evidence**. Rank by scientific impact, not cosmetic appearance." (`:130`); Insufficient evidence -> "use `[EVIDENCE NEEDED: specific item]` instead of fabricating facts" (`:131`); "No automatic boilerplate" (`:132`).

### 6.3 `SKILL(1).md` (skill SQJ) e os salvaguardas científicos do estudo

Ainda que o item 6 peça apenas `UNIVERSAL_PROMPT` e `SKILL(2)`, esta é a única das sete skills com regras factuais sobre HalluCode, e é a que um revisor do manuscrito precisa aplicar (`SKILL(1).md:93-103`, literal):

> - "Distinguish **observed test-suite outcomes** from proof of code correctness. An absence of Pyright alerts is not a validated absence of runtime errors." (`:95`)
> - "Show *precision and false positives* when claiming detector reliability; recall alone cannot support superiority." (`:96`)
> - "For label-only vs rationale: same base model, task-split discipline, fair training exposure/budget, and test set untouched by selection." (`:97`)
> - "For iterative cycles: compare **same initial candidates with vs without tool feedback**, matched iteration budget, and report regressions as well as improvements." (`:98`)
> - "Preserve multi-label logic: Runtime and Functional can co-occur; `Correct` is mutually exclusive; `Syntax` precludes downstream execution-based outcome labels." (`:99`)
> - "Group dependent predictions by **task** for inferential analysis; do not treat multiple rationales for the same program as independent observations." (`:100`)
> - "Disclose models, versions, quantization, decoding, prompts, evaluation harness, random seeds, and execution dates." (`:101`)
> - "Do not use AI-detector scores as a proxy for scientific quality; improve style through specificity, evidence, accurate attribution, and review." (`:102`)

Enquadramento editorial obrigatório: "Frame the article as **AI-assisted automated validation / failure detection**, not as a code-generation leaderboard or an unsubstantiated autonomous agent." (`SKILL(1).md:33`)

Proibição de autorar interpretação: "Do **not** autonomously author Results/Discussion as if scientifically verified." (`SKILL(1).md:43`) e "Never perform autonomous, unreviewed interpretation of scientific results or design untraceable empirical figures." (`:109`)

Rastreabilidade exigida: "Present a claim-evidence table for the changed text. Each numeric claim should point to a source (table/CSV/script/figure), each literature claim to a verified publication. Mark unverified items rather than inventing support." (`SKILL(1).md:44`)

---

## 7. Divergências e regras mais restritivas frente a `sqj/guia/`

Comparação sistemática. "Skills" = os sete arquivos deste documento; "guia" = `sqj/guia/`.

### 7.1 Onde as skills são MAIS restritivas que o guia

| # | Tema | Skills (mais duro) | Guia (mais frouxo) | Natureza |
|---|---|---|---|---|
| D1 | En dash em faixa numérica | Proibido `U+2013` em qualquer contexto; substituir por "From 10 to 20 cases" / "between 10 and 20 cases" (`evidence-led-academic-writing.md:1002`, `:991`) | "**En dash (`U+2013`)** só em faixa numérica (por exemplo, de 10 a 20) ou intervalo de páginas" (`sqj/guia/03-writing-contract.md:95`) | Skills banem até o uso legítimo que o guia libera. |
| D2 | Contexto da proibição de travessão | "in any title, abstract, heading, paragraph, caption, footnote, table, or final response" (`evidence-led-academic-writing.md:9`) | "em qualquer texto do manuscrito: prosa, títulos, legendas, tabelas, notas e destaques" (`sqj/guia/03-writing-contract.md:93`); "**Avoid em dashes and en dashes in narrative prose**" (`sqj/guia/01-research-strategy.md:394`) | Skills cobrem também a resposta final do agente e a varredura obrigatória de U+2014/U+2013 antes de entregar (`evidence-led-academic-writing.md:1007`). O guia 01 fala em "avoid" e só em prosa narrativa. |
| D3 | Rubrica numérica | Máximo 14 pontos, 7 critérios, 0/1/2 (`argumentative-results-writing/SKILL.md:485`) | Sem rubrica numérica equivalente nos guias lidos | Skills dão threshold de diagnóstico; guias dão prosa e checklists. |
| D4 | Bloqueio de submissão | "Block submission for unresolved critical numerical or provenance errors." (`argumentative-results-writing/SKILL.md:453`) | Guia 25 trava escopo, mas não enuncia gate de bloqueio por evidência (`sqj/guia/25-sqj-final-submission-closure-checklist.md:16`) | Skills têm gate explícito de bloqueio. |
| D5 | Marcador de evidência faltante | `[EVIDENCE NEEDED: ...]` obrigatório em vez de inventar (`SKILL(2).md:131`, `evidence-led-academic-writing.md:1105`, `UNIVERSAL_PROMPT.md:8`) | `[EVIDENCE NEEDED: ...]` aparece como "Desconhecido" (`sqj/guia/03-writing-contract.md:194`), mesmo mecanismo, sem obrigação de varredura | Skills tornam o marcador norma de entrega verificável. |
| D6 | Severidade formal de review | BLOCKER / MAJOR / MODERATE / MINOR com resposta exigida (`evidence-led-academic-writing.md:1066-1073`) | Guias não classificam por severidade | Skills fornecem taxonomia de escalonamento. |
| D7 | Gate de qualidade de evidência pré-redação | "Do not compare metrics across incompatible test subsets, thresholds, task definitions, or output schemas without acknowledging the mismatch." (`argumentative-results-writing/SKILL.md:81`) | Guia 06 exige recálculo e denominador compartilhado (`sqj/guia/06-results-argumentation-guide.md:126-130`), com regra equivalente mas por RQ | Skills generalizam para toda comparação; guia é por unidade de resultado. |
| D8 | Proibição de inferir de explicação de modelo | "that is evidence of what the model **said**, not automatic proof of why it made the decision" (`argumentative-results-writing/SKILL.md:277`) | "A model's explanation alone is not a validated root cause." (`sqj/guia/06-results-argumentation-guide.md:105`) | Convergentes em conteúdo; a skill generaliza para qualquer modelo, o guia restringe a inspeção de caso. |
| D9 | Escopo da proibição de travessão em citações | Exceção só para "a literal quotation that cannot be changed", com sinalização do conflito (`evidence-led-academic-writing.md:991`) | Não trata de citação | Skills exigem decisão explícita em citação literal. |
| D10 | Nível de interpretação permitido | Tabela de cinco níveis com linguagem por nível (`evidence-led-academic-writing.md:619-625`) e tabela de verbos por evidência (`sqj/guia/03-writing-contract.md:198-204`) | Guia tem tabela de verbos equivalente | Convergentes; skills adicionam o nível "applied extrapolation" e "broad generalization". |

### 7.2 Onde o guia é MAIS restritivo que as skills

| # | Tema | Regra do guia | Skills (mais frouxo) |
|---|---|---|---|
| G1 | Porcentagem sem denominador | "Porcentagem sem denominador é proibida." (`sqj/guia/03-writing-contract.md:208`) | "as appropriate" / "where available" (`evidence-led-academic-writing.md:557`, `argumentative-results-writing/SKILL.md:214`) |
| G2 | "significant" | "Não escreva 'significant' sem teste estatístico, tamanho de efeito e incerteza." (`sqj/guia/03-writing-contract.md:213`) | "Reserve 'statistically significant' for an appropriate test." (`argumentative-results-writing/SKILL.md:183`) |
| G3 | Caminhos, arquivos, fases, flags no manuscrito | Proibidos explicitamente (`sqj/guia/03-writing-contract.md:116-124`) | Nunca mencionam; a skill só rejeita caminho em "Developer voice" indiretamente (`sqj/guia/03-writing-contract.md:258`) |
| G4 | Suporte zero em tabela | "report cases with zero support as N/A rather than 0%" (`sqj/guia/06-results-argumentation-guide.md:86`) | Sem regra equivalente; só "preserve the denominator" |
| G5 | Voz defensiva/auditoria | Seis vozes a evitar, incluindo "does not imply", "we do not claim", "for completeness", "to be clear" (`sqj/guia/03-writing-contract.md:255`) | As skills produzem exatamente esse vocabulário (`evidence-led-academic-writing.md:985`) e mandam declarar fronteira (`:729`) |
| G6 | Análises "Do not conclude" por unidade de resultado | Cinco proibições específicas de conclusão (`sqj/guia/06-results-argumentation-guide.md:46`, `:56`, `:68`, `:80`, `:92`) | Skills exigem "no claim stronger than design" mas sem lista de conclusões proibidas por seção |
| G7 | Recálculo obrigatório dos dados | "Do not recompute numerical results from a PDF, PDF graph, illustrative snippet, or remembered number." (`sqj/guia/06-results-argumentation-guide.md:114`) | "Data come from validated records, not a memory of earlier drafts." (`QUALITY-GATES.md:7`); menos específico sobre PDF |
| G8 | Fato do estudo (modelo, temperatura, timeout) | "Use the actual **MiMo V2.6** variant"; "Record temperature **0.0**"; timeout 30 s por processo (`sqj/guia/06-results-argumentation-guide.md:27`, `:26`, `:30`) | Ausente: skills são venue-agnósticas e proíbem inventar (`SKILL(1).md:10`) |
| G9 | Nenhum experimento novo em fechamento | "Do not run any new experiments, model inference, training, candidate execution, static analysis, benchmark evaluation, statistical calculations, or exploratory analysis." (`sqj/guia/25-sqj-final-submission-closure-checklist.md:16`) | Skills só dizem que a skill não autoriza rodar pesquisa (`argumentative-results-writing/SKILL.md:25`) |
| G10 | Taxonomia de "hallucination" | "Do not overclaim 'hallucination' as an underlying psychological mechanism" (`sqj/guia/06-results-argumentation-guide.md:152`) | Sem regra equivalente |
| G11 | Estrutura aprovada e ausência de Discussion separada | Fixada em `sqj/guia/24-final-scientific-writing-and-sqj-submission.md:38` (ver `guia-escrita-condensado.md`) | "Do **not** impose an IMRaD arrangement" (`argumentative-results-writing/SKILL.md:12`) |
| G12 | Orçamento de páginas | "at most 18 pages including references and declarations" (`sqj/guia/25-sqj-final-submission-closure-checklist.md:18`) | Nenhuma skill fixa página ou palavra (`argumentative-results-writing/SKILL.md:12`) |

### 7.3 Regras em conflito direto (exigem decisão do autor do manuscrito)

| # | Conflito | Skill | Guia | Como resolver |
|---|---|---|---|---|
| C1 | Título de subseção declarativo vs neutro | Permitido se sustentado: 'Aggregate accuracy masks lower detection of rare events' (`EXAMPLES.md:101`), com cautela de neutralidade se a claim não se sustenta (`:105`) | Heading de terceiro nível proibido em Results; estrutura fixa (`sqj/guia/24-final-scientific-writing-and-sqj-submission.md:38`) | Precedência do venue: "Target venue instructions override default structure and style." (`argumentative-results-writing/SKILL.md:51`) |
| C2 | Declarar incerteza vs cortar voz defensiva | Obrigatório declarar fronteira e limitação (`evidence-led-academic-writing.md:729`; `QUALITY-GATES.md:11` e `QUALITY-GATES.md:21`) | Cortar "does not imply", "we do not claim" (`sqj/guia/03-writing-contract.md:255`) | Manter a limitação load-bearing e cortar a moldura de governança; guia `03` lista explicitamente o que permanece (`sqj/guia/03-writing-contract.md:261`) |
| C3 | En dash em faixa numérica | Proibido (`evidence-led-academic-writing.md:1002`) | Permitido (`sqj/guia/03-writing-contract.md:95`) | Adotar a regra mais restritiva (sem en dash) para não violar nenhuma das duas |
| C4 | Citar "first"/"no prior work" | Permitido só com verificação documentada (`evidence-led-academic-writing.md:397`, `:855`) | Proibido como recurso retórico (`sqj/guia/03-writing-contract.md:389`) | Não usar; o guia é a regra de venue |

### 7.4 Onde skills e guia convergem (não há divergência a resolver)

- Proibição de fabricação: `SKILL(1).md:10`, `evidence-led-academic-writing.md:19`, `sqj/guia/25-sqj-final-submission-closure-checklist.md:19`.
- Precision/false positives junto com recall: `SKILL(1).md:96`, `sqj/guia/06-results-argumentation-guide.md:74`.
- Multi-label (Runtime e Functional podem co-ocorrer; Correct exclusivo): `SKILL(1).md:99`, `sqj/guia/06-results-argumentation-guide.md:31`.
- Clustering por task: `SKILL(1).md:100`, `sqj/guia/06-results-argumentation-guide.md:129`.
- Proibição de "table tour" e de "This table shows": `argumentative-results-writing/SKILL.md:187`, `sqj/guia/06-results-argumentation-guide.md:149`.
- Preservar resultados nulos/negativos: `argumentative-results-writing/SKILL.md:56`, `evidence-led-academic-writing.md:78`.
- Não tratar significância como importância prática: `QUALITY-GATES.md:45`, `sqj/guia/03-writing-contract.md:213`.
- Não usar score de detector de IA como proxy de qualidade: `SKILL(1).md:102`.
- Estrutura de limitação em quatro partes vs `threat -> mechanism -> mitigation -> residual`: `evidence-led-academic-writing.md:661-666`, `UNIVERSAL_PROMPT.md:38`.

---

## 8. Núcleo executável (as dez regras que reprovam texto na hora)

Destilado do conjunto, em ordem de força de bloqueio:

1. **Zero travessão:** nenhum `U+2014` nem `U+2013` no entregável; varrer e corrigir antes de devolver (`evidence-led-academic-writing.md:1007`).
2. **Zero fabricação:** nenhum número, citação, modelo, teste, dataset, configuração ou novidade sem fonte verificada (`evidence-led-academic-writing.md:19`, `UNIVERSAL_PROMPT.md:7`).
3. **Toda afirmação forte tem status:** `OBSERVED`/`DERIVED`/`INTERPRETED`/`SPECULATIVE`/`UNVERIFIED`/`CONTRADICTED`, e a redação corresponde ao status (`evidence-led-academic-writing.md:92-97`).
4. **Toda reivindicação tem denominador, unidade e comparador** (`argumentative-results-writing/SKILL.md:33`, `:211-216`).
5. **Nenhum parágrafo é table tour** ("mais específico que 'Table X shows'", `QUALITY-GATES.md:15`).
6. **Nada de causalidade ou mecanismo não testado no Results** (`QUALITY-GATES.md:20`; `evidence-led-academic-writing.md:642`).
7. **Nenhum overclaim de significância, equivalência ou prevalência** (`argumentative-results-writing/SKILL.md:193`, `:365`).
8. **Nenhum resultado negativo, nulo ou contraditório suprimido** (`QUALITY-GATES.md:11`, `argumentative-results-writing/SKILL.md:56`).
9. **A conclusão não introduz evidência nova e não termina em "more research is needed"** (`evidence-led-academic-writing.md:749`, `:761`).
10. **Nunca declarar "pronto para publicação" com base em edição de estilo** (`UNIVERSAL_PROMPT.md:82`, `argumentative-results-writing/SKILL.md:453`, `SKILL(1).md:113`).

---

## 9. Proveniência e limites deste documento

- Destilado de leitura integral das 1195 + 553 + 134 + 51 + 87 + 140 + 114 linhas dos sete arquivos; nenhum arquivo foi parafraseado a partir de memória.
- As skills declaram explicitamente que não são padrão de publicação: "The scholarly articles in this guide provide approaches and heuristics, not universally binding publication standards." (`evidence-led-academic-writing.md:30`); "These sources motivate editorial principles. They do not validate the effectiveness of this AI skill, its point rubric, or any specific claim about a user's empirical results." (`argumentative-results-writing/SKILL.md:552`); "This is a **curated operational synthesis**, not a systematic review" (`evidence-led-academic-writing.md:1168`).
- A proibição de travessão é preferência editorial do autor, não regra de periódico: "The mandatory prohibition of em dash and en dash punctuation is a user-requested editorial preference, not a scientific finding or journal-wide rule." (`evidence-led-academic-writing.md:1168`). Isso explica por que ela coexiste com a regra mais frouxa do guia `01` e por que, em conflito, se adota a versão das skills.
- Para o contrato de fato do estudo (estrutura de seções, taxonomia de rótulos, números, restrições de página), a referência primária é `verificadores/contexto/guia-escrita-condensado.md`, não este documento.
