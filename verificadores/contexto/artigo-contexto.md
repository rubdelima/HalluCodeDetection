# Contexto do manuscrito SQJ (HalluCodeDetection)

**Fonte:** `sqj/`, commit `c42f0ad` ("sqj finish write", 2026-11-27 17:53). `article/` está depreciado e não foi usado. **Escopo:** leitura e contextualização; nada em `sqj/`, `article/`, `src/`, `configs`, `data` ou resultados foi alterado.

## 1. Venue, template e limites declarados

**Veículo:** Software Quality Journal (Springer), coleção especial *Artificial Intelligence and agentic-based automation for software testing*; Original Paper, single-blind. **Prazo:** 15/01/2027 (`main.tex:5`), a reconfirmar no portal, pois a chamada consultada em 25/11/2026 não exibia data (`OPEN_QUESTIONS.md`, item 10).

**Template:** classe oficial `sn-jnl`, `\documentclass[pdflatex,iicol,sn-apa]{sn-jnl}`; `iicol` é a opção documentada de duas colunas e `sn-apa` impõe autor-ano (APA, com `\citep` e `\citet`). Margens, fontes e corpo (10 bp) intactos; o `.cls` local confere com a cópia oficial.

**Limites:** abstract de 150 a 250 palavras, sem citações nem abreviações indefinidas; 4 a 6 keywords; títulos decimais com até três níveis; conclusão sem citações; travessão proibido como pontuação; todo número deve vir de artefato validado. **Medido:** abstract de 230 palavras, 6 keywords, 8 tabelas, 2 figuras, 37 entradas bibliográficas citadas, alvo de 18 páginas. O `COMPLIANCE_REPORT.md` (25/11) descreve build anterior (25 páginas, 12 tabelas, 4 figuras, 199 palavras), que não vale aqui; não recontei as páginas de `main.pdf`. **Repositório:** `https://github.com/rubdelima/HalluCodeDetection`.

## 2. Título, autores e abstract (verbatim)

**Título curto:** `Can Small Language Models Reliably Detect Failures in Generated Code?`

**Título completo:** `Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback`

**Autores:** Rubens Nascimento de Lima (correspondente, ORCID `0009-0001-9864-9582`, `rnl2@cin.ufpe.br`, afiliações 1 e 2); Willams Costa (1); Cristiano Araújo (1, 2); Verônica Teichrieb (1, 2). Afiliação 1: Voxar Labs, Recife, Brazil. Afiliação 2: CIn, Federal University of Pernambuco, Recife, Brazil.

**Abstract (verbatim):**

> **Background:** Automated validation of generated code must decide whether to accept, investigate, or revise a candidate before the reference tests run. A single accuracy score hides whether a detector intercepts failures, names their category, or raises unsupported alerts. **Objective:** We characterize these dimensions for small language models (SLMs), test whether matched specialization changes them, and evaluate static diagnostics and tool-assisted revision. **Methods:** We study 1,243 execution-verified Python candidates from 113 held-out EvalPlus tasks, judged by 14 general-purpose SLMs, two hosted comparators, and four specialized Gemma 4 E4B checkpoints; we add task-clustered intervals, paired feedback, and a separate revision cohort. **Results:** An always-Correct rule matches 900 of 1,243 reference sets (72.4\%). General detectors trade failure recall against false alarms, and Runtime is rarely named even when a failure is alerted. The accuracy-oriented checkpoint improves exact agreement (575 to 971), alert precision (36.5\% to 65.6\%), and informedness (0.312 to 0.579), reduces false alarms from 556 to 130, but raises missed failures from 24 to 95. Static feedback leaves exact agreement near zero change (-1.07 points) and raises alert recall by 5.15 points. Revision is net positive within its cohorts but has no iteration-only control. **Conclusions:** Reliability requires reporting interception, diagnosis, and false alarms together. Specialization moves the operating point with real gains, while higher observed alert recall did not establish a gain in exact agreement; revision complements rather than replaces detector evaluation.

**Keywords:** Small Language Models; Automated Software Testing; Code Failure Detection; Code Validation; Static Analysis; AI-Generated Code.

## 3. Estrutura seção a seção e tese

`main.tex` traz só front matter e `\input` (`00`–`06`, `08`, `09`, `10`). `07_discussion.tex` está desativado (esqueleto com TODOs), porque RQ1–RQ3 já trazem respostas limitadas e o guia 14 pede manuscrito compacto: **não há Discussion no PDF**; a interpretação fica em `Results and Discussion` (`sec:results`).

| Arquivo | Seção | Tese |
|---|---|---|
| `00_introduction.tex` | 1 Introduction | Acurácia única esconde concordância, interceptação e alarmes; apresenta RQ1–RQ3, o desenho (1.243 candidatos de 113 tarefas), a regra always-Correct (900/1.243, 72,4%) e três contribuições. |
| `01_background_related_work.tex` | 2 Background | Execução como referência finita; detectores especializados e supervisão por rationale; ferramentas estáticas. Tese: instrumentos distintos, a manter separados. |
| `02_methodology.tex` | 3 Methodology | Desenho, taxonomia de desfechos, métricas e bootstrap agrupado por tarefa; detector sem rótulos, testes ou rationales. |
| `03_experimental_setup.tex` | 4 Experimental Setup | 20 condições, geração e detecção, treinamento QLoRA/Optuna, ferramentas e revisão. |
| `04_results_rq1.tex` | 5.1 RQ1 | Exatidão recompensa o silêncio; detectores em pontos de operação distintos; Runtime raramente nomeado. |
| `05_results_rq2.tex` | 5.2 RQ2 | Ganho real em exatidão, precisão de alerta e informedness, com custo em recall. |
| `06_results_rq3.tex` | 5.3 RQ3 | Ferramentas esparsas; feedback aumenta alertas sem ganho de exatidão; revisão positiva sem controle de iteração. |
| `08_threats_to_validity.tex` | 6 Threats | Construct, internal, conclusion e external validity. |
| `09_conclusion.tex` | 7 Conclusion | Sem citações; consenso não substitui execução; especialização melhora alguns endpoints e piora outros. |
| `10_statements_declarations.tex` | Statements | Funding, interesses, contribuições, disponibilidade, ética e uso de IA. |

## 4. Perguntas de pesquisa e contrato de medição

**RQ1:** *How reliably can small language models detect different types of failures in AI-generated code?*
**RQ2:** *To what extent does specialized fine-tuning improve the reliability of code-failure detection?*
**RQ3:** *How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?*

**Unidades.** RQ1 e RQ2: o candidato (1.243 programas de 113 tarefas; três julgamentos por candidato, agregados por maioria por rótulo, mantido o rótulo em ao menos 2 de 3). RQ3 tem três unidades, reportadas separadamente: ferramentas e combinações por candidato; feedback por par detector-candidato (24.860 tentados, 24.835 válidos); revisão por execução modelo-tarefa (5.962 single-agent, 5.957 dual-agent).

**Denominadores.** 900 reference-Correct e 343 reference-failing; 79 positivos de Runtime, 272 de Functional, 17 de Syntax. Recall de alerta usa 343, falsos alarmes usam 900, falhas perdidas usam 343.

**Métricas.** Exact-set accuracy; TP/FP/TN/FN por rótulo com precisão, recall, F1 e taxa de falso positivo; macro-F1 não ponderada dos quatro rótulos (Correct como positivo); alert recall (qualquer rótulo de erro); alert precision; informedness J = recall de alerta menos taxa de falso alarme. Incerteza: bootstrap percentílico de 95% com 10.000 reamostragens, tarefas reamostradas com todos os candidatos; contrastes pareados usam as mesmas tarefas. Análises exploratórias, sem ajuste por multiplicidade.

## 5. Dados, modelos, configurações, splits, ferramentas e protocolo

**Benchmark.** EvalPlus (HumanEval+/MBPP+); 6.193 candidatos de 11 geradores locais em 563 tarefas. O oráculo recupera, compila e executa os testes com limite de 30 s por processo.

**Splits.** Determinístico e agrupado por tarefa: 366 tarefas/12.078 registros (treino), 84/2.772 (validação), 113/3.729 (teste); total 563/18.579. O teste tem 1.243 candidatos (11 por tarefa); os artefatos registram 1.116 programas únicos após deduplicação, número que o artigo não reporta.

**Temperatura.** Coleta a 1.0; professor, detector, feedback e revisão a 0.0. O corpus T=0.0 existe em `data/` e alimentou a taxonomia v2, mas os números do artigo vêm do corpus congelado de 1.0.

**Detector.** Recebe especificação e resposta bruta armazenada; não recebe rótulos, saídas esperadas, resultados de teste nem rationales. JSON inválido vira conjunto vazio e permanece no denominador.

**20 condições.** 14 gerais (11 geradores mais 3 bases Gemma, até 35B), 4 especializados sobre Gemma 4 E4B, 2 hospedados (DeepSeek V4.1 Flash 552B; MiMo V2.6 Flash 309B). "SLM" é designação operacional do conjunto local.

**Treinamento.** QLoRA (LoRA sobre pesos 4-bit NormalFloat) com Optuna TPE. Espaço: rank/alpha {8,16,32}; dropout {0.05,0.1}; lr {5e-5,1e-4}; bias {none,all,lora_only}; épocas {3,4}. De 54 trials, 41 concluídos, 9 podados, 1 falhou, 3 marcados running. Entropia cruzada causal com ponderação opcional de tokens de classe; algumas configurações excluíram Syntax do treino e subsampleram classes em 1:1:1 e 3:3:1, só no treino.

**Ferramentas e revisão.** Compilação seguida de Pyright (só se compila), com cinco famílias fixas de diagnóstico. Revisão: geração nova, compilação, Pyright, achados ao modelo, até cinco rodadas; single-agent (o modelo revisa) e dual-agent (Developer gera/revê, Analyzer decide). Testes só no candidato final.

## 6. Inventário de tabelas e figuras

**Tabelas (8):** `tab:models` "Model roster, roles, and sources" (§4.1); `tab:split` "Task-level split" (§4.2); `tab:training` "Specialized detector training: search space" (§4.3); `tab:rq1-reliability` "Reliability and detection performance of general-purpose models" (§5.1); `tab:rq2-conditions` "Performance and alert risk of specialized detectors on 1,243 held-out candidates" e `tab:rq2-transitions` "Paired transitions against the base model" (§5.2); `tab:rq3-tools` "Static tools and offline combinations" e `tab:rq3-revision` "Iterative revision by protocol" (§5.3).

**Figuras (2):** `fig:rq1-tradeoff` (`figures/rq1-alert-tradeoff.pdf`), "Alert recall against false-alarm rate for the 16 general conditions" (§5.1); `fig:rq3-feedback` (`figures/rq3-feedback-transitions.pdf`), "Paired feedback transitions over 24,835 valid pairs" (§5.3). `rq1-consensus.pdf` e `rq2-precision-recall.pdf` são gerados mas **não referenciados**. A tabela completa de incerteza do RQ1 é o *Supplementary File S1* (`supplementary/S1-rq1-metrics-ci.csv`).

## 7. Números principais e onde aparecem

- **RQ1 (§5.1, Tabela 3):** always-Correct 900/1.243 (72,4%), macro-F1 0,21. Extremos: Muse Glimmer 30B 79,7% exato, 0,55 macro-F1, 58,9% alert recall, 74,8% precisão; Gemma 3 4B 33,0% exato; base E4B 46,3% exato e 93,0% alert recall com 36,5% de precisão; melhor Runtime recall 32,9% (26/79). Muse Glimmer +7,32 pontos sobre a regra (IC 3,54 a 11,18); Gemma 4 31B +0,40 (−3,62 a 4,26). O base alerta em 875 candidatos: 319/343 capturados e 556 falsos alarmes. Nos 54 candidatos cuja única falha é Runtime: 147 de 756 julgamentos nomeiam Runtime, 435 devolvem Functional sem Runtime, 152 apenas Correct, 20 Syntax, 2 agregados vazios. Unanimidade: 100 conjuntos idênticos dos 14 (91 certos, 9 errados); 97 todos-alerta (83 failing, 14 falsos) e 69 todos-silêncio (65 corretos, 4 perdidos); 9 dos 24.860 agregados vazios. Auto-detecção: 218 de 343 falhas próprias (63,56%), 5,19 pontos abaixo dos pares (−9,34 a −1,07). Concordância entre julgamentos 85,1%–99,8% (pior: GLM 4.7 Flash).
- **RQ2 (§5.2, Tabelas 4 e 5):** accuracy-oriented 78,1% exato (971, +31,9 pontos, 24,9 a 39,1), precisão 65,6%, J 0,579 (+0,266; 0,147 a 0,380), falsos alarmes 130 (de 556), falhas perdidas 95 (de 24); recall cai de 319 para 248 de 343 (−20,7; −29,8 a −12,5). Weighted Macro-F1: 73,6% (915), 56,2%, J 0,569. Balanced Macro-F1 64,1%; balanced accuracy 68,1%. Transições: 469 correções e 73 regressões, 433 falsos alarmes removidos, 76 alertas perdidos, correções em 93 das 113 tarefas e nos 11 geradores. Alarmes do base: 445 Functional-only, 59 Runtime-only, 33 Syntax-only, 19 multi; no especializado 118/5/7/0. Custo: regra 343, base 580, Muse 209, accuracy-oriented 225, weighted 282; com 2 unidades vence accuracy-oriented (320), com 5 o weighted (542), com 10 o base (796). Trials: 15 acc 0,6665; 28 MF1 0,5239; 17 MF1 0,4381; 1 acc 0,6970.
- **RQ3 ferramentas (§5.3, Tabela 6):** compilação 17/17 no sinal arquivado, sem falso positivo; Pyright 7/79 Runtime (recall 8,9%, precisão 25,9%), nenhum dos 17 timeouts. Média sobre 20 detectores: detector só TP 243,85/FP 308,15/FN 98,85, P 0,483, R 0,712; ferramentas só 26,00/14,00/316,70, P 0,650, R 0,076; união 247,30/314,45/95,40, P 0,479, R 0,722; interseção 22,55/7,70/320,15, P 0,756, R 0,066.
- **RQ3 feedback (§5.3, Figura 2):** 24.835 pares; 1.631 correções, 1.896 regressões, −1,07 (−4,58 a 1,56); alert recall +5,15 (1,23 a 9,85); FPR +4,49 (0,08 a 10,33; semente independente dá limite −0,16); 565 ganham alerta, 212 perdem; 1.639 falsos alarmes aparecem, 831 são removidos. Famílias: 23 candidatos e 460 células (140 com suporte de Runtime); nome/vinculação 260 células (100 regressões, 18 correções, 200 com `List` indefinido por falta de contexto); chamada/argumento 100; tipo 40 (16/1); atributo/índice 40 (26 correções, 1 regressão); opcional 20 (3 regressões).
- **RQ3 revisão (§5.3, Tabela 7):** single 5.962 execuções (472 failing→correct, 255 correct→failing, +3,64; 2,55 a 4,81); dual 5.957 (533, 145, +6,51; 5,24 a 7,94); rodadas médias 1,854 e 1,534; 985 e 405 no teto de cinco rodadas; 542 de 563 tarefas avaliáveis (21 MBPP fora do cache, cinco execuções dual sem código final).

## 8. Limitações, ameaças e ressalvas estatísticas

**Construct.** Rótulos são manifestações sob suíte finita, não correção semântica; defeito não exposto sobrevive como Correct. Syntax combina gramática e violação de contrato de entrega; Runtime combina exceções e timeouts; Runtime e Functional podem co-ocorrer. O detector leu a resposta armazenada e o oráculo pontuou o candidato recuperado, então parte da fronteira de Syntax reflete essa etapa. Informedness foi medida em um limiar, e não há repetibilidade entre execuções.

**Internal.** Condições diferem em quantização, backend e histórico de prompt; roster proposital. A especialização é uma família base com quatro checkpoints, empacotando rationales, ponderação, balanceamento e seleção, sem braço label-only ou rationale-only. O feedback muda um bloco inteiro de prompt. A análise por família usa avisos armazenados do Pyright, com ao menos 200 células sem imports do harness. A agregação sem feedback difere da com feedback; a sensibilidade de resposta única preserva a direção. Revisão não tem controle de iteração isolada e usou versões de extração diferentes nos desfechos inicial e final.

**Conclusion e external.** Análises exploratórias, roster fixo, intervalos não pré-registrados; diferenças de poucos candidatos não são superioridade. As curvas de custo usam razões hipotéticas; tempo de revisão, latência e tokens não foram medidos. A evidência cobre Python de nível de função em HumanEval+/MBPP+; comparadores hospedados são referência, não efeito causal de tamanho; split disjunto por tarefa não elimina exposição no pré-treinamento.

**Ressalvas adicionais.** Sem correção de multiplicidade; razões indefinidas são rastreadas e não zeradas; nove agregados vazios e 18 registros com erro de inferência afetam unânimidade e auto-detecção; a métrica principal usa 1.243 linhas expandidas, sem `acc_all`/`acc_valid`/`acc_dedup` lado a lado nem sensibilidade aos 1.116 programas únicos.

## 9. O que estava sendo feito e o que está pendente

**Linha do tempo.** `91adebb` (22/11, "sqj fit") montou o manuscrito na classe oficial; `3f24828` (24/11) trouxe dados T=0.0, taxonomia v2, Phase 4 regenerada (74.580 linhas), Phase 5 no corpus 0.0 e Phase 6/7; `c42f0ad` (27/11, "sqj finish write") é o estado atual.

**Decisões do `SYNC_2026-11-24.md`.** (a) Corpus por RQ: resolvido por temperatura e etapa. (b) Taxonomia v2 de sete classes (CORRECT 4.560; FUNCTIONAL_MISMATCH 1.162; RUNTIME_EXCEPTION 329; TIMEOUT 74; SYNTAX_FAILURE 66; FORMAT_FAILURE 2; INFRA_FAILURE 0; coocorrência em 108 linhas) **não é mencionada no manuscrito**, nem seu mapa para os quatro rótulos. (c) Phase 6: ambos os protocolos mantidos; coorte combinada hospedada excluída por endpoint antigo. (d) Denominador 1.243, sem `acc_dedup`. (e) Timeouts: a reconciliação 67/22 versus 74/23 não aparece; Runtime apenas "inclui timeouts".

**Revisão final de 25/11.** Resolveu X1–X8: detector recebe resposta bruta e oráculo avalia o candidato recuperado; temperatura por etapa; MiMo V2.6 Flash 309B; linha 17/17 escopada ao sinal arquivado da Phase 5; McNemar/Holm substituído por bootstrap agrupado por tarefa; coorte hospedada de revisão removida. O `AUDITORIA_METODOLOGICA.md` registra os defeitos M01–M21 e os gates G0–G9; os itens P0 (formato como Syntax, compilador como baseline tautológico, superioridade sobre Pyright por recall, temperatura, iteração sem controle, fine-tuning sem ablação, pseudorreplicação) ficaram como limitações declaradas, não como novas execuções.

**Status.** O relatório final marcava `BLOCKED_AUTHOR_INPUT` por falta de autoria, declarações e disponibilidade de dados; no fonte atual isso está em grande parte fechado (quatro autores com afiliações, ORCID e e-mail; `10_statements_declarations.tex` preenchido e incluído por `\input`). **Nenhuma submissão foi realizada.** Abertos ou não verificáveis: repositório GitHub público (sem DOI); prazo a reconfirmar; ética/consentimento auto-declarados; `OPEN_QUESTIONS.md` com 10 itens ainda abertos, vários já respondidos; `COMPLIANCE_REPORT.md` desatualizado; duas figuras sem referência; taxonomia v2 e denominador deduplicado sem documentação.

## 10. Mapa de arquivos

**Manuscrito:** `sqj/main.tex`, `sections/00`–`10` (`07` desativado), `refs.bib`, `sn-jnl.cls`, `bst/` (`sn-apacite.bst` em uso), `latexmkrc`, `main.pdf`, `figures/` (quatro PDFs, `generate_column_figures.py`, `column-figure-sources.json`, `README.md`), `supplementary/S1-rq1-metrics-ci.csv`.

**Estado e conformidade:** `SYNC_2026-11-24.md`, `AUDITORIA_METODOLOGICA.md`, `OPEN_QUESTIONS.md`, `EXPERIMENTAL_SETUP_OPEN_ITEMS.md`, `COMPLIANCE_REPORT.md`, `TEMPLATE_AND_SUBMISSION.md`, `current-manuscript-diagnostic(1).md` (auditoria do PDF JSERD antigo, ~346 palavras de abstract, sete RQs), `23-supervisor-feedback-evidence-and-final-revision.md` e os demais relatórios de QA (`METHODOLOGY_QA.md`, `RELATED_WORK_QA.md`, `PROTOCOL_REEXECUCAO.md`, `Review Assessment.md`, `structural-report(1).md`).

**Revisão e evidência:** `final_revision_reports/` (`00-LEAD-FINAL-REVISION.md`, `01-CLAIM-EVIDENCE-TRACE.csv`, `02-CROSS-SECTION-REDUNDANCY-AUDIT.md`, `03-CONSISTENCY-GATES.md`, `04-AUTHOR-DECISIONS-AND-DECLARATIONS.md`, notas `W*`); `pre_submission_exploration_v2/` (`03-unresolved-author-questions.md`, `04-cross-section-factual-conflicts.md`, `A-pipeline-syntax.md`, `B-temperature-provenance.md`, `C-model-identity.md`, `D-statistical-evidence.md`, `E-sqj-compliance.md`); `revisao/A5`–`A11` (`A10_timeouts.md`, `A11_taxonomia_v2.md`, `a4_04_phase4_metrics.json` com `acc_all`/`acc_valid`/`acc_dedup`).

**Pacotes e código:** `submission_source.zip`, `submission-draft.zip`, `sqj-submission-writer.zip` (rascunhos, nenhum enviado). Fora de `sqj/`: `data/results/evalplus/`, `artifacts/`, `src/evaluations/`, `src/phase6/`, `src/phase7/`, `scripts/run_statistical_analysis.py`.
