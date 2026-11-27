# 03 - Contrato de escrita do manuscrito SQJ

**Versão:** 1.0, 23 de novembro de 2026
**Escopo:** como escrever cada parte do artigo, com que voz, com que evidência e com que
restrições. Este documento operacionaliza o `01-research-strategy.md`, o
`02-sqj-writing-guide.md` e as skills de escrita instaladas.
**Regra de uso:** este arquivo é o brief que acompanha toda tarefa de escrita ou de
delegação a agente. Se houver conflito, vale a instrução direta do autor, depois o guia 02,
depois o guia 01, depois este contrato, depois as skills.

---

## 0. Hierarquia e princípios

1. **Instrução direta do autor** (inclui as quatro regras da seção 1).
2. **Guia 02** (exigências do periódico, estrutura, conformidade).
3. **Guia 01** (escopo científico e três RQs) e **guia 04** (taxonomia de quatro rótulos com subtipos, limites causais).
4. **Skills de escrita** (estilo, prosa, anti-slop).
5. **Este contrato** (síntese operacional das anteriores).

Princípios que não se negociam:

- **Nada é inventado.** Número, citação, execução, configuração, resultado, declaração.
  Se falta, escreva `[EVIDENCE NEEDED: item específico]` e avise. Nunca preencha com
  plausibilidade.
- **Toda frase empírica carrega evidência**: número, estatística, citação, condição
  experimental, ou figura/tabela. Sem isso, a frase vira hipótese explícita ou é deletada.
- **Observação, interpretação e implicação são camadas distintas.** Não transforme
  correlação em causa, benchmark em implantação, nem ausência de significância em prova de
  ausência de efeito.
- **Resultado negativo, nulo ou misto é resultado.** Não esconda para melhorar a narrativa.
- **O leitor é da área, não do repositório.** Nada de nomes de arquivo, script, fase,
  flag de CLI ou caminho interno.

---

## 1. As quatro regras do autor

### 1.1 Título curto, legenda essencial

- O **título** da tabela ou figura (a primeira frase do `\caption`) tem no máximo cerca de
  10 palavras e nomeia o constructo medido, não o argumento.
- A **legenda** tem no máximo duas ou três frases e cerca de 40 palavras. Ela informa:
  o que está sendo mostrado, a população e o `n`, a unidade, a codificação visual
  relevante e, no máximo, uma observação que o leitor deve notar.
- O que for método, definição longa ou interpretação vai para o texto, não para a legenda.
- Não repita a legenda no corpo. O texto diz o que notar; a legenda diz o que é.
- Sem título dentro da imagem. Sem legenda embutida no gráfico.

Ruim:

```text
Figure 3. This figure presents a comprehensive overview of the distribution of the
different categories of failures observed across all the evaluated language models,
highlighting the substantial prevalence of functional errors in comparison with the
other categories, which is discussed in detail in Section 5.1.
```

Bom:

```text
Fig. 3: Failure outcomes per model on the 563 evaluated tasks. Bars partition tasks
into Correct, Functional only, Functional and Runtime, Runtime only, and Syntax.
```

Ruim:

```text
Table 2. Performance of the different detectors evaluated in this study, reporting
accuracy, macro F1, and recalls for each class, where CR, FR, RR and SR denote recall
for Correct, Functional Error, Runtime Error and Syntax Error, respectively.
```

Bom:

```text
Table 2: Detector performance on 1,226 held-out candidates. Acc and MF1 are
percentages; CR, FR, RR and SR are class recalls. Unit: candidate.
```

Regras de conteúdo da legenda:

- Diga a unidade (tarefa, candidato, caso de teste) e o denominador de cada porcentagem.
- Defina abreviações usadas na tabela ou figura (TP, FP, FPR, MF1).
- Diferencie `0` medido, `NA` (não aplicável) e `ND` (não detectável).
- Marque incerteza só se ela foi calculada; escreva "95% CI" apenas quando houver IC.
- Cor nunca é a única codificação; a figura precisa funcionar em cinza.
- A legenda não afirma significância, causalidade ou superioridade que a análise não
  estabeleceu.

### 1.2 Sem travessão

- **Proibido o em dash (`U+2014`)** em qualquer texto do manuscrito: prosa, títulos,
  legendas, tabelas, notas e destaques.
- **En dash (`U+2013`)** só em faixa numérica (por exemplo, de 10 a 20) ou intervalo de páginas.
  Nunca como pontuação de frase.
- Substitua por vírgula, dois-pontos, parênteses, ponto final ou reescreva a frase.
- O hífen em compostos técnicos é permitido: `task-level`, `tool-assisted`, `held-out`.
- Antes de entregar, varra o arquivo por `U+2014` e `U+2013`.

Exemplos:

```text
Ruim: The detector flags syntax errors [em dash] a deterministic signal [em dash] but misses runtime failures.
Bom:  The detector flags syntax errors, a deterministic signal, but misses runtime failures.
Bom:  The detector flags syntax errors. It misses runtime failures.
```

```text
Ruim: Accuracy rose [em dash] from 45.9% to 77.9% [em dash] after specialization.
Bom:  Accuracy rose from 45.9% to 77.9% after specialization.
```

### 1.3 Sem caminhos do repositório

O artigo não é documentação do projeto. Não aparecem no manuscrito:

- caminhos (`/mnt/ssd/...`, `data/results/...`, `src/...`);
- nomes de arquivo (`dataset_base.json`, `config_phase3_balanced.yaml`, `main.tex`);
- nomes de script (`run_statistical_analysis.py`, `check_article_references.py`);
- nomes de fase interna (`Phase 1`, `Phase 5`, `phase6`, `phase7`) e flags de CLI
  (`--phase6_limit`);
- chaves de configuração (`classification_loss_strategy`, `optuna_target`);
- nomes de checkpoint ou de diretório de modelo.

Exceções legíveis por qualquer leitor: URL pública, nome de benchmark, nome e versão de
software, número de seed, identificador de modelo, DOI. A declaração de disponibilidade
pode nomear o repositório público, porque ali o leitor precisa do endereço.

Tabela de tradução:

| Interno | No artigo |
|---|---|
| Phase 1, `build_dataset` | initial code-generation corpus |
| Phase 2, judge | teacher rationale generation |
| Phase 3, `train_model` | supervised specialization |
| Phase 4, `evaluate` | detector evaluation |
| Phase 5, `phase5` | static-analysis baseline |
| Phase 6 | iterative generation protocol |
| Phase 7 | tool-conditioned detection |
| `dataset_base.json` | the evaluated candidate corpus |
| `evaluation_results.jsonl` | detector judgments |
| `config_phase3_balanced.yaml` | the balanced specialization configuration |
| `trained/...` | the specialized detector (describe training, not the path) |

Ruim:

```text
We ran main.py --phase7 with the phase7 model list and read the JSONL results.
```

Bom:

```text
The tool-conditioned detector received the same candidate code and task description,
plus the compiler and type-checker diagnostics, and produced one judgment per candidate.
```

### 1.4 Sem `\texttt`

- **Nenhum `\texttt` no manuscrito**, em texto, tabela ou legenda.
- Para nomes de classe, use roman ou `\emph{}` quando precisar destacar: `\emph{runtime}`.
- Para um token literal inevitável (nome de campo, comando), descreva em prosa:
  "the field that stores the predicted classes" em vez de `\texttt{levels}`.
- Em tabela, nomes de coluna e de classe são texto normal; não precisam de monoespaçado.
- Código só aparece em apêndice ou material suplementar, se for indispensável, e mesmo
  ali a fonte não usa `\texttt` na prosa que o cerca.

Ruim:

```text
The detector returns \texttt{levels} and \texttt{explanation} for each class.
```

Bom:

```text
Each judgment returns the predicted classes and one short explanation per class.
```

---

## 2. Contrato de evidência

### 2.1 Classificação da frase

Antes de escrever, classifique o que você sabe:

| Estado | Como escrever |
|---|---|
| Estabelecido | fato direto, com fonte ou número: "Of 1,226 candidates, 326 contained at least one observed failure." |
| Derivado | cálculo justificado: "The difference of 5.7 percentage points follows from 447 and 408 correct candidates." |
| Tentativo | hipótese explícita: "One explanation is that ..."; "This is consistent with ..." |
| Desconhecido | marcador `[EVIDENCE NEEDED: ...]`, nunca palpite. |

### 2.2 Verbo compatível com a evidência

| Evidência | Verbo aceitável | Verbo proibido |
|---|---|---|
| Observação direta | was, occurred, differed, fell, remained | proves, guarantees |
| Comparação medida | exceeded, was higher than, under this protocol | is superior, outperforms in general |
| Interpretação plausível | is consistent with, suggests, one explanation is | caused, is due to |
| Mecanismo não testado | remains untested, cannot be separated here | is well understood |
| Nulo ou misto | did not establish a difference, no reliable gain | are equivalent |

### 2.3 Números

- Cada número precisa de unidade, denominador e condição. Porcentagem sem denominador
  é proibida.
- Diferencie ponto percentual de porcentagem relativa: "5.7 percentage points", não
  "5.7% higher".
- Arredonde uma vez, no texto final, e mantenha o mesmo valor em texto, tabela e figura.
- Não escreva "significant" sem teste estatístico, tamanho de efeito e incerteza.
- IC é intervalo, não prova de causa.
- Contagens absolutas antes de proporções: "7 of 79" antes de "8.9%".
- Em estudo pareado, distinga resolvido, introduzido, persistente e ausente.

### 2.4 Frases modelo

Resultado:

```text
Under [protocol], [condition A] and [condition B] were compared on [n] candidates from
[N] tasks. [Metric] was [value] for A and [value] for B, a difference of [delta]
(95% CI [low, high]). This supports [bounded inference]. However, [factor] prevents
[stronger claim].
```

Limitação:

```text
Because [design choice], [outcome] may [type of distortion]. We [verified mitigation].
[Residual uncertainty] limits claims about [scope].
```

Conclusão:

```text
On the [N] evaluated tasks, [specific pattern]. The result holds for [scope] and does
not extend to [boundary]. [Consequence for validation practice].
```

---

## 3. Postura: escrever para o leitor, não para o revisor

Regra zero: **não adicione** qualificador, ressalva ou nota de proveniência que a frase
não exige para ser verdadeira.

As seis vozes a evitar (com o conserto):

| Voz | Cue | Conserto |
|---|---|---|
| Auditoria | "locked", "frozen", "hashed", "verified", "gate", "PASS/FAIL", "we ran the check" | diga o fato do desenho uma vez, no Método; corte a governança |
| Defensiva | "does not imply", "we do not claim", "for completeness", "to be clear" | diga o que é e o que o resultado mostra, em forma positiva |
| Autocrítica | "unfortunately", "we acknowledge", "only", "modest", "failed to" | relate o fato; deixe o número qualificar |
| Comentário | "paves the way", "opens new avenues", "the real task", perguntas retóricas | troque pela afirmação factual |
| Desenvolvedor | caminhos, arquivos, scripts, fases, flags | nomeie o objeto científico em termos do leitor |
| Compromisso | "will be released", "upon acceptance", "we intend to" | descreva o que existe hoje |

O que **permanece** (é load-bearing e não se corta):

- definição do desenho, split, controle, seed, versão, bootstrap agrupado;
- requisito de relato: unidade, `n`, exclusões, pré-especificação;
- valor ou decisão de relato (por que uma razão não é reportada);
- resultado nulo, negativo ou contraditório;
- comparação que a área espera ver, mesmo quando o método não vence.

Onde colocar cada coisa:

- Método: o que foi feito e como.
- Resultados: o que foi observado, com número e incerteza.
- Discussão: o que significa, explicações concorrentes, comparação com a literatura.
- Ameaças: o que pode distorcer qual inferência, com mitigação real e efeito residual.
- Conclusão: a resposta sustentada e o limite.

---

## 4. Prosa: frase, parágrafo, ritmo

### 4.1 Pontuação

- Em dash: **zero**.
- Ponto e vírgula: no máximo um por parágrafo, nenhum no abstract.
- Dois-pontos: no máximo um por frase.
- Ponto de exclamação: nenhum.
- Parênteses: para aparte curto, não para esconder a tese.
- Cada frase com uma ideia principal. Frase com mais de 30 palavras ou três subordinadas
  deve ser dividida.

### 4.2 Hedge

- Um qualificador por afirmação, com escopo: "under the evaluated protocol", "on the
  held-out candidates", "for the 113 test tasks".
- Não empilhe: "may potentially suggest that ... could in principle".
- Evite hedge vago: "somewhat", "relatively", "fairly", "to some extent". Quantifique.

### 4.3 Parágrafo

- Um trabalho intelectual por parágrafo. Se não tem trabalho, é deletado ou fundido.
- Progressão: afirmação (claim), evidência discriminante, interpretação, conexão,
  consequência. Não force as cinco etapas em todo parágrafo.
- A primeira frase carrega o ponto. A última fecha o ponto ou abre a consequência.
- Não abra parágrafos consecutivos com a mesma palavra ("We ... We ...").
- Conectivos leves (`but`, `so`, `because`, `here`); evite cadeias de `moreover`,
  `furthermore`, `additionally`. Teto aproximado: um conectivo pesado a cada 120 palavras.
- Sem frases em negrito no corpo. Ênfase vem da posição.
- Sem listas decorativas em Resultados. Item de lista carrega dado ou decisão.

### 4.4 Terminologia

- Um termo por constructo, do título à conclusão.
- Defina a sigla no primeiro uso (SLM, LLM) e não alterne com o nome completo.
- `Correct` significa "passou nos testes EvalPlus disponíveis", não correção semântica.
- Não chame os rótulos de "alucinações". Use "observable failure outcomes" e
  reserve "hallucination" para a discussão conceitual.
- Não troque `runtime error` por `execution error` no meio do texto.

---

## 5. Léxico

### 5.1 Palavras quase ausentes em prosa publicada (remover sempre)

`delve`, `tapestry`, `realm`, `holistic`, `in its own right`, `underscore`, `unlock`,
`paradigm`, `seamless`, `pivotal`, `not merely`, `shed light`, `harness`, `intricate`,
`it is worth noting`, `in this way` (como muleta), `crucially`, `critically`.

### 5.2 Palavras comuns que só saem se falharem no teste de informação

`robust`, `moreover`, `furthermore`, `notably`, `indeed`, `clear(ly)`, `highlight`,
`importantly`, `fundamentally`, `ultimately`, `Together, these ...`, `not only ... but`.

Teste: apague a palavra ou a frase. Se nenhum fato, número, condição ou relação se perde,
deixe apagado. **Nunca troque por sinônimo.** "This highlights" virou "This emphasizes"
continua vazio.

### 5.3 Frases de enchimento (apagar)

- "It is important to note that"
- "In this section, we will discuss"
- "The results demonstrate promising performance"
- "This paves the way for"
- "Further research is needed to unlock the full potential"
- "Taken together, these findings highlight"
- "In today's rapidly evolving landscape"
- "A comprehensive analysis reveals"

### 5.4 Adjetivos de venda (só com medida)

`novel`, `comprehensive`, `extensive`, `powerful`, `state-of-the-art`, `significant`,
`robust`, `generalizable`, `transformative`, `seamless`. Cada um exige número,
comparador ou citação de baseline. Caso contrário, corte.

---

## 6. Seção por seção

### Abstract (em `main.tex`)

- **Trabalho:** sinopse autocontida. Problema, lacuna, o que foi comparado, escala,
  achados principais, limite e implicação.
- **Forma:** um parágrafo, 150 a 250 palavras, sem citações, sem sigla indefinida.
- **Números:** só os verificados no corpus final. Placeholders entre colchetes enquanto
  os dados não chegarem.
- **Proibido:** teaser, "we introduce a novel framework", adjetivo de venda, promessa de
  resultado que não está no corpo.
- **Pronto quando:** cada frase numérica aparece igual no corpo; a última frase responde
  à pergunta motivadora.

### 00 Introduction

- **Trabalho:** por que o problema importa, o que a literatura estabelece, qual lacuna
  específica resta, o que este estudo mede.
- **Cinco parágrafos:** problema de qualidade; limites das ferramentas atuais; lacuna
  empírica (confiabilidade com falsos alarmes, não ranking de geração); o que foi medido;
  contribuições e RQs (sem quarta RQ escondida).
- **Proibido:** enciclopédia, "desde os anos 2000", pilha de benefícios, promessa de
  plataforma, novidade sem busca documentada.
- **Pronto quando:** o leitor enuncia a pergunta exata ao fim e cada afirmação
  motivadora tem citação ou número.

### 01 Background and Related Work

- **Trabalho:** sintetizar por tema, não listar paper por paper. Para cada linha:
  o que mediu, com que referência, o que resta diferente aqui.
- **Organização:** referenciais de execução e taxonomias; análise estática como evidência;
  julgamento por modelo; especialização e rationales; feedback e revisão iterativa.
- **Proibido:** "no prior work", "first", straw man, parágrafo por autor, citação solta.
- **Pronto quando:** termina nomeando uma comparação ou confusão específica que o estudo
  resolve, e cada obra citada foi verificada.

### 02 Methodology

- **Trabalho:** tornar o desenho auditável: unidades, corpus, taxonomia, métricas,
  estatística, uso de LLM na pesquisa.
- **Obrigatório:** tarefa como unidade de inferência, candidato como unidade de predição,
  caso de teste como unidade de execução; split por tarefa; os quatro rótulos com
  precedência e os dois subtipos; dentro de Syntax, a distinção entre erro de
  gramática e mismatch de entrega; dentro de Runtime, entre exceção e timeout;
  `Correct` como passagem nos testes; entrada do detector sem evidência de execução.
- **Proibido:** descrever ferramenta sem regra operacional, tratar rationale duplicado
  como candidato independente, tratar os subtipos como saídas do detector ou inventar escores de cinco classes.
- **Pronto quando:** um revisor consegue reconstruir a população e a máscara de
  avaliabilidade de cada métrica.

### 03 Experimental Setup

- **Trabalho:** reprodutibilidade. Versões, identificadores, quantização, prompts,
  extração, timeout, ferramentas, treino, protocolos.
- **Obrigatório:** versão exata de modelo e ferramenta, data de execução quando o
  provedor muda, temperatura e decodificação, regra de extração versionada, mapeamento
  Pyright documentado, completude por condição, controle sem ferramentas.
- **Proibido:** "we used the default settings", caminho de arquivo, flag de CLI, nome de
  fase, `\texttt`.
- **Pronto quando:** outro grupo consegue repetir o protocolo sem abrir o repositório.

### 04 Results, RQ1: Detection Reliability

- **Trabalho:** perfil de confiabilidade por classe, com falso positivo.
- **Ordem:** população e cobertura; desempenho por classe (P/R/F1/support); custo de falso
  alarme (FPR, alertas por 100); autodetecção como análise secundária.
- **Obrigatório:** contagens absolutas, denominador, IC agrupado por tarefa, comparação
  com o baseline trivial (`always correct`).
- **Proibido:** ranking por recall; "SLMs são confiáveis" a partir de acurácia média;
  comparar coberturas diferentes.
- **Pronto quando:** cada subseção termina com uma resposta curta e limitada à RQ1.

### 05 Results, RQ2: Specialized Detectors

- **Trabalho:** efeito da especialização, com trade-off por classe.
- **Ordem:** comparação pareada base versus especializado; mudanças por classe; efeito do
  objetivo de seleção e do balanceamento; o que o procedimento estabelece.
- **Obrigatório:** os mesmos candidatos, a mesma métrica, incerteza; registrar regressões.
- **Proibido:** "rationales improved X" sem braço label-only; "fine-tuning resolve".
- **Pronto quando:** o leitor sabe qual classe melhorou, qual piorou e qual parcela do
  ganho é comprada abandonando a classe difícil.

### 06 Results, RQ3: Static Analysis and Tool Feedback

- **Trabalho:** complementaridade e efeito do feedback, em três análises separadas.
- **A:** ferramenta isolada e combinações (união, interseção), com TP/FP incrementais.
- **B:** mesma entrada com e sem diagnóstico, julgamento pareado, regressões.
- **C:** geração iterativa, resultado final versus inicial, custo em ciclos, comparação
  com o controle sem ferramentas.
- **Proibido:** "SLMs superam o Pyright" em geral; "o feedback causou o ganho"; tratar
  alerta estático como oráculo.
- **Pronto quando:** cada afirmação causal tem o controle correspondente ou está
  declarada como observacional.

### 07 Discussion

- **Trabalho:** interpretar, comparar, admitir explicações concorrentes, derivar
  implicação condicionada.
- **Movimentos:** quando o julgamento do modelo agrega; custo do falso alarme; feedback e
  dependência excessiva; trade-off da especialização; implicação para automação de teste
  (potencial, não implantado).
- **Proibido:** repetir tabela, especular mecanismo como fato, vender sistema.
- **Pronto quando:** cada interpretação aponta para um resultado e cada limite aparece
  junto da afirmação que ele limita.

### 08 Threats to Validity

- **Trabalho:** quatro partes por ameaça: ameaça, mecanismo, mitigação executada, efeito
  residual.
- **Construct:** `Correct` limitado à suíte; entrega versus sintaxe; timeout versus
  runtime; alerta estático versus falha observada.
- **Internal:** cobertura incompleta, temperatura, extrator, rationale ruidoso, seleção de
  hiperparâmetro, confusão entre feedback e iteração.
- **Conclusion:** poucos positivos por classe, agrupamento, múltiplas comparações,
  desbalanceamento.
- **External:** funções Python isoladas, sem repositório, sem equipe, sem implantação.
- **Proibido:** desculpa genérica, mitigação inventada, lista ritual.

### 09 Conclusion

- **Trabalho:** responder às três RQs com o que a evidência sustenta, dizer o que mudou no
  conhecimento e onde o resultado para.
- **Movimentos:** resposta direta; 1 a 3 resultados decisivos integrados; contribuição;
  limite próximo da afirmação; consequência ou próxima pergunta testável.
- **Proibido:** citação (regra do periódico), repetir o abstract, novo resultado,
  "more research is needed", promessa.
- **Pronto quando:** cada frase da conclusão já aparece sustentada no corpo.

### 10 Statements and Declarations

- Data availability real (repositório ou restrição), competing interests, funding,
  authors' contributions, ethics/consent quando aplicável.
- LLM na pesquisa é documentado na Methodology; uso de ferramenta na escrita, se houver,
  entra aqui.
- Não prometa liberação futura. Descreva o que existe.

---

## 7. Fluxo de trabalho e gates

1. **Brief:** seção alvo, RQ, evidência disponível, números que podem ser usados,
   placeholders permitidos, limite de tamanho.
2. **Mapa de evidência:** cada frase forte aponta para tabela, figura, CSV, citação ou
   decisão de método. Sem mapa, não escreva.
3. **Rascunho:** prosa final, não esboço. Sem comentário de processo dentro do texto.
4. **Auditoria de prosa:** rodar `proseqa_audit` no arquivo. Alvo: faixa C ou melhor
   (score até 32) e zero afirmação sem evidência. Corrigir do componente mais pesado para
   o mais leve.
5. **Auditoria de estrutura:** `proseqa_tex` no `main.tex` (refs, labels, figuras, bib).
6. **Gates de submissão:** `proseqa_gates` (latexmk, chktex, lacheck, biber, checkcites,
   latexindent).
7. **Relato:** informar score antes e depois, o que foi reescrito e quais dados faltaram.
   Nunca reescrever para "passar no detector".

Verificações manuais obrigatórias antes de entregar:

```text
[ ] nenhum U+2014 ou U+2013 como pontuação
[ ] nenhum \texttt
[ ] nenhum caminho, nome de arquivo, script, fase ou flag
[ ] legendas curtas, com unidade e denominador
[ ] nenhum número sem fonte
[ ] nenhuma citação no abstract ou na conclusão
[ ] profundidade de heading <= 3
[ ] abstract entre 150 e 250 palavras
[ ] compilação sem overfull e sem referência indefinida
```

---

## 8. Brief para agentes (copiar em toda delegação)

```text
You are writing one section of an empirical software-engineering paper for the
Software Quality Journal. Read sqj/guia/03-writing-contract.md and follow it.

Section: [00 Introduction | 02 Methodology | 04 Results RQ1 | ...]
Question this section answers: [RQ text]
Evidence available: [tables, figures, counts, citations], numbers that may be used: [...]
Length: [n paragraphs or words].

Non-negotiable rules:
1. Every empirical sentence carries a number, a statistic, a citation, or an explicit
   condition; otherwise mark [EVIDENCE NEEDED: ...] and stop. Never invent.
2. No em dash or en dash as punctuation. Use commas, colons, parentheses, or periods.
3. Never use \texttt. Refer to software and classes in plain roman or \emph{}.
4. Never mention repository paths, file names, scripts, internal phases, or CLI flags.
   Translate them into reader terms (see the mapping in section 1.3).
5. Table and figure captions: short title (about 10 words) plus essential caption
   (at most 2 to 3 sentences) with population, n, unit, and one observation.
6. Keep one term per construct. Do not call the labels hallucinations.
7. No hype, no filler, no rhetorical questions, no recap closers. Hedge once, with scope.
8. Do not claim causality, superiority, or significance without the matching design,
   test, and uncertainty.

Output: final English prose only, no meta-commentary. When a claim lacks evidence,
return the sentence with [EVIDENCE NEEDED: ...] rather than a plausible guess.
Then run proseqa_audit on the file, report the score, and rewrite the heaviest
components before returning.
```

---

## 9. Checklist de manuscrito

- [ ] Título preservado; abstract de 150 a 250 palavras, sem citação, com números do
      corpus final.
- [ ] RQs, desenho, resultados, discussão e conclusão descrevem o mesmo estudo.
- [ ] Cinco desfechos definidos e usados de forma consistente; `Correct` delimitado.
- [ ] Nenhum resultado antigo reciclado; toda métrica rastreável a um artefato.
- [ ] Afirmações sobre Pyright limitadas a complementaridade e custo de falso alarme.
- [ ] Ganho de especialização atribuído ao procedimento, não aos rationales.
- [ ] Revisão iterativa com controle sem ferramentas ou declarada como observacional.
- [ ] Nenhum caminho, arquivo, script, fase ou `\texttt`.
- [ ] Nenhum travessão; legendas curtas; tabelas com unidade e denominador.
- [ ] Citações autor-ano verificadas, com DOI quando houver; nenhuma na conclusão.
- [ ] Declarações completas e verdadeiras.
- [ ] `proseqa_audit`, `proseqa_tex` e `proseqa_gates` executados e registrados.

---

## 10. Fontes revisadas

| Fonte | O que foi incorporado |
|---|---|
| `sqj/guia/01-research-strategy.md` | três RQs; taxonomia de quatro rótulos com subtipos (guia 04); limites causais, regra de não reciclar números |
| `sqj/guia/02-sqj-writing-guide.md` | estrutura, exigências do periódico, contrato por seção, conformidade, relatórios |
| `sqj/skills/evidence-led-academic-writing.md` | classificação de claims, 15 passos, contratos por seção, conclusão, legendas, estatística, LLM/SE, passes de revisão, bloco para agente |
| `sqj/skills/SKILL(2).md` e `UNIVERSAL_PROMPT.md` | versão curta do mesmo contrato, usada como base do brief |
| `latex-anti-slop` | contrato de evidência, blacklist, hedge com escopo, gates |
| `proseqa-anti-slop` | score determinístico, faixas, correção por componente, proibição de burlar detector |
| `scientific-prose-style` | orçamento de travessão, ponto e vírgula, hedge único, ritmo, aberturas, teste de informação |
| `scientific-argumentative-writing` | parágrafo argumentativo, funções de Results/Discussion/Conclusion, magnitude e incerteza |
| `academic-humanizer` | camadas de AI tells, over-claiming, hype de significância, preservação de hedge com evidência |
| `anti-defensive-writing` | regra zero, seis vozes, o que permanece, voz de desenvolvedor (caminhos), voz de compromisso |
| `academic-paper` | anti-patterns (citação fabricada, travessão, abertura de garganta), padrões de qualidade, declarações obrigatórias |

Observações de calibração:

- O `scientific-prose-style` mostra que palavras como `robust` e `moreover` são comuns em
  prosa publicada; o corte é por teste de informação, não por lista.
- O `proseqa` mede sinal, não autoria; a meta é substituir enfeite por evidência.
- Ferramentas de detecção de IA são informativas e nunca bloqueantes; reescrever para
  enganar detector é proibido e piora o texto.
