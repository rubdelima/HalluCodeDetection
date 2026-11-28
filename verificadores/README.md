# Verificadores de texto (importados do projeto ScenarioHallucinations)

Esta pasta reúne, de forma autocontida, as dependências dos verificadores usados no
projeto `ScenarioHallucinations` para auditar prosa acadêmica e sinalizar padrões de
texto gerado por IA. O objetivo é permitir a revisão editorial do manuscrito em
`sqj/` sem alterar o artigo, o código de pesquisa ou os dados congelados.

## Regras

- **Não alterar** `sqj/`, `article/`, `src/`, `config*.yaml`, `data/` nem resultados.
  Todo trabalho novo fica em `verificadores/`.
- Inferência usa **CUDA quando disponível**; CPU é apenas fallback registrado no log.
  Não instalar builds `+cpu` por padrão.
- Escores de detector são **diagnóstico não calibrado**, nunca prova de autoria.
  Não reescrever texto para "passar" em detector.
- Ambientes, fontes e cache de modelos ficam em `verificadores/.runtime/` (ignorado
  pelo Git). Scripts, achados e relatórios ficam versionáveis.

## Layout

```
verificadores/
  comum/extract_manuscript.py   # extrai prosa ativa de sqj/main.tex e gera chunks
  core/                         # ProseQA, AITextJury, Clarity, ai-detect, Vale
  detectores/                   # ModernBERT, GPTTrace, Tropa, PT, ConPara, DetectorScope, WaveDetect
  contexto/                     # contexto do artigo, guias condensados, status
  .runtime/                     # envs Python, fontes pinadas, cache HF, chunks, relatórios
```

## Ambiente

- Python 3.12 via `uv`. Definir sempre `UV_CACHE_DIR` local para evitar o cache do usuário.
- `HF_HOME` / `HF_HUB_CACHE` apontam para `verificadores/.runtime/hf-cache`.
- Modelos públicos já copiados do laboratório anterior; usar `local_files_only` quando possível.
- Chunks compartilhados: `verificadores/.runtime/chunks/chunks.json` (85 chunks, 6.542 palavras).

## Entrada compartilhada

```powershell
verificadores\.runtime\env-tools\Scripts\python.exe `
  verificadores\comum\extract_manuscript.py sqj\main.tex `
  --output verificadores\.runtime\chunks
```

## Verificadores

### Escrita / estilo (não são detectores de autoria)

| ID | Ferramenta | Papel |
|---|---|---|
| `proseqa` | ProseQA (DSH) | rubrica determinística anti-slop, score 0-100, frases sinalizadas |
| `vale` | Vale + regras acadêmicas | enchimento, prolixidade, frases longas |
| `aitextjury` | AITextJury | estilometria + perplexidade GPT-2 |
| `clarity` | Clarity (Binoculars) | razão de perplexidade Qwen2.5-1.5B base/instruct |
| `ai-detect` | Desklib DeBERTa-v3 | score por sentença e sugestões |

### Detectores de texto gerado por IA

| ID | Modelo | Observação |
|---|---|---|
| `modernbert` | GeorgeDrayson/modernbert-ai-detection-raid-mage | classificador EN |
| `gpttrace` | nakas/gpttrace-v5-1b | requer normalizador oficial do repo |
| `tropa` | wasitaigeneratedcom/tropa-mini-ai-text-detector | 4 classes; fora do domínio |
| `pt-document` | Detecting-ai/pt-ai-detector | documento PT |
| `pt-sentence` | Detecting-ai/pt-ai-detector-sent | sentença PT |
| `conpara` | SES-Lab-OTH/deberta-conpara | margem de IA |
| `detectorscope` | liamdugan/detector-scope-peer-review-gpt4o | features auditáveis |
| `wavedetect` | KaitongQin/WaveDetect | wavelet + CNN |

Bloqueados por dependência externa (documentar, não fingir sucesso): MELD (gated),
LAPD (Llama gated/multi-GPU), Fast-DetectGPT (LM de scoring), MGT-Eval (harness),
revisor Qwen3-8B/vLLM (WSL2).

## Saída

Cada detector grava `verificadores/.runtime/relatorios/<id>/<timestamp>.json` com:
`detector`, `device`, `gpu`, `peak_vram_mb`, `chunks` (id, tokens, score/label),
`warning`, e o `sha256` do texto auditado.
