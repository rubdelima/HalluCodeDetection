# Status dos verificadores importados

Atualizado em 27/11/2026, branch `evalplus`, commit `c42f0ad` ("sqj finish write").

## O que foi feito

1. Leituras de contexto: `README.md`, `AGENTS.md`, `sqj/main.tex`, `sqj/sections/*.tex`,
   `sqj/SYNC_2026-11-24.md`, `sqj/AUDITORIA_METODOLOGICA.md`, `sqj/OPEN_QUESTIONS.md`,
   `sqj/COMPLIANCE_REPORT.md` e os guias de escrita.
2. Clone do commit mais recente do EvalPlus: `26d6d00` (v0.3.1-44), documentado em
   `contexto/evalplus-latest.md`.
3. Importação autocontida dos verificadores usados no ScenarioHallucinations:
   ProseQA, Vale, AITextJury, Clarity, ai-detect/Desklib, ModernBERT, GPTTrace,
   Tropa, PT-AI (documento e sentença), DeBERTa-ConPara, DetectorScope e
   WaveDetect. Ambientes e cache de modelos em `verificadores/.runtime/` (fora do Git).
4. Extração da prosa ativa do manuscrito: 81 parágrafos, 6.542 palavras, 85 chunks;
   `verificadores/.runtime/chunks/` com `manuscript.txt`, `source-map.json` e `chunks.json`.
5. Execução de todos os verificadores disponíveis sobre o mesmo texto, em CUDA.

## Ambiente

- GPU: NVIDIA GeForce RTX 5060 Ti, 16 GB, driver 610.88.
- PyTorch 2.14.1+cu130, CUDA 13.0, Python 3.12.
- Ambientes: `.runtime/env-core`, `env-det-a`, `env-det-b`, `env-det-c`, `env-tools`.
- Cache HF local: `.runtime/hf-cache` (28,3 GB, 13 modelos).
- UV cache local: `.runtime/uv-cache`.
- `torch.cuda.is_available() == True` em todos os ambientes; nenhum fallback para CPU
  foi necessário.

## Resultados no manuscrito (diagnóstico, não prova de autoria)

| Verificador | Device | Tempo | VRAM pico | Leitura |
|---|---|---:|---:|---|
| ProseQA (texto completo) | CPU (Node) | - | - | **12/100, grau B**; 13 hits de léxico; 13 frases de resultado sem número/citação (limite superior: a extração removeu citações) |
| ProseQA (`tex`, expande `\input`) | CPU (Node) | - | - | **11/100, grau B**; 31 labels, 0 referência indefinida, 36/36 referências citadas |
| Vale 3.25.1 | CPU | - | - | 730 alertas; 464 (63,6%) vêm de E-Prime/Contractions/Semicolon/Passive, regras de ruído para artigo; ~80 aproveitáveis |
| AITextJury | cuda | 8,3 s | 912 MB | consenso **0,262 likely human**; 39 sentenças sinalizadas |
| Clarity (Binoculars) | cuda | 22,2 s | 6.120 MB | 41 chunks: **28 human / 13 uncertain / 0 AI**; 19 sentenças sinalizadas |
| ai-detect (Desklib) | cuda | 11,4 s | 944 MB | **30,3% AI**, 59/346 sentenças; padrões: 60 `missing_contraction`, 2 `vague_abstraction` |
| ModernBERT RAID-MAGE | cuda | 2,8 s | 630 MB | **11/85** chunks ≥ 0,5; média 0,147 |
| GPTTrace 1B v5 | cuda | 4,2 s | 3.988 MB | **17/85** chunks ≥ 0,5; média 0,191 |
| Tropa-mini | cuda | 4,8 s | 1.739 MB | **77/85** no escore bruto e **54/85** em `1 − p(human)`; fora do domínio, não usar como gate |
| PT-AI documento/sentença | cuda | 3,4 s | ~455 MB | amostras PT: `human` 1,0; controle de direção `ai` 1,0; sonda EN fora de domínio ≈ 0. Artigo é EN: **não aplicado** |
| DeBERTa-ConPara | cuda | 15,2 s | 2.437 MB | **4/85** flags no threshold do checkpoint (2,9424); margem média −6,19; 12/85 ≥ 0,5 |
| DetectorScope | cuda (bf16) | 47,8 s | 6.251 MB | **0/85** flags (τ = 0,85); P(ai) média 0,241, máx 0,370; 12,4 features SAE ativas/chunk |
| WaveDetect | cuda (bf16) | 49,3 s | 1.148 MB | **9/85** chunks ≥ 0,5; média 0,224; dois acima de 0,95 (`c005`, `c080`) |

Concordância entre ConPara, DetectorScope e WaveDetect: 73 chunks sem nenhum detector,
11 com um, 1 com dois (`c080`: ConPara 6,29 e WaveDetect 0,951).

Os detectores discordam entre si (ModernBERT 11, GPTTrace 17, Tropa 54–77, Clarity 0/41
chunks), como no laboratório anterior. Nenhum escore é calibrado para prosa acadêmica
técnica e nenhum autoriza afirmar autoria. O objetivo é triagem editorial.

## Bloqueados (dependência externa, não falha de configuração)

| Componente | Razão | O que seria necessário |
|---|---|---|
| MELD | checkpoint com gate obrigatório; `resolve/main/config.json` retorna 403 | aceite do gate no Hugging Face + token |
| LAPD | Llama-2 e Instruct sob gate manual; Python 3.10; 2×7B fp16 ≈ 28 GB | acesso gated, ambiente 3.10 e mais VRAM ou quantização |
| Fast-DetectGPT | pin `transformers==4.28.1`, LM de scoring 7B e constantes calibradas por par; Falcon-7B é aberto, mas o par recomendado (Llama-3) é gated | ambiente isolado, LM de scoring e calibração por par |
| MGT-Eval | harness completo (backend + frontend, ~200 pins, `vllm` e `torch` próprios) | ambiente dedicado; não é um detector isolado |
| Revisor Qwen3-8B/vLLM | vLLM não publica wheel `win_amd64`; exige WSL2/Linux | WSL2 com CUDA e instalação separada |

Os detalhes e as evidências linha a linha estão em `detectores/grupo-c/BLOQUEIOS.md`.

## Contexto e guias

- `contexto/artigo-contexto.md`: mapa completo do manuscrito (venue, RQs, números,
  tabelas/figuras, limitações, pendências).
- `contexto/guia-escrita-condensado.md`: contrato de escrita dos guias (argumentação,
  evidência, estilo, blacklist, seção por seção, SQJ).
- `contexto/skills-escrita-condensado.md`: regras e quality gates das skills.
- `contexto/evalplus-latest.md`: commit do EvalPlus e mudanças desde v0.2.1.

## Pontos de atenção descobertos

- `article/` está depreciado; o manuscrito vivo é `sqj/`.
- `07_discussion.tex` está desativado; a interpretação vive em `Results and Discussion`.
- `COMPLIANCE_REPORT.md` descreve um build antigo (199 palavras, 12 tabelas, 4 figuras,
  25 páginas), enquanto o fonte atual tem 230 palavras, 8 tabelas, 2 figuras e ~18 páginas.
- O guia 17 pede abstract sem numerais; o abstract atual usa vários. O guia 02, porém,
  pede 2–3 achados medidos. É um conflito de guias, não um erro de dados.
- A taxonomia v2 de sete classes e o denominador deduplicado (1.116 programas) não
  aparecem no artigo; a reconciliação de timeouts 67/22 vs 74/23 não é discutida.
- `rq1-consensus.pdf` e `rq2-precision-recall.pdf` existem em `sqj/figures/` mas não são
  referenciados pelo texto.
- `OPEN_QUESTIONS.md` ainda lista 10 itens, vários já respondidos no texto.

## Limitações

- A extração incluiu dois parágrafos de afiliação do front matter (`Voxar Labs` e `CIn`)
  porque o extrator habilita a coleta em `\begin{document}`; são 2 de 85 chunks e não
  alteram a leitura. Corrigir antes de uma auditoria final, se desejado.
- Os gates LaTeX (latexmk/chktex) ficaram bloqueados por `cuted.sty` ausente e por
  permissões do MiKTeX; lacheck rodou e apontou 2 avisos em `main.tex`.
- Nenhum arquivo de `sqj/`, `article/`, `src/`, `data/`, configs ou `.venv` foi alterado.
