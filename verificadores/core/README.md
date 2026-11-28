# Verificadores de texto do manuscrito SQJ

Execução autocontida, offline e GPU-first de três detectores públicos sobre a
prosa ativa de `sqj/main.tex`:

| Ferramenta | Versão fixada | O que mede |
|---|---|---|
| [AITextJury](https://github.com/YiCQi/AITextJury) | commit `57c4ae32dec314e54be3d78f890329dbc0b3d85e` | estilometria + perplexidade com GPT-2 local |
| [Clarity](https://github.com/roowus/clarity) | commit `99bd33c083046b76b22489ec0eaebb79c84c81ae` | Binoculars com o par Qwen2.5-1.5B base/instruct |
| [ai-detect](https://github.com/houtini-ai/ai-detect) | commit `17609da0caeffff4946ce93ab3e94c3b380a4eb6` | Desklib DeBERTa-v3-large, por sentença |

Nada em `sqj/`, `article/`, `src/`, `configs`, `data` ou `.venv` do projeto foi
alterado. Todo artefato vive em `verificadores/core/` e `verificadores/.runtime/`.

Os escores são medidas consultivas. Não são prova de autoria, não são uma
porcentagem de palavras escritas por IA e não foram calibrados para este
manuscrito.

## Texto auditado

- Arquivo: `verificadores/.runtime/chunks/manuscript.txt`
- SHA-256: `2c33c662aa57c71bba901bdc774a068ef24291064ca31437a0ed4a1e6ecb9bcc`
- 44.940 caracteres, 6.542 palavras, 81 parágrafos
- Proveniência: `verificadores/.runtime/chunks/source-map.json`; os hashes dos
  10 arquivos `.tex` de origem conferem com o registro
- `verify_snapshot.py` revalida o hash do texto e de cada fonte (saída 0)

O extrator original não foi reutilizado porque o template SQJ usa
`\abstract{...}`, enquanto o extrator de referência espera
`\begin{abstract}`. O snapshot já extraído foi tratado como fonte autoritativa
e verificado byte a byte.

## Ambiente

- Python 3.12.12 em `verificadores/.runtime/env-core`
- `torch 2.14.1+cu130`, CUDA 13.0, `transformers 4.57.6`, `tokenizers 0.22.2`
- GPU: NVIDIA GeForce RTX 5060 Ti, 16.310,6 MiB, compute capability 12.0
  (`sm_120`), driver 610.88
- `torch.cuda.is_available() == True`, `torch.cuda.device_count() == 1`
- Cache Hugging Face: `verificadores/.runtime/hf-cache/hub`
- `AITEXTJURY_HOME`: `verificadores/.runtime/aitextjury`
- Modo offline: `HF_HUB_OFFLINE=1` e `TRANSFORMERS_OFFLINE=1` em todas as
  execuções; nenhum texto foi enviado a serviço remoto

Revisões dos modelos presentes no cache local:

| Modelo | Revisão |
|---|---|
| `openai-community/gpt2` | `607a30d783dfa663caf39e06633721c8d4cfcd7e` |
| `Qwen/Qwen2.5-1.5B-Instruct` | `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` |
| `Qwen/Qwen2.5-1.5B` | `8faed761d45a263340a0528343f099c05c9a4323` |
| `desklib/ai-text-detector-v1.01` | `5fdea974cd4287c61674951ec78803aa274e2fb7` |

O `requirements.lock.txt` de referência fixa `torch==2.14.1`. O comando
`uv pip install --torch-backend auto` resolveu essa versão para
`2.14.1+cu130`, sem necessidade de trocar o lock.

## Instalação reproduzível

PowerShell, a partir de `F:\Voxar\HalluCodeDetection`:

```powershell
$env:UV_CACHE_DIR='F:\Voxar\HalluCodeDetection\verificadores\.runtime\uv-cache'

uv venv --python 3.12 verificadores\.runtime\env-core

uv pip install `
  --python verificadores\.runtime\env-core\Scripts\python.exe `
  -r F:\Voxar\scenarioshallucination\article\helpers\requirements.lock.txt `
  --torch-backend auto
```

Confirmação de CUDA:

```powershell
$py='F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-core\Scripts\python.exe'
& $py -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available(), torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))"
```

Saída observada: `2.14.1+cu130 13.0 True NVIDIA GeForce RTX 5060 Ti (12, 0)`.

As fontes fixadas foram copiadas para `verificadores/core/fontes/` sem
alteração. Hash agregado das árvores copiadas (arquivos `.py`, docs e dados,
excluindo `__pycache__`):

| Fonte | Arquivos | SHA-256 da árvore | Igual à origem fixada |
|---|---|---|---|
| `aitextjury` | 75 | `cfd6f737a60402e1e9e215d89e805ed6638d9597e01a2dcc3b8d616ccfc41e50` | sim |
| `clarity` | 28 | `a6df1bacf20497092479be1ec6971f5f20c6a5806ec76b49d3cfd0301de57e47` | sim |
| `ai-detect` | 20 | `fc45f5b24181067e88d31eaba809624583f5c07e94f59eda557ed107dbe89e6f` | sim |

## Comandos de execução

```powershell
$py='F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-core\Scripts\python.exe'
$core='F:\Voxar\HalluCodeDetection\verificadores\core'

# texto completo, três ferramentas, CUDA quando disponível
& $py "$core\run_checks.py" full

# smoke test de um chunk por ferramenta
& $py "$core\run_checks.py" jury     --chunk c011
& $py "$core\run_checks.py" clarity  --chunk c011
& $py "$core\run_checks.py" aidetect --chunk c011

# caminho de fallback em CPU (registrado no log)
& $py "$core\run_checks.py" jury --chunk c011 --device cpu --label cpu-fallback

# validação da proveniência do texto
& $py "$core\verify_snapshot.py"
```

`run_checks.py` inicia um subprocesso por ferramenta, registra stdout/stderr
em `relatorios/<label>/<tool>.log` e grava o JSON bruto e o JSON normalizado.
Se a tentativa em CUDA falhar, ele repete em CPU e registra a tentativa e o
motivo em `attempts`/`fallback_reason`.

## Resultados no texto completo

Execução `full`, device `cuda`, snapshot `2c33c6...bcc`:

| Ferramenta | Tempo (s) | VRAM pico (MB) | Síntese |
|---|---:|---:|---|
| AITextJury | 8,296 | 911,5 | estilometria 0,318 (`likely_human`); perplexidade 0,207, NLL 4,612 nats, perplexidade 100,6 (`likely_human`); consenso 0,2624 (`likely_human`, concordância 1,0) |
| Clarity | 22,205 | 6.120,3 | 41 chunks: 0 `ai`, 13 `uncertain`, 28 `human`; score mínimo 1,0331, médio 1,1352, máximo 1,254; 19 sentenças sinalizadas |
| ai-detect | 11,369 | 944,0 | 59 de 335 sentenças pontuadas como `AI`; 276 `Human`; 11 ignoradas por terem menos de 5 palavras; `model_ai_pct` 30,3 |

Tempos são parede, incluindo carregamento dos modelos. A VRAM é
`torch.cuda.max_memory_allocated()`, portanto não inclui todo o overhead de
contexto CUDA do processo. O primeiro carregamento a frio do Clarity levou
38,8 s no smoke; com o cache de páginas aquecido, o texto completo levou 22,2 s.

### AITextJury

- 39 trechos sinalizados por limiar de sentença: 32 por estilometria
  (`raw_score >= 0,5`) e 7 por baixa perplexidade (`raw_score <= 2,2` nats).
- Maior desvio estilométrico: "Runtime includes exceptions and
  execution-process timeouts; the 30-second limit applies to each launched
  process, not to each test case." (raw 0,626).
- Menor surprisal: "The code is available in the same repository at
  <https://github.com/rubdelima/HalluCodeDetection>." (raw 0,901 nats).
- O consenso é a média de dois detectores não calibrados; ele não substitui
  um veredito de autoria.

### Clarity (Binoculars)

- Nenhum chunk caiu na faixa `ai` (score < 0,905).
- 19 sentenças cruzaram o limiar de sentença, todas no Abstract, entre os
  caracteres 332 e 1.184 do snapshot.
- Menores scores de sentença: "The five-round cap bound 985 and 405 runs; the
  data do not support a claim that either protocol is cheaper or superior."
  (0,768), "Not applicable; the study involved no human participants."
  (0,785) e "Recall falls from 319 to 248 of 343 for the accuracy-oriented
  checkpoint..." (0,815).
- Sentenças curtas podem ser misturadas com vizinhas (`blended=True`) para
  atingir o mínimo de 30 tokens.

### ai-detect (Desklib)

- `model_ai_pct` 30,3 é a média das probabilidades por sentença, não uma
  posterior calibrada do documento. A contagem bruta é 59/335 sentenças com
  `ai_prob >= 0,5` (17,6%).
- Maiores probabilidades: "Binary failure detection uses any error label as an
  alert." (0,961), "The authors declare no competing interests." (0,957) e
  "The 1,243 test candidates are the 11 generator outputs for each of the 113
  test tasks." (0,945).
- Padrões lexicais: 60 ocorrências de `missing_contraction`, 2 de
  `vague_abstraction`.
- Métricas de ritmo: média 19,4 palavras por sentença, desvio 8,8, CV 0,45,
  veredito `somewhat uniform`.

## Smoke tests (chunk `c011`, Introdução)

| Ferramenta | Device | Tempo (s) | VRAM pico (MB) | Resultado |
|---|---|---:|---:|---|
| AITextJury | cuda | 7,106 | 674,0 | estilometria `likely_ai` (0,594), perplexidade `likely_human` (0,131), 1 trecho sinalizado |
| Clarity | cuda | 38,814 | 6.065,6 | 1 chunk `human` (1,1949), 1 sentença sinalizada |
| ai-detect | cuda | 7,121 | 900,8 | `model_ai_pct` 19,7, 0 de 6 sentenças `AI` |

O teste em CPU do AITextJury no mesmo chunk concluiu em 7,076 s, com
`device=cpu` no log, confirmando o caminho de fallback.

## Limitações

1. Escores não calibrados. Nenhuma das três ferramentas produz probabilidade
   de autoria válida para este manuscrito, para este gênero ou para este
   recorte de texto.
2. AITextJury usa GPT-2, um modelo inglês; a estilometria é heurística. O
   adaptador executa `_analyze_sync` na thread principal para evitar o
   travamento de `asyncio.to_thread` observado no host de referência. A
   fórmula do detector não foi alterada.
3. Clarity usa os limiares provisórios do par Qwen2.5-1.5B (0,905 e 1,11),
   calibrados em 10 documentos de IA e 40 humanos. O chunking de 160 palavras
   sem sobreposição difere da janela de 4.096 tokens do upstream e não gera
   probabilidade documental sintética.
4. ai-detect classifica sentenças independentemente, ignora sentenças com
   menos de 5 palavras e não é um detector calibrado no nível do documento.
   Declarações administrativas e frases curtas recebem probabilidades altas.
5. A extração exclui títulos, tabelas, legendas, equações de display,
   notas de rodapé e bibliografia. Os resultados valem para a prosa listada em
   `source-map.json`.
6. Avisos de `pysbd` (`SyntaxWarning`) e o aviso de `torch_dtype` do
   Transformers aparecem nos logs e não afetam os resultados.
7. O Clarity concentrou todas as sentenças sinalizadas no Abstract. Isso é
   um padrão observado neste snapshot, não uma conclusão sobre seções
   específicas nem sobre autoria.

## Artefatos

```text
verificadores/
  core/
    environment.py          caminhos, cache local, modo offline, revisões
    model_checks.py         adaptadores das três APIs reais
    run_checks.py           orquestração, logs, JSON normalizado, sumário
    verify_snapshot.py      prova de hash do texto e das fontes
    fontes/                 cópias fixadas de aitextjury, clarity, ai-detect
    relatorios/
      full/                 execução completa (JSON, JSON bruto, log, summary,
                            environment.json, pip-freeze.txt)
      smoke-jury/           smoke de 1 chunk
      smoke-clarity/
      smoke-aidetect/
      cpu-fallback/         teste do caminho CPU
  .runtime/
    env-core/               Python 3.12 + torch cu130
    hf-cache/hub/           gpt2, Qwen2.5-1.5B, Qwen2.5-1.5B-Instruct, Desklib
    chunks/                 manuscript.txt, chunks.json, source-map.json
    uv-cache/               cache do uv
    aitextjury/             dados de runtime do AITextJury
```

Cada `relatorios/<label>/<tool>.json` contém ferramenta, device, GPU, tempo,
VRAM de pico, hash do texto, escores, estatísticas e trechos sinalizados. O
`<tool>.raw.json` preserva a saída integral do upstream; `<tool>.log` preserva
comando, stdout, stderr e código de saída.
