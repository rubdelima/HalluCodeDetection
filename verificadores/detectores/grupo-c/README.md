# Grupo C — detectores PT-AI-Detector (documento e sentença)

Inferência local, em CUDA, dos dois checkpoints em português do pacote
`ai-text-audit-agent`: `Detecting-ai/pt-ai-detector` (nível documento) e
`Detecting-ai/pt-ai-detector-sent` (nível sentença). Ambos são BERTimbau-base com
`max_position_embeddings = 512`, então o limite de tokens é uma restrição do modelo, não uma
escolha de configuração.

**Escopo linguístico.** O artigo do projeto está em inglês e **não** foi analisado por estes
detectores. Tudo aqui é português: as duas amostras do pacote mais um controle de direção. O
único texto em inglês processado é a amostra `samples/en_short.txt` do próprio pacote, usada como
sonda fora de domínio (seção "Sonda fora de domínio") — ela não é o artigo e o resultado não mede
o artigo.

## Ambiente

`verificadores\.runtime\env-det-c`, Python 3.12.9, criado com `uv`. O cache do uv do perfil do
usuário não é gravável nesta máquina (`Acesso negado` em `sdists-v9\.git`), então o cache do
projeto é usado explicitamente:

```powershell
$env:UV_CACHE_DIR = 'F:\Voxar\HalluCodeDetection\verificadores\.runtime\uv-cache'
uv venv 'F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-det-c' --python 3.12
uv pip install --python 'F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-det-c\Scripts\python.exe' `
  --index-url https://download.pytorch.org/whl/cu130 torch
uv pip install --python 'F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-det-c\Scripts\python.exe' `
  transformers safetensors sentencepiece protobuf
```

Versões instaladas e verificadas (`python -c "import torch, transformers"`):

| item | valor |
|---|---|
| torch | `2.14.1+cu130` |
| runtime CUDA do build | `13.0` |
| `torch.cuda.is_available()` | `True` |
| GPU | `NVIDIA GeForce RTX 5060 Ti`, 16 311 MiB, driver 610.88 |
| transformers | `5.24.1` |
| sentencepiece | `0.2.3` |
| protobuf | `7.36.2` |

Os pesos vêm do cache local `verificadores\.runtime\hf-cache`, com `HF_HUB_OFFLINE=1` e
`TRANSFORMERS_OFFLINE=1` definidos pelo próprio `run.py`; nenhum download ocorre na execução
padrão (`--online` desliga o modo offline).

## Uso

```powershell
$PY  = 'F:\Voxar\HalluCodeDetection\verificadores\.runtime\env-det-c\Scripts\python.exe'
$RUN = 'F:\Voxar\HalluCodeDetection\verificadores\detectores\grupo-c\run.py'
$S   = 'F:\Voxar\scenarioshallucination\.runtime\ai-text-audit-agent\ai-text-audit-agent\samples'
$OUT = 'F:\Voxar\HalluCodeDetection\verificadores\detectores\grupo-c\out'

# documento
& $PY $RUN --detector pt-document --file "$S\pt_short.txt" --out "$OUT\pt-document_short.json" --device cuda:0

# sentença (cada sentença é uma unidade de inferência)
& $PY $RUN --detector pt-sentence --file "$S\pt_short.txt" --out "$OUT\pt-sentence_short.json" --device cuda:0

# lote de trechos
& $PY $RUN --detector pt-sentence --chunks '...\grupo-c\inputs\pt_chunks.json' --out "$OUT\pt-sentence_chunks.json"

# fallback CPU explícito e registrado
& $PY $RUN --detector pt-sentence --file "$S\pt_one_sentence.txt" --device cpu --out "$OUT\pt-sentence_cpu_fallback.json"

# consolidar
& $PY $RUN --summarize --reports (Get-ChildItem "$OUT\pt-*.json" | ForEach-Object FullName) --out "$OUT\resumo.json"
```

`--device` aceita `cuda:0` (padrão), `cpu` ou `auto`. Não existe queda silenciosa para CPU: pedir
`cuda` sem CUDA aborta com mensagem, e `--device cpu` grava `cpu_fallback: true` e
`gpu_verified: false` no relatório.

## Contrato de integridade

- **Sem truncamento silencioso.** Texto acima de 512 tokens é dividido em janelas registradas em
  `windows` e `window_splits`; qualquer unidade maior que o limite é quebrada por palavras e
  contabilizada. O script aborta se alguma janela exceder o limite.
- **Prova de cobertura.** Cada relatório traz `coverage_check` com o SHA-256 do texto de entrada e
  das janelas, ambos calculados **sem espaços**. Se um único caractere de conteúdo se perder, os
  hashes divergem e a execução falha. Nos dez relatórios gerados, os hashes coincidem e
  `windows_over_limit = 0`.
- **Prova de GPU.** `run.py` afirma que todos os parâmetros estão no device pedido, move as entradas
  para o device, chama `torch.cuda.synchronize()` e registra `max_memory_allocated`. `gpu_verified`
  só é `true` quando o device é CUDA **e** todos os parâmetros estão em CUDA.
- **Rótulos.** `config.json` dos dois checkpoints não traz `id2label`; o mapeamento usado é o do
  model card: `0 = human`, `1 = ai`. O score reportado é `softmax(logits)[1] = p(ai)`.

## Resultados

Todos os relatórios estão em `out/`; `out/resumo.json` consolida os dez. Pico de VRAM entre
449,19 MB e 459,64 MB; nenhuma execução passou de 7,2 s.

### `pt-document` (documento, 512 tokens)

| entrada | tokens | janelas | `p_human` | `p_ai` | faixa do card (>0,70) |
|---|---|---|---|---|---|
| `samples/pt_short.txt` | 179 | 1 | 1,000000 | 0,000000 | human |
| `samples/pt_one_sentence.txt` | 14 | 1 | 1,000000 | 0,000000 | human |
| `controles/pt_ai_direction_control.txt` | 161 | 1 | 0,000000 | 1,000000 | ai |

### `pt-sentence` (sentença, 512 tokens)

`pt_short.txt` gera 8 sentenças (17 a 33 tokens). Probabilidades `p_ai` por sentença:
0,000055 · 0,000021 · 0,000667 · 0,003321 · 0,000651 · 0,000310 · 0,000010 · 0,000255.

| entrada | sentenças | `p_ai` médio | mín | máx | fração ≥ 0,70 |
|---|---|---|---|---|---|
| `pt_short.txt` | 8 | 0,000661 | 0,000010 | 0,003321 | 0,00 |
| `pt_one_sentence.txt` | 1 | 0,000346 | 0,000346 | 0,000346 | 0,00 |
| controle de direção | 6 | 0,999744 | 0,998995 | 0,999998 | 1,00 |

### Lote `inputs/pt_chunks.json`

As três entradas do lote reproduzem os mesmos valores obtidos por `--file`, o que confirma que a
interface `--chunks` não altera o cálculo: `pt_short` 0,000000/0,000661, `pt_one_sentence`
0,000000/0,000346 e o controle 1,000000/0,999744 (`pt-document`/`pt-sentence`).

### Fallback CPU

`pt-sentence` em `--device cpu` devolve `p_ai = 0,000346` para `pt_one_sentence.txt`, idêntico ao
run em CUDA, com `device: "cpu"`, `cpu_fallback: true`, `gpu_verified: false` e
`peak_vram_mb: null`. A GPU não é necessária para o resultado, apenas para o custo.

### Sonda fora de domínio (inglês)

`samples/en_short.txt` (338 tokens) em `pt-document`: `p_ai = 0,000000`; em `pt-sentence`, 8
sentenças com `p_ai` médio 0,000006 (máx 0,000033). Os dois modelos foram treinados em português,
então esses números **não** são medição de nada: servem para mostrar que o classificador
responde de forma saturada mesmo em texto que não é do seu domínio. O artigo é em inglês e não
foi submetido a estes detectores.

## Controle de direção — o que ele prova e o que não prova

`controles/pt_ai_direction_control.txt` é um parágrafo em português escrito com marcas ostensivas
de texto gerado (conectivos de enchimento, generalidade, tríade final), redigido aqui apenas para
verificar o **sentido** dos rótulos. Ele separa claramente os dois lados: 1,000000 contra
0,000000 no nível documento e 0,9997 contra 0,0007 no nível sentença.

Ele **não** é calibração. Com duas entradas por lado e um controle construído para ser óbvio, não
há base para estimar limiar, acurácia ou taxa de falso positivo. O `pt_short.txt`, por sua vez, é
uma amostra funcional do pacote: `KNOWN_ISSUES.md:10` diz que os exemplos "não são benchmarks e
não validam métricas de detecção".

## Limitações registradas

- A saturação em 0,000000 e 1,000000 nos dois extremos indica confiança alta do classificador;
  não indica probabilidade real de autoria. Os escores são diagnósticos não calibrados.
- `pt_short.txt` tem 179 tokens e não testa o limite de 512. Para exercitar a quebra de janelas
  seria preciso um documento PT com mais de 512 tokens; o caminho existe (`--max-tokens` e as
  janelas registradas), mas não foi exercitado com um texto longo real.
- Os checkpoints são **CC BY-NC 4.0** (`GUIA_INSTALACAO_GPU.md:31-32,42`): uso não comercial.
- Os cinco componentes que não puderam ser instalados estão em `BLOQUEIOS.md`, com arquivo e linha
  de evidência.

## Arquivos

| caminho | conteúdo |
|---|---|
| `run.py` | runner dos dois detectores, com janelas, prova de cobertura e device explícito |
| `controles/pt_ai_direction_control.txt` | controle de direção dos rótulos |
| `inputs/pt_chunks.json` | lote com as três entradas PT |
| `out/*.json` | dez relatórios + `resumo.json` |
| `BLOQUEIOS.md` | bloqueios com evidência local |
