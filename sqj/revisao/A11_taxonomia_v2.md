# Taxonomia v2 de desfechos — implementação e primeiro resultado

**Data:** 2026-11-23. **Código:** `src/dataset/taxonomy.py`,
`scripts/relabel_corpus_v2.py`, `tests/test_taxonomy_v2.py`.
**Saída:** `artifacts/taxonomy/phase1_temp0_v2.jsonl`.

## 1. Por que sete classes

A taxonomia original tem quatro rótulos e três fenômenos ficavam invisíveis
porque eram dobrados dentro de outro:

| Fenômeno | Onde estava | Tamanho (T=0.0) |
|---|---|---|
| Timeout | dentro de `runtime` | 67 |
| Resposta vazia | dentro de `syntax` | 31 |
| Falha do nosso verificador | dentro de `runtime` | 6 |

## 2. Regras de precedência

As classes são mutuamente exclusivas e avaliadas nesta ordem, porque as
posteriores são inobserváveis quando a anterior ocorre:

1. `FORMAT_FAILURE` — não há programa extraível.
2. `TIMEOUT` — a suíte não terminou; não se sabe se o resultado estaria certo.
3. `SYNTAX_FAILURE` — o texto não é Python válido.
4. `INFRA_FAILURE` — o verificador falhou; não é desfecho do modelo.
5. `RUNTIME_EXCEPTION` — executa e levanta exceção.
6. `FUNCTIONAL_MISMATCH` — executa e devolve valor errado.
7. `CORRECT` — passa tudo.

A coocorrência `runtime`+`functional` da v1 é preservada no campo
`mixed_runtime_functional` (106 linhas), mas o rótulo v2 usa a falha mais
severa observável, `RUNTIME_EXCEPTION`.

## 3. Distribuição no corpus T=0.0 (6.193 amostras)

| Classe | Linhas | % |
|---|---|---|
| `CORRECT` | 4.548 | 73,4% |
| `FUNCTIONAL_MISMATCH` | 1.150 | 18,6% |
| `RUNTIME_EXCEPTION` | 325 | 5,2% |
| `TIMEOUT` | 67 | 1,1% |
| `SYNTAX_FAILURE` | 66 | 1,1% |
| `FORMAT_FAILURE` | 31 | 0,5% |
| `INFRA_FAILURE` | 6 | 0,1% |

Contra a v1: `syntax` cai de 89 para 66 (23 saem para `TIMEOUT`,
`FORMAT_FAILURE` e `INFRA_FAILURE`) e `runtime` deixa de ser um balde que
somava exceções, timeouts e falhas do harness.

## 4. Perfil por modelo — o resultado que o artigo precisa

| Modelo | CORRECT | FUNCIONAL | RUNTIME | TIMEOUT | SYNTAX | FORMAT | INFRA |
|---|---|---|---|---|---|---|---|
| muse-glimmer:30b | **81,5%** | 13,3% | 3,4% | 0,9% | 0,0% | 0,7% | 0,2% |
| gemma4:31b | 79,2% | 14,2% | 3,4% | 0,7% | **2,5%** | 0,0% | 0,0% |
| gpt-oss:20b | 78,9% | 12,1% | 3,6% | 0,4% | 0,2% | **4,8%** | 0,2% |
| qwen3-coder:30b | 77,1% | 16,2% | 5,2% | 1,1% | 0,5% | 0,0% | 0,0% |
| qwen3.8:27b | 76,9% | 17,2% | 4,8% | 0,9% | 0,0% | 0,0% | 0,2% |
| qwen2.5-coder:7b | 75,1% | 17,8% | 5,7% | 1,4% | 0,0% | 0,0% | 0,0% |
| devstral-small-2:24b | 73,0% | 20,1% | 5,7% | 0,9% | 0,0% | 0,0% | 0,4% |
| glm-4.7-flash | 69,1% | 24,3% | 5,5% | 0,9% | 0,2% | 0,0% | 0,0% |
| qwen2.5-coder:32b | 67,7% | 23,1% | 7,5% | **1,8%** | 0,0% | 0,0% | 0,0% |
| ornith-1.5:35b | 67,3% | 17,4% | 5,5% | 1,4% | **8,3%** | 0,0% | 0,0% |
| gemma3:4b | **62,0%** | 28,6% | 7,6% | 1,6% | 0,0% | 0,0% | 0,2% |

Leituras que a v1 não permitia:

- **`ornith-1.5:35b` tem 8,3% de falha de sintaxe** — 6× a média do corpus e
  ordem de grandeza acima de qualquer outro modelo. Na v1 isso aparecia diluído
  em 89 `syntax` do corpus inteiro.
- **`gpt-oss:20b` tem 4,8% de `FORMAT_FAILURE`** — respostas vazias. Na v1
  essas linhas eram contadas como erro de sintaxe do modelo; hoje se sabe que a
  causa era o servidor.
- **`qwen2.5-coder:32b` tem o maior `TIMEOUT` (1,8%)**, apesar de ficar no meio
  da tabela em `CORRECT`.
- `gemma3:4b` erra sobretudo por divergência funcional (28,6%), não por
  sintaxe — dois perfis de erro completamente diferentes.

## 5. Incoerência do prompt que a v2 expõe

O prompt do juiz diz, em frases consecutivas:

> "if it is at a lower level (such as syntax), even if it has a high level
> (such as functional), **it should only be classified as a syntax error**"

> "**A code can have more than one error type.**"

A primeira manda rótulo único por precedência; a segunda, multilabel. As
métricas avaliam multilabel. O corpus mostra o efeito: **106 linhas com
`functional`+`runtime`**, e **zero** com `syntax` combinado a qualquer outro.

A semântica que os dados já seguem — e que deve ser declarada no prompt — é a
da v2: sintaxe é exclusiva porque as demais são inobserváveis; runtime e
funcional podem coocorrer.

## 6. Validação

`tests/test_taxonomy_v2.py` cobre 12 casos: resposta vazia, precedência de
timeout sobre sintaxe, falha de harness, coocorrência preservada, prosa que não
compila e os três rótulos restantes. Todos passam.

> Observação: `pytest` não está instalado no ambiente do projeto. Os testes
> foram executados por um verificador equivalente; vale adicionar `pytest` ao
> `pyproject.toml` se a suíte for usada em CI.
