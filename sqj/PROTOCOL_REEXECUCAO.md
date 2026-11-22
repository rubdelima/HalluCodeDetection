# Protocolo operacional v2 — estudo de validade da detecção

## Hipótese e estimandos

O objetivo não é obter o maior número de alertas, mas detectar falhas **observáveis em testes** de soluções Python sem executar testes no momento da decisão do detector. Uma tarefa de programação pode gerar múltiplas soluções, mas um mesmo `task_id` representa uma unidade dependente para inferência.

- **População primária:** soluções geradas com extração única, compilação bem-sucedida e suíte de testes completamente avaliada.
- **Alvo binário primário:** ao menos uma falha de execução/comportamento nos testes, contra nenhuma falha observada. Reportar F1, Precision, Recall, False Positive Rate, balanced accuracy e prevalência.
- **Alvos secundários multilabel:** `RUNTIME_EXCEPTION`, `TIMEOUT`, `FUNCTIONAL_MISMATCH`; apresentar métricas por classe. A classe `PASSED_TESTS` nunca coexiste com falhas.
- **População secundária de formato:** todas as saídas brutas, para medir falha de extração e resgate pelo sanitizador.
- **População secundária de compilação:** saídas com código extraído, para avaliar `SYNTAX_FAILURE` de forma separada e determinística.
- **População end-to-end:** todas as solicitações aos geradores; classes não observáveis ou resultados de infraestrutura não podem ser tratados como corretos.

## Pré-registro de decisões antes de reexecutar

1. Fixar versões: commit do repositório EvalPlus, dataset snapshot, Python, container, limite de CPU/memória/timeout, Pyright e opcional Ruff.
2. Fixar extrator e política de ambiguidade sem consultar os resultados dos testes. Definir precedência de `python` fenced code, texto puro, múltiplos blocos, nomes duplicados e completions HumanEval. Comparar com EvalPlus sanitize **como sensitivity analysis separada**.
3. Fixar classificação por teste: `pass`, `wrong_output`, `exception`, `timeout`, `infra_error`. Fazer runner continuar os outros testes após falha de um teste individual, respeitando isolamentos do benchmark.
4. Fixar rótulos por candidato, com reprodutibilidade a partir dos logs; marcar casos incompletos/inconclusivos, inclusive suite parcial.
5. Fixar task-level split e impedir que vários geradores/rationales da mesma tarefa cruzem conjuntos.
6. Fixar RQs/contrastes primários antes de observar os novos resultados. Selecionar configurações com validação, não com teste.

## Esquema de tabelas de dados

**candidates**: `candidate_id, task_id, dataset, origin_model, raw_text_sha256, prompt_sha256, temperature, top_p, seed, model_revision, quantization, backend, generation_time`.

**extractions**: `candidate_id, extractor_revision, status, chosen_code_sha256, candidate_count, extraction_method, ambiguity_reason, entrypoint_status, compilation_status`.

**test_events**: `candidate_id, testcase_id, suite_version, run_id, outcome, exception_name, duration_ms, timeout_limit_ms, infrastructure_error, sandbox_version`.

**ground_truth_v2**: `candidate_id, format_status, syntax_status, runtime_exception, timeout, functional_mismatch, tests_passed, evaluability, expected_test_count, actual_test_count`.

**detector_runs**: `candidate_id, detector_model, checkpoint, prompt_revision, condition, temperature, top_p, seed, raw_prediction, parse_status, predicted_labels, latency_ms, tokens_in, tokens_out`.

**teacher_rationales**: `candidate_id, teacher_model, teacher_run_id, teacher_prompt_revision, privileged_test_information_used, rationale_text, human_audit_status`.

**revisions**: `candidate_id, initial_code_sha256, model, iteration_condition, iteration_index, code_sha256, tool_diagnostics, stop_decision, tokens, evaluation_outcome`.

## Comparações e análise

**RQ1:** comparar detector específico sobre o mesmo pool. Produzir taxa de JSON inválido, confusão multilabel, uma matriz binária qualquer-falha por modelo, métricas estratificadas por fonte `HumanEval+`/`MBPP+` e por gerador. Evitar comparar self-detection em pools de dificuldades diferentes como se fossem pareados.

**RQ2:** mesmo backbone, mesmo task split, o mais próximo possível do mesmo orçamento de exemplos e treinamento. Targets `label-only` contra `label+rationale`; separar a formatação da saída do conteúdo supervisionado; no teste exigir resposta padronizada de rótulos (para ambas as condições). Documentar se o token budget não ficou equivalente. Comparar contra modelo-base e sempre-Correct.

**RQ3:** Pyright com configuração exata e mapeamento predefinido. OR e AND das decisões independentes, além de SLM com feedback textual como **uma condição distinta**. Exibir ΔTP e ΔFP, FPR e alertas/100 casos. A comparação deve esclarecer que Pyright não recebe a descrição NL como o SLM.

**Iterative secondary:** mesmos candidatos iniciais, até cinco ciclos, controle sem ferramentas e ferramenta composta; comparar transições `initial wrong → final correct` e `initial correct → final wrong`, com custo/ciclos. Se a condição original não partiu do mesmo código, ela é apenas um estudo observacional, não controle do efeito.

**Temperature sensitivity:** examinar desempenho dos geradores em T=0 e T=1 com repetições sobre tarefas e modelos escolhidos **antes de conhecer resultados**; não substituir os rótulos dos 6.193 candidatos por uma população nova sem transparência.

**Inferência:** IC por bootstrap de `task_id`, carregando **todas** as soluções e detectores da mesma tarefa no mesmo resample. Relatar intervalos e tamanho do efeito. McNemar exato quando a unidade e o estimando forem de decisões binárias pareadas; não usar teste por registro tratado como independente. Holm para família de contrastes pré-especificados. Detalhar número de tarefas, soluções e instâncias de justificativa separadamente.

## Decisões de reexecução (gate -> ação)

| Gate | Se passou | Se falhou |
|---|---|---|
| Raw outputs presentes | Rerodar extrator/GT sem custo de inferência do gerador | Não é possível corrigir o corpus original; revisar escopo e coletar corpus novo identificado como tal |
| IDs por tarefa e candidato | Reaproveitar splits e comparar condições | Reconstruir IDs com proveniência; não realizar testes pareados duvidosos |
| Runtime runner com logs completos | Recomputar rótulos diretamente | Reexecutar testes em sandbox e auditar timeouts/infra |
| Referência v2 muda pouco | Reinferir detector em candidatos alterados + controle amostral | Rerodar inferência para população principal e reconsiderar treino racionales |
| Label-only treinado | Estimar valor incremental rationale | Não reivindicar ganho específico de rationales |
| No-tools matched available | Inferir efeito do feedback sobre iteração | Não reivindicar efeito causal do feedback na revisão |
| Temperature/initial code matched | Comparação de evolução válida | Separar em análise descritiva e executar condição controlada |

## Ferramentas científicas recomendadas

- `EvalPlus` como referência principal, com commit e sanitizador congelados. Nunca presumir que o código `evalplus.sanitize` produz uma única interpretação legítima em todos os casos: registrar ambiguidade.
- `ast` + `compile` para verificar extração e sintaxe de forma determinística (sem executar código no validador).
- `Pyright` com `pyrightconfig.json` versionado, diagnósticos identificados, ambiente e versão fixados.
- `Ruff` F821/F823 como contraste adicional de detecção de variáveis indefinidas/antes de atribuição.
- `Docker`/sandbox com memória, tempo e recursos limitados para executar soluções de modelos. Isolar processos; não usar `exec()` no agente para executar candidatos arbitrários.
- `Python pandas/Polars` e bootstrap por tarefa para análises; notebooks apenas para exploração, métricas finais em scripts idempotentes.

## Critério de aceitação para a nova execução

1. `100%` das soluções avaliadas têm status de formato e caminho até os testes documentados (não precisam todas passar; precisam ser rastreáveis).
2. Não existem rótulos de sintaxe decorrentes exclusivamente do formato da resposta.
3. Não existem `PASSED_TESTS` de suítes incompletas, vazias ou com falhas de infraestrutura.
4. Nenhum `task_id` cruza splits; nenhum teacher rationale vira solução independente.
5. Toda tabela de detector tem denominador, TP/FP/FN/TN, Precision/Recall e IC quando comparativa.
6. O efeito de rationale é comparado ao label-only, não apenas à base.
7. A revisão iterativa relata comparações com código inicial idêntico ou admite impossibilidade causal.
8. RQs, resultados, interpretação e conclusão têm a mesma definição operacional de falha.
