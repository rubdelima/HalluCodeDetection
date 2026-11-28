# Grupo A — detectores de texto sobre a prosa do manuscrito `sqj/`

Executa três classificadores de texto gerado por máquina sobre os 85 chunks de
prosa compartilhados, GPU-first, e grava um relatório rastreável por detector.

| detector | modelo | limite de tokens | normalização |
|---|---|---|---|
| `modernbert` | `GeorgeDrayson/modernbert-ai-detection-raid-mage` | 512 | nenhuma |
| `gpttrace` | `nakas/gpttrace-v5-1b` (base `jhu-clsp/ettin-encoder-1b`) | 512 | `normalize_text` oficial do repo GPTTrace |
| `tropa` | `wasitaigeneratedcom/tropa-mini-ai-text-detector` | 768 | nenhuma |

## Status (2026-11-27)

Os três detectores rodaram nos 85 chunks, todos em CUDA, sem falhas.

| detector | device | VRAM pico | carga | escore (85 chunks) | total | ≥ 0,5 | média | mediana | máx. | tokens máx. |
|---|---|---|---|---|---|---|---|---|---|---|
| modernbert | cuda | 630,0 MB | 4,46 s | 2,80 s | 7,26 s | **11/85** | 0,1472 | 0,0164 | 0,9916 | 226 |
| gpttrace | cuda | 3 988,2 MB | 8,03 s | 4,19 s | 12,22 s | **17/85** | 0,1914 | 0,0033 | 0,9981 | 226 |
| tropa | cuda | 1 738,6 MB | 6,36 s | 4,79 s | 11,15 s | **77/85** | 0,8756 | 0,9783 | 0,9997 | 226 |

`all(p.device.type == 'cuda')` foi verificado em cada execução
(`gpu_verified: true` nos três relatórios). GPU: NVIDIA GeForce RTX 5060 Ti
16 311 MiB, compute capability (12,0). Nenhum fallback para CPU foi usado.

Contagem secundária para o Tropa (ver "Agregado do Tropa" abaixo):

| detector | agregado | ≥ 0,5 | média |
|---|---|---|---|
| tropa | `ai_score` (referência: p0+p1+p2) | 77/85 | 0,8756 |
| tropa | `ai_score_alt` (1 − p(human)) | 54/85 | 0,6288 |

Reprodutibilidade: os escores são determinísticos em `eval()` com fp32; as
reexecuções deram contagens e médias idênticas.

## Ambiente

`verificadores\.runtime\env-det-a` — Python 3.12.9.

```powershell
$env:UV_CACHE_DIR='F:\Voxar\HalluCodeDetection\verificadores\.runtime\uv-cache'
$env:HF_HOME='F:\Voxar\HalluCodeDetection\verificadores\.runtime\hf-cache'
$env:HF_HUB_CACHE="$env:HF_HOME\hub"

uv venv --python 3.12 "$env:HF_HOME\..\env-det-a"
uv pip install --python "$env:HF_HOME\..\env-det-a\Scripts\python.exe" --torch-backend auto torch
uv pip install --python "$env:HF_HOME\..\env-det-a\Scripts\python.exe" `
  transformers accelerate safetensors sentencepiece protobuf numpy scipy huggingface_hub
```

| pacote | versão instalada |
|---|---|
| torch | 2.14.1+cu130 (build CUDA 13.0) |
| transformers | 5.24.1 |
| huggingface-hub | 2.5.0 |
| tokenizers | 0.23.3 |
| numpy / scipy | 2.5.5 / 1.18.1 |
| safetensors | 0.8.0 |
| sentencepiece / protobuf | 0.2.3 / 7.36.2 |

`--torch-backend auto` resolveu para cu130 a partir do driver 610.88 e a GPU
sm_120 executa matmul normalmente (`torch.cuda.is_available() == True`).

Os pesos são lidos dos snapshots locais do cache HF
(`.runtime\hf-cache\hub\models--<org>--<modelo>\snapshots\<sha>`), com
`local_files_only=True` e `HF_HUB_OFFLINE=1`; nenhum download ocorreu nesta
execução. O `model_path` gravado em cada relatório é o snapshot exato usado.

## Uso

```powershell
$py = 'F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-det-a\Scripts\python.exe'
$rt = 'F:\Voxar\HalluCodeDetection\verificadores\.runtime'
Set-Location 'F:\Voxar\HalluCodeDetection\verificadores\detectores\grupo-a'

# um detector por execução; --out recebe o diretório-base e gera
# <out>\<detector>\<timestamp UTC>.json
& $py run.py --detector modernbert --chunks "$rt\chunks\chunks.json" --out "$rt\relatorios"
& $py run.py --detector gpttrace   --chunks "$rt\chunks\chunks.json" --out "$rt\relatorios"
& $py run.py --detector tropa      --chunks "$rt\chunks\chunks.json" --out "$rt\relatorios"

# resumo agregado
& $py run.py --summarize --out 'F:\Voxar\HalluCodeDetection\verificadores\detectores\grupo-a\resumo.json'
```

Opções: `--device auto|cuda|cpu` (auto = CUDA quando disponível; `cpu` grava
`device: "cpu"` e `peak_vram_mb: null` no relatório), `--dtype
float32|bfloat16|float16` (padrão float32), `--limit N` (smoke),
`--allow-download`, `--relatorios` (para `--summarize`).

## Contrato de tokens (sem truncamento silencioso)

Limites: 512 (ModernBERT, GPTTrace) e 768 (Tropa). O `run.py` mede
`len(tokenizer(text, add_special_tokens=True)["input_ids"])` **antes** de
inferir e nunca passa `truncation=True`.

Se um chunk exceder o limite, ele é dividido por uma escada fixa de
granularidade — parágrafo → frase → palavra → caractere — até cada peça caber;
o nível de caractere garante terminação. Cada peça é pontuada separadamente e
registrada em `chunks[].segments` (índice, método, tokens, `char_start`/
`char_end`, sha256 da peça, probs, ai_score). O escore do chunk é a média das
peças ponderada pelo número de tokens (`probs` e `ai_score` agregados), e o
caso é listado em `splits[]` com os métodos usados. Se, ainda assim, uma peça
exceder o limite, a execução falha com `RuntimeError` em vez de truncar.

Nesta execução nenhum chunk precisou de divisão: `max_tokens = 226`,
`chunks_over_limit = 0`, `split_parents = 0` nos três detectores (o maior
chunk tem 1 056 caracteres e ~226 tokens, contra limites de 512/768).

## Normalização

Só o GPTTrace aplica normalização, como no código de referência:
`repos\gpttrace\eval\train\text\normalize.py::normalize_text` (remove
caracteres invisíveis `Cf` e mapeia homoglifos cirílicos/grego em texto
majoritariamente latino). O arquivo foi copiado do repo
(`github.com/andrewnakas/gpttrace`, commit `c7dedecb0df5d71e520e3d10c21cd745b4f2df96`,
ver `repos\gpttrace\PROVENANCE.md`) e não tem dependências fora da stdlib.
Os outros dois detectores recebem o texto cru do chunk; o relatório registra
`normalization.applied` e o sha256 do texto efetivamente pontuado
(`scored_text_sha256`) ao lado do sha256 do texto original (`text_sha256`).

## Agregado do Tropa (atenção)

O Tropa tem 4 classes — `human`, `ai`, `ai_edited`, `humanized`
(`config.json → id2label`). O código de referência define
`ai_score = probs[0] + probs[1] + probs[2]`, isto é, **soma p(human) + p(ai) +
p(ai_edited)**. Como inclui a probabilidade de "humano", o escore fica próximo
de `1 − p(humanized)` e satura: média 0,876 e 77/85 chunks acima de 0,5, com
p(human) médio de 0,371 e p(ai_edited) médio de apenas 0,0017.

Esse valor foi preservado em `ai_score` para fidelidade à referência, e o
relatório expõe também `ai_score_alt = p(ai) + p(ai_edited) + p(humanized)
= 1 − p(human)`, que é o agregado coerente de "não humano" e o único
comparável aos detectores binários (média 0,6288; 54/85 ≥ 0,5). As probs das
quatro classes ficam em `chunks[].probs`, na ordem `label_order`, de modo que
qualquer outra agregação pode ser recalculada sem reinferência.

## Limitações

- **Escores não calibrados.** São saídas de classificadores; nenhum foi
  calibrado neste corpus (85 chunks curtos de prosa acadêmica), então 0,5 não é
  um ponto de operação com FPR/FNR conhecidos. Contagens ≥ 0,5 são descritivas.
- **Não é prova de autoria.** Um escore alto indica que a saída do
  classificador está próxima da classe "máquina" naquele trecho; não
  estabelece quem escreveu o texto nem substitui auditoria de conteúdo.
- **Sem ground truth.** A prosa do manuscrito não tem rótulo humano/IA
  verificado; não há aqui acurácia, precisão ou recall — apenas distribuições.
- **Não comparáveis entre si.** Os três modelos têm cabeças, dados de treino e
  normalizações diferentes; a diferença 11 / 17 / 77 reflete também o viés de
  cada detector e o agregado de 4 classes do Tropa, não uma hierarquia de
  qualidade. Para comparar, use `tropa.ai_score_alt`.
- **Chunks curtos e fora de domínio.** Média de 527 caracteres e 108 tokens
  (mín. 6, máx. 226), muito abaixo dos limites de 512/768. Cada chunk traz o
  rótulo de seção (25 seções distintas), mas não o argumento em volta, então o
  classificador julga um parágrafo isolado. Detectores treinados em RAID/MAGE
  veem prosa acadêmica como domínio deslocado.
- **Config do ModernBERT.** `problem_type` é `multi_label_classification`, mas o
  model card e o código de referência usam `softmax(logits)[1]` como
  probabilidade de texto gerado; é o que se aplica aqui. A leitura alternativa
  por sigmoid do logit 1 não foi calculada.
- **Escopo.** Um modelo por vez na GPU, fp32, um chunk por passo; sem
  batch/quantização, sem multi-GPU e sem ensemble.
- **Agregação de split.** Se algum dia houver split, a média ponderada por
  tokens das peças é uma escolha deste script, não dos modelos.

## Versão de transformers

Não houve falha por versão de transformers: ModernBERT, o Ettin-1B do GPTTrace
e o DeBERTa-v2 do Tropa carregaram com transformers 5.24.1 (os configs foram
escritos com 4.52.0.dev0, 5.18.0 e 5.15.1, respectivamente), então nenhum
ajuste de carregamento foi necessário além de apontar para o snapshot local.

Se o carregamento quebrar no futuro, a ordem de investigação é: (1) fixar
`transformers` na menor versão que aceite o config mais novo encontrado em
`hub\models--*\snapshots\*\*\config.json`; (2) para o Tropa, a classe
customizada `TropaAIDetectionModel` em `run.py` segue a referência
(`_tied_weights_keys = []` e `all_tied_weights_keys`), e mudanças na API de
`PreTrainedModel` são o ponto provável de quebra; (3) o `normalize.py` é stdlib
e não depende de versão.

## Arquivos

```text
verificadores\detectores\grupo-a\
  run.py                     # CLI: os três detectores + --summarize
  resumo.json                # agregado dos três relatórios
  README.md
  repos\gpttrace\            # subconjunto vendorizado: normalize.py (+ licença, proveniência)
verificadores\.runtime\
  env-det-a\                 # Python 3.12 + torch cu130
  relatorios\modernbert\<timestamp>.json
  relatorios\gpttrace\<timestamp>.json
  relatorios\tropa\<timestamp>.json
```

Cada relatório contém: `detector`, `model_id`, `model_path`, `token_limit`,
`device`, `gpu`, `gpu_verified`, `peak_vram_mb`, `dtype`, `load_s`,
`elapsed_s`, versões (`torch_version`, `torch_cuda`, `transformers_version`,
`python`), normalização aplicada, `label_order`, definição do escore,
sha256 do `chunks.json` e do `source-map.json` (nível do texto normalizado do
manuscrito, `normalization_version`), `counts`, `splits` e, por chunk, `id`,
`source`, `line`, `section`, `text_sha256`, `scored_text_sha256`, `tokens`,
`probs`, `ai_score` e `segments`.

## Aviso

Os escores são diagnósticos não calibrados, não prova de autoria. Nenhum
arquivo de `sqj/`, `article/`, `src/`, `configs`, `data` ou `.venv` do projeto
foi modificado por este trabalho.
