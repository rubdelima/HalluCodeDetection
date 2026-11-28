# Detectores grupo B — ConPara, DetectorScope e WaveDetect

Execução dos três detectores de texto gerado por IA sobre os 85 chunks de prosa
ativa do manuscrito (`verificadores/.runtime/chunks/chunks.json`), com CUDA como
primeira opção e fallback de device explícito e registrado.

Nada foi escrito fora de `verificadores/detectores/grupo-b/` e
`verificadores/.runtime/`. `sqj/`, `article/`, `src/`, `config*.yaml`, `data/` e
`.venv` não foram tocados.

> Escores de detector são **diagnóstico não calibrado**, nunca prova de autoria.
> Não reescrever o texto para "passar" em detector.

## Ambiente

| Item | Valor |
|---|---|
| Python | 3.12.9 (`verificadores/.runtime/env-det-b`) |
| PyTorch | 2.10.0+cu130 (CUDA 13.0) |
| transformers | 4.57.6 |
| GPU | NVIDIA GeForce RTX 5060 Ti, 16 GB (15,93 GiB), sm_120 |
| Driver | 610.88 |
| Cache HF | `verificadores/.runtime/hf-cache/hub` (offline por padrão) |

Criação (idempotente):

```powershell
$env:UV_CACHE_DIR = "F:\Voxar\HalluCodeDetection\verificadores\.runtime\uv-cache"
$env:HF_HOME     = "F:\Voxar\HalluCodeDetection\verificadores\.runtime\hf-cache"
$env:HF_HUB_CACHE = "$env:HF_HOME\hub"
Set-Location F:\Voxar\HalluCodeDetection

uv venv --python 3.12 "verificadores\.runtime\env-det-b"
$py = "verificadores\.runtime\env-det-b\Scripts\python.exe"

# torch CUDA 13.0 (Blackwell/sm_120)
uv pip install --python $py --index-url https://download.pytorch.org/whl/cu130 "torch>=2.9,<2.11"

# restante (PyPI)
uv pip install --python $py "transformers==4.57.6" "accelerate>=1.10" "safetensors>=0.4.3" `
  "scikit-learn>=1.7" "xgboost>=3.2,<4" "numpy>=2,<3" "scipy>=1.15" "huggingface_hub>=0.34" `
  sentencepiece protobuf tqdm
```

Dependências lidas dos repos antes de instalar:

- `repos/deberta-conpara/requirements.txt` — `torch>=2.0`, `transformers>=4.35,<5`,
  `sentencepiece`, `huggingface_hub`, `numpy`. Na prática `src/conpara.py` só importa
  `numpy`, `torch` e `transformers` (o `features.py`, que puxa GPT-2/scipy, não é
  usado pelo caminho de inferência).
- `repos/detectorscope/pyproject.toml` — `huggingface_hub>=0.34`, `safetensors>=0.4.3`,
  `torch>=2.6,<3`, `transformers>=4.57,<6`; extras `xgboost~=3.2`, `scikit-learn`, `scipy`.
- `repos/wavedetect/requirements.txt` — pinado em `torch==2.9.0`/`transformers==4.57.1`;
  o caminho de inferência usado (`wavedetect_hf.py`) só precisa de `torch` e
  `transformers` (sem `einops`, `datasets`, `openai`).

Os três repos foram copiados para `repos/` (`deberta-conpara`, `detectorscope`,
`wavedetect`), sem `.git` nem `__pycache__`.

## API real usada (não inventada)

**ConPara** — `repos/deberta-conpara/src/conpara.py`

- `class ConPara` (linha 84); `ConPara.from_pretrained(path=None, device=None,
  repo_id="SES-Lab-OTH/deberta-conpara", filename="rawguard.pt",
  use_fast_tokenizer=True)`.
- `score(texts, batch_size=16, normalise_input=True)` → `np.ndarray` de margens
  `logit[ai] - logit[human]`; `predict(texts, threshold=None)` → `list[bool]`;
  `band(texts)` → rótulos verbais; `threshold` = `threshold_margin` do checkpoint.
- Arquitetura: `DeBERTa-v3-large → CLS → Linear(1024,512) → GELU → Dropout →
  Linear(512,2)`, `max_length=512`, backbone `microsoft/deberta-v3-large`
  (tokenizer do cache: `spm.model` + `tokenizer_config.json`; `tokenizer.json`
  ausente, então o fast tokenizer é construído convertendo o sentencepiece).

**DetectorScope** — `repos/detectorscope/detectorscope/`

- `from detectorscope import AuditableDetector` (`__init__.py`).
- `from_pretrained` vem de `huggingface_hub.PyTorchModelHubMixin` e **aceita
  diretório local** (`_from_pretrained`: `if os.path.isdir(model_id)` →
  `model.safetensors` da raiz). O construtor é
  `AuditableDetector(base_model, hook_points, d_model=2304, d_sae=16384,
  head="logreg", tau=0.85, torch_dtype=None)`; com `base_model=None` o
  `_from_pretrained` do pacote carrega `<snapshot>/extractor`.
- `det(text)` (→ `forward`) devolve `Detection` com `logit`, `p_ai`
  (`sigmoid(logit)`), `label` (`ai`/`human` no threshold do head), `bias`,
  `residual` e `features` (`id`, `importance`, `description`).
- Config local: `hook_points = [model.layers.8, .14, .18, .23]`,
  `head = logreg`, `tau = 0.85`; extractor é Gemma-2-2B (`Gemma2ForSequenceClassification`,
  26 camadas, hidden 2304).

**WaveDetect** — snapshot `c4d72102…/wavedetect_hf.py`

- `class WaveDetectPredictor` (linha 110):
  `WaveDetectPredictor(model_dir, device=None, max_length=1024)`; `.predict(text)`
  → `{"label": int, "label_name": "ai_generated"|"human", "ai_score": float}`.
- Constrói o LM causal a partir do `config.json` do snapshot (qwen2,
  `hidden_size=896`, 24 camadas, vocab 151936) + `WaveletTransform` (Morlet, 16
  escalas) + `ResNet18`, e carrega `wavedetect_all.bin`.

## Como rodar

```powershell
# tudo (85 chunks, três detectores + resumo)
powershell -ExecutionPolicy Bypass -File verificadores\detectores\grupo-b\run_all.ps1

# um detector
$py = "F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-det-b\Scripts\python.exe"
Set-Location F:\Voxar\HalluCodeDetection\verificadores\detectores\grupo-b

& $py run.py --detector conpara       --chunks ..\..\.runtime\chunks\chunks.json --out ..\..\.runtime\relatorios --bands
& $py run.py --detector detectorscope --chunks ..\..\.runtime\chunks\chunks.json --out ..\..\.runtime\relatorios
& $py run.py --detector wavedetect    --chunks ..\..\.runtime\chunks\chunks.json --out ..\..\.runtime\relatorios

# resumo e concordância
& $py run.py --summarize --out resumo.json --relatorios ..\..\.runtime\relatorios
& $py comparar.py --json concordancia.json
```

Flags de `run.py`: `--device auto|cuda|cpu`, `--dtype float32|bfloat16|float16`,
`--model` (snapshot/checkpoint local), `--limit N` (smoke), `--bands`
(bandas verbais do ConPara), `--allow-download` (default é offline puro),
`--batch-size` (ConPara). `--out` aceita diretório (grava
`<out>/<detector>/<timestamp>.json`) ou caminho `.json` exato.

Saída por execução: `verificadores/.runtime/relatorios/<detector>/<timestamp>.json`
com `device`, `device_reason`, `device_attempts`, `gpu`, `gpu_verified`,
`peak_vram_mb`, `dtype`, tempos, `chunks_sha256` (arquivo), `text_sha256` (texto
auditado), `model_artifacts` (sha256 + manifesto) e um registro por chunk
(score, label, flag e, no DetectorScope, as 8 features de maior |importância|).

## Resultados (85 chunks, 44.775 caracteres)

`text_sha256 = bb8617a6b3cf68df39d5bfcc6178d8f70baeed1a6293f78d61d788f247e9f3ff`

| Detector | Device | dtype | VRAM pico | load | score | total | flags nativos | ≥ 0,5 | média (escala do score) |
|---|---|---|---|---|---|---|---|---|---|
| conpara | cuda | float32 | 2.437 MB (res. 2.632) | 9,6 s | 2,9 s | 15,2 s | **4** | 12 | margem −6,193 (mediana −8,236; máx 8,734) |
| detectorscope | cuda | bfloat16 | 6.251 MB (res. 6.636) | 39,5 s | 8,2 s | 47,7 s | **0** | 0 | P(ai) 0,241 (mediana 0,239; máx 0,370) |
| wavedetect | cuda | bfloat16 | 1.148 MB (res. 1.458) | 39,0 s | 7,1 s | 46,1 s | **9** | 9 | ai_score 0,224 (mediana 0,143; máx 0,966) |

- Relatórios: `relatorios/conpara/20261127T214120Z.json`,
  `relatorios/detectorscope/20261127T214214Z.json`,
  `relatorios/wavedetect/20261127T214310Z.json`.
- Threshold do ConPara: **2,9424** (`threshold_margin` do checkpoint), por isso
  4 flags nativos; a coluna "≥ 0,5" é só comparação de escala, não decisão.
- DetectorScope: nenhum chunk cruzou o threshold do head logístico (τ = 0,85);
  todas as decisões foram `human`, com P(ai) entre 0,131 e 0,370 e 12,4 features
  ativas por chunk em média.
- WaveDetect: 9/85 = 10,6% marcados, com dois casos quase certos
  (`c005` Introduction 0,966; `c080` Author contributions 0,951), quatro acima de
  0,7 e três na faixa 0,5–0,6 (`c048` 0,576; `c044` 0,539; `c006` 0,508).

A coluna "total" é o `total_seconds` do relatório (do início do load ao fim da
pontuação); o `elapsed_s` do `resumo.json` é o `wall_seconds`, que inclui imports,
probe de device e hash dos artefatos (ConPara 18,6 s; DetectorScope 47,8 s;
WaveDetect 49,3 s).

### Concordância (`concordancia.json`)

| Nº de detectores que marcaram o mesmo chunk | Chunks |
|---|---|
| 0 | 73 |
| 1 | 11 |
| 2 | 1 (`c080`) |

- ConPara marcou `c030, c034, c035, c080`; WaveDetect marcou
  `c005, c006, c025, c026, c037, c044, c048, c057, c080`; DetectorScope, nenhum.
- Único acordo entre dois detectores: `c080` ("Author contributions"), marcado
  por ConPara (margem 6,29) e WaveDetect (0,951).
- Por seção, os flags se concentram em Introduction (2), RQ1 (2),
  RQ2 (1), Specialized Detector Training (2 de 5 chunks) e Evaluation (2).

## Limitações

1. **Escalas diferentes.** ConPara devolve margem de logito ilimitada, DetectorScope
   devolve logit/P(ai) de um head linear sobre features SAE, WaveDetect devolve
   softmax de duas classes. Só `flags` e ranking são comparáveis entre detectores;
   médias não são.
2. **DetectorScope exigiu bf16.** O extractor em fp32 ocupa ~10,4 GB num GPU de
   15,93 GiB com ~2,1 GB já em uso. A cadeia implementada é
   `bfloat16 → float16 → dtype do checkpoint (fp32) → CPU`; bf16 coube (pico
   6,25 GB), então fp16 e fp32 **não foram executados**. `device_map` não é
   suportado: `HFExtractor` faz `model.to(device)` internamente. O fallback de CPU
   existe e força `torch.cuda.is_available=False` apenas durante o load, porque o
   extractor escolhe o device por essa função; não foi necessário nesta execução.
3. **Domínio.** DetectorScope foi treinado em peer review GPT-4o; a prosa do
   manuscrito é de outro domínio, e o head ficou sempre do lado `human`. Um zero
   aqui não é atestado de autoria humana: é o comportamento do detector fora de
   sua distribuição.
4. **ConPara tokenizer.** O cache local de `microsoft/deberta-v3-large` não tem
   `tokenizer.json`; o fast tokenizer é convertido de `spm.model`, com o aviso do
   transformers sobre byte-fallback. `use_fast_tokenizer=True` funcionou
   (registrado em `tokenizer_attempts`); há fallback para o tokenizer lento.
   `predict()` re-pontua internamente: o relatório confere `predict` contra
   `score > threshold` e registra `predict_score_mismatches` (0 nesta execução).
5. **WaveDetect** não faz batching (um forward por chunk) e usa `max_length=1024`;
   o maior chunk tem 1.056 caracteres, então não houve truncamento. O LM embutido
   segue o `config.json` do snapshot (qwen2, hidden 896), não os Qwen2.5-1.5B do
   cache.
6. **Hash de pesos.** Arquivos acima de 64 MB entram no `model_artifacts` pelo
   tamanho, sem sha256 completo (`rawguard.pt` 1,66 GB, três shards do extractor,
   `model.safetensors` das SAEs 1,21 GB, `wavedetect_all.bin` 0,94 GB);
   `manifest_sha256` amarra a lista inteira, e os arquivos pequenos
   (`features.jsonl`, head, configs, `wavedetect_hf.py`) têm sha256 completo.
7. **Offline.** `HF_HUB_OFFLINE=1`/`TRANSFORMERS_OFFLINE=1` por padrão; tudo veio
   do cache local. Use `--allow-download` só se for necessário baixar algo.
8. **Sem inferência de autoria.** Flags isolados não sustentam nenhuma afirmação
   sobre quem escreveu o texto; use como triagem de revisão, junto com o ProseQA e
   a leitura humana.

## Arquivos

| Arquivo | Papel |
|---|---|
| `run.py` | executa os três detectores, escreve os relatórios e monta o resumo |
| `run_all.ps1` | roda os três + `--summarize` com o ambiente e o cache corretos |
| `comparar.py` | cruza os flags por chunk e grava `concordancia.json` |
| `resumo.json` | nº de flags, ≥ 0,5, médias, device/VRAM, tempos, dtype, sha256 |
| `concordancia.json` | tabela por chunk + concordância entre detectores |
| `repos/` | cópias dos três repositórios usados |
