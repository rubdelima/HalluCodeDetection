# HalluCodeDetection — auditoria metodológica adversarial e plano de correção

**Data:** 13 November 2026. **Base primária:** PDF `_JSERD_2027__Rubens.pdf` (16 páginas). **Escopo:** adequação científica para o *Software Quality Journal*, edição especial *Artificial Intelligence and Agentic-Based Automation for Software Testing*. **Prazo interno:** 20/11/2026 a 20/12/2026.

> Este documento é um parecer crítico, não um atestado de erros nos dados. Problemas descritos como **CONFIRMADO NO MANUSCRITO** decorrem diretamente do protocolo relatado. **A VERIFICAR NOS LOGS** indica que a hipótese não foi testada porque predições, código-fonte, identificadores e arquivos brutos não foram fornecidos. **RECOMENDAÇÃO** é uma escolha de desenho, não uma regra mandatória do periódico.

## Parecer

**A versão atual não deveria ser submetida sem uma reavaliação do ground truth e do pipeline de extração.** O argumento mais forte não é que SLMs são superiores às ferramentas, mas que a confiança em um detector depende da definição do erro, da prevalência, do custo de falsos alarmes e da qualidade da evidência externa. O trabalho deve passar de sete perguntas dispersas a três perguntas centrais sobre validação, especialização e complementaridade, relegando geração e correção iterativa a análises de suporte (ou uma quarta RQ, apenas se houver controle novo convincente).

### Escala de prioridades

- **P0 / bloqueante:** se não resolvido, pode tornar a conclusão principal indefensável.
- **P1 / alto:** pode introduzir viés importante, impedir reprodução ou enfraquecer a comparação.
- **P2 / médio:** melhora validade, clareza ou generalização; pode ser limitado explicitamente se não houver prazo.

## Registro de defeitos e testes de falsificação

| ID | Prioridade | Evidência/diagnóstico | Consequência para as conclusões | Correção ou verificação exigida |
|---|---|---|---|---|
| M01 | P0 | **CONFIRMADO:** texto misturado ao código e descumprimento do formato são classificados como Syntax Error (p. 3–5 e p. 8). | Parte de Syntax mede formatação/extrator, não gramática de Python. | Recuperar respostas brutas, avaliar extrator robusto, classificar `FORMAT_FAILURE` separadamente e reportar transições de rótulos. |
| M02 | P0 | **CONFIRMADO:** `compile` gera o rótulo Syntax e aparece como baseline com 100% recall da mesma definição (p. 4/11). | 100% é quase tautológico; não constitui validação independente. | Passar o compilador para etapa obrigatória de triagem; qualquer análise de sua independência exige outro critério. |
| M03 | P0 | **CONFIRMADO:** superioridade sobre Pyright é discutida pelo recall de Runtime (7/79), sem precisão equivalente (p. 11). | Um detector que sinaliza quase tudo pode ter maior recall e utilidade inferior. | Matriz TP/FP/FN/TN por solução e classe; Precision, Recall, F1, FPR, avisos por 100 soluções e comparação sobre mesmos candidatos. |
| M04 | P0 | **CONFIRMADO:** a geração inicial usa temperatura 1,0, fases posteriores temperatura 0,0 (p. 5). **A VERIFICAR:** o código inicial do experimento iterativo foi reutilizado ou regenerado. | Se foi regenerado, a comparação do feedback não está pareada no mesmo código inicial. Mesmo se reutilizado, uma geração T=1 é sensível ao sorteio. | Inspecionar `initial_candidate_hash`, configuração e seeds; para iteração usar os mesmos candidatos iniciais; para geração executar análise de sensibilidade T=0/1 com repetições. |
| M05 | P0 | **CONFIRMADO:** RQ6 compara uma geração com ciclo de até cinco turnos com ferramentas (p. 7/12). | Não separa efeito de múltiplas tentativas do efeito do feedback. | Introduzir braço `iteration_no_tools` com mesmo código inicial, turnos, instrução e orçamento; avaliar correções e regressões. |
| M06 | P0 | **CONFIRMADO:** efeitos do fine-tuning são comparados apenas ao modelo-base (p. 10). | Ganho não demonstra utilidade das justificativas produzidas por outros modelos. | Comparar `base`, `label_only`, `label+rationale`, e majority baseline, com mesmo split e critério explícito de equiparação de treinamento. |
| M07 | P0 | **CONFIRMADO:** 6.193 soluções geram 18.579 justificativas; split tem 3.729 registros para 113 tarefas (p. 6). **A VERIFICAR:** como test predictions e inferência estatística desduplicam os registros. | Pseudorreplicação e sobrepeso artificial de soluções idênticas; IC indevidamente estreitos. | Inventariar `task_id`, `candidate_id`, `teacher_id`, `rationale_id`; unidade de inferência `task_id` com cluster; unidade de predição `candidate_id`. Desduplicar amostras de mesmo código ao medir detecção. |
| M08 | P1 | **CONFIRMADO:** a taxonomia mistura exceção, timeout e resultado incorreto em resultados de execução (p. 4). | Causas distintas são agregadas, e timeout de ambiente pode se tornar erro do modelo. | Registrar por teste `exception`, `timeout`, `wrong_output`, `pass`, `infra_error`; reportar timeout separadamente e somente agregá-lo a Runtime em análise secundária declarada. |
| M09 | P1 | **CONFIRMADO:** as justificativas do professor recebem informações dos testes, saídas esperadas e obtidas; sua qualidade não é verificada (p. 5–6). | Supervisionamento pode conter narrativas incorretas e sinais não disponíveis na inferência; o ganho pode decorrer de outros fatores. | Auditar amostra estratificada de racionales (factualidade + correspondência com classe), registrar informações privilegiadas apenas na criação dos targets de treino; não usar testes do split de avaliação. |
| M10 | P1 | **CONFIRMADO:** detectores devolvem JSON com justificativas genéricas e resposta malformada vira conjunto vazio (p. 5–6). | Confusão entre capacidade de detecção e obediência ao formato; previsão vazia não equivale a decisão negativa. | Separar `INVALID_DETECTOR_OUTPUT`; apresentar taxa de parse. Primário: JSON curto com rótulos; usar justificação apenas como alvo auxiliar/ablação de treinamento. |
| M11 | P1 | **CONFIRMADO:** baseline Pyright usa grupos de diagnósticos escolhidos manualmente (p. 7). | Configuração, stubs, severidade e regra de mapeamento mudam recall/FP; ausência de alertas nunca prova ausência de Runtime. | Versionar `pyrightconfig.json`, pythonVersion, typeCheckingMode, severidades, ambiente, stubs e diagnósticos por caso. Adicionar Ruff F821/F823 como controle de baixo custo, não como substituto do Pyright. |
| M12 | P1 | **CONFIRMADO:** Correct significa aprovação de testes existentes (p. 4); não há prova de comportamento para todos os inputs. | Medida real é *test-suite-based correctness*, não correção semântica absoluta. | Renomear, explicar limites, auditoria humana estratificada de casos surpreendentes e validação da suíte com soluções de referência. |
| M13 | P1 | **CONFIRMADO:** treinamento tem desbalanceamento (~72,4% Correct no corpus expandido) e usa objetivos de Accuracy (p. 6/10). | +32 pp sobre base pode ser menor que ganho contra classificador majoritário no teste; especialização pode colapsar para `Correct`. | Baseline always-correct calculado no mesmo split, per-class precision/recall/F1, macro-F1, PR-AUC apenas se houver scores, confusão e contagens. |
| M14 | P1 | **CONFIRMADO:** self-detection calculada apenas nos erros do próprio gerador (p. 10). | Comparação entre modelos mistura diferença de detector e diferença de dificuldade/composição dos próprios erros. | Avaliar detectores no mesmo pool de programas; manter self-detection como subconjunto descritivo, sem inferir superioridade direta entre modelos com conjuntos distintos. |
| M15 | P1 | **CONFIRMADO:** um pool multi-gerador fornece treinamento/teste divididos por task (p. 6). **A VERIFICAR:** representação desbalanceada de geradores e repetição de soluções. | O classificador pode aproveitar estilo de saída do gerador e prevalência de classes em vez de raciocinar sobre código. | Reportar desempenho estratificado por gerador/dataset; testar holdout de um gerador como stress test se viável; ablação `spec-only`/`code-only` em amostra. |
| M16 | P1 | **CONFIRMADO:** seção estatística só explicita bootstrap no fine-tuning e McNemar em revisão iterativa (p. 4). | Variação por família, múltiplos contrastes e poucos erros positivos produzem interpretações frágeis. | Pré-definir contraste principal, bootstrap agrupado por task_id, IC 95%, testes pareados compatíveis e correção de Holm para famílias de testes; reportar denominadores. |
| M17 | P1 | **A VERIFICAR:** inferências em temperatura 0 são tratadas como reprodutíveis e não há seeds/repetições explicitadas para todas as condições. | Temperatura 0 reduz variabilidade, mas não a elimina em todos os sistemas de inferência. | Registrar seeds, backend, lotes, quantização, checkpoints, prompts completos, data e versões, e executar repetições prioritárias. |
| M18 | P2 | **CONFIRMADO:** o texto alterna `Execution Error` e `Runtime Error` e nomeia as classes como alucinações (pp. 2–4). | Desfecho observável não identifica necessariamente causa cognitiva/alucinação; terminologia instável. | Adotar `observable failure modes` e dizer explicitamente que não se determina a causa de alucinação só pelos testes. Mapear para categorias causais de CodeHalu apenas como análise qualitativa facultativa. |
| M19 | P2 | **CONFIRMADO:** comparação SLMs vs LLMs e geração dominam seções RQ1/RQ7 (pp. 8/13). | Foco editorial disperso; sete RQs geram objetivos parcialmente redundantes. | Três RQs centrais de detecção, especialização e complementaridade; ciclo iterativo como RQ4 apenas se controle for executado. |
| M20 | P2 | **A VERIFICAR:** rótulos e testes foram calculados por runner próprio e não se documentam container, limites, reexecuções de timeout por caso. | Flakiness, versão de dependência e sanitização podem alterar referência. | Usar EvalPlus versionado, sandbox isolado, limite de memória/CPU/tempo fixos, rastreamento de erro de infraestrutura, reexecução de timeouts, smoke test com solução canônica. |
| M21 | P2 | **CONFIRMADO:** execução em funções Python isoladas dos benchmarks HumanEval+/MBPP+ (pp. 3/14). | Não demonstra validade em projetos reais, dependências ou bugs industriais. | Restringir título/claim ao escopo; se houver tempo, pequeno conjunto independente e claramente exploratório. Não fazer novo benchmark grande agora. |

## 1. A nova taxonomia deve ter eixos, não apenas uma lista única

**Eixo A — Protocol compliance:** `FORMAT_OK`, `NO_CODE`, `AMBIGUOUS_CODE`, `MISSING_ENTRYPOINT`, `TRUNCATED_OUTPUT` ou `UNEXTRACTABLE` (os rótulos podem ser agrupados como `FORMAT_FAILURE`). Esse eixo usa o **texto bruto**, extrator determinístico e metadados da entrada. Não deve gerar `Syntax Error` por si só.

**Eixo B — Program validity/outcome:** somente após uma extração bem-sucedida: `SYNTAX_FAILURE`, `RUNTIME_EXCEPTION`, `TIMEOUT`, `FUNCTIONAL_MISMATCH`, `PASSED_TESTS`. Exceção e output incorreto podem coexistir em **testes diferentes** da mesma solução; não são o mesmo evento. Timeout deve ser distinguido de exceção, mesmo que depois seja agregado à classe Runtime em análise de sensibilidade.

**Eixo C — Evaluability:** `EVALUATED`, `PARTIALLY_EVALUATED`, `INCONCLUSIVE_INFRA`. Uma exceção de infraestrutura (`container died`, import de pacote que deveria estar no ambiente, falha do runner) não pode virar automaticamente erro do código. Atribuição da falha de import a programa ou infraestrutura depende da lista de dependências autorizadas e de logs.

**Eixo D — Causal mechanism (qualitativo, facultativo):** `wrong API/name`, `missing logic`, `boundary condition`, `algorithmic misunderstanding`, `data type mismatch` etc., somente quando o caso permite inspeção. Não inferir mecanismos causais automaticamente a partir de status de teste. CodeHalu distingue categorias causais como mapping/naming/resource/logic, diferentes da taxonomia de desfechos deste estudo.

### Regras de precedência e de observabilidade

1. `FORMAT_FAILURE`: nenhum juízo de compilabilidade pode ser atribuído ao texto bruto sem definir uma extração. A taxa end-to-end de falha de interface é reportada separadamente.
2. `FORMAT_OK` + `compile` falha: `SYNTAX_FAILURE`; testes não são executados; `Runtime/Functional` ficam **não observáveis**, não negativos.
3. `compile` passa: executar a suíte caso a caso, capturando `PASS`, `WRONG_OUTPUT`, `EXCEPTION`, `TIMEOUT`, `INFRA_ERROR` sem interrupção por falha de um teste.
4. Se qualquer teste falha por infraestrutura, o agregado é `INCONCLUSIVE_INFRA` (pode preservar flags de falhas já observadas), nunca `PASSED_TESTS`.
5. `PASSED_TESTS` somente com todos os testes disponíveis executados com sucesso, resultado correto e zero erros de infraestrutura.
6. `RUNTIME_EXCEPTION` e `FUNCTIONAL_MISMATCH` podem coexistir no agregado se ocorreram em testes distintos. `TIMEOUT` pode coexistir com ambos em outros testes.
7. Reportar sempre `raw_output_hash`, `extracted_code_hash`, `parser_version`, `harness_version` e número de testes executados.

### Cortes analíticos para comparação justa

- **Corte principal de avaliação do detector:** código extraído e compilável, com suíte avaliável; classificar `RUNTIME_EXCEPTION`, `FUNCTIONAL_MISMATCH`, `TIMEOUT` (separado), `PASSED_TESTS`. A pergunta é se o SLM detecta desfechos, não se ele obedece a formato de mensagem.
- **Corte secundário de interface:** proporção de `FORMAT_FAILURE` por modelo, temperatura e extrator, com auditoria manual de casos.
- **Corte secundário de sintaxe:** desempenho de detectar `SYNTAX_FAILURE` entre outputs extraídos, mas não usar compiler-derives-compiler como evidência de inovação.
- **Corte end-to-end:** proporção de respostas que passam todas as etapas sobre **todas** as solicitações, incluindo formato e infraestrutura explícitos.

## 2. Extrator robusto, sem usar gabarito como oráculo

**Não fazer limpeza humana ad hoc nem selecionar a melhor interpretação após conhecer o resultado dos testes.** A extração precisa ser determinística, versionada e cega à aprovação EvalPlus.

1. Salvar resposta bruta integral, prompt, task_id, modelo, temperatura e limites de output.
2. Se uma resposta contém um único bloco `python`, extrair seu corpo. Se houver mais de um, usar regra pré-definida, ou marcar ambiguidade.
3. Para saída sem fence, tentar o sanitizador oficial de EvalPlus **com versão congelada**; consultar `entry_point` somente do metadata da tarefa publicado na especificação (não dos testes ocultos).
4. Exigir a função-alvo (quando apropriado) e validar árvore AST; para HumanEval distinguir função completa vs corpo a ser inserido na assinatura; para MBPP respeitar definição completa da função.
5. Salvar `candidate_count`, `extraction_method`, `ambiguity_reason`, `raw_text`, `code` e hashes. **Nunca** escolher extração alternativa com base em quem passa nos testes.
6. Fazer experimento de sensibilidade **strict vs EvalPlus sanitizer vs audited protocol**, reportando taxa de resgate de casos e transições entre `FORMAT_FAILURE`, `SYNTAX_FAILURE`, etc.
7. Auditar manualmente **todos os casos de falha/ambiguidade de extração** na amostra viável ou usar amostragem estratificada com regra e N reportados; dois revisores independentes para decisões ambíguas, com adjudicação. Não reclassificar o benchmark silenciosamente.

> Atenção: `ast.parse` não executa o programa, mas não substitui `compile` para todos os tipos de erro. A verificação sintática deve usar ambos de forma documentada. Qualquer execução de código não confiável deve ocorrer em sandbox, não no processo do agente de redação.

## 3. Temperatura: o que é realmente problemático?

Usar `temperature=1.0` para **geração** e `temperature=0.0` para **classificação** não é, por si só, metodologicamente errado: são duas tarefas diferentes. O problema é reivindicar resultados gerais com um único candidato amostrado e, principalmente, confundir efeitos se os candidatos iniciais mudaram entre condições de revisão.

**Verificações obrigatórias:**

- Localizar `generation_run_id`, `candidate_id`, `seed`, `temperature`, `top_p`, `backend`, `model_revision`, `quantization`, `max_tokens`, `stop_tokens` para cada saída.
- Calcular `hash(raw_response)` e `hash(extracted_code)` antes e depois dos ciclos. O primeiro candidato de `with_feedback` e `without_feedback` deve ser **identicamente o mesmo código**.
- Comparar robustez da classificação sobre candidatos coletados a T=1 (pool histórico) e T=0 (sensibilidade restrita), sem substituir um pelo outro no mesmo contraste.
- Se houver recursos, usar 3 replicações por condição em 3 modelos representativos, sobre um subconjunto de 113 tarefas ou outro selecionado **antes** de olhar os resultados. Registrar variação por seed, não só média; não confundir essa sensibilidade com novo benchmark integral.
- Se uma condição T=0 do modelo já foi executada anteriormente, separar os efeitos de geração e de revisão. Uma geração diferente não pode ser tratada como contrafactual da mesma saída.

Pesquisa empírica demonstra que `temperature=0` reduz mas não zera a não-determinismo de saída; o estudo de Baltes et al. (2026) requer relato do sistema e rastros, e recomenda repetição de experimentos.

## 4. Redesenho mínimo recomendado (três RQs principais)

**RQ1 — Detection reliability:** *How reliably can small language models detect execution-observable failures in generated Python code, and how do their errors vary by failure type?* Inclui precision/recall, falsos alertas, prevalência, modelos, origem das soluções e self-detection como análise contextual.

**RQ2 — Specialization and rationale ablation:** *Does specialized fine-tuning improve failure detection beyond label-only supervision, and what additional value do teacher-generated rationales provide?* Compares base/majoritário/label-only/rationale, mesmo conjunto de testes, e detectores com outputs padronizados.

**RQ3 — Complementarity with conventional analysis:** *Under what conditions do SLM-based predictions complement static-analysis diagnostics, and what false-positive costs or regressions do they introduce?* Comparar métodos independentes, união/interseção e contexto de feedback.

**Análise suplementar ou RQ4 condicionada:** *Does static-analysis feedback improve code revision beyond iteration alone?* Só manter como RQ separada depois de executar `same initial candidates` vs `no-tools` com orçamento equivalente. Caso contrário, apresentar estudo exploratório sem reivindicação causal.

Geração de código T=1 vira **caracterização do corpus de candidatos**, não contribuição paralela. Comparação com LLMs grandes vira contextualização, não uma RQ.

## 5. Plano experimental eficiente (não regenerar tudo sem necessidade)

| Bloco | Trabalhos indispensáveis | Precisa chamar geradores novamente? | Critério de fechamento |
|---|---|---|---|
| E0 — freeze e auditoria | Preservar raw, extrator atual, metadados, hash, splits e versões | Não | 100% das amostras com lineage e contagens reconciliadas |
| E1 — reextração e ground truth v2 | Reprocessar 6.193 saídas brutas, executar sandbox/testes, comparar rótulos antigos vs novos; reexecutar timeouts/ambíguos | **Não**, se raw está preservado | Matriz de transição e auditoria de casos de extração |
| E2 — detectores e baselines | Recalcular métricas pareadas com corpus v2; Pyright configurado; Ruff opcional; maior foco em TP/FP, precisão e taxa de alerta | Não; pode precisar **reinferir detectores** quando o código de entrada mudar | Tabelas de classes e custos de FP com IC |
| E3 — fine-tuning | Treinar `label-only`; ajustar ou regenerar justificativas nas soluções reclassificadas; comparar formato/steps/tokens | Não | Benchmark de especialização justo e label-only ablation |
| E4 — controle iterativo | Selecionar 3 modelos representativos; `same code` com e sem ferramentas; até 5 ciclos | Apenas **revisões**, não geração inicial | Pares completos, transições, custos e regressões |
| E5 — temperatura | Subamostra predefinida T=0 vs T=1 com repetições | **Sim, mas apenas subamostra** | Análise de sensibilidade; não alegar invariância se não testada |
| E6 — avaliação qualitativa | Revisar casos de extração, FP, inconsistência, racionales e mudança de categoria | Não | Planilha com critérios, evidências, concordância/adjudicação |

### Controles que aumentam o rigor por custo quase zero

- `Majority Correct`: classificador trivial na mesma amostra de teste.
- `SLM + Pyright OR`, `SLM + Pyright AND`: não requerem nova inferência.
- `Pyright different modes` (standard/strict) como análise de sensibilidade apenas, mantendo a configuração principal pré-definida.
- `Ruff F821/F823` para erros evidentes de nome/variável, com ferramenta e versão explícitas.
- Estratificação por `HumanEval+` vs `MBPP+`, `generator_model`, `failure_type`, `format_rescued`, sem usar o split de teste para selecionar casos favoráveis.
- Prompts `code-only` vs `code+task` numa amostra predefinida para verificar se o detector realmente usa especificação textual na avaliação funcional.
- Relatar `INVALID_DETECTOR_OUTPUT` como status de interface separado, sem reclassificá-lo como previsão legítima de negativo.

## 6. Testes de verificação/falsificação para o artigo

**Gate G0 — Lineage:** todo `candidate_id` possui raw/hash, task, gerador, decoding, prompt, data, extrator, código, versão de EvalPlus e resultado de cada teste; nenhum campo crítico ausente.

**Gate G1 — Extractability:** falhas de formato não aparecem como Syntax; mais de um candidato sem regra prévia é `ambiguous`; prevalência reportada por gerador.

**Gate G2 — Reference correctness:** todo `PASSED_TESTS` possui pelo menos um teste e nenhum erro/timeout/infra; código inválido não recebe rótulos de execução; infra não é confundido com código.

**Gate G3 — Dataset independence:** train/val/test disjuntos por task_id; justificativas múltiplas e candidatos do mesmo task agrupados na inferência e na incerteza; números 6.193, 18.579 e 366/84/113 reconciliados.

**Gate G4 — Fair comparators:** mesmos candidatos e rótulos; prompts/regra de parse fixos; versões e configurações dos checkers publicadas; na RQ4 mesma solução inicial.

**Gate G5 — Model specialization:** base, majority, label-only e rationale; mesmo teste intocado; relatório de orçamento de treino, seeds, parâmetros e classe minoritária.

**Gate G6 — Statistical validity:** denominadores por classe, IC agrupados por tarefa, falsos positivos, efeito e correção de testes múltiplos; todos os números recuperáveis dos CSVs.

**Gate G7 — Human audit:** definições operacionais e amostragem de revisores registradas; julgamentos controversos com adjudicação; racionales não chamados de verdade.

**Gate G8 — Paper logic:** cada RQ tem método, estimando, tabela, resultado negativo/positivo, limite explícito e conclusão que responde a pergunta; geração e LLMs grandes não dominam narrativa.

**Gate G9 — Reproducibility:** conjunto de testes, código do extrator, runner, ambiente isolado, ferramentas, modelos, seeds, hashes, raw outputs e README compatíveis com replicação legal e tecnicamente possível.

## 7. O que *não* fazer ao corrigir

1. **Não** recodificar manualmente só os casos que prejudicam resultados; fixar regras antes de ver distribuição por modelo.
2. **Não** descartar falhas de extração da métrica end-to-end sem reportá-las separadamente; a análise do código compilável é condicional.
3. **Não** passar automaticamente um `FORMAT_FAILURE` para `Correct` por achar que existe código plausível; sanitizador deve produzir código, então executar.
4. **Não** usar códigos recuperados do teste para ajustar o extrator até melhorar pass@1 — isso introduz *test-informed normalization*.
5. **Não** chamar todos os erros observados de alucinação causal. Use `failure detection` e descreva *outcome labels*.
6. **Não** declarar superioridade sobre Pyright ao comparar habilidade de inspeção sem especificação com um detector que recebe a linguagem natural da tarefa. Eles analisam entradas distintas; comparar complementaridade, não vencedor universal.
7. **Não** escolher melhor modelo/hyperparam pelo split teste, mesmo após reclassificação. Se redirecionar a taxonomia, revalidar no split de validação.
8. **Não** analisar as 18.579 justificativas como 18.579 unidades independentes.
9. **Não** usar diferença temperatura entre tarefas de geração e detecção como justificativa automática para invalidar tudo: identificar o contraste efetivamente confundido.
10. **Não** esconder resultados em que o compilador faz melhor, a racionalização não ajuda ou o feedback piora a detecção.

## 8. Cronograma obrigatório: 20/11 a 20/12

| Intervalo | Decisão/execução | Entrega objetiva |
|---|---|---|
| 20–23/11 | Congelar corpus, RQs, inventário e código do extrator; auditar desenho de temperatura | Pre-registro/decisões, esquema de logs, população fixa |
| 24–28/11 | Reextração do histórico, separação FORMAT/SYNTAX, auditoria manual e reexecução de testes; ferramentas estáticas | Ground truth v2, matriz de transição v1→v2, baselines de precisão/FP |
| 29/11–04/12 | Rerodar predições afetadas e fine-tuning label-only; criar análise da estratégia rationale | Baselines de supervisão e tabela de classificação |
| 05–10/12 | Controle de revisão sem ferramentas, análise de temperatura em subamostra, avaliação de concordância humana | Tabelas por condições e sensitivity checks |
| 11–16/12 | Consolidar RQs, Results, Discussion, Threats e Conclusion; validar afirmações contra CSVs | Manuscrito completo cientificamente consistente |
| 17–20/12 | Verificadores, reprodução rápida, template Springer, pacote para orientadores | Versão interna final e lista curta de pendências |

**Decisão de contingência:** se não houver raw outputs ou tempo suficiente, declarar explicitamente a impossibilidade de corrigir a referência original. Não mascarar com revisão textual. Priorizar reclassificação v2 + inferência de detectores e label-only; rebaixar feedback iterativo/temperatura para análise de sensibilidade ou trabalho futuro conforme dados disponíveis.

## 9. Fontes científicas e técnicas consultadas

- Baltes et al. (2026), *Guidelines for empirical studies in software engineering involving large language models*, Empirical Software Engineering, https://doi.org/10.1007/s10664-026-10922-3 (publicado 03/11/2026). Oito orientações de configuração, protocolos, logs, benchmarks, baselines e validação.
- EvalPlus, documentação oficial do CLI e sanitização, https://github.com/evalplus/evalplus/blob/master/docs/cli.md; pipeline oficial com preservação raw/sanitized, https://github.com/evalplus/evalplus/blob/master/evalplus/codegen.py. As versões do benchmark e do sanitizador devem ser congeladas.
- Tian et al. (2025), *CodeHalu: Investigating Code Hallucinations in LLMs via Execution-based Verification*, AAAI, https://doi.org/10.1609/aaai.v39i24.34717. Taxonomia de mecanismos diferente de taxonomia de desfechos.
- Nogueira et al. (2026), *PROBE: Benchmarking code generation in large language models*, Empirical Software Engineering, https://doi.org/10.1007/s10664-026-10904-5. Distingue compilation, runtime, timeout, incorrect output em avaliação qualitativa.
- Jin and Chen (2026), *Are LLMs reliable code reviewers? systematic overcorrection in requirement conformance judgement*, Automated Software Engineering, https://doi.org/10.1007/s10515-026-00638-5. Falsos julgamentos e explicações inconsistentes em revisores LLM.
- *An Empirical Study of the Non-Determinism of ChatGPT in Code Generation* (2024), https://doi.org/10.1145/3697010. Temperatura zero não garante determinismo.
- Pyright official configuration, https://github.com/microsoft/pyright/blob/main/docs/configuration.md. A configuração muda regras/diagnósticos.
- Ruff, F821/F823, https://docs.astral.sh/ruff/rules/undefined-name/ e https://docs.astral.sh/ruff/rules/undefined-local/. Baseline estático adicional de baixo custo.
- Observação de risco de contaminação e erros de oráculo em benchmarks públicos: https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/ (não é evidência de que EvalPlus específico esteja contaminado; é motivação para discussão de ameaça).

## 10. Limitação da auditoria atual

Não tenho os registros de geração, resposta bruta, código normalizado, predições por candidato, treinamento ou logs de ferramentas. Consequentemente, **não é possível estimar quantos rótulos mudarão, qual será o novo pass@1, se o fine-tuning perderá o ganho de 32 pp, nem quantos FPs o Pyright produziu.** Nenhuma dessas quantidades deve ser inventada. O próximo passo empírico, e não editorial, é disponibilizar os artefatos para a auditoria de lineage e reclassificação.
