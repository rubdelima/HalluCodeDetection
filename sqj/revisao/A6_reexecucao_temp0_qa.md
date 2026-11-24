# Reexecução da RQ1 a T=0.0 — controle de qualidade da execução

**Data:** 2026-11-23. **Config:** `config_phase1_temp0_ollama.yaml` +
`config_phase1_temp0_hosted.yaml`. **Saída:** `data/results/evalplus/phase1_temp0/`.

## 1. Completude

| Run | Modelos | Linhas | Esperado | Skips | Duplicatas | Tempo |
|---|---|---|---|---|---|---|
| Ollama | 11 | 6.193 | 6.193 | 0 | 0 | 7 h 11 min (25.874 s) |
| Hospedados (API) | 2 | 1.126 | 1.126 | 0 | 0 | 14,7 min (880 s) |
| **Total** | **13** | **7.319** | **7.319** | **0** | **0** | — |

O conjunto de 563 tarefas é **idêntico** ao do corpus T=1.0 (mesmos
`(benchmark, benchmark_id)`, verificado por igualdade de conjuntos). Seed 42,
`dataset_load: 1.0`.

## 2. Distribuição de rótulos

| | T=1.0 (antigo) | T=0.0 (novo) | Δ |
|---|---|---|---|
| correct | 4.486 (72,44%) | 4.548 (73,44%) | +62 |
| functional | 1.321 | 1.264 | −57 |
| runtime | 408 | 398 | −10 |
| syntax | 90 | 89 | −1 |
| respostas vazias | 9 | 31 | +22 |
| timeouts | 65 | 67 | +2 |

Por modelo (exact-correct):

| Modelo | T=1.0 | T=0.0 | Δ p.p. |
|---|---|---|---|
| devstral-small-2:24b | 70,7% | 73,0% | +2,3 |
| gemma3:4b | 62,2% | 62,0% | −0,2 |
| gemma4:31b | 78,7% | 79,2% | +0,5 |
| glm-4.7-flash:latest | 66,3% | 69,1% | +2,8 |
| gpt-oss:20b | 79,0% | 78,9% | −0,2 |
| muse-glimmer:30b | 80,8% | 81,5% | +0,7 |
| ornith-1.5:35b | 65,9% | 67,3% | +1,4 |
| qwen2.5-coder:32b | 67,1% | 67,7% | +0,5 |
| qwen2.5-coder:7b | 73,4% | 75,1% | +1,8 |
| qwen3-coder:30b | 76,6% | 77,1% | +0,5 |
| qwen3.8:27b | 76,2% | 76,9% | +0,7 |

## 3. Estabilidade amostra a amostra (o ponto central da reexecução)

Nos 6.193 pares modelo×tarefa, o rótulo binário correct/não-correct **mudou em
520 casos (8,4%)**: 291 ganharam, 229 perderam.

As taxas agregadas são quase idênticas (72,44% → 73,44%, +1,0 p.p.), mas
**8,4% do corpus é outro código com outro desfecho**. Qualquer análise que
pareie código T=1.0 com detector avaliado a T=0.0 estava comparando amostras
diferentes; o erro agregado é pequeno, o erro por amostra não é.

Prevalência no conjunto de teste (113 tarefas, 1.243 amostras únicas):
**72,73% correct** (904/1.243) contra 72,41% (900/1.243) no corpus antigo. A
linha de base do preditor constante permanece ~72,7%.

## 4. Defeitos de medição encontrados nesta execução

### D1 — resposta vazia virou rótulo de alucinação (23 casos)

31 respostas vazias (27 gpt-oss:20b, 4 muse-glimmer:30b). Dessas, **23 foram
rotuladas `syntax`** e as demais `functional`/`runtime`.

Causa raiz reproduzida: `think=False` não desliga o raciocínio do gpt-oss no
Ollama 0.32.14. Ele emite 9–13 mil caracteres de raciocínio oculto, atinge
`num_predict=4096` (`done_reason=length`) e devolve `content=""`. O
`build_candidate_code` embrulha a string vazia na assinatura da tarefa, o
`compile()` levanta `IndentationError`, e o pipeline grava `syntax`.

Teste de correção (think=True, 12.288 tokens) em três tarefas afetadas:
`mbpp/56` e `human_eval/147` passam a produzir código; `mbpp/603` continua
vazio mesmo com 43.776 caracteres de raciocínio. **Não é corrigível só por
configuração**: resposta vazia precisa ser classe própria.

Sintaxe real (código não vazio): **66 casos** (58 `IndentationError`, 8
`SyntaxError`). É esse o número que pode ser atribuído ao modelo.

### D8 — falha do nosso harness contada como Runtime Error (novo)

Em 6 registros o subprocesso de verificação morreu por bug **do harness**
(rc=1, `_match` levantando exceção em `mbpp/300` e `mbpp/84`). O código trata
"sem resultado" como:

```python
if "base_total" not in result:
    return ClassificationResult(levels=[Level("runtime", [stderr])], ...)
```

Ou seja, um traceback do **nosso** código vira evidência de `runtime` do
modelo, com `exception_type=None`. São 6 linhas contaminadas (4 em `mbpp/300`,
2 em `mbpp/84`). No corpus antigo o mesmo defeito ocorreu 2 vezes.

### D2 — timeouts concentrados e dobrados em `runtime`

67 timeouts em 11 modelos, concentrados: `HumanEval/163` (9), `Mbpp/267` (8),
`Mbpp/765` (7), `Mbpp/300` (7), `Mbpp/126` (6). Cinco tarefas respondem pela
maior parte dos timeouts. Sem classe `TIMEOUT` própria, esses casos entram como
`runtime`, inflando um tipo com um fenômeno diferente (limite de recursos do
nosso runner).

## 5. Anomalias verificadas e descartadas

- `base_passed=True` com rótulo `syntax`: **0 casos**.
- `tc_fail=0` com rótulo diferente de `correct`: **0 casos**.
- Código >8.000 caracteres: **2 casos** (máx. 16.337); não há truncamento
  sistemático.
- Duplicatas de `(benchmark, benchmark_id, model)`: **0**.

## 6. Conclusão

A reexecução está **completa e consistente nas contagens**, e é utilizável como
corpus do artigo. Antes de qualquer análise, três correções são obrigatórias:
(1) resposta vazia → `FORMAT_FAILURE`; (2) falha do harness → `INFRA_FAILURE`,
nunca `runtime`; (3) `TIMEOUT` como classe própria. Sem elas, 89 rótulos
`syntax` e 398 `runtime` misturam três fenômenos distintos.
