# Cobertura dos experimentos — o que está 100% e o que não está

**Data:** 2026-11-23. **Pergunta:** todos os casos foram executados com 100% dos
dados, em todos os experimentos?

**Resposta curta:** as **contagens** estão completas em todos os experimentos
(nenhum modelo ou tarefa faltante, nenhum run parcial). A **validade das
respostas** não está: duas condições têm mais da metade das respostas
inutilizáveis, e essas respostas são pontuadas como "não previu nada" em vez de
serem excluídas.

## 1. Inventário de execuções

| # | Experimento | Arquivo | Linhas | Esperado | Completo |
|---|---|---|---|---|---|
| 1 | Phase 1 T=1.0 (SLMs) | `data/results/evalplus/dataset_base.json` | 6.193 | 11 × 563 | ✅ |
| 2 | Phase 1 T=1.0 (hospedados) | `.../phase1_opencode_baselines/dataset_base.json` | 1.126 | 2 × 563 | ✅ |
| 3 | Phase 1 T=0.0 (SLMs) | `.../phase1_temp0/ollama/dataset_base.json` | 6.193 | 11 × 563 | ✅ |
| 4 | Phase 1 T=0.0 (hospedados) | `.../phase1_temp0/hosted/dataset_base.json` | 1.126 | 2 × 563 | ✅ |
| 5 | Phase 2 judge | `.../judge/dataset_judge.jsonl` | 18.579 | 3 × 6.193 | ✅ |
| 6 | Phase 3 treino | `.../trained_models.jsonl` + SSD | 20 trials | — | ✅ |
| 7 | Phase 4 avaliação | `.../evaluation_results.jsonl` | 74.626 | 20 × 3.729 | ✅ |
| 8 | Phase 5 análise estática | `.../phase5/static_analysis_results.jsonl` | 37.158 | 6 × 6.193 | ✅ |
| 9 | Phase 6 hospedados | `.../phase6/generation_with_tools.jsonl` | 1.126 | 2 × 563 | ✅ |
| 10 | Phase 6 SLMs (direct) | `/mnt/ssd/.../phase6_local_tools_legacy_direct/` | 6.193 | 11 × 563 | ✅ |
| 11 | Phase 6 SLMs (agentic) | `/mnt/ssd/.../phase6_local_agentic/` | 6.193 | 11 × 563 | ✅ |
| 12 | Phase 7 hospedados | `.../phase7/classification_with_tools.jsonl` | 2.486 | 2 × 1.243 | ✅ |
| 13 | Phase 7 locais | `/mnt/ssd/.../phase7_local_tools/` | 22.461 | 18 × 1.243 (+87) | ✅ |

Phase 5: 6 ferramentas × 6.193, **0 erros** em todas.
Phase 2: 3 juízes × 6.193, **0 explicações ausentes**.

## 2. Onde a validade não é 100%

### Phase 4 (RQ2 — detecção)

| Modelo | Linhas | Válidas | Cobertura |
|---|---|---|---|
| **gpt-oss:20b** | 3.729 | 1.511 | **40,5%** |
| google/gemma-4-E2B-it | 3.729 | 3.465 | 92,9% |
| muse-glimmer:30b | 3.729 | 3.421 | 91,7% |
| qwen2.5-coder:32b | 3.729 | 3.521 | 94,4% |
| demais 16 condições | 3.729 | ≥ 3.687 | ≥ 98,9% |

Duplicatas de `sample_index` por retry: mimo-v2.5 +45, deepseek-v4.1-flash +1.
São 46 linhas a mais que precisam de deduplicação antes de qualquer estatística.

### Phase 7 (RQ5 — detecção assistida por ferramenta)

| Modelo | Linhas | Válidas | Cobertura |
|---|---|---|---|
| **gpt-oss:20b** | 1.243 | 550 | **44,2%** |
| qwen2.5-coder:32b | 1.243 | 964 | 77,6% |
| google/gemma-4-E2B-it | 1.243 | 1.121 | 90,2% |
| muse-glimmer:30b | 1.243 | 1.180 | 94,9% |
| google/gemma-4-E4B-it | 1.243 | 1.203 | 96,8% |
| trained/...-balanced-macro-f1-best | 1.327 | 1.217 | 97,9% |
| demais 12 condições | 1.243 | ≥ 1.236 | ≥ 99,4% |

Total: 24.947 linhas, 24.860 únicas, **23.554 válidas (94,7%)**.
Duplicatas por retry: 87.

## 3. Por que isso muda conclusões

`add_classification_metrics` recebe `predicted_levels=[]` e trata a linha como
"não previu nenhuma classe". Para a classe `correct`, isso vira falso negativo;
a linha também conta como erro de acurácia. Ou seja: **falha de formato é
pontuada como falha de detecção**.

Efeito medido na Phase 4:

| Modelo | Acc sobre 3.729 (como hoje) | Acc sobre respostas válidas | Δ |
|---|---|---|---|
| **gpt-oss:20b** | **25,1%** | **62,0%** | **+36,9 p.p.** |
| muse-glimmer:30b | 73,1% | 79,7% | +6,6 |
| qwen2.5-coder:32b | 60,8% | 64,4% | +3,6 |
| google/gemma-4-E2B-it | 48,1% | 51,8% | +3,7 |
| google/gemma-4-E4B-it | 45,9% | 46,4% | +0,5 |

O gpt-oss:20b passa de **penúltimo** (25,1%) para **acima da mediana** (62,0%)
quando se conta apenas o que ele efetivamente respondeu. A ordenação de modelos
na RQ2 e na RQ5 é, hoje, em parte uma ordenação de **conformidade de formato**,
não de capacidade de detecção.

## 4. Conclusão

- Nenhum experimento ficou incompleto em contagem: não falta tarefa, modelo nem
  linha.
- Faltam **respostas válidas** em 2 condições críticas e a política atual as
  transforma em erro de detecção, não em falha de formato.
- Antes de qualquer tabela: (a) deduplicar por `sample_index`/`sample_id`;
  (b) separar `INVALID_DETECTOR_OUTPUT` de "previu conjunto vazio"; (c) reportar
  cobertura por condição ao lado de cada métrica; (d) nunca comparar modelos com
  cobertura tão desigual sem reamostragem no mesmo subconjunto válido.
