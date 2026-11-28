# Bloqueios do pacote `ai-text-audit-agent` nesta máquina

**Máquina:** Windows, NVIDIA GeForce RTX 5060 Ti com 16 311 MiB, driver 610.88, Python 3.12.9.
**Data da verificação:** 2026-11-27.
**Escopo:** somente os componentes que não puderam ser instalados ou executados. Os dois
detectores em português, `pt-document` e `pt-sentence`, não estão nesta lista: rodaram em CUDA e
estão documentados no `README.md`.

Regra de evidência aplicada: cada bloqueio cita arquivo e linha locais. Onde a evidência é uma
consulta de rede, o comando e o código HTTP aparecem no texto. Nenhum bloqueio foi declarado por
suposição. Quando a premissa inicial não se confirmou, o texto diz isso de forma explícita, como
acontece com Fast-DetectGPT e com o backend HF do MGT-Eval.

## Resumo

| Componente | Status | Razão exata |
|---|---|---|
| MELD | `requires_auth` | Pesos sob gate; download com o token local retorna 403 |
| LAPD | `blocked_env` | Exige par base+instruct Llama-2 sob gate manual, Python 3.10 e cerca de 28 GB em fp16 |
| Fast-DetectGPT | `blocked_env` | Fixa `transformers==4.28.1` e exige LM de scoring de 7B; `falcon-7b` é baixável, mas fica fora do ambiente atual |
| MGT-Eval | `blocked_env` | É harness com backend e frontend, cerca de 200 pins e `torch==2.9.0+cu128`; não é detector avulso |
| Revisor Qwen3-8B via vLLM | `blocked_runtime` | vLLM não publica wheel Windows, apenas manylinux e sdist; o Qwen3-8B em si é baixável |

## 1. MELD: checkpoint com gate obrigatório

**O que é.** Classificador próprio de 1B parâmetros, publicado como `anon-review-meld-2026/meld`,
distribuído como código em `meld.py` e `meld_config.json` em vez de `AutoModel`. Produz scores a
partir de `score_offsets` calibrados para 1% de FPR, com recomendação de entradas de pelo menos
100 palavras.

**Por que bloqueia.** O repositório é gated e a licença MIT do modelo vem acompanhada de um acordo
de compartilhamento de dados que precisa ser aceito manualmente no navegador. O token local existe,
mas não tem autorização para esse repositório.

**Evidência local.**
- `GUIA_INSTALACAO_GPU.md:35`: a coluna de observações diz "Gated: usuário deve aceitar termos e
  autenticar; não é `pipeline()` nem `AutoModel`".
- `GUIA_INSTALACAO_GPU.md:180-194`, seção "4.3 MELD": exige aceite no navegador e `hf auth login`,
  proíbe token em chat ou log, e só então permite `hf download anon-review-meld-2026/meld`. A linha
  194 manda registrar `requires_auth` quando o acesso não existe e proíbe contornar por mirror não
  oficial.
- `install_status.json:13`: `"meld": "requires_auth"`.
- Cache local: nenhum diretório `models--anon-review-meld-2026--*` em
  `verificadores\.runtime\hf-cache\hub`, e nenhum `meld*.py` sob
  `F:\Voxar\scenarioshallucination\.runtime`.
- Consulta de rede feita com o token do arquivo `~/.cache/huggingface/token`, sem imprimir o
  valor:

  | verificação | resultado |
  |---|---|
  | `GET /api/models/anon-review-meld-2026/meld` | 200, `gated: "auto"` |
  | `HEAD /anon-review-meld-2026/meld/resolve/main/config.json` | 403 Forbidden |

  O 200 no endpoint de metadados mostra que a descrição do repositório é pública. O 403 no
  endpoint de arquivo é o bloqueio efetivo de download.

**Requisitos para habilitar.**
1. O usuário aceita os termos e o acordo de dados na página do modelo, autenticado na própria
   conta.
2. O token local é renovado e `resolve/main` passa a responder 200.
3. Ambiente dedicado em Python 3.11, como o guia sugere, com download dos arquivos e leitura de
   `meld.py` para adaptar a chamada a CUDA explícita, já que não há `pipeline()`.
4. A VRAM só deve ser medida e `gpu_verified` só deve ser marcado depois de uma inferência real.

## 2. LAPD: Llama-2 com gate, Python 3.10 e múltiplas GPUs

**O que é.** Método de detecção com base em razão de verossimilhança entre um modelo base e o seu
correspondente alinhado ou instruct. Calcula likelihoods token a token sob os dois modelos e
compara. Não é classificador treinado: depende do par de LMs.

**Por que bloqueia.** Três condições independentes, todas verificadas localmente:
1. os modelos default são Llama-2-7B e Llama-2-7B-Instruct, com gate manual e resposta 403 no
   download;
2. o ambiente dos autores é Python 3.10, incompatível com o Python 3.12.9 usado aqui;
3. manter dois LMs de 7B em fp16 ao mesmo tempo pede cerca de 28 GB de VRAM, ou 2 × 14 GB, acima
   dos 16,3 GB da placa.

**Evidência local.**
- `repos\lapd\README.md:36-37`: passos 1 e 2 do método, "Computes token-level likelihoods under a
  base model" e "under the corresponding aligned or instruction-tuned model".
- `repos\lapd\README.md:50-53`: "Create a Python 3.10 environment first" e
  `conda create -n lapd python=3.10`.
- `repos\lapd\README.md:69-71` e `:78-84`: defaults `--base_model llama2-7b`,
  `--instruct_model llama2-7b-instruct` e `--sampling_model llama2-7b`.
- `repos\lapd\README.md:113` lista o baseline `rai_double_gpu`; `:154` descreve
  `lapd_multi_gpu.py` como "Multi-GPU LAPD variant"; `:140-141` e `:172-175` mostram que o cache
  esperado é `./cache/llama-2-7b` e `./cache/llama-2-7b-instruct`.
- `repos\lapd\method\model.py:24-28`: aliases `llama2-7b` para `local.llama-2-7b`,
  `llama2-7b-instruct` para `local.Llama-2-7b-instruct` e `llama3.1-8b` para
  `local.Meta-Llama-3.1-8B`.
- `repos\lapd\method\model.py:54,75,81`: todos os carregamentos usam `device_map` com
  `torch_dtype: torch.float16`, o que sustenta a conta de VRAM acima.
- `repos\lapd\requirements.txt:1`: `torch==2.7.1+cu118`; linha 3: `transformers==4.56.2`. O
  ambiente do grupo C usa `torch 2.14.1+cu130` e `transformers 5.24.1`.
- Cache local: nenhum `models--meta-llama--*` em `verificadores\.runtime\hf-cache\hub`.
- Consulta de rede: `HEAD /meta-llama/Llama-2-7b-hf/resolve/main/config.json` devolveu 403, e os
  metadados indicam `gated: "manual"`.

**Requisitos para habilitar.**
1. Aprovação manual do acesso Llama-2, e também de `meta-llama/Meta-Llama-3.1-8B` para a variante
   3.1, ambas sob 403 na verificação.
2. Ambiente separado em Python 3.10 com `torch 2.7.1+cu118`; o driver 610.88 retrocompatibiliza a
   runtime cu118.
3. Estratégia de memória com quantização em 4 ou 8 bits, ou `device_map` com offload, registrando
   que o offload altera a semântica de tempo e de likelihood.
4. Recalibração de limiares, porque o método é sensível ao par de modelos, como registra
   `README.md:46` com a expressão "model-pair sensitivity".

## 3. Fast-DetectGPT: LM de scoring de 7B e pin de Transformers

**O que é.** Detector estatístico white-box ou black-box que compara a probabilidade de um texto
sob um LM de scoring com a de amostras geradas por um LM de sampling, usando constantes de
calibração `mu0`, `sigma0`, `mu1` e `sigma1` por par de modelos. Não existe classificador neural
binário: a saída é um z-score convertido em probabilidade.

**Por que bloqueia.** Cabe uma correção à premissa inicial: não há bloqueio de gating para o modelo
original. `tiiuae/falcon-7b` responde 200 no download, então o default histórico do repositório é
acessível. O bloqueio real nesta máquina é de ambiente, em três frentes:
- `requirements.txt` fixa `transformers==4.28.1`, contra `5.24.1` no ambiente do grupo C, e
  `datasets==2.12.0`, o que exige um ambiente isolado próprio;
- o método precisa de um LM de 7B como scoring e de um par de sampling com constantes de
  calibração específicas; usar um LM pequeno já em cache, como `Qwen2.5-1.5B`, invalidaria as
  constantes publicadas;
- os modelos recomendados na versão atual são Llama3-8B e Instruct, que estão sob gate manual com
  resposta 403.

**Evidência local.**
- `repos\fast-detect-gpt\README.md:9` e `:13`: o README afirma que Llama3-8B e
  Llama3-8B-Instruct "substantially outperforms falcon-7b/falcon-7b-instruct", e a linha 13 ordena
  "Llama3-8B > falcon-7b >> gpt-j-6B/gpt-neo-2.7B".
- `repos\fast-detect-gpt\README.md:46`: "our experiments are run on 1 GPU of Tesla A100 with 80G
  memory"; a linha 53 diz que os defaults de sampling e scoring são ambos `gpt-neo-2.7B`.
- `repos\fast-detect-gpt\scripts\local_infer.py:104`: `--sampling_model_name` tem default
  `"falcon-7b"`.
- `repos\fast-detect-gpt\scripts\local_infer.py:42-49`: constantes por par, entre elas
  `'falcon-7b_falcon-7b-instruct'` com `mu0 -0.0707`, `sigma0 0.9520`, `mu1 2.9306` e
  `sigma1 1.9039`. A linha 51 monta a chave como
  `f'{sampling_model_name}_{scoring_model_name}'`, de modo que trocar o par sem reestimar quebra o
  método.
- `repos\fast-detect-gpt\requirements.txt:3-4`: `transformers==4.28.1` e `datasets==2.12.0`.
- Cache local: nenhum `*falcon*`, `*gpt-j*` ou `*neo*`; há apenas `gpt2` e `Qwen2.5-1.5B` com a
  variante Instruct.
- Consulta de rede: `tiiuae/falcon-7b` devolveu 200 e é baixável;
  `meta-llama/Meta-Llama-3.1-8B` devolveu 403.

**Requisitos para habilitar.**
1. Ambiente isolado em Python 3.10 com `transformers==4.28.1` e torch compatível com cu118 ou
   cu121.
2. Download de `falcon-7b` e `falcon-7b-instruct`, cerca de 14 GB cada em fp16, ou obtenção de
   acesso ao Llama3-8B.
3. Manutenção das constantes `mu` e `sigma` do par efetivamente usado, ou reestimação documentada.
4. Declaração, no relatório, de que a saída é z-score ou probabilidade calibrada por par, não
   probabilidade de autoria.

## 4. MGT-Eval: harness de avaliação com múltiplos ambientes

**O que é.** Plataforma de avaliação comparativa com backend, frontend, CLI e resultados de
calibração, que despacha diversos métodos de detecção. Não é detector único: o valor dele está em
orquestrar e comparar métodos.

**Por que bloqueia.** Pela própria natureza. Instalar o harness significa montar uma aplicação com
servidor, autenticação de admin, `JWT_SECRET` e banco de resultados, e não apenas rodar um modelo.
O `environment.yml` descreve um Python 3.12.12 próprio com `torch==2.9.0+cu128`, `vllm==0.12.0`,
`flashinfer-python`, `cupy-cuda12x` e `openai==2.16.0`, somando mais de 200 pins. O
`requirements.txt` é um `pip freeze` completo desse ambiente. Uma ressalva honesta: o vLLM é
opcional no backend HF, com `--use_vllm` em 0 por default, então o harness não é impossível no
Windows por causa do vLLM. O bloqueio vem do custo de instalação e do conflito de ambiente.

**Evidência local.**
- `repos\mgt-eval\environment.yml:1`: `name: mgteval`; linha 31: `python=3.12.12`; linhas 203-205:
  `torch==2.9.0+cu128`, `torchaudio` e `torchvision`; linha 216: `vllm==0.12.0`; linha 86:
  `flashinfer-python==0.5.3`; linha 68: `cuda-python==13.1.1`; linha 148: `openai==2.16.0`.
- `repos\mgt-eval\requirements.txt:1-25`: `accelerate==1.12.0`, `cupy-cuda12x==13.6.0`,
  `compressed-tensors==0.12.2` e outros, num freeze integral incompatível com o ambiente do
  grupo C.
- `repos\mgt-eval\README.md:95-103`: setup por conda com `python=3.12`; linhas 128-133: setup
  alternativo por `venv`. São dois caminhos de ambiente documentados, ambos completos.
- `repos\mgt-eval\cli.py:1005-1011`: `--use_vllm` com default 0 e as opções `--vllm_*`; a linha
  1005 traz o comentário "vLLM (optional for local HF backend)".
- `repos\mgt-eval\cli_helpers.py:925-926`: aviso "vLLM enabled with HF backend - this is
  expected".
- `repos\mgt-eval\.env` existe e declara `HF_TOKEN`, `JWT_SECRET`, `ADMIN_PASSWORD`,
  `ADMIN_PASSWORD_HASH`, `ALLOWED_ORIGINS` e `CSP_CONNECT_SRC` entre outras chaves. Apenas os nomes
  foram lidos; os valores não foram transcritos.
- A listagem do diretório traz seis subdiretórios e dez arquivos no topo, entre eles `backend/`,
  `frontend/`, `calibration_results/`, `start_dev.sh` e `workflow.png`.

**Requisitos para habilitar.**
1. Ambiente dedicado por conda em Python 3.12.12, sem compartilhar com os detectores do grupo C.
2. Definição do backend antes da instalação: HF puro, sem vLLM, é o único caminho realista no
   Windows.
3. Configuração de `.env` com segredos próprios, sem reutilizar os valores do pacote, e servidor
   restrito a loopback.
4. Declaração de que o resultado é comparação entre métodos dentro do harness, não score de
   autoria.

## 5. Revisor científico Qwen3-8B via vLLM

**O que é.** Revisor editorial local que aponta problemas de clareza, evidência, estrutura e
estilo, com prompt em `prompts/revisor_cientifico.md`. Não é detector de autoria e não deve
orientar evasão de detector.

**Por que bloqueia.** O runtime proposto é vLLM, e o vLLM não publica wheel para Windows. A
resolução de dependências feita aqui confirma o quadro: para todas as versões candidatas, o único
artefato compatível é o sdist `vllm-0.34.0.tar.gz` ou wheels `manylinux_2_28_aarch64`, sem wheel
`win_amd64`. Instalar exigiria compilar kernels CUDA com NVCC no Windows. O modelo em si não é o
problema: `Qwen/Qwen3-8B` não tem gate e responde 200 no download.

**Evidência local.**
- `GUIA_INSTALACAO_GPU.md:40`: a linha do revisor diz "vLLM/CUDA, servidor em loopback"; a linha
  21 propõe "usar Qwen3-8B Instruct via vLLM"; a linha 376 inclui no checklist "Revisor vLLM local
  em GPU, API apenas localhost".
- `uv pip install --dry-run -v vllm`, com o cache local `verificadores\.runtime\uv-cache` e alvo
  `env-det-c`, imprime `DEBUG Selecting: vllm==0.34.0 [compatible] (vllm-0.34.0.tar.gz)` e
  `vllm-0.34.0-cp38-abi3-manylinux_2_28_aarch64.whl.metadata`. A contagem de artefatos `win_amd64`
  para vllm foi 0. Numa segunda resolução o seletor propôs `vllm==0.20.2` junto com
  `torch==2.11.0`, o que já seria um downgrade destrutivo do `2.14.1+cu130` atual.
- Cache local: `models--Qwen--Qwen2.5-1.5B` e a variante Instruct existem; não há
  `models--Qwen--Qwen3-8B`.
- Consulta de rede: `HEAD /Qwen/Qwen3-8B/resolve/main/config.json` devolveu 200, sem gate.

**Requisitos para habilitar, em ordem de custo.**
1. WSL2 com CUDA: instalar vLLM dentro do WSL, expor o servidor em `127.0.0.1` e consumir pela
   máquina Windows. É o caminho que preserva o runtime previsto no guia.
2. Transformers puro com `Qwen3-8B` em bf16 ou 4 bits no `env-det-c` estendido. Perde o throughput
   do vLLM, mas roda nativo no Windows; exige validação de VRAM, já que 8B em bf16 ocupa cerca de
   16 GB, no limite da placa, além do prompt e do JSON de saída.
3. Ollama com um Qwen já disponível. Muda o runtime e a versão do modelo, então precisa ser
   registrado como desvio, não como equivalência.

Os dois detectores PT deste grupo não dependem de nenhum desses cinco componentes. Eles rodam com
`transformers` e `torch` e estão verdes.

## 6. O que não está bloqueado

| Componente | Status | Evidência |
|---|---|---|
| `pt-document` | `gpu_verified` | `out/pt-document_*.json`: `device=cuda:0`, `gpu_verified=true`, pico de 454,51 MB |
| `pt-sentence` | `gpu_verified` | `out/pt-sentence_*.json`: `device=cuda:0`, `gpu_verified=true`, pico de 449,93 MB |
| Fallback CPU | registrado | `out/pt-sentence_cpu_fallback.json`: `device=cpu`, `cpu_fallback=true`, `gpu_verified=false` e o mesmo `p_ai=0,000346` do run em CUDA |

Os dois checkpoints PT-AI-Detector são CC BY-NC 4.0, conforme
`GUIA_INSTALACAO_GPU.md:31-32,42`: uso não comercial, com registro dos termos em qualquer
redistribuição.
