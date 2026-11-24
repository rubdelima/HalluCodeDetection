# Causa raiz da baixa cobertura e correções aplicadas

**Data:** 2026-11-23. Este documento substitui a conclusão de
`A7_cobertura_experimentos.md`, que atribuía a baixa cobertura de Phase 4 e
Phase 7 a falha dos modelos. A investigação mostrou que **três das quatro causas
são defeitos nossos** e que a maior parte das respostas descartadas pode ser
recuperada sem chamar nenhum modelo.

## 1. Resumo dos quatro defeitos

| # | Defeito | Onde | Afetados |
|---|---|---|---|
| R1 | Servidor Ollama **ignorava `think=False`** para o gpt-oss | ambiente (server 0.32.14) | 106 respostas em Phase 4, 115 em Phase 7, 27 em Phase 1 |
| R2 | Parser olhava **apenas o primeiro bloco cercado** | `_extract_json_payload` | 208 linhas só no qwen2.5-coder:32b |
| R3 | `json.loads` falhava com **escape inválido** (LaTeX) | `_extract_json_payload` | 264 linhas só no gemma-4-E2B |
| R4 | `{"levels": []}` era lido como "não previu nada" | normalização de rótulos | 2.110 linhas do gpt-oss + 287 do muse-glimmer |

## 2. R1 — o `think` não estava sendo desabilitado

O `OllamaHandler` passava `think=False`, mas o **servidor** estava em 0.32.14 e
não honrava o parâmetro para modelos de raciocínio. O modelo gastava de 9 a 13
mil caracteres de raciocínio oculto, atingia `num_predict=4096`
(`done_reason=length`) e devolvia `content=""`.

Reprodução com o servidor antigo, tarefa `Mbpp/603`:

```
think=False    content=    0  thinking=12716  eval=4096  reason=length
think=True     content=    0  thinking=11797  eval=4096  reason=length
```

Com o servidor atualizado (**0.40.17**), mesma tarefa e mesmos parâmetros:

```
think=False    content=  531  thinking=  176  eval= 193  reason=stop
think='low'    content=  531  thinking=  176  eval= 193  reason=stop
sem think      content=    0  thinking= 9295  eval=4096  reason=length
```

Duas conclusões: (a) a causa era o servidor, não o nosso cliente, e está
resolvida; (b) **é obrigatório passar `think` explicitamente** — sem o
parâmetro, o modelo volta a perder a resposta.

Verificação de que a correção funciona de ponta a ponta: após reexecutar as 107
linhas ausentes do gpt-oss na Phase 4, a cobertura foi de 3.622 para
**3.729/3.729**, sem nenhuma predição vazia, e a acurácia passou de **25,1% para
75,7%**.

## 3. R2 — primeiro bloco cercado

O extrator antigo:

```python
fenced = re.search(r"```(?:json)?\s*(.*?)```", cleaned, ...)
if fenced:
    cleaned = fenced.group(1).strip()
```

Quando o modelo cita o código analisado antes de responder, o texto tem um
bloco ```python e depois o bloco ```json. A regex capturava o bloco **Python** e
descartava a resposta. Exemplo real (qwen2.5-coder:32b):

```
Let's analyze the provided code ...
```python
def new_tuple(test_list, test_str): ...
```
```json
{"levels": [{"level": "correct", "explanation": "..."}]}
```
```

O parser devolvia `None` e a linha ficava sem predição, embora a resposta
correta estivesse no texto.

**Correção:** todos os blocos cercados são candidatos, do último para o
primeiro, com `json.JSONDecoder.raw_decode` como último recurso para respostas
com preâmbulo em prosa.

## 4. R3 — escape inválido de JSON

Respostas do gemma-4-E2B citam LaTeX:

```
"explanation": "...calculates $2^n \pmod{p}$ using the efficient built-in pow..."
```

`\p` não é escape válido em JSON, então `json.loads` falhava com
`Invalid \escape` e a resposta era descartada — apesar de o payload estar
correto exceto por esse detalhe.

**Correção:** `_repair_json_escapes` dobra apenas as barras invertidas que não
formam escape JSON válido, preservando o texto.

## 5. R4 — lista vazia não é ausência de resposta

O gpt-oss respondeu `{"levels": []}` em 2.110 das 3.729 amostras da Phase 4.
O prompt lista `correct` como uma das classes, mas também manda descrever
"cada tipo de erro presente" — então devolver lista vazia quando não há erro é
uma leitura legítima. O pipeline gravava `predicted_levels=[]`, e
`add_classification_metrics` interpreta lista vazia como "não previu classe
nenhuma": a classe `correct` vira falso negativo e a linha conta como erro.

Evidência de que a leitura "sem erro" é a correta: nas 2.110 linhas com
`levels: []`, o rótulo verdadeiro é `correct` em **1.831 (86,8%)** — acima da
prevalência de 72,4% do conjunto.

**Correções:**
- `_normalise_empty_levels` converte **lista explicitamente vazia** em
  `correct`. Payload ausente ou ilegível continua inválido, para não esconder
  falha de formato real.
- O prompt passou a dizer, explicitamente: *"The 'levels' list must never be
  empty. When the code is correct, return exactly one entry whose 'level' is
  `correct`."* Assim execuções futuras não dependem da normalização.

## 6. Migração aplicada aos artefatos

`scripts/migrate_stored_predictions.py` reprocessa o `raw_response` já
armazenado. Nenhum modelo é chamado. Backups `.bak-migration-*` são criados ao
lado de cada arquivo.

| Arquivo | Antes | Depois | Recuperadas | Removidas p/ reexecução |
|---|---|---|---|---|
| `phase4/evaluation_results.jsonl` | 74.626 | 74.158 | 2.877 | 422 (46 duplicatas) |
| `phase7/classification_with_tools.jsonl` | 2.486 | 2.476 | 5 | 10 |
| `phase7_local/classification_with_tools.jsonl` | 22.461 | 22.132 | 1.049 | 242 (87 duplicatas) |

As linhas "removidas" são respostas sem conteúdo nenhum (R1) e foram apagadas
de propósito, para que `--evaluate` e `--phase7` as regenerem.

## 7. Impacto na comparação de detectores (Phase 4)

| Modelo | Acc antes | Acc depois da migração | Acc depois da reexecução |
|---|---|---|---|
| **gpt-oss:20b** | **25,1%** | 74,3% | **75,7%** |
| muse-glimmer:30b | 73,1% | 79,5% | pendente |
| qwen2.5-coder:32b | 60,8% | 65,1% | pendente |
| google/gemma-4-E2B-it | 48,1% | 51,6% | pendente |
| demais | — | inalterado | — |

O gpt-oss:20b deixa de ser o penúltimo colocado e passa a ficar entre os
melhores. Isso confirma que a ordenação anterior media, em boa parte,
**conformidade de formato**, não capacidade de detecção.

## 8. O que ainda falta reexecutar

| Experimento | Linhas a regenerar | Motivo |
|---|---|---|
| Phase 4 | ~171 | R1 (respostas vazias) |
| Phase 7 local | 242 | R1 |
| Phase 7 hospedados | 10 | R1 |
| Phase 1 T=0.0 | 31 (gpt-oss 27, muse 4) | R1 |
| Phase 6 SLM direct | 6 | R1 |
| Phase 6 SLM agentic | 21 | R1 |

`mimo-v2.5` está aposentado pelo provedor: suas 6 linhas ausentes na Phase 4 e
4 na Phase 7 **não podem ser regeneradas**. Precisam ser documentadas como
lacuna ou substituídas por `mimo-v2.6-flash`, com a substituição declarada.

## 9. Prevenção

- `think` deve ser sempre explícito no handler de Ollama e a versão do servidor
  registrada junto ao experimento.
- Resposta vazia precisa ser `INVALID_GENERATION`, nunca `syntax`.
- O parser deve ser testado com os quatro formatos observados: objeto puro,
  bloco ```json, preâmbulo + ```python + ```json, e LaTeX com escapes.
- Cobertura deve ser reportada como `linhas presentes / população alvo`
  (3.729 na Phase 4, 1.243 na Phase 7), não como fração das linhas sobreviventes.
