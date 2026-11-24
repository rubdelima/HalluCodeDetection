# FIX_GUIDELINE — correções do pipeline de detecção de alucinações

**Data:** 2026-11-24
**Escopo:** correções de extração/parsing, taxonomia de desfechos, padronização
de temperatura, cobertura das fases de detecção e versionamento dos dados.
**Branch:** `evalplus` (base `91adebb`).

Este documento registra **tudo** o que foi alterado, os defeitos que motivaram
cada alteração, a evidência numérica de cada um e onde estão os dados novos.

---

## 1. Leia primeiro: temperatura e corpus

Há duas coisas diferentes que costumam ser confundidas.

**(a) Temperatura de execução de cada fase.** Nenhuma fase executa a 1.0.

| Fase | Temperatura de execução |
|---|---|
| Phase 1 geração | 1.0 **apenas no corpus histórico** |
| Phase 2 juiz | 0.0 |
| Phase 4 avaliação | 0.0 |
| Phase 6 geração e revisão | 0.0 |
| Phase 7 detecção | 0.0 |

**(b) Qual arquivo de código cada fase classifica.** É aqui que está a
diferença que importa:

| Fase | Arquivo consumido | Gerado a |
|---|---|---|
| Phase 1 (nova) | — | **0.0** |
| Phase 5 (nova execução) | `phase1_temp0/ollama/dataset_base.json` | **0.0** |
| Phase 2 juiz | `data/results/evalplus/dataset_base.json` | 1.0 |
| Phase 4 avaliação | idem + `judge/dataset_judge.jsonl` | 1.0 |
| Phase 6 (comparação) | `phase1_results_path` → idem | 1.0 |
| Phase 7 detecção | idem | 1.0 |

Ou seja: **a geração e a análise estática estão no padrão 0.0; as fases de
detecção classificam o corpus congelado gerado a 1.0.**

Isto **não é inconsistência de protocolo**: são tarefas de pesquisa diferentes.
A temperatura relevante para a RQ de geração é a que produziu o código; a
temperatura relevante para a RQ de detecção é a da inferência do detector, que
é 0.0 em todas as fases. O corpus de código é o *objeto* analisado, não uma
configuração do detector.

O corpus 0.0 existe e cobre a geração e a análise estática. Refazer as fases de
detecção sobre ele custaria Phase 2 (18.579 chamadas), Phase 4 (74.580) e
Phase 7 (24.860) — cerca de 950 h de GPU — sem alterar nenhuma conclusão sobre
capacidade de detecção, apenas a população de código. A decisão foi manter o
corpus congelado para detecção e identificar explicitamente, em cada tabela,
qual corpus a alimenta.

**Correção aplicada:** `config.yaml` declarava `dataset_building.model_temperature: 1.0`.
Qualquer rebuild da Phase 1 voltaria a gerar a 1.0. Passou para **0.0**. A
reprodução deliberada do corpus histórico ficou isolada em
`config_phase1_opencode_baselines.yaml`, que fixa 1.0 de propósito.

---

## 2. Defeitos encontrados

Oito defeitos. Seis eram nossos, um era do ambiente e um do modelo.

### D1 — Resposta vazia virava erro de sintaxe (nosso + ambiente)

O servidor Ollama **0.32.14 ignorava `think=False`** para modelos de raciocínio.
O gpt-oss gastava 9–13 mil caracteres de raciocínio oculto, atingia
`num_predict=4096` (`done_reason=length`) e devolvia `content=""`. O
`build_candidate_code` embrulhava a string vazia na assinatura da tarefa, o
`compile()` levantava `IndentationError` e o pipeline gravava `syntax`.

```
Reprodução em Mbpp/603 (servidor antigo):
  think=False  content=0  thinking=12716  eval=4096  reason=length
Servidor 0.40.17:
  think=False  content=531 thinking=176    eval=193   reason=stop
  sem think    content=0   thinking=9295   eval=4096  reason=length
```

Três consequências: (a) a causa era o servidor; (b) **passar `think`
explicitamente é obrigatório**; (c) resposta vazia precisa de classe própria.

Corrigido com retry automático no handler, classe `FORMAT_FAILURE` e o
diagnóstico acima.

### D2 — Parser de JSON olhava só o primeiro bloco cercado (nosso)

A regex capturava o primeiro ``` ... ``` do texto. Quando o modelo cita o
código analisado antes de responder, o primeiro bloco é ```python e a resposta
em ```json era descartada. Afetava 208 linhas só no `qwen2.5-coder:32b`.

### D3 — Escapes inválidos de JSON (nosso)

Respostas com LaTeX (`$2^n \pmod{p}$`) falhavam em `json.loads` por `\p` não
ser escape válido. 264 linhas só no `google/gemma-4-E2B-it`.

### D4 — Lista vazia lida como "não previu nada" (nosso)

O gpt-oss respondeu `{"levels": []}` em **2.110 de 3.729** amostras. O prompt
lista `correct` como classe, mas também manda descrever "cada tipo de erro
presente", então lista vazia é leitura legítima de "nenhum erro". O pipeline
gravava `predicted_levels=[]` e `add_classification_metrics` interpreta isso
como "não previu classe nenhuma": `correct` vira falso negativo.

Evidência de que a leitura correta era "sem erro": nessas 2.110 linhas o rótulo
verdadeiro é `correct` em **1.831 (86,8%)**, acima da prevalência de 72,4%.

### D5 — JSON truncado, aspas não escapadas e newline literal (nosso)

Três defeitos adicionais no parser, descobertos na segunda passada:

* objeto externo fechado com `]` sem `}` (colchetes desbalanceados);
* aspas duplas não escapadas dentro da explicação, que desalinham o documento
  inteiro (43 linhas no MiMo v2.6 na Phase 7);
* quebras de linha literais dentro de strings.

### D6 — Extração de código só removia cerca na primeira e na última linha (nosso)

O extrator antigo:

```python
if lines and lines[0].strip().startswith("```"): lines = lines[1:]
if lines and lines[-1].strip().startswith("```"): lines = lines[:-1]
```

Preâmbulo antes do bloco ou comentário depois impediam a remoção da cerca, e a
prosa entrava no `compile()` e no EvalPlus.

### D7 — Harness quebrava e o erro virava `runtime` do modelo (nosso)

Duas exceções no verificador:

* `_allclose` fazia `float()` de inteiro gigante → `OverflowError` (o `Mbpp/300`
  retorna inteiros de milhares de dígitos);
* a mensagem de evidência formatava o inteiro com `{!r}` →
  `ValueError: Exceeds the limit (4300 digits) for integer string conversion`.

O subprocesso morria e o pipeline gravava `runtime` com `exception_type=None`.
6 linhas contaminadas.

### D8 — Revisão vazia apagava candidato válido (nosso)

Na Phase 6, `code = review.code` substituía o programa anterior mesmo quando a
revisão vinha vazia. O muse-glimmer zerou o `final_code` em 5 rodadas seguidas
em 6 tarefas.

### D9 — Modelo devolve nada em tarefas específicas (do modelo)

O **muse-glimmer:30b** retorna `content_len=0` de forma determinística nas
tarefas `Mbpp/260`, `Mbpp/430`, `Mbpp/461`, `Mbpp/590`, `Mbpp/769` e
`HumanEval/145` — em todas as fases, nas duas temperaturas e com 3 tentativas.
Não é parser nem servidor: é o modelo não produzindo saída para esses
enunciados. Fica registrado como `EmptyResponse`.

---

## 3. Alterações de código

### `src/models/base.py` (+196 linhas)

Reescrita da camada de extração de JSON do juiz:

| Função | O que faz |
|---|---|
| `_extract_json_payload` | todos os blocos cercados (último primeiro), `raw_decode` para preâmbulo em prosa, e fallback estrutural |
| `_parse_candidate` | tenta o texto cru, escapes reparados e JSON truncado fechado |
| `_repair_json_escapes` | dobra só as barras invertidas que não formam escape JSON válido |
| `_close_truncated_json` | fecha colchetes/chaves deixados abertos |
| `_wrap_levels_payload` | normaliza objeto de nível único ou lista pura para `{"levels": [...]}` |
| `_normalise_empty_levels` | lista **explicitamente vazia** → `correct` |
| `_strip_markdown_fence` | delega ao extrator compartilhado de código |

O último recurso é estrutural: se o JSON é irreparável, os campos
`"level": "..."` são recuperados por regex. Isso recuperou 43/43 linhas antes
perdidas só no MiMo v2.6.

### `src/evaluations/extraction.py` (novo, 148 linhas)

Extrator de código determinístico:

* coleta **todos** os blocos cercados, aceitando `python`, `py`, `python3`,
  `Python` e bloco sem tag;
* escolhe o bloco que contém `def <entry_point>`; na ausência, o maior;
* remove linhas de cerca órfãs;
* remove prosa **apenas à esquerda** — remover à direita apagaria continuações
  como `            all(...))`, que não começam com palavra-chave;
* `trim_prose=False` para tarefas de completion.

### `src/evaluations/classify.py` (+52 linhas)

* `_build_candidate_code` usa o novo extrator;
* `_allclose` trata `OverflowError` com comparação exata;
* `_safe_repr` trunca a evidência em 200 caracteres;
* `_remove_fences` removido (código morto).

### `src/dataset/taxonomy.py` (novo, 146 linhas)

Taxonomia v2 com sete classes mutuamente exclusivas e precedência documentada:

```
FORMAT_FAILURE > TIMEOUT > SYNTAX_FAILURE > INFRA_FAILURE
              > RUNTIME_EXCEPTION > FUNCTIONAL_MISMATCH > CORRECT
```

A coocorrência `runtime`+`functional` da v1 continua disponível no campo
`mixed_runtime_functional`.

### `src/models/ollama_handler.py` (+40 linhas)

Retry de até 3 tentativas quando o servidor devolve conteúdo vazio. Antes a
linha vazia era gravada como se fosse resposta do modelo.

### `src/models/prompts.py` (+1 linha)

O prompt do juiz passou a exigir explicitamente:

> "The 'levels' list must never be empty. When the code is correct, return
> exactly one entry whose 'level' is `correct`."

Isso elimina a ambiguidade que gerava o `{"levels": []}`. Execuções antigas
continuam válidas porque a normalização mapeia as duas convenções para o mesmo
rótulo.

### `src/phase6/run.py` (+9 linhas)

* revisão vazia não substitui mais o candidato válido;
* threading habilitado para qualquer provedor (antes só `opencode_go`).

### `src/phase7/run.py` (+2 linhas)

Threading habilitado para qualquer provedor.

### `src/dataset/build.py` (+9 linhas)

Threading habilitado para qualquer provedor.

### `config.yaml` (modificado)

`dataset_building.model_temperature: 1.0` → **0.0**, com comentário explicando
por que não voltar a 1.0.

### Configurações novas

| Arquivo | Para quê |
|---|---|
| `config_phase1_temp0_ollama.yaml` | Phase 1 dos 11 SLMs a 0.0, diretório isolado |
| `config_phase1_temp0_hosted.yaml` | Phase 1 dos 2 hospedados a 0.0, isolado |
| `config_phase5_temp0.yaml` | Phase 5 lendo o corpus 0.0 |
| `config_phase4_mimo26.yaml` | Condição MiMo com `mimo-v2.6-flash` |
| `config_phase6_direct_legacy.yaml` | Phase 6 apontando para o diretório histórico correto |
| `config_phase7_complete.yaml` | Phase 7 com as 18 condições (11 Ollama + 3 HF + 4 fine-tunados) |

---

## 4. Scripts novos

| Script | Função |
|---|---|
| `migrate_stored_predictions.py` | reprocessa `raw_response` já gravado e regrava predições; remove linhas irrecuperáveis para reexecução |
| `reparse_stored_predictions.py` | recalcula cobertura e métricas com denominador correto |
| `refill_empty_predictions.py` | reclassifica linhas gravadas com resposta vazia |
| `reverify_phase1_corpus.py` | reexecuta o EvalPlus de um corpus inteiro com o extrator atual |
| `reverify_infra_rows.py` | re-verifica as linhas que caíram por falha do harness |
| `drop_empty_generations.py` | remove linhas com geração vazia (com backup) para a retomada refazê-las |
| `relabel_corpus_v2.py` | aplica a taxonomia v2 a um corpus |
| `rebuild_phase5_summary.py` | regenera o CSV de resumo do Phase 5 a partir do JSONL |
| `watch_progress.py` | painel: o que roda agora e o que falta por modelo |
| `watchdog.py` | supervisor: verifica a cada 60 s, retoma etapa parada, separa faixas CPU/GPU |

Teste novo: `tests/test_taxonomy_v2.py` (12 casos).

> `pytest` não está instalado no ambiente; os casos foram validados por
> verificador equivalente. Adicionar `pytest` ao `pyproject.toml` se a suíte for
> usada em CI.

---

## 5. Dados novos e onde estão

Todos os artefatos abaixo agora estão **dentro do repositório e rastreados pelo
git**. Os originais em `/mnt/ssd/HalluCode/results/` foram copiados e
verificados por SHA-256 (idênticos).

| Artefato | Caminho | Linhas | Tamanho | SHA-256 (16) |
|---|---|---|---|---|
| Phase 1 T=0.0 SLMs | `data/results/evalplus/phase1_temp0/ollama/dataset_base.json` | 6.193 | 10,5 MB | `2760a3fd58979e16` |
| Phase 1 T=0.0 hospedados | `data/results/evalplus/phase1_temp0/hosted/dataset_base.json` | 1.126 | 1,7 MB | `3c97ddd8f1f6cd34` |
| Phase 5 T=0.0 | `data/results/evalplus/phase1_temp0/ollama/phase5/static_analysis_results.jsonl` | 37.158 | 12,7 MB | `91c05efab607c62f` |
| Phase 4 (regenerada) | `data/results/evalplus/evaluation_results.jsonl` | 74.580 | 86,1 MB | `0983f945910550a5` |
| Phase 7 hospedados | `data/results/evalplus/phase7/classification_with_tools.jsonl` | 2.486 | 2,9 MB | `d3700f4e6d1a6d75` |
| Phase 7 locais | `data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl` | 22.374 | 34,2 MB | `98503069f94b5c54` |
| Phase 6 direto | `data/results/evalplus/phase6_local_tools_legacy_direct/generation_with_tools.jsonl` | 6.193 | 36,9 MB | `403bd75818100321` |
| Phase 6 agentic | `data/results/evalplus/phase6_local_agentic/generation_with_tools.jsonl` | 6.193 | 31,3 MB | `94ff41c923103d97` |

Derivados de auditoria (gerados pelos scripts, versionados):

| Artefato | Caminho |
|---|---|
| Taxonomia v2 do corpus 0.0 | `artifacts/taxonomy/phase1_temp0_v2.jsonl` |
| Relatórios de reparo | `artifacts/reprocessed/*.json` |
| Re-verificação do corpus | `artifacts/reverified/*.jsonl` |
| Relatórios de auditoria | `sqj/revisao/A1…A11*.md` |

Os backups intermediários de migração (`.bak-*`, 490 MB) foram removidos após
verificação de integridade dos canônicos.

---

## 6. Inventário numérico por fase

| Experimento | Linhas | Condições | Lacunas |
|---|---|---|---|
| Phase 1 T=0.0 SLMs | 6.193 | 11 | 0 |
| Phase 1 T=0.0 hospedados | 1.126 | 2 | 0 |
| Phase 1 T=1.0 SLMs | 6.193 | 11 | 0 |
| Phase 1 T=1.0 hospedados | 1.126 | 2 | 0 |
| Phase 2 juiz | 18.579 | 3 | 0 |
| Phase 4 avaliação | **74.580** | **20** | **0** |
| Phase 5 T=0.0 | 37.158 | 6 ferramentas | 0 |
| Phase 5 T=1.0 | 37.158 | 6 ferramentas | 0 |
| Phase 6 direto | 6.193 | 11 | 0 |
| Phase 6 agentic | 6.193 | 11 | 0 |
| Phase 6 hospedados | 1.126 | 2 | 0 |
| Phase 7 hospedados | 2.486 | 2 | 0 |
| Phase 7 locais | 22.374 | 18 | 0 |

`mimo-v2.5` foi **removido de todos os artefatos** (3.723 + 1.239 linhas). A
condição MiMo é reportada com `mimo-v2.6-flash`, executado para a população
completa.

---

## 7. Taxonomia v2 no corpus 0.0

| Classe | Linhas | % |
|---|---|---|
| `CORRECT` | 4.560 | 73,6% |
| `FUNCTIONAL_MISMATCH` | 1.162 | 18,8% |
| `RUNTIME_EXCEPTION` | 329 | 5,3% |
| `TIMEOUT` | 74 | 1,2% |
| `SYNTAX_FAILURE` | 66 | 1,1% |
| `FORMAT_FAILURE` | 2 | 0,0% |
| **`INFRA_FAILURE`** | **0** | **0,0%** |

Coocorrência `runtime`+`functional` preservada em 108 linhas.

---

## 8. Resultados finais

### Phase 4 — detecção (20 condições × 3.729)

**Linha de base:** responder "correto" sempre acerta **72,41%**
(54.000/74.580).

| Modelo | Acc | MF1 | Rcorr | Rfunc | Rrun | Rsyn |
|---|---|---|---|---|---|---|
| muse-glimmer:30b | **79,8%** | 54,8% | 92,5% | 55,5% | 27,0% | 52,9% |
| trained/gemma-4-e4b-best | 78,1% | 52,6% | 85,6% | 69,5% | 27,8% | 17,6% |
| deepseek-v4.1-flash | 75,7% | 50,9% | 89,6% | 51,6% | 14,8% | 35,3% |
| gpt-oss:20b | 75,7% | 53,2% | 87,0% | 56,5% | **32,9%** | 76,5% |
| trained/…weighted-macro-f1 | 73,6% | 54,7% | 75,9% | 77,9% | **32,9%** | 70,6% |
| gemma4:31b | 72,5% | 48,8% | 83,7% | 50,1% | 24,1% | 82,4% |
| mimo-v2.6-flash | 70,6% | 48,1% | 78,2% | 60,3% | 15,6% | 94,1% |
| trained/…balanced-accuracy | 68,1% | 38,0% | 74,4% | 66,9% | 15,2% | 0,0% |
| qwen2.5-coder:32b | 65,2% | 43,6% | 76,4% | 39,7% | 13,1% | 88,2% |
| trained/…balanced-macro-f1 | 64,1% | 35,8% | 69,0% | 66,5% | 13,9% | 0,0% |
| qwen3.8:27b | 63,0% | 42,7% | 63,3% | 76,5% | 12,7% | 64,7% |
| qwen2.5-coder:7b | 62,5% | 33,7% | 72,3% | 46,7% | 2,5% | 17,6% |
| qwen3-coder:30b | 60,6% | 38,9% | 63,8% | 65,9% | 9,3% | 27,5% |
| ornith-1.5:35b | 56,4% | 36,2% | 55,4% | 78,3% | 8,0% | 41,2% |
| devstral-small-2:24b | 54,0% | 38,8% | 54,9% | 64,1% | 17,7% | 41,2% |
| gemma-4-E2B-it | 52,1% | 34,5% | 51,3% | 71,7% | 17,7% | 5,9% |
| glm-4.7-flash | 50,7% | 37,3% | 49,7% | 64,1% | 26,2% | 94,1% |
| gemma-4-E4B-it | 46,3% | 37,9% | 38,2% | 87,1% | 32,9% | 52,9% |
| gemma-3-4b-it | 38,5% | 26,7% | 30,0% | 82,0% | 10,1% | 5,9% |
| gemma3:4b | 33,0% | 23,5% | 22,7% | 84,7% | 6,3% | 17,6% |

**Só 6 de 20 superam o preditor constante.** O maior recall de runtime é 32,9%.

### Phase 7 — detecção com feedback de ferramenta

| Modelo | Acc | | Modelo | Acc |
|---|---|---|---|---|
| muse-glimmer:30b | **83,4%** | | qwen2.5-coder:32b | 58,2% |
| trained/gemma-4-e4b-best | 77,5% | | devstral-small-2:24b | 55,8% |
| gpt-oss:20b | 77,2% | | gemma-4-E2B-it | 54,7% |
| gemma4:31b | 76,7% | | qwen3-coder:30b | 52,3% |
| deepseek-v4.1-flash | 76,7% | | glm-4.7-flash | 47,6% |
| trained/…weighted | 75,8% | | gemma-4-E4B-it | 46,9% |
| mimo-v2.6-flash | 71,5% | | qwen2.5-coder:7b | 36,9% |
| qwen3.8:27b | 69,4% | | gemma-3-4b-it | 36,1% |
| trained/…balanced-accuracy | 67,1% | | gemma3:4b | 36,0% |
| trained/…balanced-macro-f1 | 61,3% | | ornith-1.5:35b | 58,8% |

Com feedback, **11 de 20** superam a linha de base de 72,4% (contra 6 de 20 sem
feedback).

### Phase 5 — ferramentas estáticas, corpus 0.0

| Ferramenta | RR (T) | RS (T) | RR (G) | RS (G) | Tempo médio |
|---|---|---|---|---|---|
| Python compile | 0,0% | 100,0% | 0,0% | 94,1% | 0,05 ms |
| Ruff | 13,6% | 100,0% | 4,2% | 94,1% | 0,05 ms |
| Pyright | **22,2%** | 92,9% | 9,7% | 85,3% | 3,6 ms |
| Pylint | 21,0% | 100,0% | 6,0% | 94,1% | 3,9 ms |
| Semgrep | 0,0% | 0,0% | 0,2% | 2,9% | 6,5 ms |
| CrossHair | 0,0% | 100,0% | 0,0% | 94,1% | 311 ms |

O resumo do corpus T=1.0 estava incompleto (só CrossHair, sobrescrito por uma
execução parcial); foi **regenerado** a partir do JSONL íntegro.

---

## 9. Casos investigados e o que se concluiu

### Timeouts — 74 no corpus 0.0, em 23 tarefas

Concentrados: `HumanEval/163` (9), `Mbpp/267` (8), `Mbpp/765` (7), `Mbpp/300`
(7), `Mbpp/126` (6). **Nenhum é falha do verificador.**

A solução canônica roda em ~0,0 s nas mesmas tarefas e no mesmo limite. Os
`plus_input` do EvalPlus são adversariais: soma de entradas chega a 111 bilhões
em `HumanEval/163`. `Mbpp/267` estoura até 300 s (10× o limite).

Causa por código: laço linear sobre 10⁹ (`Mbpp/267`, `Mbpp/126`,
`HumanEval/163`), laço Python sobre big-int (`Mbpp/300`, onde a canônica usa
`math.comb` em C), explosão combinatória 2^n (`Mbpp/620`), enumeração de
caminhos (`HumanEval/129`).

### Sintaxe — 66 casos reais

Dos 179 rótulos `syntax` dos dois corpora, **19 eram nossos** (cerca mal
removida) e 160 eram do modelo ou de infraestrutura. Depois das correções, o
corpus 0.0 tem 66 falhas reais de sintaxe.

Testei exaustivamente se havia código válido não recuperado: **nenhuma das 68
linhas `syntax` tem bloco alternativo que compile**. O `ornith-1.5:35b`
concentra 47, por misturar indentação de 8 e 4 espaços na mesma função e emitir
strings sem aspas de fechamento. Recuperar exigiria reescrever a gramática do
modelo — isso seria fabricar código, não medir.

### Cobertura — o caso gpt-oss

| Modelo | Antes | Depois |
|---|---|---|
| gpt-oss:20b (Phase 4) | 40,5% válidas, 25,1% acc | **100% válidas, 75,7% acc** |
| gpt-oss:20b (Phase 7) | 44,2% válidas | **100% válidas, 77,2% acc** |
| qwen2.5-coder:32b | 77,6% (Phase 7) | 100% |
| gemma-4-E2B-it | 90,2% (Phase 7) | 100% |

Os 2.961 descartes da Phase 4 eram **majoritariamente defeito nosso de
extração**, não violação de contrato do modelo.

---

## 10. Limitações que permanecem

| Item | Qtd | Situação |
|---|---|---|
| `ContextOverflow` — `mbpp:638` nos 5 modelos Gemma HF | 5 | código de 9.887 caracteres + geração excede `num_ctx=12288` |
| `EmptyResponse` — muse-glimmer em Phase 1 e 6 | 2 + 6 | modelo não produz saída nessas 6 tarefas |
| `mimo-v2.5` | — | aposentado pelo provedor; substituído por `mimo-v2.6-flash` |

Total: **13 linhas de ~185.000 (0,007%)**, todas com causa registrada no campo
`error`.

Nota de proveniência: as fases de detecção (2, 4, 6, 7) analisam o corpus
gerado a 1.0; geração e análise estática usam o corpus 0.0. Cada tabela do
artigo deve indicar o corpus que a alimenta (ver §1).

---

## 11. Como reproduzir

```bash
# Phase 1 a 0.0 (corpus canônico)
uv run main.py --config config_phase1_temp0_ollama.yaml --build_dataset
uv run main.py --config config_phase1_temp0_hosted.yaml --build_dataset

# Phase 5 sobre o corpus 0.0
uv run main.py --config config_phase5_temp0.yaml --phase5
uv run python scripts/rebuild_phase5_summary.py

# Taxonomia v2
uv run python scripts/relabel_corpus_v2.py \
  --input data/results/evalplus/phase1_temp0/ollama/dataset_base.json \
  --config config_phase1_temp0_ollama.yaml \
  --output artifacts/taxonomy/phase1_temp0_v2.jsonl

# Acompanhamento e supervisão
scripts/watch_progress.sh --loop        # painel
uv run python scripts/watchdog.py       # supervisor (retoma etapa parada)

# Verificação
uv run python -m compileall -q src
```

---

## 12. Arquivos alterados neste commit

```
M AGENTS.md
M config.yaml
M data/results/evalplus/evaluation_results.jsonl
M data/results/evalplus/phase5/static_analysis_summary.csv
M data/results/evalplus/phase5_raw_original/static_analysis_summary.csv
M data/results/evalplus/phase7/classification_with_tools.jsonl
M src/dataset/build.py
M src/evaluations/classify.py
M src/models/base.py
M src/models/ollama_handler.py
M src/models/prompts.py
M src/phase6/run.py
M src/phase7/run.py

+ config_phase1_temp0_ollama.yaml      + config_phase1_temp0_hosted.yaml
+ config_phase4_mimo26.yaml            + config_phase5_temp0.yaml
+ config_phase6_direct_legacy.yaml     + config_phase7_complete.yaml
+ src/dataset/taxonomy.py              + src/evaluations/extraction.py
+ scripts/*.py (10 arquivos)           + tests/test_taxonomy_v2.py
+ data/results/evalplus/phase1_temp0/
+ data/results/evalplus/phase6_local_agentic/
+ data/results/evalplus/phase6_local_tools_legacy_direct/
+ data/results/evalplus/phase7_local_tools/
+ artifacts/{taxonomy,reprocessed,reverified}/
+ sqj/revisao/
```
