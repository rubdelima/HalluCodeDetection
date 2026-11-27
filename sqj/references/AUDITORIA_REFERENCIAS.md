# Auditoria final das referências de SQJ

> **Atualização posterior:** a pedido do autor, os títulos das tabelas foram
> encurtados e parte da redação de Related Work foi restaurada depois desta
> auditoria. As fichas e citações abaixo refletem a versão arquivada em
> `manuscript_snapshot/`, anterior a essa mudança. A bibliografia citada permanece
> a mesma; as frases restauradas sobre predominância da execução na área voltam
> a ter a ressalva de escopo apontada na auditoria inicial.

**Validação das fontes primárias: 36/36 referências confirmadas; 0 referências inválidas; 0 referências pendentes.**

Revisão concluída em 27 de novembro de 2026, após as correções autorizadas pelo autor. São 26 artigos/relatórios conferidos em índices e nas fontes primárias e 10 recursos Web conferidos nos documentos oficiais. A revisão cética independente confirmou as 36 entradas, os 35 grupos de citações e suas 57 associações com fontes.

**Resultado literal do programa que consulta índices bibliográficos:**

```text
VERDICT-LINE: PARTIAL-PASS: 26/36 verified, 0 errors, 6 warnings (0 checks skipped) — 3 MISSING_DOI, 2 CANONICAL_INSTANCE, 1 AUTHOR_LIST_DIFFERS, 1 ENTRY_TYPE_MISMATCH, 1 VENUE_MISMATCH
```

Os resultados têm escopos diferentes. O programa de índices não valida cartões e documentação sem DOI/arXiv; esses dez itens foram de fato consultados e verificados separadamente. O cartão específico Qwen3.8 substitui um relatório genérico indexado, por isso a parcela indexada passou de 27 para 26 sem reduzir a cobertura total de 36. O programa ainda registra limitações auxiliares do Semantic Scholar; seu resultado parcial e seus alertas não foram apagados ou promovidos a PASS.

A [triagem final do resultado automático](VALIDACAO_ONLINE.md) explica os avisos de DOI de preprint e veículo. Não se inventaram DOI para páginas ou cartões. A confirmação de 36/36 se baseia na união explícita de registros de índices, documentos oficiais acessíveis e revisão de suporte, não na alteração do contador de outro programa.

## Correções aplicadas

| Ponto | Alteração | Evidência |
|---|---|---|
| EvalPlus / HumanEval+ / MBPP+ | Acrescentada a referência já existente de EvalPerf nos trechos sobre ambos os benchmarks. Mantidas as 563 tarefas e as 36 entradas. | Liu 2024 documenta 164 + 399; o release oficial EvalPlus v0.2.0 já apresentava MBPP+. |
| Qwen3-Coder 30B | A página centrada em 480B foi substituída pelo cartão Qwen3-Coder-30B-A3B-Instruct. | Cartão oficial específico, com revisão arquivada. Nenhum modelo foi executado ou substituído no experimento. |
| Qwen3.8 27B | O relatório genérico Qwen3 foi substituído pelo cartão específico Qwen3.8-27B. | Cartão oficial e metadados HF; a contagem continua em 36 referências. |
| GLM-4.7-Flash | Ano corrigido de 2025 para 2026. | Documento oficial GLM, p. 1, registra janeiro de 2026. |
| Tamanhos de modelos | Preservados 20B, 30B e os demais nomes nominais. A legenda agora declara valores nominais/aproximados e qualifica 552B como backbone. | Aproximação não foi tratada como troca de identidade do checkpoint. |
| MiMo | Título bibliográfico corrigido para MiMo-V2.6-Flash-RL; o texto distingue o cartão público do alias de inferência. | Cartão Xiaomi e API pública do provedor. |
| compile() | A frase sobre imports foi corrigida para compilabilidade. | Documentação Python e contraprova local preservada. |
| Alcance de afirmações | Removidas a afirmação de frequência “usually” e a generalização “have become the reference”; “agentic” foi precisado como “iterative”. | Alterações pequenas de alcance, sem reestruturar a argumentação. |
| Dados bibliográficos | CodeHalu alinhado à exportação @article, Schärli com grafia original, DOI editorial QLoRA acrescentado e datas de acesso nos dez recursos Web. | Metadados canônicos e documentos arquivados. |
| Autores e estilo | Completadas sete listas abreviadas com “others”, diretamente das exportações oficiais arXiv. | Listas completas e manifestos em revision_sources/author_lists; recompilação sem avisos BibTeX. |

## Ajustes na interpretação da auditoria anterior

O autor estava correto sobre o software EvalPlus: ele estende os dois benchmarks. O README da versão oficial v0.2.0 já recomendava citar o artigo de 2023. Acrescentar EvalPerf documenta explicitamente os dois conjuntos e suas contagens; a referência inicial não era fabricada.

Nomes nominais como GPT-OSS 20B são aproximações legítimas. Com a legenda corrigida, 20 versus 20,91B não é uma incompatibilidade bibliográfica. Isso é diferente de apontar uma fonte de 480B para identificar o checkpoint de 30B, que foi corrigido com o cartão específico.

Citações agrupadas podem distribuir o apoio entre trabalhos: CodeJudge documenta julgamento estruturado, Jin sobrecorreção e Zhan efeitos da evidência apresentada. O grupo sustenta a frase; não se exige que cada fonte isolada prove todos os componentes. Da mesma forma, os artigos originais HumanEval/MBPP sustentam a origem, enquanto EvalPlus/EvalPerf sustentam as extensões.

A [auditoria inicial](history/initial_audit/AUDITORIA_REFERENCIAS.md) foi preservada como histórico, com o texto anterior. Suas propostas e contagens não descrevem o estado atual. O relato atual não altera resultados, testes, tarefas, modelos executados ou estatísticas.

## Conferência reproduzível

- [Reconferência cética das 36 entradas](revision_sources/FINAL_SKEPTICAL_RECHECK.md).
- [Veredictos independentes estruturados](revision_sources/final_skeptic_checks.json).
- [Conferência ao vivo dos dez recursos Web](web_recheck.json).
- [Evidências literais verificadas para as 36 fontes](revised_evidence.json).
- [JSON original do programa de índices](bibliography_final_online.json) e [log](bibliography_final_online.log).
- [Inventário atual](inventory.json), [cópia do manuscrito corrigido](manuscript_snapshot/) e [manifesto de integridade](MANIFEST.sha256).

## Todas as referências e suas evidências

Os trechos abaixo foram confrontados automaticamente com os documentos locais, permitindo espaços e hifenização de fim de linha do PDF. Os números de linha identificam o trecho completo no texto extraído. A ficha descreve o papel da fonte; ela não atribui a trabalhos externos as medições originais deste estudo.

### `liu2023evalplus` — CONFIRMADA

**Obra/documento:** Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models for Code Generation.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.52202/075280-0943).

**Usos no manuscrito:** C001, C008, C009, C020, C033.

**O que sustenta:** Origem de EvalPlus/HumanEval+; as citações sobre MBPP+ e 563 tarefas são agora acompanhadas de Liu 2024. O software oficial de 2023 já recomendava este artigo para citar o projeto.

**Trecho literal da fonte:**

> the popular H UMAN E VAL benchmark by 80×

**Localização:** [sources/liu2023evalplus/alternative.txt](sources/liu2023evalplus/alternative.txt), linhas 31–31.

**Arquivo-fonte original preservado:** [alternative.pdf](sources/liu2023evalplus/alternative.pdf).

### `tian2025codehalu` — CONFIRMADA

**Obra/documento:** CodeHalu: Investigating Code Hallucinations in LLMs via Execution-Based Verification.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1609/aaai.v39i24.34717).

**Usos no manuscrito:** C001, C010.

**O que sustenta:** Estudo de alucinações de código com verificação por execução; o tipo BibTeX foi alinhado à exportação Crossref, sem mudar a obra.

**Trecho literal da fonte:**

> propose a classification method for code hallucination based on execution verification

**Localização:** [sources/tian2025codehalu/landing.txt](sources/tian2025codehalu/landing.txt), linhas 18–18.

**Arquivo-fonte original preservado:** [landing.txt](sources/tian2025codehalu/landing.txt).

### `dou2026wrongcode` — CONFIRMADA

**Obra/documento:** What Is Wrong with Your Code Generated by Large Language Models? An Extensive Study.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1007/s11432-025-4632-8).

**Usos no manuscrito:** C010.

**O que sustenta:** Estudo de código incorreto e taxonomia de bugs; usado como exemplo de resultados derivados de execução, sem alegar prevalência universal.

**Trecho literal da fonte:**

> a taxonomy of bugs

**Localização:** [sources/dou2026wrongcode/paper.txt](sources/dou2026wrongcode/paper.txt), linhas 37–37.

**Arquivo-fonte original preservado:** [paper.pdf](sources/dou2026wrongcode/paper.pdf).

### `lee2025hallucination` — CONFIRMADA

**Obra/documento:** Hallucination by Code Generation LLMs: Taxonomy, Benchmarks, Mitigation, and Challenges.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2504.20799).

**Usos no manuscrito:** C010.

**O que sustenta:** Survey pertinente à taxonomia e avaliação de alucinações; integra uma citação coletiva, sem atribuição de um novo experimento primário a este survey.

**Trecho literal da fonte:**

> there remains a lack of standardized methods

**Localização:** [sources/lee2025hallucination/paper.txt](sources/lee2025hallucination/paper.txt), linhas 29–29.

**Arquivo-fonte original preservado:** [paper.pdf](sources/lee2025hallucination/paper.pdf).

### `liu2024evalperf` — CONFIRMADA

**Obra/documento:** Evaluating Language Models for Efficient Code Generation.

**Validação:** Registro de índice + documento primário. [Origem pública](https://openreview.net/forum?id=IBCBMeAhmC).

**Usos no manuscrito:** C008, C009, C011, C020, C033.

**O que sustenta:** Documenta explicitamente HumanEval+ (164) e MBPP+ (399), o total de 563 e avaliação de eficiência por execução; cobre o componente MBPP+ nas citações coletivas.

**Trecho literal da fonte:**

> We put HumanEval+ (164 tasks) and MBPP+ (399 tasks) together as the initial tasks to DPE,

**Localização:** [sources/liu2024evalperf/alternative.txt](sources/liu2024evalperf/alternative.txt), linhas 351–351.

**Arquivo-fonte original preservado:** [alternative.pdf](sources/liu2024evalperf/alternative.pdf).

### `kowalczuk2027codetrans` — CONFIRMADA

**Obra/documento:** CodeTransBenchmark: Evaluating LLM-Based Code Translation and Repair across Programming Languages.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1007/s10664-026-10968-3).

**Usos no manuscrito:** C011.

**O que sustenta:** Tradução e reparo avaliados por critérios/testes de execução. Ano 2027 é o ano real do volume, com publicação online em novembro de 2026.

**Trecho literal da fonte:**

> framework compiles, executes, and tests these translations

**Localização:** [sources/kowalczuk2027codetrans/published.txt](sources/kowalczuk2027codetrans/published.txt), linhas 173–173.

**Arquivo-fonte original preservado:** [published.pdf](sources/kowalczuk2027codetrans/published.pdf).

### `tong2024codejudge` — CONFIRMADA

**Obra/documento:** CodeJudge: Evaluating Code Generation with Large Language Models.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.18653/v1/2024.emnlp-main.1118).

**Usos no manuscrito:** C002, C012.

**O que sustenta:** Julgamento de código com análise e sumarização estruturadas. Nas citações agrupadas, Jin cobre sobre-rejeição e Zhan os efeitos da evidência.

**Trecho literal da fonte:**

> We investigate different ways to guide the LLM in performing “slow thinking” to arrive at an in-depth and reliable evaluation.

**Localização:** [sources/tong2024codejudge/landing.txt](sources/tong2024codejudge/landing.txt), linhas 53–53.

**Arquivo-fonte original preservado:** [paper.pdf](sources/tong2024codejudge/paper.pdf).

### `jin2026reviewers` — CONFIRMADA

**Obra/documento:** Are LLMs Reliable Code Reviewers? Systematic Overcorrection in Requirement Conformance Judgement.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1007/s10515-026-00638-5).

**Usos no manuscrito:** C003, C012.

**O que sustenta:** Sobrecorreção e rejeição de código correto em julgamento de conformidade; componente correspondente das citações agrupadas.

**Trecho literal da fonte:**

> LLMs frequently misclassify correct code

**Localização:** [sources/jin2026reviewers/published.txt](sources/jin2026reviewers/published.txt), linhas 26–26.

**Arquivo-fonte original preservado:** [published.pdf](sources/jin2026reviewers/published.pdf).

### `zhan2026judge` — CONFIRMADA

**Obra/documento:** How Reliable Is LLM-as-Judge for Patch Correctness Assessment? An Empirical Study.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.4230/LIPIcs.ESEM.2026.21).

**Usos no manuscrito:** C003, C012.

**O que sustenta:** Efeitos da evidência fornecida ao juiz na correção de patches; não se extrapola sua população de patches Java para uma medição neste corpus Python.

**Trecho literal da fonte:**

> providing a developer reference patch leads to substantial and statistically significant

**Localização:** [sources/zhan2026judge/alternative.txt](sources/zhan2026judge/alternative.txt), linhas 32–32.

**Arquivo-fonte original preservado:** [alternative.pdf](sources/zhan2026judge/alternative.pdf).

### `andriushchenko2026efficient` — CONFIRMADA

**Obra/documento:** Efficient Hallucination Detection in Automatic Code Generation.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.18653/v1/2026.findings-acl.2143).

**Usos no manuscrito:** C004, C015.

**O que sustenta:** Detector especializado e localização de alucinações; não é apresentado como o mesmo classificador externo de quatro rótulos deste estudo.

**Trecho literal da fonte:**

> we train a lightweight Transformer-based detector that uses LLM internal representations to identify hallucinations

**Localização:** [sources/andriushchenko2026efficient/landing.txt](sources/andriushchenko2026efficient/landing.txt), linhas 56–56.

**Arquivo-fonte original preservado:** [paper.pdf](sources/andriushchenko2026efficient/paper.pdf).

### `hsieh2023distilling` — CONFIRMADA

**Obra/documento:** Distilling Step-by-Step! Outperforming Larger Language Models with Less Training Data and Smaller Model Sizes.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.18653/v1/2023.findings-acl.507).

**Usos no manuscrito:** C005, C016.

**O que sustenta:** Supervisão por racionales melhora modelos menores em outras tarefas; a redação não atribui benefício causal de rationales ao treinamento local sem ablação.

**Trecho literal da fonte:**

> Our method extracts LLM rationales as additional supervision for training small models within a multi-task framework.

**Localização:** [sources/hsieh2023distilling/landing.txt](sources/hsieh2023distilling/landing.txt), linhas 60–60.

**Arquivo-fonte original preservado:** [paper.pdf](sources/hsieh2023distilling/paper.pdf).

### `dolcetti2026feedback` — CONFIRMADA

**Obra/documento:** Helping LLMs Improve Code Generation Using Feedback from Testing and Static Analysis.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1007/s44163-026-01009-5).

**Usos no manuscrito:** C006, C018.

**O que sustenta:** Pipeline de geração, avaliação, análise estática e reparo iterativo; a fonte combina testes e análise estática, sem isolar o efeito de Pyright.

**Trecho literal da fonte:**

> static analysis and incorrectness evaluation phases

**Localização:** [sources/dolcetti2026feedback/published.txt](sources/dolcetti2026feedback/published.txt), linhas 35–35.

**Arquivo-fonte original preservado:** [published.pdf](sources/dolcetti2026feedback/published.pdf).

### `chen2024selfdebug` — CONFIRMADA

**Obra/documento:** Teaching Large Language Models to Self-Debug.

**Validação:** Registro de índice + documento primário. [Origem pública](https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html).

**Usos no manuscrito:** C007, C019.

**O que sustenta:** Self-debugging com execução/explicação e testes disponíveis; publicação ICLR 2024 confirmada e grafia Schärli preservada.

**Trecho literal da fonte:**

> investigating the execution results

**Localização:** [sources/chen2024selfdebug/paper.txt](sources/chen2024selfdebug/paper.txt), linhas 22–22.

**Arquivo-fonte original preservado:** [paper.pdf](sources/chen2024selfdebug/paper.pdf).

### `patcas2026codequality` — CONFIRMADA

**Obra/documento:** An Evaluation Study of Large Language Models for Addressing Code Quality Issues.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1007/s10664-026-10858-8).

**Usos no manuscrito:** C011.

**O que sustenta:** Avaliação de questões de qualidade com protocolo de testes executáveis na versão editorial; sustenta o exemplo de estudo de qualidade baseado em execução.

**Trecho literal da fonte:**

> addresses RQ4 by introducing an execution-based evaluation

**Localização:** [sources/patcas2026codequality/alternative.txt](sources/patcas2026codequality/alternative.txt), linhas 1667–1667.

**Arquivo-fonte original preservado:** [alternative.pdf](sources/patcas2026codequality/alternative.pdf).

### `huang2024effibench` — CONFIRMADA

**Obra/documento:** EffiBench: Benchmarking the Efficiency of Automatically Generated Code.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.52202/079017-0367).

**Usos no manuscrito:** C011.

**O que sustenta:** Medições de tempo e memória por execução de código; mantida a referência publicada NeurIPS 2024, em vez de trocá-la pelo preprint por contagens de citações.

**Trecho literal da fonte:**

> execution time and total memory usage

**Localização:** [sources/huang2024effibench/alternative.txt](sources/huang2024effibench/alternative.txt), linhas 36–37.

**Arquivo-fonte original preservado:** [alternative.pdf](sources/huang2024effibench/alternative.pdf).

### `rastogi2025devstral` — CONFIRMADA

**Obra/documento:** Devstral: Fine-tuning Language Models for Coding Agent Applications.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2509.25193).

**Usos no manuscrito:** C023.

**O que sustenta:** Relatório da família Devstral-Small; o lançamento Small 2 é documentado pela outra referência da mesma chamada.

**Trecho literal da fonte:**

> Devstral-Small is a small 24B model

**Localização:** [sources/rastogi2025devstral/paper.txt](sources/rastogi2025devstral/paper.txt), linhas 18–19.

**Arquivo-fonte original preservado:** [paper.pdf](sources/rastogi2025devstral/paper.pdf).

### `mistralai2025devstral2` — CONFIRMADA

**Obra/documento:** Introducing Devstral 2 and Mistral Vibe CLI.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://mistral.ai/news/devstral-2-vibe-cli/).

**Usos no manuscrito:** C023.

**O que sustenta:** Fonte específica de Devstral Small 2 24B, distinto de Devstral 2 123B.

**Trecho literal da fonte:**

> Devstral Small 2: 24B parameter model

**Localização:** [sources/mistralai2025devstral2/release.html.txt](sources/mistralai2025devstral2/release.html.txt), linhas 64–64.

**Arquivo-fonte original preservado:** [release.html](sources/mistralai2025devstral2/release.html).

### `zai2026glm47flash` — CONFIRMADA

**Obra/documento:** GLM-4.7-Flash Model Card.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://huggingface.co/zai-org/GLM-4.7-Flash).

**Usos no manuscrito:** C024.

**O que sustenta:** Ano corrigido para 2026, confirmado também pelo resumo oficial de treinamento GLM. 30B é a designação nominal da família.

**Trecho literal da fonte:**

> GLM-4.7-Flash is a 30B-A3B MoE model.

**Localização:** [sources/zai2025glm47flash/card.md](sources/zai2025glm47flash/card.md), linhas 27–27.

**Arquivo-fonte original preservado:** [card.md](sources/zai2025glm47flash/card.md).

### `gemmateam2025gemma3` — CONFIRMADA

**Obra/documento:** Gemma 3 Technical Report.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2503.19786).

**Usos no manuscrito:** C021.

**O que sustenta:** Família Gemma 3 e variante 4B IT; preservada a designação nominal. A palavra Gemma3- está separada desse fragmento por um cabeçalho na extração; o PDF conserva a leitura.

**Trecho literal da fonte:**

> 4B-IT competitive with Gemma2-27B-IT

**Localização:** [sources/gemmateam2025gemma3/paper.txt](sources/gemmateam2025gemma3/paper.txt), linhas 23–23.

**Arquivo-fonte original preservado:** [paper.pdf](sources/gemmateam2025gemma3/paper.pdf).

### `gemmateam2026gemma4` — CONFIRMADA

**Obra/documento:** Gemma 4 Technical Report.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2607.02770).

**Usos no manuscrito:** C021.

**O que sustenta:** Família Gemma 4 31B e designações E2B/E4B; a legenda explicita que as últimas são nomes de checkpoints.

**Trecho literal da fonte:**

> out of 5B and 8B total parameters respectively.

**Localização:** [sources/gemmateam2026gemma4/paper.txt](sources/gemmateam2026gemma4/paper.txt), linhas 98–98.

**Arquivo-fonte original preservado:** [paper.pdf](sources/gemmateam2026gemma4/paper.pdf).

### `openai2025gptoss` — CONFIRMADA

**Obra/documento:** gpt-oss-120b \,\& gpt-oss-20b Model Card.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2508.10925).

**Usos no manuscrito:** C022.

**O que sustenta:** Nome nominal GPT-OSS 20B preservado; a legenda informa que os tamanhos são nominais/aproximados, sem tratar 20 versus 20,91 como erro de identidade.

**Trecho literal da fonte:**

> 20.91B

**Localização:** [sources/openai2025gptoss/paper.txt](sources/openai2025gptoss/paper.txt), linhas 184–184.

**Arquivo-fonte original preservado:** [paper.pdf](sources/openai2025gptoss/paper.pdf).

### `meta2026museglimmer` — CONFIRMADA

**Obra/documento:** Muse Glimmer 30B Model Card.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://huggingface.co/meta-models/Muse-Glimmer-30B).

**Usos no manuscrito:** C025.

**O que sustenta:** Muse Glimmer 30B é nome nominal compatível com cerca de 29,6B. O item bibliográfico descreve o cartão, não outro relatório.

**Trecho literal da fonte:**

> 29.6B

**Localização:** [sources/meta2026museglimmer/card.md](sources/meta2026museglimmer/card.md), linhas 29–29.

**Arquivo-fonte original preservado:** [card.md](sources/meta2026museglimmer/card.md).

### `ornithteam2026ornith15` — CONFIRMADA

**Obra/documento:** Ornith-1.5: From Self-Scaffolding to Self-Improvement.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://ornith.ai/ornith_1_5.html).

**Usos no manuscrito:** C026.

**O que sustenta:** Relatório oficial com a escala nominal 35B; o papel de teacher é uma configuração local, não propriedade inferida do relatório.

**Trecho literal da fonte:**

> 35B MoE

**Localização:** [sources/ornithteam2026ornith15/release.html.txt](sources/ornithteam2026ornith15/release.html.txt), linhas 10–10.

**Arquivo-fonte original preservado:** [release.html](sources/ornithteam2026ornith15/release.html).

### `hui2024qwen25coder` — CONFIRMADA

**Obra/documento:** Qwen2.5-Coder Technical Report.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2409.12186).

**Usos no manuscrito:** C027.

**O que sustenta:** Relatório confirma as duas escalas usadas, 7B e 32B. Lista completa de autores obtida do arXiv.

**Trecho literal da fonte:**

> Qwen2.5-Coder-(0.5B/1.5B/3B/7B/14B/32B).

**Localização:** [sources/hui2024qwen25coder/paper.txt](sources/hui2024qwen25coder/paper.txt), linhas 26–26.

**Arquivo-fonte original preservado:** [paper.pdf](sources/hui2024qwen25coder/paper.pdf).

### `qwenteam2026qwen38` — CONFIRMADA

**Obra/documento:** Qwen3.8-27B.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://huggingface.co/Qwen/Qwen3.8-27B).

**Usos no manuscrito:** C028.

**O que sustenta:** Cartão específico Qwen3.8-27B substitui a referência genérica ao Qwen3 original; não foi acrescentada uma 37ª entrada.

**Trecho literal da fonte:**

> Number of Parameters: 27B

**Localização:** [revision_sources/qwen38_pinned_card.md](revision_sources/qwen38_pinned_card.md), linhas 37–37.

**Arquivo-fonte original preservado:** [qwen38_pinned_card.md](revision_sources/qwen38_pinned_card.md).

### `qwenteam2025qwen3coder30b` — CONFIRMADA

**Obra/documento:** Qwen3-Coder-30B-A3B-Instruct.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct).

**Usos no manuscrito:** C029.

**O que sustenta:** Cartão específico Qwen3-Coder-30B-A3B-Instruct substitui o lançamento centrado em 480B. 30B é a escala nominal usada no estudo.

**Trecho literal da fonte:**

> Number of Parameters: 30.5B in total and 3.3B activated

**Localização:** [revision_sources/qwen30_pinned_card.md](revision_sources/qwen30_pinned_card.md), linhas 28–28.

**Arquivo-fonte original preservado:** [qwen30_pinned_card.md](revision_sources/qwen30_pinned_card.md).

### `deepseekai2026deepseekv41flash` — CONFIRMADA

**Obra/documento:** DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash).

**Usos no manuscrito:** C030.

**O que sustenta:** A legenda qualifica corretamente a contagem de backbone. Não se inventou uma soma com a memória condicional Engram.

**Trecho literal da fonte:**

> 552B backbone parameters

**Localização:** [sources/deepseekai2026deepseekv41flash/card.md](sources/deepseekai2026deepseekv41flash/card.md), linhas 45–45.

**Arquivo-fonte original preservado:** [card.md](sources/deepseekai2026deepseekv41flash/card.md).

### `xiaomimimo2026mimov26flash` — CONFIRMADA

**Obra/documento:** MiMo-V2.6-Flash-RL.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL).

**Usos no manuscrito:** C031.

**O que sustenta:** Título do documento corrigido para Flash-RL. O texto distingue o cartão público do alias de inferência mimo-v2.6-flash, confirmado pelos registros e API do provedor.

**Trecho literal da fonte:**

> 309B total / 15B activated parameters

**Localização:** [sources/xiaomimimo2026mimov26flash/card.md](sources/xiaomimimo2026mimov26flash/card.md), linhas 80–80.

**Arquivo-fonte original preservado:** [card.md](sources/xiaomimimo2026mimov26flash/card.md).

### `hu2022lora` — CONFIRMADA

**Obra/documento:** LoRA: Low-Rank Adaptation of Large Language Models.

**Validação:** Registro de índice + documento primário. [Origem pública](https://openreview.net/forum?id=nZeVKeeFYf9).

**Usos no manuscrito:** C013, C034.

**O que sustenta:** Adaptação com menos parâmetros treináveis; publicação ICLR 2022 confirmada pela página dos autores. A extração une pa-/rameters no fim da linha.

**Trecho literal da fonte:**

> greatly reducing the number of trainable parameters for downstream tasks.

**Localização:** [sources/hu2022lora/paper.txt](sources/hu2022lora/paper.txt), linhas 24–25.

**Arquivo-fonte original preservado:** [arxiv-paper.pdf](sources/hu2022lora/arxiv-paper.pdf).

### `dettmers2023qlora` — CONFIRMADA

**Obra/documento:** QLoRA: Efficient Finetuning of Quantized LLMs.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.52202/075280-0441).

**Usos no manuscrito:** C013, C034.

**O que sustenta:** NF4 de 4 bits e adaptadores LoRA; DOI editorial NeurIPS acrescentado a partir do registro canônico.

**Trecho literal da fonte:**

> 4-bit NormalFloat (NF4)

**Localização:** [sources/dettmers2023qlora/published-paper.txt](sources/dettmers2023qlora/published-paper.txt), linhas 22–22.

**Arquivo-fonte original preservado:** [published-paper.pdf](sources/dettmers2023qlora/published-paper.pdf).

### `akiba2019optuna` — CONFIRMADA

**Obra/documento:** Optuna: A Next-generation Hyperparameter Optimization Framework.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1145/3292500.3330701).

**Usos no manuscrito:** C014, C035.

**O que sustenta:** Capacidade de busca com TPE e reprodução condicionada a sementes/objetivo determinístico; não é garantia automática do experimento.

**Trecho literal da fonte:**

> methods including TPE

**Localização:** [sources/akiba2019optuna/paper.txt](sources/akiba2019optuna/paper.txt), linhas 269–269.

**Arquivo-fonte original preservado:** [paper.pdf](sources/akiba2019optuna/paper.pdf).

### `chen2021humaneval` — CONFIRMADA

**Obra/documento:** Evaluating Large Language Models Trained on Code.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2107.03374).

**Usos no manuscrito:** C020, C033.

**O que sustenta:** Origem do HumanEval; as extensões + são sustentadas pelas referências EvalPlus/EvalPerf na mesma chamada.

**Trecho literal da fonte:**

> we create a dataset of 164 original programming problems with unit tests.

**Localização:** [sources/chen2021humaneval/paper.raw.txt](sources/chen2021humaneval/paper.raw.txt), linhas 153–154.

**Arquivo-fonte original preservado:** [paper.pdf](sources/chen2021humaneval/paper.pdf).

### `austin2021mbpp` — CONFIRMADA

**Obra/documento:** Program Synthesis with Large Language Models.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.48550/arXiv.2108.07732).

**Usos no manuscrito:** C020, C033.

**O que sustenta:** Origem do MBPP; não se atribui a este artigo o recorte de 399 MBPP+. As referências EvalPlus/EvalPerf cobrem a extensão.

**Trecho literal da fonte:**

> contains 974 short Python programs constructed by crowd-sourcing

**Localização:** [sources/austin2021mbpp/paper.txt](sources/austin2021mbpp/paper.txt), linhas 220–220.

**Arquivo-fonte original preservado:** [paper.pdf](sources/austin2021mbpp/paper.pdf).

### `pythoncompile` — CONFIRMADA

**Obra/documento:** Built-in Function compile.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://docs.python.org/3.13/library/functions.html#compile).

**Usos no manuscrito:** C017.

**O que sustenta:** Documentação da compilação; corrigida a frase sobre imports para compilabilidade. O documento é Web e não exige DOI.

**Trecho literal da fonte:**

> into a code or AST object.

**Localização:** [sources/pythoncompile/landing.html.txt](sources/pythoncompile/landing.html.txt), linhas 700–700.

**Arquivo-fonte original preservado:** [landing.html](sources/pythoncompile/landing.html).

### `microsoftpyright` — CONFIRMADA

**Obra/documento:** Pyright: Static Type Checker for Python.

**Validação:** Documento Web oficial + verificação de identidade e conteúdo. [Origem pública](https://github.com/microsoft/pyright).

**Usos no manuscrito:** C017.

**O que sustenta:** Identidade de analisador estático; não implica cobertura completa de erros de execução ou prova de correção funcional.

**Trecho literal da fonte:**

> static type checker for Python

**Localização:** [sources/microsoftpyright/README.md](sources/microsoftpyright/README.md), linhas 3–3.

**Arquivo-fonte original preservado:** [README.md](sources/microsoftpyright/README.md).

### `giagnorio2026quantization` — CONFIRMADA

**Obra/documento:** Evaluating the Impact of Post-Training Quantization on Large Language Models for Code Generation.

**Validação:** Registro de índice + documento primário. [Origem pública](https://doi.org/10.1145/3794763.3794810).

**Usos no manuscrito:** C032.

**O que sustenta:** Estudo de quantização pós-treinamento para geração de código; usado apenas como precedente dessa configuração, sem validar sua execução local.

**Trecho literal da fonte:**

> the new frontier for LLM quantization is 4-bit precision

**Localização:** [sources/giagnorio2026quantization/paper.txt](sources/giagnorio2026quantization/paper.txt), linhas 39–39.

**Arquivo-fonte original preservado:** [paper.pdf](sources/giagnorio2026quantization/paper.pdf).

## Grupos de citações e trechos literais do artigo corrigido

A cobertura abaixo é do conteúdo atribuído às fontes em cada chamada de citação; o restante do parágrafo pode conter resultados ou escolhas metodológicas originais. Os papéis complementares de cada fonte estão discriminados nas fichas acima.

| Grupo | Fontes | Reconferência |
|---|---|---|
| C001 | `tian2025codehalu`, `liu2023evalplus` | CONFIRMADO no escopo do grupo |
| C002 | `tong2024codejudge` | CONFIRMADO no escopo do grupo |
| C003 | `jin2026reviewers`, `zhan2026judge` | CONFIRMADO no escopo do grupo |
| C004 | `andriushchenko2026efficient` | CONFIRMADO no escopo do grupo |
| C005 | `hsieh2023distilling` | CONFIRMADO no escopo do grupo |
| C006 | `dolcetti2026feedback` | CONFIRMADO no escopo do grupo |
| C007 | `chen2024selfdebug` | CONFIRMADO no escopo do grupo |
| C008 | `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO no escopo do grupo |
| C009 | `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO no escopo do grupo |
| C010 | `tian2025codehalu`, `dou2026wrongcode`, `lee2025hallucination` | CONFIRMADO no escopo do grupo |
| C011 | `liu2024evalperf`, `kowalczuk2027codetrans`, `patcas2026codequality`, `huang2024effibench` | CONFIRMADO no escopo do grupo |
| C012 | `tong2024codejudge`, `jin2026reviewers`, `zhan2026judge` | CONFIRMADO no escopo do grupo |
| C013 | `hu2022lora`, `dettmers2023qlora` | CONFIRMADO no escopo do grupo |
| C014 | `akiba2019optuna` | CONFIRMADO no escopo do grupo |
| C015 | `andriushchenko2026efficient` | CONFIRMADO no escopo do grupo |
| C016 | `hsieh2023distilling` | CONFIRMADO no escopo do grupo |
| C017 | `pythoncompile`, `microsoftpyright` | CONFIRMADO no escopo do grupo |
| C018 | `dolcetti2026feedback` | CONFIRMADO no escopo do grupo |
| C019 | `chen2024selfdebug` | CONFIRMADO no escopo do grupo |
| C020 | `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO no escopo do grupo |
| C021 | `gemmateam2025gemma3`, `gemmateam2026gemma4` | CONFIRMADO no escopo do grupo |
| C022 | `openai2025gptoss` | CONFIRMADO no escopo do grupo |
| C023 | `rastogi2025devstral`, `mistralai2025devstral2` | CONFIRMADO no escopo do grupo |
| C024 | `zai2026glm47flash` | CONFIRMADO no escopo do grupo |
| C025 | `meta2026museglimmer` | CONFIRMADO no escopo do grupo |
| C026 | `ornithteam2026ornith15` | CONFIRMADO no escopo do grupo |
| C027 | `hui2024qwen25coder` | CONFIRMADO no escopo do grupo |
| C028 | `qwenteam2026qwen38` | CONFIRMADO no escopo do grupo |
| C029 | `qwenteam2025qwen3coder30b` | CONFIRMADO no escopo do grupo |
| C030 | `deepseekai2026deepseekv41flash` | CONFIRMADO no escopo do grupo |
| C031 | `xiaomimimo2026mimov26flash` | CONFIRMADO no escopo do grupo |
| C032 | `giagnorio2026quantization` | CONFIRMADO no escopo do grupo |
| C033 | `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO no escopo do grupo |
| C034 | `dettmers2023qlora`, `hu2022lora` | CONFIRMADO no escopo do grupo |
| C035 | `akiba2019optuna` | CONFIRMADO no escopo do grupo |

### Todas as ocorrências de citação no manuscrito

Inventário automático dos arquivos efetivamente incluídos por `sqj/main.tex`. `shortcites` apenas configura a apresentação dos nomes; não é uma citação. Comentários e seções não incluídas foram excluídos.

36 entradas; 36 chaves citadas; 35 comandos; 57 associações ocorrência–fonte.

Chaves ausentes: []. Entradas não citadas: [].

### C001 — sections/00_introduction.tex:9

Fontes: `tian2025codehalu`, `liu2023evalplus`.

Trecho literal do manuscrito:

```latex
Generated Python can compile and still fail: it may raise an exception, return
a value that contradicts the task, or exhaust the execution budget
\citep{tian2025codehalu,liu2023evalplus}. A validation stage that inspects a
candidate before its tests run must decide whether to accept, investigate, or
revise it. A missed failure lets defective code proceed, and an unsupported
alert interrupts code the available tests would accept. Neither error is
visible in a single accuracy score.
```

### C002 — sections/00_introduction.tex:25

Fontes: `tong2024codejudge`.

Trecho literal do manuscrito:

```latex
Models can judge code with structured reasoning \citep{tong2024codejudge}, yet
they overcorrect, reject correct programs, and shift with the evidence
presented \citep{jin2026reviewers,zhan2026judge}. Specialized detectors exist
for hallucination localization \citep{andriushchenko2026efficient}, and
rationale-based supervision has improved compact models elsewhere
\citep{hsieh2023distilling}. Dolcetti and colleagues combine generation, model
assessment, static analysis, and iterative repair in one workflow
\citep{dolcetti2026feedback}, and self-debugging shows that execution feedback
can improve generated programs \citep{chen2024selfdebug}. These works show that
models can judge code, that specialization can help, and that feedback can
guide repair. What they do not establish jointly, on matched candidates with
execution-derived labels, is how failure interception, exact diagnosis, and
false alarms trade against one another, how matched specialization changes that
trade, or how one detector's judgment changes when selected static diagnostics
are supplied.
```

### C003 — sections/00_introduction.tex:27

Fontes: `jin2026reviewers`, `zhan2026judge`.

Trecho literal do manuscrito:

```latex
Models can judge code with structured reasoning \citep{tong2024codejudge}, yet
they overcorrect, reject correct programs, and shift with the evidence
presented \citep{jin2026reviewers,zhan2026judge}. Specialized detectors exist
for hallucination localization \citep{andriushchenko2026efficient}, and
rationale-based supervision has improved compact models elsewhere
\citep{hsieh2023distilling}. Dolcetti and colleagues combine generation, model
assessment, static analysis, and iterative repair in one workflow
\citep{dolcetti2026feedback}, and self-debugging shows that execution feedback
can improve generated programs \citep{chen2024selfdebug}. These works show that
models can judge code, that specialization can help, and that feedback can
guide repair. What they do not establish jointly, on matched candidates with
execution-derived labels, is how failure interception, exact diagnosis, and
false alarms trade against one another, how matched specialization changes that
trade, or how one detector's judgment changes when selected static diagnostics
are supplied.
```

### C004 — sections/00_introduction.tex:28

Fontes: `andriushchenko2026efficient`.

Trecho literal do manuscrito:

```latex
Models can judge code with structured reasoning \citep{tong2024codejudge}, yet
they overcorrect, reject correct programs, and shift with the evidence
presented \citep{jin2026reviewers,zhan2026judge}. Specialized detectors exist
for hallucination localization \citep{andriushchenko2026efficient}, and
rationale-based supervision has improved compact models elsewhere
\citep{hsieh2023distilling}. Dolcetti and colleagues combine generation, model
assessment, static analysis, and iterative repair in one workflow
\citep{dolcetti2026feedback}, and self-debugging shows that execution feedback
can improve generated programs \citep{chen2024selfdebug}. These works show that
models can judge code, that specialization can help, and that feedback can
guide repair. What they do not establish jointly, on matched candidates with
execution-derived labels, is how failure interception, exact diagnosis, and
false alarms trade against one another, how matched specialization changes that
trade, or how one detector's judgment changes when selected static diagnostics
are supplied.
```

### C005 — sections/00_introduction.tex:30

Fontes: `hsieh2023distilling`.

Trecho literal do manuscrito:

```latex
Models can judge code with structured reasoning \citep{tong2024codejudge}, yet
they overcorrect, reject correct programs, and shift with the evidence
presented \citep{jin2026reviewers,zhan2026judge}. Specialized detectors exist
for hallucination localization \citep{andriushchenko2026efficient}, and
rationale-based supervision has improved compact models elsewhere
\citep{hsieh2023distilling}. Dolcetti and colleagues combine generation, model
assessment, static analysis, and iterative repair in one workflow
\citep{dolcetti2026feedback}, and self-debugging shows that execution feedback
can improve generated programs \citep{chen2024selfdebug}. These works show that
models can judge code, that specialization can help, and that feedback can
guide repair. What they do not establish jointly, on matched candidates with
execution-derived labels, is how failure interception, exact diagnosis, and
false alarms trade against one another, how matched specialization changes that
trade, or how one detector's judgment changes when selected static diagnostics
are supplied.
```

### C006 — sections/00_introduction.tex:32

Fontes: `dolcetti2026feedback`.

Trecho literal do manuscrito:

```latex
Models can judge code with structured reasoning \citep{tong2024codejudge}, yet
they overcorrect, reject correct programs, and shift with the evidence
presented \citep{jin2026reviewers,zhan2026judge}. Specialized detectors exist
for hallucination localization \citep{andriushchenko2026efficient}, and
rationale-based supervision has improved compact models elsewhere
\citep{hsieh2023distilling}. Dolcetti and colleagues combine generation, model
assessment, static analysis, and iterative repair in one workflow
\citep{dolcetti2026feedback}, and self-debugging shows that execution feedback
can improve generated programs \citep{chen2024selfdebug}. These works show that
models can judge code, that specialization can help, and that feedback can
guide repair. What they do not establish jointly, on matched candidates with
execution-derived labels, is how failure interception, exact diagnosis, and
false alarms trade against one another, how matched specialization changes that
trade, or how one detector's judgment changes when selected static diagnostics
are supplied.
```

### C007 — sections/00_introduction.tex:33

Fontes: `chen2024selfdebug`.

Trecho literal do manuscrito:

```latex
Models can judge code with structured reasoning \citep{tong2024codejudge}, yet
they overcorrect, reject correct programs, and shift with the evidence
presented \citep{jin2026reviewers,zhan2026judge}. Specialized detectors exist
for hallucination localization \citep{andriushchenko2026efficient}, and
rationale-based supervision has improved compact models elsewhere
\citep{hsieh2023distilling}. Dolcetti and colleagues combine generation, model
assessment, static analysis, and iterative repair in one workflow
\citep{dolcetti2026feedback}, and self-debugging shows that execution feedback
can improve generated programs \citep{chen2024selfdebug}. These works show that
models can judge code, that specialization can help, and that feedback can
guide repair. What they do not establish jointly, on matched candidates with
execution-derived labels, is how failure interception, exact diagnosis, and
false alarms trade against one another, how matched specialization changes that
trade, or how one detector's judgment changes when selected static diagnostics
are supplied.
```

### C008 — sections/00_introduction.tex:59

Fontes: `liu2023evalplus`, `liu2024evalperf`.

Trecho literal do manuscrito:

```latex
EvalPlus supplies 563 Python tasks from HumanEval+ and MBPP+ with executable
reference tests \citep{liu2023evalplus,liu2024evalperf}; detector comparisons use 1,243
candidates from a task-held-out subset of 113 tasks. Each judgment assigns a
set of four labels (Syntax, Runtime, Functional, Correct), where Correct means
the candidate passed the available tests rather than that it holds for every
input. The three questions share that reference and differ in condition:
general-purpose SLMs as detectors, a matched base model against four
specialized Gemma 4 E4B checkpoints, and compiler and Pyright diagnostics
evaluated alone, combined retrospectively with fixed predictions, or supplied
as feedback. Single-agent and dual-agent revision protocols are scored by the
same tests on a separate cohort and serve as a complementary evaluation.
```

### C009 — sections/01_background_related_work.tex:11

Fontes: `liu2023evalplus`, `liu2024evalperf`.

Trecho literal do manuscrito:

```latex
Execution-based benchmarks judge generated code against finite tests. EvalPlus augments HumanEval
and MBPP with additional tests and reports pass or fail per candidate
\citep{liu2023evalplus,liu2024evalperf}, and execution-derived outcomes are used
to study hallucinated or incorrect code
\citep{tian2025codehalu,dou2026wrongcode,lee2025hallucination}. Execution is
also the basis of performance and quality studies of generated programs
\citep{liu2024evalperf,kowalczuk2027codetrans,patcas2026codequality,huang2024effibench}.
The reference is finite: it records whether a candidate
passed the available tests, not whether it is correct for every input.
```

### C010 — sections/01_background_related_work.tex:13

Fontes: `tian2025codehalu`, `dou2026wrongcode`, `lee2025hallucination`.

Trecho literal do manuscrito:

```latex
Execution-based benchmarks judge generated code against finite tests. EvalPlus augments HumanEval
and MBPP with additional tests and reports pass or fail per candidate
\citep{liu2023evalplus,liu2024evalperf}, and execution-derived outcomes are used
to study hallucinated or incorrect code
\citep{tian2025codehalu,dou2026wrongcode,lee2025hallucination}. Execution is
also the basis of performance and quality studies of generated programs
\citep{liu2024evalperf,kowalczuk2027codetrans,patcas2026codequality,huang2024effibench}.
The reference is finite: it records whether a candidate
passed the available tests, not whether it is correct for every input.
```

### C011 — sections/01_background_related_work.tex:15

Fontes: `liu2024evalperf`, `kowalczuk2027codetrans`, `patcas2026codequality`, `huang2024effibench`.

Trecho literal do manuscrito:

```latex
Execution-based benchmarks judge generated code against finite tests. EvalPlus augments HumanEval
and MBPP with additional tests and reports pass or fail per candidate
\citep{liu2023evalplus,liu2024evalperf}, and execution-derived outcomes are used
to study hallucinated or incorrect code
\citep{tian2025codehalu,dou2026wrongcode,lee2025hallucination}. Execution is
also the basis of performance and quality studies of generated programs
\citep{liu2024evalperf,kowalczuk2027codetrans,patcas2026codequality,huang2024effibench}.
The reference is finite: it records whether a candidate
passed the available tests, not whether it is correct for every input.
```

### C012 — sections/01_background_related_work.tex:26

Fontes: `tong2024codejudge`, `jin2026reviewers`, `zhan2026judge`.

Trecho literal do manuscrito:

```latex
A pre-test validator is a different instrument. It sees the specification and
the candidate, not the tests or their outcomes, and its output can be an exact
diagnosis, a binary failure alert, or a category prediction. These endpoints
can disagree. A detector may alert on a failing program while naming the wrong
category, or stay silent on a program that fails a test it never saw. Work on
LLM code review and judgment shows that models can reason about code but are
sensitive to presentation and may over-reject
\citep{tong2024codejudge,jin2026reviewers,zhan2026judge}. We therefore report exact-set agreement,
binary interception, category recall, and unsupported alerts separately rather
than collapsing them.
```

### C013 — sections/01_background_related_work.tex:33

Fontes: `hu2022lora`, `dettmers2023qlora`.

Trecho literal do manuscrito:

```latex
Parameter-efficient fine-tuning adapts compact models at modest cost
\citep{hu2022lora,dettmers2023qlora}, and Optuna supports reproducible
hyperparameter search \citep{akiba2019optuna}. Specialized detectors have been
built for hallucination localization \citep{andriushchenko2026efficient}.
Rationale-augmented distillation supplies a teacher explanation together with
the label and has improved compact models in other tasks
\citep{hsieh2023distilling}. Such supervision can change both the decision
threshold and the category the model prefers, so a specialization study must
separate exact agreement, alert precision, failure recall, and discrimination
at one observed operating point. In this study the specialized conditions
share one base family and four checkpoints, so they are four
conditions rather than four independent replications, and the training
procedure bundles labels, rationales, weighting, and checkpoint selection.
```

### C014 — sections/01_background_related_work.tex:34

Fontes: `akiba2019optuna`.

Trecho literal do manuscrito:

```latex
Parameter-efficient fine-tuning adapts compact models at modest cost
\citep{hu2022lora,dettmers2023qlora}, and Optuna supports reproducible
hyperparameter search \citep{akiba2019optuna}. Specialized detectors have been
built for hallucination localization \citep{andriushchenko2026efficient}.
Rationale-augmented distillation supplies a teacher explanation together with
the label and has improved compact models in other tasks
\citep{hsieh2023distilling}. Such supervision can change both the decision
threshold and the category the model prefers, so a specialization study must
separate exact agreement, alert precision, failure recall, and discrimination
at one observed operating point. In this study the specialized conditions
share one base family and four checkpoints, so they are four
conditions rather than four independent replications, and the training
procedure bundles labels, rationales, weighting, and checkpoint selection.
```

### C015 — sections/01_background_related_work.tex:35

Fontes: `andriushchenko2026efficient`.

Trecho literal do manuscrito:

```latex
Parameter-efficient fine-tuning adapts compact models at modest cost
\citep{hu2022lora,dettmers2023qlora}, and Optuna supports reproducible
hyperparameter search \citep{akiba2019optuna}. Specialized detectors have been
built for hallucination localization \citep{andriushchenko2026efficient}.
Rationale-augmented distillation supplies a teacher explanation together with
the label and has improved compact models in other tasks
\citep{hsieh2023distilling}. Such supervision can change both the decision
threshold and the category the model prefers, so a specialization study must
separate exact agreement, alert precision, failure recall, and discrimination
at one observed operating point. In this study the specialized conditions
share one base family and four checkpoints, so they are four
conditions rather than four independent replications, and the training
procedure bundles labels, rationales, weighting, and checkpoint selection.
```

### C016 — sections/01_background_related_work.tex:38

Fontes: `hsieh2023distilling`.

Trecho literal do manuscrito:

```latex
Parameter-efficient fine-tuning adapts compact models at modest cost
\citep{hu2022lora,dettmers2023qlora}, and Optuna supports reproducible
hyperparameter search \citep{akiba2019optuna}. Specialized detectors have been
built for hallucination localization \citep{andriushchenko2026efficient}.
Rationale-augmented distillation supplies a teacher explanation together with
the label and has improved compact models in other tasks
\citep{hsieh2023distilling}. Such supervision can change both the decision
threshold and the category the model prefers, so a specialization study must
separate exact agreement, alert precision, failure recall, and discrimination
at one observed operating point. In this study the specialized conditions
share one base family and four checkpoints, so they are four
conditions rather than four independent replications, and the training
procedure bundles labels, rationales, weighting, and checkpoint selection.
```

### C017 — sections/01_background_related_work.tex:49

Fontes: `pythoncompile`, `microsoftpyright`.

Trecho literal do manuscrito:

```latex
Compilation and type checking provide deterministic, partial evidence about
source text \citep{pythoncompile,microsoftpyright}. Compilation answers a
compilability question; a type checker reports possible faults
without observing execution. Static analysis has been combined with model
judgment and repair in iterative workflows \citep{dolcetti2026feedback}, and
execution feedback can improve self-debugging \citep{chen2024selfdebug}. The
evidence is incomplete in a specific way: a clean static report does not
establish functional correctness, and a warning may be unsupported by the
tests. Supplying diagnostics to a detector is not the same as a deployed
ensemble, and iterative revision is not the same as one classification call.
We keep standalone tools, retrospective combinations, detector feedback, and
revision as separate interventions with separate cohorts and units.
```

### C018 — sections/01_background_related_work.tex:52

Fontes: `dolcetti2026feedback`.

Trecho literal do manuscrito:

```latex
Compilation and type checking provide deterministic, partial evidence about
source text \citep{pythoncompile,microsoftpyright}. Compilation answers a
compilability question; a type checker reports possible faults
without observing execution. Static analysis has been combined with model
judgment and repair in iterative workflows \citep{dolcetti2026feedback}, and
execution feedback can improve self-debugging \citep{chen2024selfdebug}. The
evidence is incomplete in a specific way: a clean static report does not
establish functional correctness, and a warning may be unsupported by the
tests. Supplying diagnostics to a detector is not the same as a deployed
ensemble, and iterative revision is not the same as one classification call.
We keep standalone tools, retrospective combinations, detector feedback, and
revision as separate interventions with separate cohorts and units.
```

### C019 — sections/01_background_related_work.tex:53

Fontes: `chen2024selfdebug`.

Trecho literal do manuscrito:

```latex
Compilation and type checking provide deterministic, partial evidence about
source text \citep{pythoncompile,microsoftpyright}. Compilation answers a
compilability question; a type checker reports possible faults
without observing execution. Static analysis has been combined with model
judgment and repair in iterative workflows \citep{dolcetti2026feedback}, and
execution feedback can improve self-debugging \citep{chen2024selfdebug}. The
evidence is incomplete in a specific way: a clean static report does not
establish functional correctness, and a warning may be unsupported by the
tests. Supplying diagnostics to a detector is not the same as a deployed
ensemble, and iterative revision is not the same as one classification call.
We keep standalone tools, retrospective combinations, detector feedback, and
revision as separate interventions with separate cohorts and units.
```

### C020 — sections/02_methodology.tex:10

Fontes: `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`, `liu2024evalperf`.

Trecho literal do manuscrito:

```latex
The study uses EvalPlus tasks from HumanEval+ and MBPP+
\citep{chen2021humaneval,austin2021mbpp,liu2023evalplus,liu2024evalperf}. The corpus contains
6,193 execution-verified candidates from 11 local generators and 563 tasks.
A deterministic, task-grouped split assigns whole tasks to training,
validation, and test; the test side has 113 tasks and 1,243 unique candidates
(11 per task). All detector conditions are evaluated on those same 1,243
candidates, so conditions are matched at the candidate level while tasks, not
candidates, are the clustering unit. The 6,193-candidate corpus also supports
rationale records and specialization training; those records never enter the
held-out detector evaluation.
```

### C021 — sections/03_experimental_setup.tex:65

Fontes: `gemmateam2025gemma3`, `gemmateam2026gemma4`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C022 — sections/03_experimental_setup.tex:66

Fontes: `openai2025gptoss`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C023 — sections/03_experimental_setup.tex:67

Fontes: `rastogi2025devstral`, `mistralai2025devstral2`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C024 — sections/03_experimental_setup.tex:68

Fontes: `zai2026glm47flash`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C025 — sections/03_experimental_setup.tex:68

Fontes: `meta2026museglimmer`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C026 — sections/03_experimental_setup.tex:69

Fontes: `ornithteam2026ornith15`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C027 — sections/03_experimental_setup.tex:69

Fontes: `hui2024qwen25coder`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C028 — sections/03_experimental_setup.tex:70

Fontes: `qwenteam2026qwen38`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C029 — sections/03_experimental_setup.tex:71

Fontes: `qwenteam2025qwen3coder30b`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C030 — sections/03_experimental_setup.tex:72

Fontes: `deepseekai2026deepseekv41flash`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C031 — sections/03_experimental_setup.tex:73

Fontes: `xiaomimimo2026mimov26flash`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2026glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder},
Qwen 3.8 27B \citep{qwenteam2026qwen38}, Qwen 3 Coder 30B
\citep{qwenteam2025qwen3coder30b}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. The MiMo reference describes the public
Flash-RL model card; inference used the provider alias \texttt{mimo-v2.6-flash}.
```

### C032 — sections/03_experimental_setup.tex:77

Fontes: `giagnorio2026quantization`.

Trecho literal do manuscrito:

```latex
Local models used 4-bit quantized weights, a setting evaluated for code
generation in prior work \citep{giagnorio2026quantization}. Gemma base and
specialized checkpoints were loaded from local weights; hosted models were
accessed through their providers, and their precision was not controlled.
Candidate collection used temperature 1.0; teacher, detector, feedback, and
revision inference used 0.0, with internal reasoning modes disabled where the
runtime exposed the option. Other decoding parameters were not varied.
Quantization and backend differences are part of the evaluated conditions;
they are not a controlled architecture or scale experiment.
```

### C033 — sections/03_experimental_setup.tex:95

Fontes: `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`, `liu2024evalperf`.

Trecho literal do manuscrito:

```latex
Generation used HumanEval+ and MBPP+ task specifications
\citep{chen2021humaneval,austin2021mbpp,liu2023evalplus,liu2024evalperf}. HumanEval+ prompts supplied the
target signature and requested the body; MBPP+ requested a complete function.
A system instruction asked for Python code without explanations, tests, or
usage examples. Responses were stored as delivered. The oracle recovered a
candidate through the extraction contract, compiled it, and executed the
available tests under a 30-second limit per launched process. The resulting
labels are the reference outcomes in Table~\ref{tab:outcomes}.
```

### C034 — sections/03_experimental_setup.tex:140

Fontes: `dettmers2023qlora`, `hu2022lora`.

Trecho literal do manuscrito:

```latex
Adaptation used quantized low-rank adaptation (QLoRA) with 4-bit NormalFloat
quantization and LoRA adapters \citep{dettmers2023qlora,hu2022lora}. Optuna
with Tree-structured Parzen Estimator sampling searched LoRA rank and alpha in
{8, 16, 32}, dropout in {0.05, 0.1}, learning rate in {5e-5, 1e-4}, adapter
bias in {none, all, lora\_only}, and three or four epochs
\citep{akiba2019optuna}. The search recorded 54 trials across three databases and four studies: 41
completed, 9 were pruned, 1 failed, and 3 remained marked running. The main
database contributed 29 trials (21 complete), the balanced database 24 (19),
and the accuracy retrain 1 (1). Some configurations excluded Syntax from training and some
undersampled majority classes at ratios such as 1:1:1 and 3:3:1; these
operations applied to training only and left validation and test unchanged.
Training used causal language-model cross-entropy, with an optional class-token
weighting that increased the loss on label names.
```

### C035 — sections/03_experimental_setup.tex:144

Fontes: `akiba2019optuna`.

Trecho literal do manuscrito:

```latex
Adaptation used quantized low-rank adaptation (QLoRA) with 4-bit NormalFloat
quantization and LoRA adapters \citep{dettmers2023qlora,hu2022lora}. Optuna
with Tree-structured Parzen Estimator sampling searched LoRA rank and alpha in
{8, 16, 32}, dropout in {0.05, 0.1}, learning rate in {5e-5, 1e-4}, adapter
bias in {none, all, lora\_only}, and three or four epochs
\citep{akiba2019optuna}. The search recorded 54 trials across three databases and four studies: 41
completed, 9 were pruned, 1 failed, and 3 remained marked running. The main
database contributed 29 trials (21 complete), the balanced database 24 (19),
and the accuracy retrain 1 (1). Some configurations excluded Syntax from training and some
undersampled majority classes at ratios such as 1:1:1 and 3:3:1; these
operations applied to training only and left validation and test unchanged.
Training used causal language-model cross-entropy, with an optional class-token
weighting that increased the loss on label names.
```


