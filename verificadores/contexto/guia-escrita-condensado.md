# Contrato de escrita condensado (HalluCodeDetection / SQJ)

**Fonte:** destilado de `sqj/guia/` (guias 02, 03, 06, 14, 15, 16, 17, 18, 20, 22, 24, 26).
**Escopo:** contrato operacional para escrever e revisar o manuscrito enviado ao *Software Quality Journal* (Springer Nature, Original Paper, special collection *Artificial Intelligence and Agentic-Based Automation for Software Testing*).
**Regra de leitura:** cada regra abaixo cita `arquivo:linha` ou `arquivo:§seção`. Em caso de conflito, vale a precedência declarada em `03-writing-contract.md:7` e `03-writing-contract.md:15`:

1. instrução direta do autor (inclui as quatro regras de `03-writing-contract.md:37`);
2. guia `02-sqj-writing-guide.md`;
3. guias `01-research-strategy.md` e `04` (taxonomia de rótulos, limites causais);
4. skills de escrita instaladas;
5. o contrato (`03-writing-contract.md`).

> Consequência prática: quando um guia posterior (`22`, `24`, `26`) fixa uma decisão do autor (por exemplo, proibir numerais no abstract), essa decisão **vence** a recomendação genérica do guia `02` (`02-sqj-writing-guide.md:243`), porque a instrução do autor é o nível 1 da hierarquia (`03-writing-contract.md:15`).

---

## a) Arquitetura argumentativa do artigo

### a.1 Estrutura aprovada (ordem das seções)

`24-final-scientific-writing-and-sqj-submission.md:38` fixa a estrutura, com **proibição de heading de terceiro nível em Results** (`24-final-scientific-writing-and-sqj-submission.md:38`, `02-sqj-writing-guide.md:81`):

1. Introduction
2. Background and Related Work (até três subseções substantivas)
3. Methodology (desenho, desfechos de referência, avaliação/estatística)
4. Experimental Setup (modelos, dados/detecção, treino, ferramentas estáticas/revisão)
5. Results and Discussion (uma subseção por RQ, e só isso)
6. Threats to Validity
7. Conclusion (com um parágrafo curto de future work, se necessário)
8. Statements and Declarations
9. References

**Não existe seção Discussion independente.** A interpretação fica dentro dos Results de cada RQ e a síntese cross-RQ na Conclusion (`14-threats-to-validity-writing-guide.md:7`, `16-introduction-writing-guide.md:31`, `18-parallel-manuscript-concision-review-guide.md:18`, `24-final-scientific-writing-and-sqj-submission.md:44`). Criar uma Discussion separada é proibido (`15-conclusion-and-future-work-writing-guide.md:346`).

### a.2 O que cada seção deve provar

| Seção | Tese a estabelecer | Fonte |
|---|---|---|
| Title + Abstract | sinopse autocontida: problema, lacuna, o que foi comparado, escala, 2 a 3 achados, limite e implicação | `02-sqj-writing-guide.md:242`, `03-writing-contract.md:361`, `17-abstract-and-keywords-writing-guide.md:64` |
| Introduction | por que o problema importa, o que a literatura estabelece, qual lacuna exata resta, o que este estudo mede | `03-writing-contract.md:373`, `16-introduction-writing-guide.md:13` |
| Background / Related Work | síntese por tema (não paper por paper), terminando numa comparação ou confusão específica que o estudo resolve | `03-writing-contract.md:385`, `02-sqj-writing-guide.md:260` |
| Methodology | tornar o desenho auditável: unidades, corpus, taxonomia, métricas, estatística, uso de LLM na pesquisa | `03-writing-contract.md:395`, `02-sqj-writing-guide.md:262` |
| Experimental Setup | reprodutibilidade: outro grupo repete o protocolo sem abrir o repositório | `03-writing-contract.md:409`, `02-sqj-writing-guide.md:275` |
| Results RQ1 (detecção) | perfil de confiabilidade por classe, incluindo custo de falso alarme | `03-writing-contract.md:420`, `02-sqj-writing-guide.md:284` |
| Results RQ2 (especialização) | efeito da especialização com trade-off por classe, incluindo regressões | `03-writing-contract.md:431`, `02-sqj-writing-guide.md:286` |
| Results RQ3 (ferramentas/feedback/revisão) | complementaridade, efeito do feedback e efeito da revisão, em três análises separadas | `03-writing-contract.md:441`, `02-sqj-writing-guide.md:288` |
| Threats | o que pode distorcer qual inferência, com mitigação real e efeito residual | `03-writing-contract.md:464`, `14-threats-to-validity-writing-guide.md:42` |
| Conclusion | a resposta sustentada, o que muda no conhecimento e onde o resultado para | `03-writing-contract.md:477`, `15-conclusion-and-future-work-writing-guide.md:13` |
| Statements / Declarations | disponibilidade real, conflitos, financiamento, contribuições, ética, LLM na escrita | `03-writing-contract.md:487`, `02-sqj-writing-guide.md:84` |

### a.3 Tese unificadora que todas as seções devem servir

A acurácia de conjunto exato (exact-set) **não caracteriza** a confiabilidade de um julgamento de validação. A especialização melhora concordância/precisão em pontos operacionais avaliados **à custa** de recall de falhas; o diagnóstico estático pode complementar **ou** enganar a detecção; agir sobre essa evidência na revisão é uma avaliação relacionada, mas separada (`24-final-scientific-writing-and-sqj-submission.md:28`).

Consequências de enquadramento:

- Confiabilidade é definida operacionalmente como **concordância com desfechos de referência derivados de execução**, não como confiabilidade de sistema de software nem reprodutibilidade run-to-run (`24-final-scientific-writing-and-sqj-submission.md:26`).
- A aplicação é **triagem prospectiva** antes de o detector ver os desfechos de teste, não substituição de testes baratos e acessíveis; nenhum custo, latência ou benefício de implantação foi medido (`24-final-scientific-writing-and-sqj-submission.md:30`).
- `Correct` significa "passou nos testes EvalPlus disponíveis", nunca correção semântica ou prova de correção (`03-writing-contract.md:314`, `02-sqj-writing-guide.md:235`, `24-final-scientific-writing-and-sqj-submission.md:59`).

---

## b) Contrato de parágrafo

### b.1 Progressão obrigatória

Um parágrafo = **um trabalho intelectual**; se não há trabalho, ele é deletado ou fundido (`03-writing-contract.md:300`). A progressão é `afirmação (claim) → evidência discriminante → interpretação → conexão → consequência`, sem forçar as cinco etapas em todo parágrafo (`03-writing-contract.md:301`).

Formas canônicas declaradas nos guias:

- **Results:** `Result; Evidence (table/figure & denominator); Contrast; Bounded interpretation; Caveat` (`02-sqj-writing-guide.md:290`).
- **Conclusion:** `observation → warrant → interpretation → implication` (`15-conclusion-and-future-work-writing-guide.md:60`).
- **Intro:** cada parágrafo herda uma premissa do anterior e cria a necessidade do próximo (`16-introduction-writing-guide.md:352`).

Regras de superfície:

- A primeira frase carrega o ponto; a última fecha o ponto ou abre a consequência (`03-writing-contract.md:303`).
- Não abrir parágrafos consecutivos com a mesma palavra ("We ... We ...") (`03-writing-contract.md:304`).
- Cada frase com uma ideia principal; frase com mais de 30 palavras ou três subordinadas deve ser dividida (`03-writing-contract.md:288`).
- Conectivos leves (`but`, `so`, `because`, `here`); teto aproximado de **um conectivo pesado a cada 120 palavras** (`03-writing-contract.md:305`).
- Sem negrito no corpo; ênfase vem da posição (`03-writing-contract.md:307`). Sem listas decorativas em Results: item de lista carrega dado ou decisão (`03-writing-contract.md:308`).
- Transições carregam lógica, não enchimento; nem todo parágrafo precisa terminar com implicação geral (`20-final-evidence-grounded-manuscript-revision-guide.md:267`).
- Sem headings de fachada: não criar `Motivation`, `Research Gap`, `Contributions`, `Paper Organization` só para rotular movimentos (`16-introduction-writing-guide.md:27`); não restaurar mini-headings em negrito que substituem headings removidos (`24-final-scientific-writing-and-sqj-submission.md:50`).

### b.2 O que nunca fazer num parágrafo

| Proibição | Fonte |
|---|---|
| Narrar tabela linha por linha, repetir todas as células, ou refazer o conteúdo da tabela no fecho da RQ e na Conclusion | `18-parallel-manuscript-concision-review-guide.md:14`, `20-final-evidence-grounded-manuscript-revision-guide.md:258` |
| Abrir o parágrafo com enumeração de células antes da claim | `20-final-evidence-grounded-manuscript-revision-guide.md:257` |
| "This table shows that" / "these results highlight the importance of" | `06-results-argumentation-guide.md:149` |
| Frase empírica sem número, estatística, citação, condição ou display | `03-writing-contract.md:26` |
| Causalidade a partir de comparação desbalanceada ou diferença observacional entre modelos | `06-results-argumentation-guide.md:151` |
| Causalidade sem o controle correspondente (feedback, rationales, iteração) | `03-writing-contract.md:448`, `15-conclusion-and-future-work-writing-guide.md:260` |
| Alegar `significant` sem teste, tamanho de efeito e incerteza | `03-writing-contract.md:213`, `02-sqj-writing-guide.md:227` |
| Transformar ausência de significância em prova de ausência de efeito | `03-writing-contract.md:29`, `26-final-targeted-editorial-corrections.md:101` |
| Empilhar ressalvas (uma por frase) ou repetir a mesma ressalva em várias seções | `16-introduction-writing-guide.md:348`, `20-final-evidence-grounded-manuscript-revision-guide.md:261` |
| Fechar com frase que apenas repete que o tema é importante | `02-sqj-writing-guide.md:233` |
| Narrar estados mentais, confiança interna, thresholds ou mecanismos do modelo | `15-conclusion-and-future-work-writing-guide.md:259` |
| Usar "hallucination" como mecanismo psicológico | `06-results-argumentation-guide.md:152`, `03-writing-contract.md:315` |
| Empilhar benefícios não medidos ("lower requirements, local deployment, lower costs, enhanced privacy") | `02-sqj-writing-guide.md:223` |
| Finalizações de escopo vazias ("understanding whether", "assessing reliability", "beyond generation performance alone") | `02-sqj-writing-guide.md:224`, `16-introduction-writing-guide.md:342` |

### b.3 As seis vozes a evitar (e o conserto)

`03-writing-contract.md:252` lista cues e correções; a regra zero é **não adicionar** qualificador, ressalva ou nota de proveniência que a frase não exige para ser verdadeira (`03-writing-contract.md:247`).

| Voz | Cues literais | Conserto |
|---|---|---|
| Auditoria | "locked", "frozen", "hashed", "verified", "gate", "PASS/FAIL", "we ran the check" | dizer o fato do desenho uma vez, no Método; cortar governança |
| Defensiva | "does not imply", "we do not claim", "for completeness", "to be clear" | dizer o que é e o que o resultado mostra, em forma positiva |
| Autocrítica | "unfortunately", "we acknowledge", "only", "modest", "failed to" | relatar o fato; deixar o número qualificar |
| Comentário | "paves the way", "opens new avenues", "the real task", perguntas retóricas | trocar pela afirmação factual |
| Desenvolvedor | caminhos, arquivos, scripts, fases, flags | nomear o objeto científico em termos do leitor |
| Compromisso | "will be released", "upon acceptance", "we intend to" | descrever o que existe hoje |

O que **permanece** (load-bearing, não cortar): definição de desenho/split/controle/seed/versão/bootstrap agrupado; requisito de relato (unidade, `n`, exclusões, pré-especificação); decisão de relato; resultado nulo, negativo ou contraditório; comparação que a área espera ver mesmo quando o método não vence (`03-writing-contract.md:261`).

---

## c) Contrato de evidência

### c.1 As quatro camadas

`03-writing-contract.md:23` fixa: **nada é inventado**; se falta, escrever `[EVIDENCE NEEDED: item específico]` e avisar, nunca preencher com plausibilidade. `03-writing-contract.md:28` separa observação, interpretação e implicação: não transformar correlação em causa, benchmark em implantação, nem ausência de significância em prova de ausência de efeito.

Classificação obrigatória antes de escrever (`03-writing-contract.md:189`):

| Estado | Como escrever | Exemplo do guia |
|---|---|---|
| Estabelecido | fato direto, com fonte ou número | "Of 1,226 candidates, 326 contained at least one observed failure." |
| Derivado | cálculo justificado | "The difference of 5.7 percentage points follows from 447 and 408 correct candidates." |
| Tentativo | hipótese explícita | "One explanation is that ..."; "This is consistent with ..." |
| Desconhecido | marcador `[EVIDENCE NEEDED: ...]`, nunca palpite | (nenhum) |

### c.2 Verbo compatível com a evidência

Tabela de `03-writing-contract.md:198` (aceitável vs proibido):

| Evidência | Verbo aceitável | Verbo proibido |
|---|---|---|
| Observação direta | was, occurred, differed, fell, remained | proves, guarantees |
| Comparação medida | exceeded, was higher than, under this protocol | is superior, outperforms in general |
| Interpretação plausível | is consistent with, suggests, one explanation is | caused, is due to |
| Mecanismo não testado | remains untested, cannot be separated here | is well understood |
| Nulo ou misto | did not establish a difference, no reliable gain | are equivalent |

### c.3 Números

- Cada número precisa de **unidade, denominador e condição**; porcentagem sem denominador é proibida (`03-writing-contract.md:208`).
- Diferenciar **ponto percentual** de porcentagem relativa: "5.7 percentage points", não "5.7% higher" (`03-writing-contract.md:210`).
- Arredondar uma vez, no texto final, e manter o mesmo valor em texto, tabela e figura (`03-writing-contract.md:212`).
- Contagens absolutas antes de proporções: "7 of 79" antes de "8.9%" (`03-writing-contract.md:215`).
- IC é intervalo, não prova de causa (`03-writing-contract.md:214`).
- Em estudo pareado, distinguir resolvido, introduzido, persistente e ausente (`03-writing-contract.md:216`).
- Distinguir `0` (zero medido), `NA` (não aplicável) e `ND` (não detectável/indefinido); nunca usar travessão que esconda qual é (`02-sqj-writing-guide.md:157`, `03-writing-contract.md:85`).
- Rotular como "95% CI" só se o IC foi realmente calculado; identificar clustering por tarefa, número de reamostragens e contrastes (`02-sqj-writing-guide.md:158`).
- **Nunca inventar números em gráficos**; se a classificação mudou, regenerar todas as figuras afetadas (`02-sqj-writing-guide.md:148`).
- Não misturar convenções incompatíveis: exact-set vs binary alert são eventos distintos, não estimativas rivais do mesmo número (exemplo: 39 falhas dentro de regressões exact-set vs 51 candidatos que perdem alerta binário) (`26-final-targeted-editorial-corrections.md:30`); "Never interchange these definitions" (`15-conclusion-and-future-work-writing-guide.md:138`).
- Não preservar afirmação de McNemar/Holm sem saída pareada correspondente; relatar apenas o bootstrap real e seu escopo (`20-final-evidence-grounded-manuscript-revision-guide.md:347`).

### c.4 Ledger finding-evidence

Antes de escrever, manter um ledger por finding (`06-results-argumentation-guide.md:137`):

```
Finding_ID | Claim | Evidence_file | Calculation_script | Numerator | Denominator |
Effect_size | Uncertainty | Counterexample | Qualitative_case_ID | RQ_relevance |
Claim_strength (observed/derived/interpretive) | Status
```

Status permitidos: `supported`, `qualified`, `refuted`, `not yet evaluated` (`06-results-argumentation-guide.md:139`). O inventário deve devolver os quatro status, não só o que sustenta a narrativa (`06-results-argumentation-guide.md:141`).

### c.5 Unidades que não se confundem

Não apagar a distinção entre tarefas, programas candidatos, pares detector-candidato, registros de rationale e execuções modelo-tarefa; requisições correlacionadas não são programas independentes (`18-parallel-manuscript-concision-review-guide.md:30`, `20-final-evidence-grounded-manuscript-revision-guide.md:263`).

---

## d) Regras de estilo e blacklist lexical

### d.1 Proibições tipográficas duras (varredura obrigatória)

1. **Em dash (`U+2014`): proibido** em qualquer texto do manuscrito (prosa, títulos, legendas, tabelas, notas, destaques) (`03-writing-contract.md:93`; `02-sqj-writing-guide.md:220`; `16-introduction-writing-guide.md:338`; `17-abstract-and-keywords-writing-guide.md:19`; `15-conclusion-and-future-work-writing-guide.md:266`; `20-final-evidence-grounded-manuscript-revision-guide.md:266`; `18-parallel-manuscript-concision-review-guide.md:33`).
2. **En dash (`U+2013`)**: só em faixa numérica ou intervalo de páginas, nunca como pontuação de frase (`03-writing-contract.md:95`).
3. Substituir por vírgula, dois-pontos, parênteses, ponto final, ou reescrever (`03-writing-contract.md:97`). Hífen em compostos técnicos é permitido: `task-level`, `tool-assisted`, `held-out` (`03-writing-contract.md:98`).
4. Varrer o arquivo por `U+2014` e `U+2013` antes de entregar (`03-writing-contract.md:99`); comando de varredura em `20-final-evidence-grounded-manuscript-revision-guide.md:315`.

Exemplos literais (`03-writing-contract.md:104`):

```text
Ruim: The detector flags syntax errors [em dash] a deterministic signal [em dash] but misses runtime failures.
Bom:  The detector flags syntax errors, a deterministic signal, but misses runtime failures.
Bom:  The detector flags syntax errors. It misses runtime failures.
Ruim: Accuracy rose [em dash] from 45.9% to 77.9% [em dash] after specialization.
Bom:  Accuracy rose from 45.9% to 77.9% after specialization.
```

5. **`\texttt`: proibido** em texto, tabela ou legenda (`03-writing-contract.md:161`). Usar roman ou `\emph{}` (`03-writing-contract.md:162`).

```text
Ruim: The detector returns \texttt{levels} and \texttt{explanation} for each class.
Bom:  Each judgment returns the predicted classes and one short explanation per class.
```
(`03-writing-contract.md:172`)

6. **Caminhos e nomes internos: proibidos**. Não aparecem caminhos (`/mnt/ssd/...`, `data/results/...`), nomes de arquivo (`dataset_base.json`), nomes de script, nomes de fase (`Phase 1`, `phase6`, `phase7`), flags de CLI, chaves de configuração, checkpoints (`03-writing-contract.md:118`). Exceções legíveis: URL pública, nome de benchmark, nome/versão de software, seed, identificador de modelo, DOI (`03-writing-contract.md:126`). Tradução interna → artigo em `03-writing-contract.md:132`.

```text
Ruim: We ran main.py --phase7 with the phase7 model list and read the JSONL results.
Bom:  The tool-conditioned detector received the same candidate code and task description,
      plus the compiler and type-checker diagnostics, and produced one judgment per candidate.
```
(`03-writing-contract.md:149`)

### d.2 Pontuação e ritmo

- Ponto e vírgula: **no máximo um por parágrafo, nenhum no abstract** (`03-writing-contract.md:284`).
- Dois-pontos: no máximo um por frase (`03-writing-contract.md:285`).
- Ponto de exclamação: nenhum (`03-writing-contract.md:286`).
- Parênteses: aparte curto, não para esconder a tese (`03-writing-contract.md:287`).

### d.3 Hedge

Um qualificador por afirmação, **com escopo**: "under the evaluated protocol", "on the held-out candidates", "for the 113 test tasks" (`03-writing-contract.md:293`). Não empilhar ("may potentially suggest that ... could in principle", `03-writing-contract.md:295`). Evitar hedge vago ("somewhat", "relatively", "fairly", "to some extent"): quantificar (`03-writing-contract.md:296`). Não diluir toda frase com disclaimer longo; colocar o limite perto da asserção que ele qualifica (`16-introduction-writing-guide.md:348`).

### d.4 Blacklist lexical (literais dos guias)

**(i) Palavras quase ausentes em prosa publicada, remover sempre** (`03-writing-contract.md:325`):

`delve`, `tapestry`, `realm`, `holistic`, `in its own right`, `underscore`, `unlock`, `paradigm`, `seamless`, `pivotal`, `not merely`, `shed light`, `harness`, `intricate`, `it is worth noting`, `in this way` (como muleta), `crucially`, `critically`.

**(ii) Palavras comuns que só saem se falharem no teste de informação** (`03-writing-contract.md:331`):

`robust`, `moreover`, `furthermore`, `notably`, `indeed`, `clear(ly)`, `highlight`, `importantly`, `fundamentally`, `ultimately`, `Together, these ...`, `not only ... but`.

Teste (`03-writing-contract.md:334`): apague a palavra ou a frase. Se nenhum fato, número, condição ou relação se perde, deixe apagado. **Nunca troque por sinônimo**: "This highlights" → "This emphasizes" continua vazio.

**(iii) Frases de enchimento, apagar** (`03-writing-contract.md:340`):

- "It is important to note that"
- "In this section, we will discuss"
- "The results demonstrate promising performance"
- "This paves the way for"
- "Further research is needed to unlock the full potential"
- "Taken together, these findings highlight"
- "In today's rapidly evolving landscape"
- "A comprehensive analysis reveals"

**(iv) Adjetivos de venda, só com medida** (`03-writing-contract.md:351`):

`novel`, `comprehensive`, `extensive`, `powerful`, `state-of-the-art`, `significant`, `robust`, `generalizable`, `transformative`, `seamless`. Cada um exige número, comparador ou citação de baseline; caso contrário, corte. Reforço em `02-sqj-writing-guide.md:228` (`novel`, `first`, `comprehensive`, `robust`, `generalizable` sem evidência) e `02-sqj-writing-guide.md:229` (contraste teatral: `transformative`, `revolutionary`, `crucial`, `seamless`).

**(v) Anti-slop: cuidar de não enviesar para o outro extremo** (`17-abstract-and-keywords-writing-guide.md:86`). Cinco formulações literais a evitar, salvo substanciação imediata:

- "The rapid advancement of artificial intelligence has transformed the software development landscape."
- "This research highlights the critical importance of robust, efficient, reliable, and scalable validation."
- "The findings offer valuable insights for future intelligent testing ecosystems."
- "Our comprehensive study sheds light on the complex interplay between various approaches."
- "These results pave the way for more trustworthy and effective solutions."

Advertência explícita: não responder ao requisito anti-slop tornando o texto artificialmente telegráfico, usando vocabulário obscuro ou substituindo terminologia técnica padrão (`17-abstract-and-keywords-writing-guide.md:94`).

**(vi) Metadiscurso e muletas de propósito** (`16-introduction-writing-guide.md:341`):

"In today's rapidly evolving landscape," "bridging a critical gap," "unlocking the potential," "paving the way," "holistic framework," "comprehensive insights," "this underscores the importance," "beyond performance alone," "Taken together, these findings highlight...". E enchimento de propósito de pesquisa: "understanding whether," "assessing reliability," "providing valuable insights," sem identificar a **comparação e o risco específicos** (`16-introduction-writing-guide.md:342`).

**(vii) Aberturas e fechos formulaicos** (`15-conclusion-and-future-work-writing-guide.md:268`):

Evitar "In this paper, we investigated...", "The findings highlight the importance of...", "The results underscore...", "This study paves the way for..." quando apenas afirmam importância sem consequência ancorada. Evitar "enhanced trustworthiness and comprehensive reliability of automated AI-enabled ecosystems"; preferir referentes exatos: um falso alerta, uma exceção Runtime perdida, uma suíte que passa, uma regressão induzida por revisão, um warning de compilador, um candidato held-out (`15-conclusion-and-future-work-writing-guide.md:270`).

**(viii) Construções recorrentes de literatura** (`18-parallel-manuscript-concision-review-guide.md:159`):

Evitar, em todo parágrafo: "This study differs...", "The question here is narrower...", "These works establish...", "The comparison is therefore...".

**(ix) Fórmulas de enchimento em Results** (`20-final-evidence-grounded-manuscript-revision-guide.md:259`):

Remover "These findings offer important insights", "The results highlight the importance of...", "This study contributes to an improved understanding", salvo se contiverem implicação específica e testável que foi realmente avaliada.

**(x) Absolutos e superlativos** (`16-introduction-writing-guide.md:344`):

Evitar `always`, `never`, `proves`, `guarantees`, `first`, `only`, exceto quando uma observação exata o exigir com população definida. Evitar "state of the art" sem análise SOTA comparável completa (`16-introduction-writing-guide.md:345`).

### d.5 Reformulações obrigatórias (tabela do guia 26)

`26-final-targeted-editorial-corrections.md:97` lista formulações a **não** usar e a correção exigida:

| Formulação proibida | Correção |
|---|---|
| "not because format handling improves", "a formatting explanation accounts for a minority" | relatar que a maior parte da redução de falso alarme ocorre entre previsões Functional-only (445→118), não Syntax-only (33→7); a influência do formato não pode ser isolada |
| "moves along the ... frontier" | "changes the observed operating point" ou "different observed recall–false-alarm trade-offs"; não há fronteira ótima estabelecida nem análise ROC completa |
| "The shift is not an artifact ..." | dizer que a direção persistiu sob agregação de resposta única nos três índices; é robustez, não eliminação de todos os confounds |
| "part of the harm is attributable to", "regressions trace to warnings" | dizer que regressões ocorreram em casos com diagnósticos não suportados pela referência Runtime, incluindo contexto de harness ausente; sem atribuição causal |
| "without improving exact agreement", "does not make exact diagnosis better" | descrever estimativa negativa observada com intervalo que inclui zero; sem equivalência nem ausência de efeito |
| "static feedback is not a free improvement" (abstract) | síntese precisa: recall de alerta observado maior não estabeleceu ganho em concordância exata |

### d.6 Terminologia

- Um termo por constructo, do título à conclusão (`03-writing-contract.md:312`). Definir sigla no primeiro uso e não alternar com o nome completo (`03-writing-contract.md:313`).
- Não chamar os rótulos de "alucinações": usar "observable failure outcomes" e reservar "hallucination" para a discussão conceitual (`03-writing-contract.md:315`).
- Não trocar `runtime error` por `execution error` no meio do texto (`03-writing-contract.md:317`).
- Distinguir *failure* (desfecho observado em teste), *fault/defect* (causa), *hallucination* (afirmação sobre artefato gerado), *warning/diagnostic* (sinal estático), *delivery mismatch* (contrato de resposta), *performance failure* (timeout) (`02-sqj-writing-guide.md:235`).
- Terminologia de protocolo publicada (não usar "Phase 1/6/7"): One-shot generation, Single-agent revision, Dual-agent revision, Hosted-model cohort, Static-analysis rounds (`22-final-editorial-closure-and-page-reduction-guide.md:39`).
- `rounds`/`cycles` são **checagens**, não edições, chamadas de modelo ou tentativas independentes de geração (`22-final-editorial-closure-and-page-reduction-guide.md:45`).
- Dual-agent significa dois papéis, não necessariamente dois checkpoints (`22-final-editorial-closure-and-page-reduction-guide.md:47`).

---

## e) Fórmulas por seção

### e.1 Abstract

**Forma:** um parágrafo, 150 a 250 palavras, sem citações, sem sigla indefinida (`03-writing-contract.md:363`; `02-sqj-writing-guide.md:242`).

**Labels aprovados:** `Background`, `Objective`, `Methods`, `Results`, `Conclusions` (`17-abstract-and-keywords-writing-guide.md:15`).

**Trabalho de cada label** (`17-abstract-and-keywords-writing-guide.md:66`):

| Label | Trabalho retórico | Prioridade de conteúdo | Falha a evitar |
|---|---|---|---|
| Background | tornar concreta a decisão de teste/validação | uma decisão errada deixa defeito passar ou rejeita código que passa | claims de que a IA revoluciona a engenharia de software |
| Objective | enunciar a pergunta empírica | confiabilidade do julgamento, especialização, feedback estático | listar RQ1/RQ2/RQ3 ou alegar nova arquitetura de teste |
| Methods | identificar a evidência independente e as comparações | referência baseada em execução, código Python held-out, geral vs especializado, feedback/revisão | catálogo de amostras, hiperparâmetros, porcentagens, métodos estatísticos |
| Results | apresentar os achados distintivos das três RQs | RQ1 perfis de erro e dificuldade Runtime; RQ2 trade-off precisão/recall; RQ3 correção/regressão | "performed well"/"showed limitations" genéricos; explicação causal inventada |
| Conclusions | dizer o que muda no entendimento da validação automatizada | acurácia, concordância e silêncio de ferramenta não certificam decisão útil | repetir Results com outras palavras, recomendação de implantação não testada, otimismo vago |

**Proibições duras do abstract** (`17-abstract-and-keywords-writing-guide.md:17`): sem numerais, sem resultados de teste estatístico, sem porcentagens, sem contagem de tarefas do benchmark, sem inventário de amostra, sem contagem de parâmetros; sem citações, sem referência a tabela/figura/RQ por número, sem fórmulas, sem claim de significância (`:18`); sem travessão (`:19`); sem declaração de adequação ao venue ("suitable for this special issue", `:21`). O abstract não é uma segunda Introduction nem um Methods em miniatura; dar mais espaço ao que a evidência ensina (`:22`).

> **Conflito registrado:** `02-sqj-writing-guide.md:243` recomenda incluir 2 a 3 achados medidos com escala verificada, e `02-sqj-writing-guide.md:78` apenas exige 150 a 250 palavras. A decisão do autor em `17-abstract-and-keywords-writing-guide.md:17` (sem numerais) é mais específica e mais recente: prevalece pela hierarquia de `03-writing-contract.md:15`.

**Argumentação por relação, não por adjetivo** (`17-abstract-and-keywords-writing-guide.md:80`):

- Bom: "Specialization reduces false alarms but increases missed failures."
- Ruim: "Fine-tuning significantly improves performance." (sugere benefício uniforme e convida claim de significância indevida)
- Bom: "Static feedback corrects some judgments while making others incorrect."
- Ruim: "Static analysis provides valuable complementary insights."

**Upgrades retóricos proibidos** (`17-abstract-and-keywords-writing-guide.md:98`):

| Não transformar | Em |
|---|---|
| "some correct programs are falsely rejected" | "costly disruption of production pipelines" |
| "the tested models struggle with Runtime failures" | "SLMs cannot reason about runtime behavior" |
| "four specialized configurations have lower failure-alert recall" | "fine-tuning inherently makes detectors conservative" |
| "iterative revision has a positive net outcome" | "static feedback directly improves functional correctness" |
| "tool warnings can mislead" | "compiler and Pyright are generally unreliable" |
| benchmark-passing code | "proven correct" |

**Critério de pronto:** o abstract não contém números, porcentagens, IC, estatística, citação, travessão ou slogan de impacto; mantém os cinco labels e 150 a 250 palavras; preserva exatamente **seis** keywords (`17-abstract-and-keywords-writing-guide.md:143`).

**Keywords aprovadas** (`17-abstract-and-keywords-writing-guide.md:40`): `Small Language Models; Automated Software Testing; Code Failure Detection; Code Validation; Static Analysis; AI-Generated Code`.

### e.2 Introduction

**Sete movimentos** (`16-introduction-writing-guide.md:19`, `02-sqj-writing-guide.md:248`):

1. Por que o problema importa.
2. Por que é difícil (erros distintos de detecção, classificação e rejeição falsa; evidência diferente para modelo vs ferramenta).
3. Um parágrafo compacto literatura→lacuna (o que estudos próximos não estabelecem para *esta* pergunta).
4. Ideia empírica central + as três RQs explícitas (verbatim).
5. Detalhes técnicos essenciais (oráculo, candidatos, rótulos, condições de modelo, adaptação, diagnósticos, desenhos de comparação).
6. Achados discriminantes (poucos contrastes numéricos) + o que significam para automação de teste.
7. Contribuições distintas (três bullets que relatam **conhecimento obtido**, não trabalho realizado). Roadmap final é opcional, não um oitavo parágrafo.

**Progressão lógica de P1** (`16-introduction-writing-guide.md:117`): código gerado pode estar comportamentalmente errado → uma etapa de validação é valiosa → um julgamento automatizado pode ele próprio errar → a confiança nesse julgamento é um problema mensurável de qualidade de software.

**Não fazer em P1** (`16-introduction-writing-guide.md:119`): abrir com "Artificial intelligence has revolutionized software development", citar estatísticas de adoção/custo não medidas, afirmar que código de LLM é geralmente inseguro, ou confundir programa que passa em benchmark com prova matemática.

**Dificuldade em P2, sequência útil** (`16-introduction-writing-guide.md:129`): evidência incompleta (o detector não vê o oráculo); categorias de falha diferentes (sintaxe/contrato, runtime/timeout, desvio funcional, cada uma exigindo evidência distinta); erros de decisão assimétricos (aprovar programa falho ≠ acusar programa que passa); descompasso de ferramenta (compilação responde pergunta restrita; warning de type checker pode não refletir o ambiente de execução).

**Gap em P3** (`16-introduction-writing-guide.md:140`): engajamento seletivo, terminando numa lacuna testável, não uma segunda Related Work. Ao citar trabalhos próximos, não alegar que falsos positivos ou model-as-judge nunca foram estudados (`:145`).

**Achados em P6**: escolher poucos âncoras discriminantes, não um abstract em miniatura nem tabela (`16-introduction-writing-guide.md:213`). Exemplos de âncoras com escopo correto (`:217`): "an 'always Correct' rule matches 900/1,243 (72.41%) reference label sets while flagging no defective program"; "Eleven of 14 general-purpose SLMs fall below that exact-set baseline"; "32/79 Runtime-positive candidates had their Runtime label missed by every one of the 14 SLMs. Do not generalize from this to all runtime faults or all models."

**Contribuições em P7** (`16-introduction-writing-guide.md:246`): lead-in curto + três bullets (no máximo quatro). A novidade está na **análise e nos achados específicos**, não em inventar "LLMs as judges" (`:248`).

**Transições** (`16-introduction-writing-guide.md:354`): P1→P2 necessidade de decisão → dificuldade de julgar sem execução; P2→P3 evidências distintas → o que a literatura já estabeleceu; P3→P4 comparação ausente → objetivo e RQs; P4→P5 RQs exigem oráculo comum e condições pareadas; P5→P6 desenho → achados; P6→P7 achados → contribuições. É dependência argumentativa, não frases de transição de fachada (`:361`).

**Orçamento** (`16-introduction-writing-guide.md:365`): 700 a 950 palavras incluindo RQs e bullets; P1 75-100, P2 90-115, P3 115-150, P4 115-160, P5 100-135, P6 130-175, P7 110-145.

### e.3 Results

**Modelo de frase para resultado** (`03-writing-contract.md:222`):

```text
Under [protocol], [condition A] and [condition B] were compared on [n] candidates from
[N] tasks. [Metric] was [value] for A and [value] for B, a difference of [delta]
(95% CI [low, high]). This supports [bounded inference]. However, [factor] prevents
[stronger claim].
```

**Modelo para limitação** (`03-writing-contract.md:231`):

```text
Because [design choice], [outcome] may [type of distortion]. We [verified mitigation].
[Residual uncertainty] limits claims about [scope].
```

**Sequência por subseção** (`02-sqj-writing-guide.md:290`): `Result; Evidence (table/figure & denominator); Contrast; Bounded interpretation; Caveat`. Não repetir parágrafos de método nem anexar claims genéricas.

**Regra de abertura** (`20-final-evidence-grounded-manuscript-revision-guide.md:257`): claim primeiro, evidência mínima suficiente, depois a consequência para a tarefa de validação. Nunca abrir com enumeração de células.

**RQ1** (`03-writing-contract.md:420`): população e cobertura → desempenho por classe (P/R/F1/support) → custo de falso alarme (FPR, alertas por 100) → autodetecção como análise secundária. Obrigatório: contagens absolutas, denominador, IC agrupado por tarefa, comparação com o baseline trivial `always correct`. Proibido: ranking por recall; "SLMs são confiáveis" a partir de acurácia média; comparar coberturas diferentes (`:425`).

**RQ2** (`03-writing-contract.md:431`): comparação pareada base vs especializado → mudanças por classe → efeito do objetivo de seleção e do balanceamento → o que o procedimento estabelece. Proibido: "rationales improved X" sem braço label-only; "fine-tuning resolve" (`:435`). Exemplo de proibição concreta em `06-results-argumentation-guide.md:56`: não concluir que o modelo topo de ranking é validador autônomo confiável a partir da acurácia, nem que recall grande garante utilidade sem precisão.

**RQ3** (`03-writing-contract.md:441`): (A) ferramenta isolada e combinações (união, interseção) com TP/FP incrementais; (B) mesma entrada com e sem diagnóstico, julgamento pareado, regressões; (C) geração iterativa, final vs inicial, custo em ciclos, comparação com controle sem ferramentas. Proibido: "SLMs superam o Pyright" em geral; "o feedback causou o ganho"; tratar alerta estático como oráculo (`:446`).

**Exemplos de "Do not conclude"** (`06-results-argumentation-guide.md:46`): não concluir que uma classe é intrinsecamente mais fácil de detectar por ser mais rara ou mais comum; não concluir dependência autônoma do topo do ranking (`:56`).

**Guardrails** (`06-results-argumentation-guide.md:145`): introduzir a claim substantiva antes de discutir as células da figura; nomear os contrastes críticos, não cada linha; incluir contraevidência, desfechos ambíguos, denominadores estreitos e resultados negativos materiais.

### e.4 Discussion (embutida em Results)

Trabalho: interpretar, comparar, admitir explicações concorrentes, derivar implicação condicionada (`03-writing-contract.md:453`). Movimentos: quando o julgamento do modelo agrega; custo do falso alarme; feedback e dependência excessiva; trade-off da especialização; implicação para automação de teste (potencial, não implantado). Proibido: repetir tabela, especular mecanismo como fato, vender sistema (`:458`). Critério de pronto: cada interpretação aponta para um resultado e cada limite aparece junto da afirmação que ele limita (`:459`).

Complemento de `02-sqj-writing-guide.md:294`: amarrar padrões específicos a decisões de implantação (quando o julgamento de SLM é informativo, quando falsos alertas o tornam arriscado, quando Pyright deve prevalecer em sintaxe, quando o feedback piora desempenho); delimitar que um *triage gate* é **potencial** se não implementado e avaliado; incluir achados negativos e nulos.

### e.5 Conclusion

**Arquitetura aprovada:** exatamente **seis parágrafos substantivos** + `\subsection{Future Work}` com exatamente **três** parágrafos desenvolvidos (`15-conclusion-and-future-work-writing-guide.md:99`, `:336`). Não criar seis subsubseções nem rotulá-las "RQ1", "RQ2" (`:101`). Não dividir Future Work em três subseções nomeadas (`:282`).

Sequência (`15-conclusion-and-future-work-writing-guide.md:103`):

1. Resposta direta à pergunta do título, qualificada.
2. RQ1: reconhecer, diagnosticar e custo do alerta são desfechos diferentes.
3. RQ2: especialização troca erros de rejeição por defeitos negligenciados.
4. RQ3: a informação da ferramenta não é o mesmo que a decisão.
5. Síntese cross-RQ: o insight que nenhuma RQ isolada demonstra (o parágrafo mais consequente, `:168`).
6. Implicações específicas para teste inteligente/agêntico.

**Técnica central por parágrafo** (`15-conclusion-and-future-work-writing-guide.md:62`): Observation (contraste verificado e discriminante) → Warrant (por que sustenta a inferência) → Interpretation (o que se aprendeu) → Implication. Advertência literal: não basta acrescentar "this highlights the importance of reliability" (`:66`).

**Modelo de frase para conclusão** (`03-writing-contract.md:238`):

```text
On the [N] evaluated tasks, [specific pattern]. The result holds for [scope] and does
not extend to [boundary]. [Consequence for validation practice].
```

**Proibido na Conclusion** (`03-writing-contract.md:481`): citação (regra do periódico), repetir o abstract, novo resultado, "more research is needed", promessa. Reforço: nenhum `\cite`/`\citet`/`\citep` ou citação nomeada em Conclusion ou Future Work (`15-conclusion-and-future-work-writing-guide.md:256`, `02-sqj-writing-guide.md:80`); sem figuras/tabelas (`15-conclusion-and-future-work-writing-guide.md:282`).

**Enquadramento obrigatório** (`15-conclusion-and-future-work-writing-guide.md:261`): distinguir *achado empírico*, *interpretação limitada*, *implicação de engenharia* e *hipótese para trabalho futuro*. Ser decisivo sobre achados e contido sobre inferência além do estudo.

**Future Work**: cada direção diz **por que importa** e **o que o novo estudo poderia estabelecer**, não apenas que "deveria ser investigado" (`15-conclusion-and-future-work-writing-guide.md:343`). As três direções são: diagnóstico de falhas em nível de repositório; atribuição controlada de feedback/revisão (ablações); especialização confiável e validação seletiva/consciente de incerteza (`:342`).

**Extensão**: 750 a 950 palavras no total, ~500-650 para os seis parágrafos e 250-350 para os três de Future Work (`15-conclusion-and-future-work-writing-guide.md:280`).

### e.6 Threats to Validity

**Extensão e forma:** ~250-350 palavras, cerca de meia página; três parágrafos rotulados sob um único `\section{Threats to Validity}` (Construct, Internal, External) (`14-threats-to-validity-writing-guide.md:8`, `:9`). Preferir três parágrafos substantivos a três subseções longas; sem figuras ou tabelas (`:44`). Não introduzir taxonomia genérica de ameaças nem repetir resultados numéricos das RQs (`:10`).

**Fórmula da ameaça:** fonte concreta + consequência para a interpretação + mitigação onde uma foi realmente usada (`14-threats-to-validity-writing-guide.md:42`). Exemplo do guia: prompt fixo sustenta avaliação comparável mas restringe claims sobre outras estratégias de prompting.

**Construct** (`14-threats-to-validity-writing-guide.md:18`): prompts fixos e protocolo consistente tornam modelos comparáveis mas não representam otimização de prompt nem todos os modos de uso; rótulos vêm de parsing/compilação e testes EvalPlus disponíveis, não prova de correção semântica; a taxonomia combina fenômenos observáveis distintos (Syntax inclui falha de gramática Python e violação de contrato de saída; Runtime inclui exceções e timeouts); erro não exposto pode sobreviver à suíte (`:20`).

**Internal** (`14-threats-to-validity-writing-guide.md:26`): quantização e configuração de modelo, poucas execuções repetidas, especialização de uma única família de modelos; rationales gerados pelo professor podem conter explicações imprecisas; **sem ablação label-only**, não atribuir os resultados de fine-tuning especificamente a rationales, weighting ou balancing (`:28`); limitações do feedback estático: Pyright não reproduz desfechos de execução e pode ser incompleto ou enganoso; na revisão iterativa não houve controle pareado iteração-sem-ferramentas, então as mudanças pertencem ao **protocolo completo de revisão**, não unicamente à análise estática (`:30`).

**External** (`14-threats-to-validity-writing-guide.md:36`): tarefas Python em nível de função (HumanEval+/MBPP+), não repositórios completos, projetos industriais, outras linguagens ou implantações; controla complexidade e permite comparações controladas mas limita generalização. Qualificação opcional: contagem de parâmetros sozinha não determina comportamento (`:38`).

**Versão consolidada** (`24-final-scientific-writing-and-sqj-submission.md:143`): consolidar caveats existentes em vez de repeti-los pelo texto; incluir oráculo finito, código bruto vs recuperado, rótulos dependentes de entradas de teste não observadas, possível aprendizado relacionado a formato, ausência de isolamento de mecanismo/discriminação, configurações de inferência heterogêneas, ausência de replicações/ablações de treino, agregação e sensibilidade divergentes, contexto do harness vs Pyright, amostra diagnóstica pequena, descompasso de extração retrospectiva, regras de parada e ausência de controle iteração-apenas, custo de implantação não medido.

**Modelos literais de parágrafo** (`22-final-editorial-closure-and-page-reduction-guide.md:110`):

> The experiments use function-level Python tasks and a fixed set of model configurations, limiting generalization to other languages, repository-scale code, and industrial testing workflows. The task-disjoint split prevents overlap between experimental partitions but cannot rule out benchmark exposure during model pretraining. Specialization results concern the evaluated Gemma checkpoints.

> Revision transitions combine retrospectively evaluated initial candidates with archived final outcomes obtained under different extraction versions. Their sensitivity to this difference is unknown. Without a matched iteration-only control, the observed changes cannot isolate the effect of static feedback. Differences in response aggregation and stopping rules also constrain comparisons across conditions.

**Proibido** (`03-writing-contract.md:473`): desculpa genérica, mitigação inventada, lista ritual. Não chamar problema de validade interna de ameaça externa (`22-final-editorial-closure-and-page-reduction-guide.md:114`). Não apresentar toda limitação como defeito nem insistir numa frase de fecho que elogia o estudo (`14-threats-to-validity-writing-guide.md:42`).

---

## f) Concisão e redução de páginas

### f.1 Princípio

"Um artigo empírico forte não precisa provar o mesmo fato quatro vezes. **Introduza o problema uma vez, defina cada constructo uma vez, apresente cada medição completa no seu display autoritativo, desenvolva a inferência local uma vez em Results e sintetize suas consequências na Conclusion.**" (`18-parallel-manuscript-concision-review-guide.md:461`). Um artigo mais curto que remove a cadeia inferencial é pior que um mais longo: o objetivo é remover palavras que não contribuem com evidência, raciocínio ou precisão necessária (`:461`).

"A table is a data carrier; the prose should extract the scientific inference, explain the decisive comparison, and identify a relevant exception." (`18-parallel-manuscript-concision-review-guide.md:14`). Encurtar não é qualidade científica: preservar as contribuições substantivas listadas em `18-parallel-manuscript-concision-review-guide.md:16`.

### f.2 Matriz de repetição (local autoritativo único)

`18-parallel-manuscript-concision-review-guide.md:259` mantém uma **localização autoritativa única** por tópico. Reprodução resumida:

| Tópico | Local autoritativo | Reaparecimento permitido | Remover/ reduzir |
|---|---|---|---|
| Motivação central e lacuna | Introduction + comparação essencial em Related Work | resposta de uma linha na Conclusion | abertura duplicada de métodos |
| Redação completa das três RQs | Introduction | headings RQ1/RQ2/RQ3 | segunda lista verbatim em Methodology |
| Definições taxonômicas | tabela de taxonomia / Methodology | nomes de classe quando necessário | exposição repetida em Introduction/Setup/Results |
| Dimensões do dataset e partição | Study Design, tabela de split | denominadores ligados ao coorte da RQ | resumo global repetido em toda RQ |
| Extração/normalização e oráculo | Methodology | fronteira curta de validade | múltiplas explicações longas |
| Roster de modelos e papéis | Tabela 2 / Setup | apenas contrastes nomeados que sustentam claims | lista repetida de nomes/tamanhos em prosa |
| Desenho de treino e rationale | Specialized Training | uma frase de escopo/caveat em Threats | rejustificativa em Related Work e RQ2 |
| Faixas de hiperparâmetro | tabela ou suplemento real | apenas a abordagem de seleção no texto | valores da tabela narrados |
| Escopo de diagnóstico de ferramenta | Methodology + tabela | uma comparação direta em RQ3 | tutorial de tooling repetido |
| Unidades pareadas/agrupadas | Statistical Analysis | unidades curtas em legendas | repetição no fecho de cada RQ |
| Escores completos por modelo | tabelas | um exemplo ou contraste decisivo | prosa linha a linha e Conclusion |
| Ledgers de transição | tabela/figura | mecanismo ou contraexemplo crítico | reenumeração de todas as transições |
| Casos observados | Results | uma consequência interpretativa | casos duplicados verbatim em prosa |
| Ausência de ablação label-only | Protocol + Threats | nenhum overclaim causal em outro lugar | caveat repetido em parágrafo |
| Ausência de controle iteração-apenas | Protocolo de revisão + Threats | evitar claim causal em outro lugar | disclaimer completo repetido |
| Escopo dos testes/repositórios | definição de oráculo + Threats | motivação de Future Work | limitação idêntica no fim de cada RQ |
| Interpretação cross-RQ | Conclusion | achado antecipatório breve no Abstract/Introduction | outro resumo quantitativo em Results |

Repetição **legítima** existe quando a função retórica difere (abstract enuncia, introdução motiva, Results prova, Conclusion explica a implicação conjunta); repetir as **mesmas frases, contagens e caveats** não é legítimo só porque a seção mudou (`18-parallel-manuscript-concision-review-guide.md:279`).

### f.3 Substituir, não acrescentar

"Se corrigir uma frase exige 25 palavras novas, primeiro identifique 25 palavras desnecessárias ou superadas por perto." Heurística contra crescimento descontrolado, não permissão para deletar evidência essencial (`20-final-evidence-grounded-manuscript-revision-guide.md:269`). Cada correção factual deve ser **text-neutra ou text-negativa** quando viável; nenhuma seção pode crescer mais que poucas frases só porque recebeu um fact-check (`20-final-evidence-grounded-manuscript-revision-guide.md:277`).

### f.4 Ordem de corte

`22-final-editorial-closure-and-page-reduction-guide.md:120`:

1. Reservar espaço para metadados de autor e Statements/Declarations; manter layout compatível com o periódico; **sem fonte artificialmente pequena, espaçamento negativo, manipulação agressiva de margem ou escala ilegível** de figura/tabela (`:122`).
2. **Substituir** parágrafos existentes (definições de protocolo, qualificações essenciais) em vez de adicionar novos parágrafos; remover descrições de método repetidas em RQ3.
3. Apertar Introduction, Related Work e Conclusion cortando motivação genérica, background redundante, valores de resultado repetidos e claims amplos; preservar lacuna, RQs, citações relevantes e a interpretação dos achados; não transformar a Conclusion em abstract (`:124`).
4. Reduzir exposição repetitiva em torno de figuras e tabelas em Results; manter a evidência mais forte e os contraexemplos; remover exemplos redundantes em vez de suprimir achados negativos; remover colunas redundantes e encurtar legendas quando o significado autocontido é mantido.

Ordem específica do guia 16 quando o artigo passa de 15 páginas (`16-introduction-writing-guide.md:379`): remover primeiro material introdutório genérico repetido, sumários de citação excessivos, trivialidades de implementação, detalhes duplicados de metodologia e roadmap desnecessário. **Não cortar** as RQs, a lacuna real, os achados negativos qualificadores ou as distinções entre tipos de erro só para caber em página. **Nunca** mudar fonte, margens ou template para esconder conteúdo.

### f.5 Gate de poda de displays

Antes de remover figura/tabela, perguntar: ela mostra relação científica não inspecionável em outro lugar, reduz esforço de leitura comparada à prosa, documenta unidade/denominador importante, ou sustenta claim-chave? Se sim, manter (`18-parallel-manuscript-concision-review-guide.md:285`). Toda decisão registra `KEEP`, `COMPACT`, `MOVE TO REAL SUPPLEMENT` ou `REMOVE`, com razão, fonte sobrevivente, impacto em referências e layout antes/depois (`:305`). Nunca dizer "movido para suplemento" se o artefato suplementar não existe no pacote (`:305`).

### f.6 Alvos numéricos (contexto, não regra do periódico)

- Alvo editorial de **~15 páginas** para o artigo inteiro (`14-threats-to-validity-writing-guide.md:8`, `15-conclusion-and-future-work-writing-guide.md:278`), sem virar três parágrafos de conclusão.
- **16 a 18 páginas** incluindo referências e declarações; 18 é alvo do autor, não limite do periódico (`24-final-scientific-writing-and-sqj-submission.md:52`).
- Estado mais recente: manuscrito de **17 páginas**, máximo autorizado de **18** incluindo referências e declarações; eliminar a última página quase vazia por limpeza de prosa/bibliografia, não por margem/fonte/espaçamento (`26-final-targeted-editorial-corrections.md:7`).
- Nunca relatar contagem de páginas de versão não compilada (`22-final-editorial-closure-and-page-reduction-guide.md:118`).

---

## g) Requisitos SQJ / Springer

### g.1 Requisitos de periódico (JOURNAL REQUIREMENT)

Tabela de `02-sqj-writing-guide.md:69`:

| Requisito | Implementação/checagem | Fonte |
|---|---|---|
| Classe LaTeX **`sn-jnl`** (Springer Nature) exigida no parágrafo de Submission Format da SQJ | `\documentclass{sn-jnl}` do template oficial; compilar e inspecionar | `02-sqj-writing-guide.md:71` |
| Pacote editável completo (PDF + `.tex` + figuras + `.bst`/`.bib`) | pacote autocontido, sem fontes/estilos locais ausentes | `02-sqj-writing-guide.md:72` |
| Original Paper (não Editorial; SQJ não aceita revisões sistemáticas/mapas) | selecionar Original Paper | `02-sqj-writing-guide.md:74` |
| Revisão **single-blind** | nomes e afiliações podem aparecer; **não** anonimizar | `02-sqj-writing-guide.md:75` |
| Título conciso e informativo | preservar o título aprovado salvo decisão do autor | `02-sqj-writing-guide.md:76` |
| Abstract **150 a 250 palavras**, sem abreviação indefinida, sem citações | contar automaticamente; definir SLM no primeiro uso | `02-sqj-writing-guide.md:78` |
| Keywords **4 a 6** | termos substantivos, sem keyword stuffing | `02-sqj-writing-guide.md:79` |
| **Sem citações no abstract e na conclusão** | varrer `\cite`, `\citet`, `\citep` e citações textuais nessas seções | `02-sqj-writing-guide.md:80` |
| Headings decimais, **máximo 3 níveis** | sections/subsections/subsubsections | `02-sqj-writing-guide.md:81` |
| Abreviações definidas no primeiro uso | auditar SLM, LLM, F1, FPR; figuras/tabelas compreensíveis isoladamente | `02-sqj-writing-guide.md:82` |
| Author Contributions e Competing Interests também na interface de submissão | preparar declarações **e** preencher no portal | `02-sqj-writing-guide.md:83` |
| Statements and Declarations (funding, contribuições, disponibilidade, ética) | entradas verdadeiras e verificadas por humano | `02-sqj-writing-guide.md:84` |
| Data Availability Statement para pesquisa original | repositório/DOI real ou restrição real; liberação proposta não é liberação existente | `02-sqj-writing-guide.md:85` |
| Citações **author-year**, lista alfabetizada, DOI completos | seguir o estilo BibTeX oficial; conferir PDF e `.bbl` | `02-sqj-writing-guide.md:86` |
| Figuras/tabelas numeradas e referenciadas consecutivamente | toda visual precisa de motivo em texto | `02-sqj-writing-guide.md:87` |
| Ferramentas de IA não são autoras; **uso de LLM na pesquisa documentado em Methods** | documentar geração de código, rationale e detecção; autores humanos responsáveis | `02-sqj-writing-guide.md:88` |

### g.2 Nuances e coisas que **não** são requisito

- Há aparente inconsistência entre o parágrafo específico da SQJ (LaTeX + `sn-jnl`) e um parágrafo genérico de "Text Formatting" que aceita Word: **aplicar a instrução específica** e sinalizar a inconsistência; não usar a opção genérica como licença para ignorar a classe (`02-sqj-writing-guide.md:93`).
- **Não** foram encontrados como requisito universal: número máximo fixo de páginas, número especificado de figuras, graphical abstract, mínimo de referências, número de RQs, benchmark de teste obrigatório, desenho multiagente obrigatório, plataforma de repositório obrigatória. Não inventar (`02-sqj-writing-guide.md:95`).
- O limite de 18 páginas é preferência do autor, não regra declarada do periódico (`26-final-targeted-editorial-corrections.md:126`, `24-final-scientific-writing-and-sqj-submission.md:52`).
- A proibição de travessão é preferência do autor, **não** exigência da SQJ (`02-sqj-writing-guide.md:220`).
- Deadline da special collection: **15 de janeiro de 2027**, a reconfirmar imediatamente antes da submissão; não confundir com o prazo de revisão do orientador (`02-sqj-writing-guide.md:89`, `20-final-evidence-grounded-manuscript-revision-guide.md:298`).
- Single-blind: não anonimizar (`02-sqj-writing-guide.md:75`).
- Rota de publicação gratuita na assinatura; OA opcional com APC; não afirmar isenção automática (`02-sqj-writing-guide.md:91`).

### g.3 Figuras e tabelas

- **Tabela:** numeração arábica, referência consecutiva no texto, legenda descritiva, atribuição de fonte quando reproduz material, notas em sobrescrito minúsculo abaixo do corpo (`02-sqj-writing-guide.md:152`).
- Tabela responde a uma RQ ou sustenta uma decisão metodológica factual; evitar tabela-líder como peça central (`02-sqj-writing-guide.md:155`).
- Reportar **contagens e proporções**, denominadores/suporte, **unidades** (candidato, tarefa, caso de teste) e definição das porcentagens; distinguir por-modelo vs pooled e explicar ponderação (`02-sqj-writing-guide.md:156`).
- Definir abreviações na legenda/nota (TP, FP, FN, TN, FPR, macro-F1, exact-set accuracy) (`02-sqj-writing-guide.md:159`).
- Não usar cor como única codificação de significância; marcar significância com símbolos e explicar (`02-sqj-writing-guide.md:161`). A figura precisa funcionar em cinza (`03-writing-contract.md:87`).
- Não alegar significância estatística a partir de estimativas visuais (`02-sqj-writing-guide.md:162`).
- Preferir resumo compacto no corpo + tabelas per-model em material suplementar online, se as conclusões permanecerem verificáveis (`02-sqj-writing-guide.md:160`).
- Resolução: halftone + line art/lettering extenso em **600 dpi**; não rasterizar gráficos textuais em baixa resolução (`02-sqj-writing-guide.md:115`).
- Nomenclatura recomendada `Fig1.eps`, `Fig2.eps`; evitar nomes opacos (`02-sqj-writing-guide.md:106`).
- Legendas: título ≤ ~10 palavras nomeando o constructo medido (não o argumento); legenda ≤ 2-3 frases e ~40 palavras com população, `n`, unidade, codificação visual e no máximo **uma** observação; método/definição longa/interpretação vão para o texto (`03-writing-contract.md:41`). Não repetir a legenda no corpo: o texto diz o que notar, a legenda diz o que é (`03-writing-contract.md:47`). Sem título dentro da imagem (`:48`).
- A legenda não afirma significância, causalidade ou superioridade que a análise não estabeleceu (`03-writing-contract.md:88`); legendas de figura sem pontuação terminal, conforme o periódico (`24-final-scientific-writing-and-sqj-submission.md:145`).

Exemplos literais (`03-writing-contract.md:53`):

```text
Ruim: Figure 3. This figure presents a comprehensive overview of the distribution of the
different categories of failures observed across all the evaluated language models,
highlighting the substantial prevalence of functional errors ...
Bom:  Fig. 3: Failure outcomes per model on the 563 evaluated tasks. Bars partition tasks
into Correct, Functional only, Functional and Runtime, Runtime only, and Syntax.

Ruim: Table 2. Performance of the different detectors evaluated in this study, reporting
accuracy, macro F1, and recalls for each class, where CR, FR, RR and SR denote recall ...
Bom:  Table 2: Detector performance on 1,226 held-out candidates. Acc and MF1 are
percentages; CR, FR, RR and SR are class recalls. Unit: candidate.
```

### g.4 Build, citações e reprodutibilidade

- Compilar a partir de `article/`/`sqj/` com `latexmk main.tex` (`AGENTS.md`, `20-final-evidence-grounded-manuscript-revision-guide.md:300`); checar exit code, referências/citações não resolvidas, entradas de bibliografia ausentes, overfull boxes, tabelas quebradas, contagem de páginas e aparência do PDF. `underfull` isolado não é erro factual, mas layout visivelmente quebrado deve ser corrigido (`20-final-evidence-grounded-manuscript-revision-guide.md:300`).
- Só entradas **ativas, citadas e relevantes** no `.bib` emitido (`20-final-evidence-grounded-manuscript-revision-guide.md:318`).
- Sintaxe/displays devem concordar com o PDF compilado: sem legendas obsoletas, `\ref` errado, figura órfã, tabela não referenciada, label duplicado, citação quebrada (`18-parallel-manuscript-concision-review-guide.md:34`).
- Gates do projeto (`03-writing-contract.md:502`): `proseqa_audit` (alvo: faixa C ou melhor, score até 32, zero afirmação sem evidência), `proseqa_tex` em `main.tex`, `proseqa_gates` (latexmk, chktex, lacheck, biber, checkcites, latexindent); relatar score antes/depois e nunca reescrever para "passar no detector" (`:509`). Detectores de IA são informativos e nunca bloqueantes; reescrever para enganar detector é proibido e piora o texto (`03-writing-contract.md:599`).
- Status finais permitidos: `READY_FOR_AUTHOR_SIGNOFF`, `BLOCKED_AUTHOR_INPUT`, `BLOCKED_EVIDENCE_CONFLICT`, `BUILD_OR_LAYOUT_ISSUE` (`20-final-evidence-grounded-manuscript-revision-guide.md:359`).

### g.5 Limites de escopo (fase científica fechada)

O autor encerrou a fase experimental: **não** rodar inferência, treino, execução de benchmark, compilação de candidatos, Pyright, testes estatísticos, novas métricas, análises de sensibilidade ou checagens de oráculo; compilação LaTeX e inspeção editorial são permitidas e exigidas (`22-final-editorial-closure-and-page-reduction-guide.md:15`). Números verificados podem ser transcritos ou reformatados, **nunca recomputados** (`:16`). Nenhuma RQ, experimento, ablação, figura ou seção nova (`:19`). Única operação analítica autorizada no guia 26: reconciliação limitada da contagem disputada de transições usando previsões já armazenadas (`26-final-targeted-editorial-corrections.md:9`).

---

## h) Checklist final acionável

### h.1 Antes de escrever

- [ ] Brief preenchido: seção alvo, RQ, evidência disponível, números permitidos, placeholders permitidos, limite de tamanho (`03-writing-contract.md:497`).
- [ ] Mapa de evidência: cada frase forte aponta para tabela, figura, CSV, citação ou decisão de método. Sem mapa, não escrever (`03-writing-contract.md:499`).
- [ ] Ledger finding-evidence com status `supported/qualified/refuted/not yet evaluated` (`06-results-argumentation-guide.md:137`).

### h.2 Varreduras mecânicas (obrigatórias)

- [ ] Nenhum `U+2014` ou `U+2013` como pontuação (`03-writing-contract.md:514`).
- [ ] Nenhum `\texttt` (`03-writing-contract.md:515`).
- [ ] Nenhum caminho, nome de arquivo, script, fase interna ou flag de CLI (`03-writing-contract.md:516`).
- [ ] Legendas curtas, com unidade e denominador (`03-writing-contract.md:517`).
- [ ] Nenhum número sem fonte (`03-writing-contract.md:518`).
- [ ] Nenhuma citação no abstract ou na conclusão (`03-writing-contract.md:519`).
- [ ] Profundidade de heading ≤ 3 (`03-writing-contract.md:520`).
- [ ] Abstract entre 150 e 250 palavras (`03-writing-contract.md:521`).
- [ ] Compilação sem overfull e sem referência indefinida (`03-writing-contract.md:522`).
- [ ] Pontuação: ≤ 1 ponto e vírgula por parágrafo (zero no abstract), ≤ 1 dois-pontos por frase, zero exclamação (`03-writing-contract.md:284`).
- [ ] Zero `\cite`/`\citet`/`\citep` em Conclusion e Future Work (`15-conclusion-and-future-work-writing-guide.md:256`).
- [ ] Nenhum numerais/porcentagem/IC/estatística/citação no abstract (`17-abstract-and-keywords-writing-guide.md:143`).
- [ ] Exatamente seis keywords (`17-abstract-and-keywords-writing-guide.md:145`).

### h.3 Auditoria de conteúdo

- [ ] Toda frase empírica carrega número, estatística, citação, condição ou display; caso contrário virou hipótese explícita ou foi deletada (`03-writing-contract.md:26`).
- [ ] Nenhum claim causal sem o controle correspondente; ausente o controle, o claim está declarado como observacional (`03-writing-contract.md:448`, `17-abstract-and-keywords-writing-guide.md:54`).
- [ ] Nenhuma alegação de melhoria uniforme onde exceções a contradizem; evidência negativa e positiva retidas (`15-conclusion-and-future-work-writing-guide.md:341`).
- [ ] `Correct` sempre relativo aos testes disponíveis; nunca "proven correct" (`17-abstract-and-keywords-writing-guide.md:103`).
- [ ] Exact-set vs binary alert nunca intercambiados (`15-conclusion-and-future-work-writing-guide.md:138`).
- [ ] Unidades (tarefa, candidato, par detector-candidato, execução de revisão) preservadas e não tratadas como independentes (`18-parallel-manuscript-concision-review-guide.md:30`).
- [ ] Nenhum resultado repetido duas ou mais vezes em prosa sem função argumentativa distinta (`20-final-evidence-grounded-manuscript-revision-guide.md:296`).
- [ ] Nenhuma seção que apenas reafirme a tabela (`20-final-evidence-grounded-manuscript-revision-guide.md:296`).
- [ ] Nenhuma promessa de disponibilidade futura; descrever o que existe (`03-writing-contract.md:491`, `02-sqj-writing-guide.md:85`).
- [ ] Declarações verdadeiras e completas; se metadado falta, usar `BLOCKED_AUTHOR_INPUT` e nunca declaração negativa fictícia (`20-final-evidence-grounded-manuscript-revision-guide.md:302`, `24-final-scientific-writing-and-sqj-submission.md:153`).
- [ ] Nenhum claim de novidade estrutural: contribuição é evidência empírica pareada e category-aware (`18-parallel-manuscript-concision-review-guide.md:31`).
- [ ] Nenhum claim não medido de custo, latência, eficiência ou vantagem de implantação (`24-final-scientific-writing-and-sqj-submission.md:30`, `15-conclusion-and-future-work-writing-guide.md:262`).

### h.4 Auditoria de estrutura e consistência

- [ ] Estrutura de seções conforme `24-final-scientific-writing-and-sqj-submission.md:38`; sem Discussion separada; sem heading de 3º nível em Results.
- [ ] Conclusion com exatamente seis parágrafos + Future Work com três (`15-conclusion-and-future-work-writing-guide.md:336`).
- [ ] Threats com três parágrafos (Construct/Internal/External), ~250-350 palavras (`14-threats-to-validity-writing-guide.md:8`).
- [ ] Intro com os sete movimentos e as três RQs verbatim (`16-introduction-writing-guide.md:19`).
- [ ] Abstract com os cinco labels na ordem e sem numerais (`17-abstract-and-keywords-writing-guide.md:15`).
- [ ] Ler o manuscrito compilado inteiro, não só os diffs, e rastrear cada RQ de Introduction → Methodology/Setup → Results → Conclusion: o que é medido, em que população, com que evidência, e qual a conclusão limitada (`20-final-evidence-grounded-manuscript-revision-guide.md:294`).
- [ ] Aplicar a matriz de repetição e registrar o local autoritativo de cada tópico repetido (`18-parallel-manuscript-concision-review-guide.md:257`).
- [ ] Toda decisão de display registrada com `KEEP`/`COMPACT`/`MOVE TO REAL SUPPLEMENT`/`REMOVE` e razão (`18-parallel-manuscript-concision-review-guide.md:305`).

### h.5 Auditoria de submissão

- [ ] `sn-jnl`, pacote editável completo, Original Paper, single-blind (`02-sqj-writing-guide.md:71`).
- [ ] Abstract 150-250, keywords 4-6 (aqui seis aprovadas), sem citação em abstract/conclusion, headings ≤ 3 níveis, abreviações definidas (`02-sqj-writing-guide.md:78`).
- [ ] Author-year, lista alfabetizada, DOI, `.bbl` conferido (`02-sqj-writing-guide.md:86`).
- [ ] Statements and Declarations antes de References; Data Availability Statement real (`26-final-targeted-editorial-corrections.md:124`, `02-sqj-writing-guide.md:84`).
- [ ] PDF compilado ≤ 18 páginas incluindo referências e declarações, sem truque de fonte/margem (`26-final-targeted-editorial-corrections.md:125`).
- [ ] Link público do GitHub e release/commit estável verificados; nunca alegar acesso a artefato não publicado (`26-final-targeted-editorial-corrections.md:123`).
- [ ] `proseqa_audit`, `proseqa_tex` e `proseqa_gates` executados e registrados (`03-writing-contract.md:574`).
- [ ] Reconfirmar deadline 15/01/2027 e canal de submissão; não submeter sem autorização (`02-sqj-writing-guide.md:89`, `26-final-targeted-editorial-corrections.md:126`).

---

## As 15 regras mais importantes

1. **Nada é inventado.** Se falta evidência, escreva `[EVIDENCE NEEDED: ...]` e pare; nunca preencha com plausibilidade (`03-writing-contract.md:23`).
2. **Toda frase empírica carrega evidência** (número, estatística, citação, condição ou display); sem isso, vira hipótese explícita ou é deletada (`03-writing-contract.md:26`).
3. **Em dash zero** em qualquer parte do manuscrito; en dash só em faixa numérica (`03-writing-contract.md:93`).
4. **Nenhum caminho, arquivo, script, fase ou flag**, e **nenhum `\texttt`** (`03-writing-contract.md:118`, `03-writing-contract.md:161`).
5. **Observação, interpretação e implicação são camadas distintas:** sem controle pareado, o resultado é observacional (`03-writing-contract.md:28`, `03-writing-contract.md:448`).
6. **Todo número precisa de unidade, denominador e condição**; ponto percentual ≠ porcentagem relativa; contagem absoluta antes de proporção (`03-writing-contract.md:208`).
7. **`significant` só com teste, tamanho de efeito e incerteza**; e ausência de significância não é prova de ausência de efeito (`03-writing-contract.md:213`, `03-writing-contract.md:29`).
8. **Um parágrafo, um trabalho intelectual**, na ordem claim → evidência → interpretação → consequência (`03-writing-contract.md:300`).
9. **Nunca narrar tabela**; a prosa extrai a inferência, explica o contraste decisivo e nomeia a exceção relevante (`18-parallel-manuscript-concision-review-guide.md:14`).
10. **Abstract:** 150-250 palavras, cinco labels, sem numerais, sem citações, seis keywords (`17-abstract-and-keywords-writing-guide.md:15`, `17-abstract-and-keywords-writing-guide.md:17`).
11. **Introduction em sete movimentos**, terminando em três contribuições que relatam conhecimento obtido, não trabalho realizado (`16-introduction-writing-guide.md:19`, `16-introduction-writing-guide.md:246`).
12. **Conclusion em seis parágrafos** com cadeia observation→warrant→interpretation→implication, **sem citações**, sem resultado novo, sem "more research is needed" (`15-conclusion-and-future-work-writing-guide.md:60`, `03-writing-contract.md:481`).
13. **Threats = fonte + consequência + mitigação real + efeito residual**, em três parágrafos, ~250-350 palavras; sem desculpa genérica (`14-threats-to-validity-writing-guide.md:42`).
14. **Sem Discussion separada** e sem repetir o mesmo fato em quatro seções: local autoritativo único por tópico (`18-parallel-manuscript-concision-review-guide.md:18`, `18-parallel-manuscript-concision-review-guide.md:257`).
15. **SQJ:** `sn-jnl`, Original Paper, single-blind, author-year, headings ≤ 3 níveis, declarações verdadeiras, ≤ 18 páginas sem truque de layout (`02-sqj-writing-guide.md:71`, `26-final-targeted-editorial-corrections.md:125`).
