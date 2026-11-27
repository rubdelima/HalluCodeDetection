# Auditoria das referências de SQJ

**Veredito da rodada automatizada online (literal):**

```text
VERDICT-LINE: PARTIAL-PASS: 27/36 verified, 0 errors, 5 warnings (0 checks skipped) — 3 MISSING_DOI, 2 ENTRY_TYPE_MISMATCH, 1 AUTHOR_LIST_DIFFERS, 1 CANONICAL_INSTANCE, 1 VENUE_MISMATCH
```

O resultado de existência e suporte abaixo é a auditoria das fontes primárias; os alertas e as limitações do programa são discriminados em [VALIDACAO_ONLINE.md](VALIDACAO_ONLINE.md).

Consulta: **27 de novembro de 2026**. Manuscrito: `sqj/main.tex`, seus arquivos efetivamente incluídos e `sqj/refs.bib`. Este relatório examina existência, identidade bibliográfica, suporte das afirmações e links oficiais dos modelos. Não modifica o artigo, a bibliografia ou os resultados experimentais.

**Resultado principal:** foram localizadas fontes públicas reais correspondentes às **36 entradas**. Não foi identificada referência fabricada. Isso não equivale a confirmar toda afirmação: há diferenças de escopo, atribuições incompletas e metadados que precisam de revisão.

**Cobertura completa:** 36/36 chaves citadas, 35 comandos de citação e 52 associações entre ocorrência e fonte. Não há chave ausente nem entrada não citada. Veredictos dessas 52 associações: **30 CONFIRMED; 22 PARTIAL; 0 REJECTED; 0 BLOCKED**.

Uma associação PARTIAL pode conter um componente sustentado e outro rejeitado, ou sustentar apenas uma parte de uma frase com várias fontes. As 3 rejeições de subafirmações da revisão cética não são 3 novas associações e não devem ser somadas à contagem de 52. A verdade sobre o software atual também não deve ser confundida com o conteúdo de um artigo antigo.

## O que corrigir primeiro

| Prioridade | Local | Achado | Providência sugerida |
|---|---|---|---|
| Alta | Background, linhas 49–50 | `compile()` não verifica disponibilidade nem executa imports. O Setup já descreve corretamente esse limite. | Remover “import-level” e manter a descrição de compilabilidade/sintaxe. Contraprova em `compile_import_check.json`. |
| Alta | C008, C009 e C020 | Liu 2023 apresenta HumanEval+, mas MBPP é extensão futura; não documenta MBPP+ nem o conjunto combinado de 563. | Manter as referências de origem e acrescentar fonte versionada do dataset/software e identificação do conjunto congelado usado. |
| Alta | Tabela de modelos e C028–C031 | Referências genéricas não demonstram todos os checkpoints e aliases executados; lançamento Qwen3-Coder enfatiza 480B, enquanto a tabela usa 30B. | Acrescentar os cartões específicos arquivados, inclusive Qwen3.8-27B, e documentar a relação entre alias e checkpoint. |
| Média | C024 | O cartão GLM-4.7-Flash é real; o ano 2025 não está demonstrado. Seu repositório foi criado em janeiro de 2026. | Confirmar a data do cartão específico, distinguir o relatório GLM-4.5 citado dentro dele e acrescentar data de acesso. |
| Média | Legenda/tamanhos da tabela | A legenda promete totais, mas há classes nominais, arredondamentos e uma contagem de backbone. | Declarar a convenção; GPT-OSS informa 20,91B; Qwen3-Coder-30B, 30,5B; Muse, cerca de 29,6B. DeepSeek qualifica 552B como backbone. |
| Média | C031 | O documento citado chama-se MiMo-V2.6-Flash-RL; o título local e o endpoint omitem RL. | Usar o título do documento e registrar a relação com o serviço usado, sem presumir equivalência dos pesos. |
| Editorial | C003, C010, C012 e C018 | Há afirmações coletivas e generalizações mais amplas que cada fonte isolada. | Separar julgamento estruturado, sobrecorreção e efeitos da evidência; restringir generalizações sobre a área e distinguir feedback estático de testes. |

## Como conferir as evidências

Cada uma das 36 fontes tem uma pasta em [`sources/`](../../sources). Os documentos originais recebidos são PDFs, HTML ou Markdown oficiais. `paper.txt` e variantes são extrações desses documentos, não reconstruções de memória. Os manifestos registram URL solicitada/final, horário UTC, tipo, tamanho e SHA-256. Falhas e páginas de desafio foram mantidas como diagnóstico e não usadas como evidência textual.

**Documentos completos:** 27 fontes citadas têm PDF; as demais são cartões, páginas oficiais ou documentação de software. **Fontes editáveis:** 21 trabalhos têm arquivo original de fonte arXiv e diretório `editable-source/`, com 161 arquivos `.tex`. Os PDFs restantes estão disponíveis mesmo quando o editor não publicou o LaTeX. Não foi criado um falso fonte editável a partir de PDF.

Para trabalhos com publicação e preprint, a ficha abaixo identifica a versão realmente lida. Correspondência de título e autores não significa que as duas versões sejam idênticas. CodeTransBenchmark/2027 é uma publicação real, disponibilizada online em novembro de 2026 e atribuída ao volume de 2027.

O arquivo [`MANIFEST.sha256`](MANIFEST.sha256) permite detectar alterações locais posteriores; não constitui assinatura do editor. A cópia congelada do texto auditado está em [`manuscript_snapshot/`](manuscript_snapshot/) e seus hashes em [`inventory.json`](inventory.json).

## Matriz completa de ocorrência e fonte

CONFIRMED = sustenta a afirmação, no escopo explicitado. PARTIAL = requer precisão de atribuição, versão, identidade ou alcance. REJECTED = afirmação contradita ou não sustentada. BLOCKED = conteúdo necessário não pôde ser consultado. Nenhuma ausência em um único índice foi usada como prova de fabricação.

| Ocorrência | Fonte | Veredicto | Limite ou evidência |
|---|---|---|---|
| C001 | `liu2023evalplus` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C001 | `tian2025codehalu` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C002 | `tong2024codejudge` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C003 | `jin2026reviewers` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C003 | `zhan2026judge` | PARTIAL | Sustenta mudança com evidência; sobrecorreção/rejeição de código correto é sustentada sobretudo por Jin. |
| C004 | `andriushchenko2026efficient` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C005 | `hsieh2023distilling` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C006 | `dolcetti2026feedback` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C007 | `chen2024selfdebug` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C008 | `liu2023evalplus` | PARTIAL | O paper original não documenta MBPP+ nem a soma 563; requer versão histórica do dataset/software. |
| C009 | `liu2023evalplus` | PARTIAL | HumanEval+ confirmado; extensão MBPP+ não está no artigo de 2023. |
| C010 | `dou2026wrongcode` | PARTIAL | Estudo de código incorreto confirmado; inferência histórica sobre predominância não é resultado medido. |
| C010 | `lee2025hallucination` | PARTIAL | Survey apoia contexto; enfatiza falta de padronização e não estabelece referência universal. |
| C010 | `tian2025codehalu` | PARTIAL | Exemplo primário de execução confirmado; adoção como referência de toda a área não foi medida. |
| C011 | `huang2024effibench` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C011 | `kowalczuk2027codetrans` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C011 | `liu2024evalperf` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C011 | `patcas2026codequality` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C012 | `jin2026reviewers` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C012 | `tong2024codejudge` | PARTIAL | Sustenta análise estruturada; sobre-rejeição/sensibilidade dependem das outras fontes do grupo. |
| C012 | `zhan2026judge` | PARTIAL | Sustenta apresentação de evidência; seu FPR é aceitar patch incorreto, não sobre-rejeitar correto. |
| C013 | `dettmers2023qlora` | CONFIRMED | Adaptação eficiente de modelos quantizados. |
| C013 | `hu2022lora` | CONFIRMED | Adaptação com menos parâmetros treináveis; não é medição de custo deste experimento. |
| C014 | `akiba2019optuna` | CONFIRMED | Supports indica capacidade, não garantia: requer sementes, objetivo determinístico e condições de paralelismo. |
| C015 | `andriushchenko2026efficient` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C016 | `hsieh2023distilling` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C017 | `microsoftpyright` | CONFIRMED | Análise estática de tipos; sem garantia universal de completude ou determinismo. |
| C017 | `pythoncompile` | PARTIAL | Evidência sintática confirmada; frase seguinte sobre imports rejeitada. |
| C018 | `dolcetti2026feedback` | PARTIAL | Pipeline e reparo são confirmados; agentic é interpretação e feedback inclui testes além de análise estática. |
| C019 | `chen2024selfdebug` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C020 | `austin2021mbpp` | PARTIAL | Define MBPP original, não MBPP+ nem 399 tarefas. |
| C020 | `chen2021humaneval` | PARTIAL | Define HumanEval original, não a extensão + nem o recorte congelado. |
| C020 | `liu2023evalplus` | PARTIAL | A referência cobre EvalPlus/HumanEval+; MBPP+ exige citação/versionamento suplementar. |
| C021 | `gemmateam2025gemma3` | CONFIRMED | Relatório real; família 4B/IT sustentada; identificadores locais distinguem as condições. |
| C021 | `gemmateam2026gemma4` | CONFIRMED | Relatório real; 31B e designações E2B/E4B sustentados; separar totais de efetivos. |
| C022 | `openai2025gptoss` | PARTIAL | Identidade e metadados confirmados; tabela chama 20B de total, mas relatório informa 20,91B totais. |
| C023 | `mistralai2025devstral2` | CONFIRMED | Lançamento oficial 09/12/2025 distingue Small 2 24B de Devstral 2 123B. |
| C023 | `rastogi2025devstral` | CONFIRMED | Relatório original Devstral-Small real; Small 2 depende da fonte complementar na mesma chamada. |
| C024 | `zai2025glm47flash` | PARTIAL | URL/cartão correspondem; ano 2025 não sustentado (repo criado 19/01/2026); 30B é classe nominal e API conta 31,22B. |
| C025 | `meta2026museglimmer` | PARTIAL | Fonte/autoria/data reais; cartão informa aproximadamente 29,6B totais em vez do total 30B da tabela. |
| C026 | `ornithteam2026ornith15` | CONFIRMED | Relatório oficial agosto 2026 confirma escala 35B MoE; papéis no estudo dependem dos registros locais. |
| C027 | `hui2024qwen25coder` | CONFIRMED | Relatório arXiv real confirma ambas as escalas 7B e 32B. |
| C028 | `yang2025qwen3` | PARTIAL | Relatório Qwen3 real; não demonstra Qwen3.8-27B. Cartão correto suplementar encontrado e arquivado, mas ainda não citado. |
| C029 | `qwenteam2025qwen3coder` | PARTIAL | Lançamento real enfatiza 480B-A35B; cartão 30B-A3B complementar arquivado informa 30,5B totais/3,3B ativos. |
| C030 | `deepseekai2026deepseekv41flash` | PARTIAL | Cartão real e metadados corretos; 552B qualificado como backbone, não total universal; Engram descrito separadamente. |
| C031 | `xiaomimimo2026mimov26flash` | PARTIAL | Cartão real sustenta 309B totais, mas título original é MiMo-V2.6-Flash-RL; equivalência ao endpoint sem RL requer proveniência. |
| C032 | `giagnorio2026quantization` | CONFIRMED | Afirmação sustentada dentro do escopo descrito na ficha da fonte. |
| C033 | `austin2021mbpp` | PARTIAL | Fonte de origem; extensão + exige EvalPlus e sua versão. |
| C033 | `chen2021humaneval` | PARTIAL | Fonte de origem; extensão + exige EvalPlus e sua versão. |
| C034 | `dettmers2023qlora` | CONFIRMED | NF4 de 4 bits e adaptadores LoRA constam no artigo. |
| C034 | `hu2022lora` | CONFIRMED | Fonte sustenta a técnica LoRA; uso concreto depende dos registros locais. |
| C035 | `akiba2019optuna` | CONFIRMED | Optuna implementa TPE; trials deste estudo exigem artefatos locais. |

## Catálogo dos 36 documentos de origem

| Chave | Identificador ou link citado | Documento local | Fonte editável |
|---|---|---|---|
| `liu2023evalplus` | [fonte citada](https://doi.org/10.52202/075280-0943) | [alternative.pdf](../../sources/liu2023evalplus/alternative.pdf) | [LaTeX original](../../sources/liu2023evalplus/editable-source) |
| `tian2025codehalu` | [fonte citada](https://doi.org/10.1609/aaai.v39i24.34717) | [alternative.pdf](../../sources/tian2025codehalu/alternative.pdf) | [LaTeX original](../../sources/tian2025codehalu/editable-source) |
| `dou2026wrongcode` | [fonte citada](https://doi.org/10.1007/s11432-025-4632-8) | [paper.pdf](../../sources/dou2026wrongcode/paper.pdf) | [LaTeX original](../../sources/dou2026wrongcode/editable-source) |
| `lee2025hallucination` | [fonte citada](https://doi.org/10.48550/arXiv.2504.20799) | [paper.pdf](../../sources/lee2025hallucination/paper.pdf) | Não disponibilizado nesta coleta; documento acima preservado |
| `liu2024evalperf` | [fonte citada](https://openreview.net/forum?id=IBCBMeAhmC) | [alternative.pdf](../../sources/liu2024evalperf/alternative.pdf) | [LaTeX original](../../sources/liu2024evalperf/editable-source) |
| `kowalczuk2027codetrans` | [fonte citada](https://doi.org/10.1007/s10664-026-10968-3) | [published.pdf](../../sources/kowalczuk2027codetrans/published.pdf) | [LaTeX original](../../sources/kowalczuk2027codetrans/editable-source) |
| `tong2024codejudge` | [fonte citada](https://doi.org/10.18653/v1/2024.emnlp-main.1118) | [paper.pdf](../../sources/tong2024codejudge/paper.pdf) | Não disponibilizado nesta coleta; documento acima preservado |
| `jin2026reviewers` | [fonte citada](https://doi.org/10.1007/s10515-026-00638-5) | [published.pdf](../../sources/jin2026reviewers/published.pdf) | [LaTeX original](../../sources/jin2026reviewers/editable-source) |
| `zhan2026judge` | [fonte citada](https://doi.org/10.4230/LIPIcs.ESEM.2026.21) | [alternative.pdf](../../sources/zhan2026judge/alternative.pdf) | Não disponibilizado nesta coleta; documento acima preservado |
| `andriushchenko2026efficient` | [fonte citada](https://doi.org/10.18653/v1/2026.findings-acl.2143) | [paper.pdf](../../sources/andriushchenko2026efficient/paper.pdf) | Não disponibilizado nesta coleta; documento acima preservado |
| `hsieh2023distilling` | [fonte citada](https://doi.org/10.18653/v1/2023.findings-acl.507) | [paper.pdf](../../sources/hsieh2023distilling/paper.pdf) | Não disponibilizado nesta coleta; documento acima preservado |
| `dolcetti2026feedback` | [fonte citada](https://doi.org/10.1007/s44163-026-01009-5) | [published.pdf](../../sources/dolcetti2026feedback/published.pdf) | [LaTeX original](../../sources/dolcetti2026feedback/editable-source) |
| `chen2024selfdebug` | [fonte citada](https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html) | [paper.pdf](../../sources/chen2024selfdebug/paper.pdf) | [LaTeX original](../../sources/chen2024selfdebug/editable-source) |
| `patcas2026codequality` | [fonte citada](https://doi.org/10.1007/s10664-026-10858-8) | [alternative.pdf](../../sources/patcas2026codequality/alternative.pdf) | Não disponibilizado nesta coleta; documento acima preservado |
| `huang2024effibench` | [fonte citada](https://doi.org/10.52202/079017-0367) | [alternative.pdf](../../sources/huang2024effibench/alternative.pdf) | [LaTeX original](../../sources/huang2024effibench/editable-source) |
| `rastogi2025devstral` | [fonte citada](https://doi.org/10.48550/arXiv.2509.25193) | [paper.pdf](../../sources/rastogi2025devstral/paper.pdf) | [LaTeX original](../../sources/rastogi2025devstral/editable-source) |
| `mistralai2025devstral2` | [fonte citada](https://mistral.ai/news/devstral-2-vibe-cli/) | [release.html](../../sources/mistralai2025devstral2/release.html) | Não disponibilizado nesta coleta; documento acima preservado |
| `zai2025glm47flash` | [fonte citada](https://huggingface.co/zai-org/GLM-4.7-Flash) | [card.md](../../sources/zai2025glm47flash/card.md) | Não disponibilizado nesta coleta; documento acima preservado |
| `gemmateam2025gemma3` | [fonte citada](https://doi.org/10.48550/arXiv.2503.19786) | [paper.pdf](../../sources/gemmateam2025gemma3/paper.pdf) | [LaTeX original](../../sources/gemmateam2025gemma3/editable-source) |
| `gemmateam2026gemma4` | [fonte citada](https://doi.org/10.48550/arXiv.2607.02770) | [paper.pdf](../../sources/gemmateam2026gemma4/paper.pdf) | [LaTeX original](../../sources/gemmateam2026gemma4/editable-source) |
| `openai2025gptoss` | [fonte citada](https://doi.org/10.48550/arXiv.2508.10925) | [paper.pdf](../../sources/openai2025gptoss/paper.pdf) | [LaTeX original](../../sources/openai2025gptoss/editable-source) |
| `meta2026museglimmer` | [fonte citada](https://huggingface.co/meta-models/Muse-Glimmer-30B) | [card.md](../../sources/meta2026museglimmer/card.md) | Não disponibilizado nesta coleta; documento acima preservado |
| `ornithteam2026ornith15` | [fonte citada](https://ornith.ai/ornith_1_5.html) | [release.html](../../sources/ornithteam2026ornith15/release.html) | Não disponibilizado nesta coleta; documento acima preservado |
| `hui2024qwen25coder` | [fonte citada](https://doi.org/10.48550/arXiv.2409.12186) | [paper.pdf](../../sources/hui2024qwen25coder/paper.pdf) | [LaTeX original](../../sources/hui2024qwen25coder/editable-source) |
| `yang2025qwen3` | [fonte citada](https://doi.org/10.48550/arXiv.2505.09388) | [paper.pdf](../../sources/yang2025qwen3/paper.pdf) | [LaTeX original](../../sources/yang2025qwen3/editable-source) |
| `qwenteam2025qwen3coder` | [fonte citada](https://qwenlm.github.io/blog/qwen3-coder/) | [release.html](../../sources/qwenteam2025qwen3coder/release.html) | Não disponibilizado nesta coleta; documento acima preservado |
| `deepseekai2026deepseekv41flash` | [fonte citada](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) | [card.md](../../sources/deepseekai2026deepseekv41flash/card.md) | Não disponibilizado nesta coleta; documento acima preservado |
| `xiaomimimo2026mimov26flash` | [fonte citada](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL) | [card.md](../../sources/xiaomimimo2026mimov26flash/card.md) | Não disponibilizado nesta coleta; documento acima preservado |
| `hu2022lora` | [fonte citada](https://openreview.net/forum?id=nZeVKeeFYf9) | [arxiv-paper.pdf](../../sources/hu2022lora/arxiv-paper.pdf) | [LaTeX original](../../sources/hu2022lora/editable-source) |
| `dettmers2023qlora` | [fonte citada](https://arxiv.org/abs/2305.14314) | [published-paper.pdf](../../sources/dettmers2023qlora/published-paper.pdf) | [LaTeX original](../../sources/dettmers2023qlora/editable-source) |
| `akiba2019optuna` | [fonte citada](https://doi.org/10.1145/3292500.3330701) | [paper.pdf](../../sources/akiba2019optuna/paper.pdf) | [LaTeX original](../../sources/akiba2019optuna/editable-source) |
| `chen2021humaneval` | [fonte citada](https://doi.org/10.48550/arXiv.2107.03374) | [paper.pdf](../../sources/chen2021humaneval/paper.pdf) | [LaTeX original](../../sources/chen2021humaneval/editable-source) |
| `austin2021mbpp` | [fonte citada](https://doi.org/10.48550/arXiv.2108.07732) | [paper.pdf](../../sources/austin2021mbpp/paper.pdf) | [LaTeX original](../../sources/austin2021mbpp/editable-source) |
| `pythoncompile` | [fonte citada](https://docs.python.org/3.13/library/functions.html#compile) | [landing.html](../../sources/pythoncompile/landing.html) | Não disponibilizado nesta coleta; documento acima preservado |
| `microsoftpyright` | [fonte citada](https://github.com/microsoft/pyright) | [README.md](../../sources/microsoftpyright/README.md) | Não disponibilizado nesta coleta; documento acima preservado |
| `giagnorio2026quantization` | [fonte citada](https://doi.org/10.1145/3794763.3794810) | [paper.pdf](../../sources/giagnorio2026quantization/paper.pdf) | [LaTeX original](../../sources/giagnorio2026quantization/editable-source) |

## Fichas de evidência: literatura científica

### Auditoria das fontes científicas e das afirmações citadas

Verificação em 27/11/2026. Escopo: 16 referências de literatura, todos os seus usos no manuscrito ativo, incluindo o estudo de quantização. As demais referências de modelos/métodos são examinadas em arquivos separados. Não houve alteração no manuscrito ou na bibliografia.

**Cobertura:** 16 trabalhos reais; 27 associações ocorrência–fonte: 17 CONFIRMED, 10 PARTIAL. Nenhuma fonte deste lote foi demonstrada fabricada. PARTIAL significa escopo ou atribuição incompleta, não falsificação da referência.

Cada ficha separa existência/metadados, trecho verificável e interpretação. As citações externas são deliberadamente curtas (máximo de 25 palavras por fonte); contexto completo está no arquivo local. Os números de linha referem-se ao texto extraído, não ao LaTeX do autor. Os arquivos `.numbered.txt` tornam a localização independente do editor. Os PDFs não são fontes editáveis TeX: onde disponível, o original editável está no arquivo `arxiv-source.tar`, cujo tipo real consta no manifesto.

As pastas também preservam respostas de bloqueio e erros de download; uma resposta HTTP 200 com desafio JavaScript não foi aceita como artigo. `provenance.json`, `fallback-provenance.json` e `*.fetch.json` registram URL, momento, conteúdo e SHA-256 de cada tentativa. `web-extract.txt` é uma extração da ferramenta de navegação, não HTML original ou substituto de PDF.

#### Problemas que merecem revisão

1. **EvalPlus/563 tarefas:** a publicação de 2023 trata HumanEval+ com 164 tarefas. Referenciar também o release/dataset que contém as 399 MBPP+ usadas no corpus. A contagem do estudo pode ser correta e ainda assim não estar documentada pela referência bibliográfica citada.
2. **Escopo das citações coletivas:** CodeJudge sustenta julgamento estruturado; Jin sustenta sobrecorreção; Zhan sustenta efeitos da evidência apresentada. Separar essas atribuições evita fazer cada fonte carregar todas as partes da frase.
3. **Lee e predominância da execução:** é survey e não mede a adoção histórica de execução como referência da área; prefira dizer que vários estudos usam execução.
4. **Dolcetti:** usa C, Infer e feedback de testes, até seis iterações. A existência de reparo iterativo está confirmada; isso não demonstra efeito isolado de diagnósticos estáticos no protocolo Python/Pyright.
5. **Metadados:** não classificar CodeTransBenchmark/2027 como inventado: a publicação online de 03/11/2026 está no volume 2027. Tampouco interpretar DOI DataCite ausente do Crossref como DOI falso.

#### Fichas por referência

##### `liu2023evalplus`

**Existência e metadados:** Título, quatro autores, NeurIPS 36/2023 e DOI conferem. Crossref fornece páginas 21558–21572, ausentes no BibTeX; adição opcional.

**Versão realmente consultada:** PDF arXiv 2305.01210v2, 2023, versão do mesmo trabalho; metadados da publicação confirmados nos anais e Crossref.

**Fonte primária:** [registro oficial](https://proceedings.neurips.cc/paper_files/paper/2023/hash/43e9d647ccd3e4b7b5baab53f0368686-Abstract-Conference.html). Documento local: [alternative.txt](../../sources/liu2023evalplus/alternative.txt), linha 31, página PDF 1.

> the popular H UMAN E VAL benchmark by 80×

**Avaliação:** O artigo de 2023 amplia HumanEval para HumanEval+ e discute incorreções não detectadas por testes insuficientes; Apêndice A, linhas 925–931 do texto local, define timeout. Não apresenta avaliação MBPP+ nem conjunto combinado de 563 tarefas; menciona MBPP como extensão futura na conclusão (linhas 667–670). A atribuição do conjunto combinado exige também a versão histórica do software/dataset EvalPlus, além da referência do artigo.

**Usos no manuscrito:**

- **C001**, `sqj/sections/00_introduction.tex:9` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C008**, `sqj/sections/00_introduction.tex:59` — **PARTIAL**. O paper original não documenta MBPP+ nem a soma 563; requer versão histórica do dataset/software.
- **C009**, `sqj/sections/01_background_related_work.tex:11` — **PARTIAL**. HumanEval+ confirmado; extensão MBPP+ não está no artigo de 2023.
- **C020**, `sqj/sections/02_methodology.tex:10` — **PARTIAL**. A referência cobre EvalPlus/HumanEval+; MBPP+ exige citação/versionamento suplementar.


##### `tian2025codehalu`

**Existência e metadados:** Nove autores, título, AAAI 39(24), 25300–25308, 2025 e DOI correspondem ao registro Crossref.

**Versão realmente consultada:** PDF arXiv 2405.00253v4 de janeiro de 2025; página AAAI protege download por desafio. Metadados da publicação conferidos independentemente.

**Fonte primária:** [registro oficial](https://arxiv.org/abs/2405.00253). Documento local: [landing.txt](../../sources/tian2025codehalu/landing.txt), linha 18.

> propose a classification method for code hallucination based on execution verification

**Avaliação:** Confirma código sintaticamente plausível que não executa ou não satisfaz requisitos, classificação por execução e categorias de recursos/lógica. O PDF local, linhas 181–188, discute limites de tempo/memória e laços infinitos. Sua taxonomia é mapping/naming/resource/logic, não os quatro rótulos deste manuscrito. É evidência de uma abordagem baseada em execução; não mede adoção dessa abordagem em toda a área.

**Usos no manuscrito:**

- **C001**, `sqj/sections/00_introduction.tex:9` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C010**, `sqj/sections/01_background_related_work.tex:13` — **PARTIAL**. Exemplo primário de execução confirmado; adoção como referência de toda a área não foi medida.


##### `dou2026wrongcode`

**Existência e metadados:** Os 17 autores, título, revista, volume 69, artigo 112107, ano 2026 e DOI conferem no Crossref e na página editorial. Não é uma referência fabricada.

**Versão realmente consultada:** Texto completo: arXiv 2407.06153v2, 17/10/2025. Publicação: Science China Information Sciences, 04/01/2026; PDF editorial indisponível, resposta HTML preservada como falha.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s11432-025-4632-8). Documento local: [paper.txt](../../sources/dou2026wrongcode/paper.txt), linha 37, página PDF 1.

> a taxonomy of bugs

**Avaliação:** Estudo empírico de código incorreto e taxonomia de três categorias/dez subcategorias. A versão final está sob assinatura; foi obtido o preprint dos autores, que sustenta o conteúdo geral citado, e os metadados da versão final. Não foi presumida identidade integral entre preprint e versão editorial nem uma medida de predominância da execução no campo.

**Usos no manuscrito:**

- **C010**, `sqj/sections/01_background_related_work.tex:13` — **PARTIAL**. Estudo de código incorreto confirmado; inferência histórica sobre predominância não é resultado medido.


##### `lee2025hallucination`

**Existência e metadados:** Título, seis autores, ano e identificador arXiv conferem. DOI 10.48550 é do DataCite/arXiv; retorno 404 no Crossref não prova inexistência.

**Versão realmente consultada:** PDF arXiv 2504.20799; o endpoint /src retornou PDF em vez de arquivo TeX. Essa limitação está registrada, sem tratar PDF como fonte editável.

**Fonte primária:** [registro oficial](https://arxiv.org/abs/2504.20799). Documento local: [paper.txt](../../sources/lee2025hallucination/paper.txt), linha 29, página PDF 1.

> there remains a lack of standardized methods

**Avaliação:** É um survey real e pertinente, mas não é uma nova avaliação primária por execução. Sua introdução afirma falta de métodos padronizados para alucinações e limitações de benchmarks gerais. Apoia contexto e diversidade de formas de avaliação; isoladamente, não estabelece que resultados de execução se tornaram a referência universal da área.

**Usos no manuscrito:**

- **C010**, `sqj/sections/01_background_related_work.tex:13` — **PARTIAL**. Survey apoia contexto; enfatiza falta de padronização e não estabelece referência universal.


##### `liu2024evalperf`

**Existência e metadados:** Título, seis autores, COLM 2024 e ID OpenReview correspondem. O PDF de autores identifica explicitamente a publicação no COLM 2024.

**Versão realmente consultada:** PDF arXiv 2408.06450v1, identificado como paper COLM 2024. Download direto OpenReview respondeu 403; falha mantida no manifesto.

**Fonte primária:** [registro oficial](https://openreview.net/forum?id=IBCBMeAhmC). Documento local: [alternative.txt](../../sources/liu2024evalperf/alternative.txt), linha 29, página PDF 1.

> DPE profiles the new solution

**Avaliação:** Mede eficiência executando/profilando soluções contra referências e define EvalPerf com 121 tarefas. Sustenta a frase geral sobre estudos de desempenho baseados em execução. Não é avaliação de detector de falhas sem testes.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `kowalczuk2027codetrans`

**Existência e metadados:** Quatro autores, título, volume 32, artigo 55 e DOI conferem. Ano 2027 está correto para o volume; publicação online ocorreu em 03/11/2026. Não é evidência de referência futura inventada.

**Versão realmente consultada:** PDF editorial completo, 53 páginas, publicado online em 2026 e alocado ao volume 2027. Preprint também preservado para distinguir versões.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s10664-026-10968-3). Documento local: [published.txt](../../sources/kowalczuk2027codetrans/published.txt), linha 176, página PDF 4.

> framework compiles, executes, and tests these translations

**Avaliação:** A avaliação compila, executa e testa traduções com casos dos datasets. Sustenta uso de execução para avaliar qualidade, com escopo de tradução/reparo entre linguagens. Não é estudo de detecção de código Python original sem execução.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `tong2024codejudge`

**Existência e metadados:** Título, dois autores, EMNLP 2024, páginas 20032–20051 e DOI conferem na ACL Anthology e Crossref.

**Versão realmente consultada:** PDF oficial ACL/EMNLP 2024, com metadados e HTML originais arquivados.

**Fonte primária:** [registro oficial](https://aclanthology.org/2024.emnlp-main.1118/). Documento local: [landing.txt](../../sources/tong2024codejudge/landing.txt), linha 53.

> We investigate different ways to guide the LLM in performing “slow thinking” to arrive at an in-depth and reliable evaluation.

**Avaliação:** Sustenta julgamento sem testes guiado por análise estruturada da funcionalidade. A frase conjunta sobre sensibilidade e sobre-rejeição precisa de Jin/Zhan para essas outras partes; não atribuir todos esses resultados a CodeJudge isoladamente.

**Usos no manuscrito:**

- **C002**, `sqj/sections/00_introduction.tex:25` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C012**, `sqj/sections/01_background_related_work.tex:25` — **PARTIAL**. Sustenta análise estruturada; sobre-rejeição/sensibilidade dependem das outras fontes do grupo.


##### `jin2026reviewers`

**Existência e metadados:** Título, dois autores, Automated Software Engineering 33, artigo 90, 2026 e DOI conferem. Publicação online: 26/06/2026.

**Versão realmente consultada:** PDF editorial completo obtido com link oficial de download; preprint arXiv 2603.00539 também arquivado e identificado separadamente.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s10515-026-00638-5). Documento local: [published.txt](../../sources/jin2026reviewers/published.txt), linha 26, página PDF 1.

> LLMs frequently misclassify correct code

**Avaliação:** Confirma rejeição indevida de implementações corretas e sensibilidade a prompts que pedem explicações/correções. É a fonte mais direta para sobrecorreção no conjunto citado. Não estender os resultados dos modelos/benchmarks estudados a todos os modelos.

**Usos no manuscrito:**

- **C003**, `sqj/sections/00_introduction.tex:27` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C012**, `sqj/sections/01_background_related_work.tex:25` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `zhan2026judge`

**Existência e metadados:** Título, quatro autores, ESEM 2026/LIPIcs 394, páginas 21:1–21:20, DOI e data 05/10/2026 conferem no editor. Crossref retornou 404; usar registro primário Dagstuhl, não declarar DOI inexistente.

**Versão realmente consultada:** PDF oficial Dagstuhl de 20 páginas; página editorial original e metadados BibTeX preservados no HTML.

**Fonte primária:** [registro oficial](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.21). Documento local: [alternative.txt](../../sources/zhan2026judge/alternative.txt), linha 32, página PDF 1.

> providing a developer reference patch leads to substantial and statistically significant

**Avaliação:** Demonstra sensibilidade à apresentação de evidências em 326 patches de 163 bugs Defects4J, GPT-4o e DeepSeek-V3. O resultado significativo refere-se à referência de patch; declarar testes passados não produziu viés significativo. Seu FPR mede aceitar patch incorreto como correto; não confundir com a sobre-rejeição de código correto examinada por Jin.

**Usos no manuscrito:**

- **C003**, `sqj/sections/00_introduction.tex:27` — **PARTIAL**. Sustenta mudança com evidência; sobrecorreção/rejeição de código correto é sustentada sobretudo por Jin.
- **C012**, `sqj/sections/01_background_related_work.tex:25` — **PARTIAL**. Sustenta apresentação de evidência; seu FPR é aceitar patch incorreto, não sobre-rejeitar correto.


##### `andriushchenko2026efficient`

**Existência e metadados:** Título, cinco autores, Findings ACL 2026, páginas 43197–43220 e DOI conferem. O V. consta nos metadados ACL/Crossref; PDF abrevia o nome do último autor.

**Versão realmente consultada:** PDF oficial ACL 2026, com HTML original e Crossref; não é apenas um resultado de busca.

**Fonte primária:** [registro oficial](https://aclanthology.org/2026.findings-acl.2143/). Documento local: [landing.txt](../../sources/andriushchenko2026efficient/landing.txt), linha 56.

> we train a lightweight Transformer-based detector that uses LLM internal representations to identify hallucinations

**Avaliação:** Confirma detector Transformer leve e localização de alucinações em nível de linha, usando representações internas do gerador. Não é o mesmo desenho do classificador por prompt e quatro rótulos deste estudo. A frase atual apenas diz que detectores especializados existem, o que é sustentado.

**Usos no manuscrito:**

- **C004**, `sqj/sections/00_introduction.tex:28` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C015**, `sqj/sections/01_background_related_work.tex:35` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `hsieh2023distilling`

**Existência e metadados:** Nove autores, título, Findings ACL 2023, páginas 8003–8017 e DOI conferem. Alex Ratner é a forma do nome registrada na ACL; BibTeX usa a mesma forma.

**Versão realmente consultada:** PDF e HTML oficiais ACL 2023. Método original multi-task: não presumir equivalência com a SFT causal concatenada utilizada aqui.

**Fonte primária:** [registro oficial](https://aclanthology.org/2023.findings-acl.507/). Documento local: [landing.txt](../../sources/hsieh2023distilling/landing.txt), linha 60.

> Our method extracts LLM rationales as additional supervision for training small models within a multi-task framework.

**Avaliação:** Confirma supervisão por rationale e label em multi-task e ganhos em quatro benchmarks NLP. O próprio manuscrito delimita a extrapolação como outras tarefas/elsewhere, adequadamente. Não comprova que racionales causaram ganho neste experimento; esse estudo não tem a ablação necessária.

**Usos no manuscrito:**

- **C005**, `sqj/sections/00_introduction.tex:30` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C016**, `sqj/sections/01_background_related_work.tex:38` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `dolcetti2026feedback`

**Existência e metadados:** Título, seis autores, Discover Artificial Intelligence 6, artigo 314, 2026 e DOI conferem. Publicação online: 05/03/2026.

**Versão realmente consultada:** PDF editorial oficial de 47 páginas; preprint arXiv 2412.14841v2 de 2025 arquivado separadamente. Use o editorial para afirmações sobre iteração.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s44163-026-01009-5). Documento local: [published.txt](../../sources/dolcetti2026feedback/published.txt), linha 35, página PDF 1.

> static analysis and incorrectness evaluation phases

**Avaliação:** Confirma pipeline de geração C, testes, Infer, avaliação por modelos e reparo iterativo (até seis iterações; linhas 482 e 507). O feedback inclui testes de correção e análise estática. Portanto sustenta a existência do workflow, mas não efeito causal isolado de feedback estático nem equivalência com o protocolo Python/Pyright de cinco ciclos deste estudo. Agentic é interpretação do manuscrito, não denominação necessária da fonte.

**Usos no manuscrito:**

- **C006**, `sqj/sections/00_introduction.tex:32` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C018**, `sqj/sections/01_background_related_work.tex:52` — **PARTIAL**. Pipeline e reparo são confirmados; agentic é interpretação e feedback inclui testes além de análise estática.


##### `chen2024selfdebug`

**Existência e metadados:** Título, quatro autores, ICLR 2024 e endereço dos anais conferem. Schärli/Schaerli é transliteração, não troca de autor.

**Versão realmente consultada:** PDF oficial ICLR 2024 e página dos anais; fonte arXiv 2304.05128 também preservada como versão anterior.

**Fonte primária:** [registro oficial](https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html). Documento local: [paper.txt](../../sources/chen2024selfdebug/paper.txt), linha 22, página PDF 1.

> investigating the execution results

**Avaliação:** Confirma auto-debug por execução e explicação e melhora nos benchmarks estudados. Em MBPP/TransCoder há testes disponíveis; no Spider, explicação de execução funciona sem testes de correção. Não usar esse trabalho para justificar que o protocolo atual empregou feedback dos testes de avaliação.

**Usos no manuscrito:**

- **C007**, `sqj/sections/00_introduction.tex:33` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C019**, `sqj/sections/01_background_related_work.tex:53` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `patcas2026codequality`

**Existência e metadados:** Título, dois autores, Empirical Software Engineering 31, artigo 118, 2026 e DOI conferem. Editora/Crossref usa Rares Patcas; nome expandido no DBLP não torna a entrada incorreta.

**Versão realmente consultada:** PDF editorial oficial completo de 45 páginas obtido; não se inferiu protocolo apenas do resumo ou do título.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s10664-026-10858-8). Documento local: [alternative.txt](../../sources/patcas2026codequality/alternative.txt), linha 1700, página PDF 34.

> addresses RQ4 by introducing an execution-based evaluation

**Avaliação:** Embora o objetivo principal seja reparar avisos SonarQube, a versão final inclui explicitamente validação por execução (§5.4), em amostra comum aos seis modelos, com preservação do comportamento observável. A citação coletiva sobre estudos de qualidade baseados em execução é defensável. Não descrevê-lo como benchmark exclusivo de geração de funções ou como prova de correção para toda entrada.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `huang2024effibench`

**Existência e metadados:** Título, cinco autores, NeurIPS 37/2024 e DOI conferem no editor e Crossref. Páginas 11506–11544 são informação adicional opcional, ausente no BibTeX.

**Versão realmente consultada:** PDF arXiv 2402.02037v5, 2025, de trabalho publicado em NeurIPS 2024. Metadados do evento confirmados; não confundir data de revisão do preprint com ano do evento.

**Fonte primária:** [registro oficial](https://proceedings.neurips.cc/paper_files/paper/2024/hash/15807b6e09d691fe5e96cdecde6d7b80-Abstract-Datasets_and_Benchmarks_Track.html). Documento local: [alternative.txt](../../sources/huang2024effibench/alternative.txt), linha 37, página PDF 1.

> execution time and total memory usage

**Avaliação:** Confirma medidas de tempo e memória de execução em 1.000 problemas de eficiência, comparando soluções geradas e canônicas. Sustenta a afirmação geral de desempenho baseado em execução; não avalia confiabilidade de detector sem testes.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.


##### `giagnorio2026quantization`

**Existência e metadados:** Cinco autores, título, ICPC 2026, páginas 195–206 e DOI conferem no registro Crossref da ACM. A lista de autores corresponde ao PDF arXiv.

**Versão realmente consultada:** PDF arXiv 2503.07103v2, janeiro de 2026. Metadados publicados ACM verificados via Crossref; PDF final ACM não obtido.

**Fonte primária:** [registro oficial](https://doi.org/10.1145/3794763.3794810). Documento local: [paper.txt](../../sources/giagnorio2026quantization/paper.txt), linha 39, página PDF 1.

> the new frontier for LLM quantization is 4-bit precision

**Avaliação:** O estudo examina geração de código sob quantização pós-treino, incluindo 4 bits, e assim sustenta o uso da referência para situar essa configuração. Não valida automaticamente os pesos, backends ou detecção deste manuscrito. A frase atual não afirma equivalência de desempenho, portanto permanece no escopo.

**Usos no manuscrito:**

- **C032**, `sqj/sections/03_experimental_setup.tex:75` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.



## Fichas de evidência: modelos

### Auditoria das referências de modelos

Consulta às fontes oficiais em 27/11/2026. Escopo: as 13 entradas de modelos de `sqj/refs.bib`, suas ocorrências no texto ativo e a Tabela 1. Nenhuma alteração foi aplicada ao manuscrito ou ao BibTeX.

**Resultado de existência:** as 13 referências remetem a fontes reais e pertinentes à família nomeada. Todas as URLs foram obtidas por HTTP 200 e os arquivos foram preservados. Isso não demonstra que o checkpoint servido por um provedor seja idêntico ao checkpoint público, nem valida automaticamente a coluna de tamanhos.

**Resultado conjunto (existência, metadados e uso no artigo):** 6 CONFIRMED, 7 PARTIAL, 0 REJECTED, 0 BLOCKED. PARTIAL identifica uma limitação concreta descrita abaixo; não significa referência inventada. As datas de criação dos repositórios são evidência sobre aquele repositório, não uma prova universal da primeira divulgação do modelo.

Os caminhos abaixo são relativos a esta pasta. Cada subpasta tem `manifest.json` com URL solicitada/final, data UTC, HTTP, bytes e SHA-256 dos arquivos recebidos. PDFs e HTML/Markdown são os documentos-fonte efetivamente recebidos, não reconstituições. `paper.txt` é a extração por `pdftotext -layout`; `.numbered` acrescenta números de linha para inspeção. Não se baixaram pesos de modelos.

Também foram obtidos os **fontes editáveis originais do arXiv**, preservados sem extração. São seis relatórios: [Devstral](../../sources/rastogi2025devstral/source.tar), [Gemma 3](../../sources/gemmateam2025gemma3/source.tar), [Gemma 4](../../sources/gemmateam2026gemma4/source.tar), [GPT-OSS](../../sources/openai2025gptoss/source.tar), [Qwen2.5-Coder](../../sources/hui2024qwen25coder/source.tar) e [Qwen3](../../sources/yang2025qwen3/source.tar). O `source-download.json` de cada pasta registra a URL, horário, SHA-256 e lista de membros `.tex`; todos foram reconhecidos como arquivos TAR válidos contendo LaTeX, e não PDFs ou páginas de bloqueio. O script `fetch_model_editable_sources.py` reproduz essas seis obtenções. Cartões e páginas de lançamento têm seus originais Markdown/HTML preservados, em vez de um projeto LaTeX inexistente.

#### Achados que requerem atenção

1. A legenda da tabela promete **contagens totais**, mas usa designações nominais. GPT-OSS 20B tem 20,91B totais; Muse Glimmer 30B informa aproximadamente 29,6B; o cartão específico de Qwen3-Coder-30B informa 30,5B totais. A designação nominal pode ser mantida no nome, mas a coluna/legenda precisa explicar o arredondamento.
2. A fonte de DeepSeek qualifica 552B como **backbone**, e discrimina ainda memória condicional Engram de 196B. Não apresentar 552B como contagem de todos os componentes sem definir a convenção. Não somei esses campos como um novo total oficial.
3. `zai2025glm47flash` traz ano 2025, enquanto o registro do repositório específico começa em 19/01/2026. A referência de 2025 dentro do cartão é o relatório **GLM-4.5**, não uma data de publicação comprovada de GLM-4.7-Flash. Verificar e corrigir a data do item citado; o link em si está correto.
4. O lançamento de Qwen3-Coder citado no artigo apresenta principalmente o checkpoint **480B-A35B**. O cartão oficial específico de **30B-A3B** foi obtido como evidência complementar e deveria acompanhar a identidade usada na tabela.
5. O cartão de MiMo citado é explicitamente **MiMo-V2.6-Flash-RL**, mas a entrada e o artigo omitem `-RL`. Sua equivalência com o serviço usado precisa vir do registro do provedor, não de semelhança dos nomes.
6. O relatório Qwen3 é real, mas não valida o checkpoint **Qwen 3.8 27B**. A revisão cética encontrou um cartão oficial específico real e acessível, arquivado como suplemento abaixo. O texto diz apenas que não afirma um cartão específico; pode agora citá-lo. A correspondência entre o alias executado e esses pesos ainda exige proveniência local/provedor.

#### M01 — rastogi2025devstral — CONFIRMED, com limite de versão

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:65–66`: `GPT-OSS \citep{openai2025gptoss}, Devstral \citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash`. A linha 33 da tabela registra `Devstral Small 2 & 24B & Generation, detection`.

**Fonte real:** [arXiv:2509.25193](https://arxiv.org/abs/2509.25193). Título, ano e os primeiros autores listados no BibTeX correspondem ao registro. O relatório refere-se a Devstral-Small, não sozinho à segunda geração; o artigo cita também o lançamento específico M02, que resolve essa diferença.

**Evidência literal:** “Devstral-Small is a small 24B model”. Localização: [PDF](../../sources/rastogi2025devstral/paper.pdf), resumo na página 1; [texto extraído](../../sources/rastogi2025devstral/paper.txt), linhas 18–21. [Registro bibliográfico](../../sources/rastogi2025devstral/arxiv.html.txt) e [proveniência](../../sources/rastogi2025devstral/manifest.json).

**Decisão:** sustenta a família e sua escala; para identificar Small 2, preservar M02 ou usar o cartão do checkpoint. Sem evidência de fabricação.

#### M02 — mistralai2025devstral2 — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:65–66`: `Devstral \citep{rastogi2025devstral,mistralai2025devstral2}`; tabela, linha 33: `Devstral Small 2 & 24B & Generation, detection`.

**Fonte real:** [lançamento Mistral](https://mistral.ai/news/devstral-2-vibe-cli/), datado de 09/12/2025; autoria institucional e ano correspondem. O título do site acrescenta pontuação, sem alteração de identidade.

**Evidência literal:** “Devstral Small 2: 24B parameter model”. Está na seção Highlights da [página arquivada em texto](../../sources/mistralai2025devstral2/release.html.txt); o [cartão do checkpoint](../../sources/mistralai2025devstral2/checkpoint.md), linha 14, identifica Small 2 24B Instruct 2512. [HTML original](../../sources/mistralai2025devstral2/release.html) e [proveniência](../../sources/mistralai2025devstral2/manifest.json).

**Decisão:** a página distingue Small 2 24B de Devstral 2 123B e sustenta o tamanho nominal usado.

#### M03 — zai2025glm47flash — PARTIAL: data não demonstrada

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:66–67`: `GLM 4.7 Flash \citep{zai2025glm47flash}`; tabela, linha 34: `GLM 4.7 Flash & 30B & Generation, detection`.

**Fonte real:** [cartão oficial](https://huggingface.co/zai-org/GLM-4.7-Flash). Identidade e organização correspondem.

**Evidência literal:** “GLM-4.7-Flash is a 30B-A3B MoE model.” [Cartão original](../../sources/zai2025glm47flash/card.md), linha 27; [HTML](../../sources/zai2025glm47flash/card.html); [metadados da API](../../sources/zai2025glm47flash/metadata.json); [proveniência](../../sources/zai2025glm47flash/manifest.json).

**Limite:** o campo `createdAt` da API é `2026-01-19T06:28:10.000Z`. O ano 2025 do BibTeX não está sustentado pelo cartão específico; sua seção Citation aponta para o relatório GLM-4.5 de 2025. O valor 30B é nominal: a API conta 31.221.488.576 parâmetros de safetensors, possivelmente sob convenção diferente. Não substituir cegamente uma contagem pela outra.

**Ação sugerida:** citar o cartão como recurso de 2026 com data de acesso, após confirmar a divulgação inicial; manter a distinção total/ativo e explicitar que 30B é a classe nominal.

#### M04 — gemmateam2025gemma3 — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:63–64`: `Model identities follow the official reports or model cards for Gemma 3 and Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}`. Tabela: linhas 30 e 44, Gemma 3 4B e Gemma 3 4B IT.

**Fonte real:** [arXiv:2503.19786](https://arxiv.org/abs/2503.19786), Gemma 3 Technical Report, 2025. Os primeiros autores do BibTeX correspondem ao registro. O PDF é v1, submetido em 25/03/2025; a data interna do relatório é 12/03/2025.

**Evidência literal:** “Gemma3-4B-IT competitive with Gemma2-27B-IT”. [PDF](../../sources/gemmateam2025gemma3/paper.pdf), página 1; [texto](../../sources/gemmateam2025gemma3/paper.txt), linha 23. A Tabela 1, página 2, apresenta os componentes do 4B (texto extraído, linha 72). [Registro](../../sources/gemmateam2025gemma3/arxiv.html.txt) e [proveniência](../../sources/gemmateam2025gemma3/manifest.json).

**Decisão:** sustenta a família, a versão instruction-tuned e o nome nominal 4B. Não prova que dois rótulos locais Gemma 3 4B/4B IT sejam checkpoints distintos; isso requer os identificadores dos artefatos executados.

#### M05 — gemmateam2026gemma4 — CONFIRMED, com ressalva explícita da legenda

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:63–64`: `Gemma 3 and Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}`. Tabela: linha 31, 31B; linhas 45–46 e 50–53, E2B/E4B.

**Fonte real:** [arXiv:2607.02770](https://arxiv.org/abs/2607.02770), Gemma 4 Technical Report, 2026, v2 de 24/07/2026; título e primeiros autores conferem.

**Evidência literal:** “out of 5B and 8B total parameters respectively.” [PDF](../../sources/gemmateam2026gemma4/paper.pdf), seção 2, página 2; [texto](../../sources/gemmateam2026gemma4/paper.txt), linhas 92–98. O mesmo trecho discrimina 2,3B/4,5B efetivos e a família 31B. [Registro](../../sources/gemmateam2026gemma4/arxiv.html.txt) e [proveniência](../../sources/gemmateam2026gemma4/manifest.json).

**Decisão:** fonte correta. O artigo já declara que E2B/E4B são designações, o que evita tratá-los como totais de 2B/4B. Caso acrescente números, separar os 5B/8B totais dos efetivos e informar os componentes incluídos.

#### M06 — openai2025gptoss — PARTIAL: nome nominal apresentado como total

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:64–65`: `GPT-OSS \citep{openai2025gptoss}`; tabela, linha 32: `GPT-OSS 20B & 20B & Generation, detection`; legenda, linhas 19–20, declara contagens totais.

**Fonte real:** [arXiv:2508.10925](https://arxiv.org/abs/2508.10925), gpt-oss-120b & gpt-oss-20b Model Card, 2025; título e autores iniciais conferem.

**Evidência literal:** “Total Parameters 116.83B 20.91B”. A extração contém espaços de alinhamento na tabela. [PDF](../../sources/openai2025gptoss/paper.pdf), Tabela 1, página 4; [texto](../../sources/openai2025gptoss/paper.txt), linhas 176–188; [cartão oficial complementar](../../sources/openai2025gptoss/card.md), linha 26. [Registro](../../sources/openai2025gptoss/arxiv.html.txt) e [proveniência](../../sources/openai2025gptoss/manifest.json).

**Ação sugerida:** manter gpt-oss-20b como nome; usar 20,91B na coluna total ou mudar a legenda para tamanhos nominais/aproximados. Os 3,61B ativos são outra medida.

#### M07 — meta2026museglimmer — PARTIAL: tamanho arredondado e instância bibliográfica

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:67`: `Muse Glimmer \citep{meta2026museglimmer}`; tabela, linha 35: `Muse Glimmer 30B & 30B & Generation, detection, teacher`.

**Fonte real:** [cartão oficial](https://huggingface.co/meta-models/Muse-Glimmer-30B), autoria Meta Superintelligence Lab, lançamento agosto de 2026. O título bibliográfico é uma descrição reconhecível do cartão, mas a citação recomendada no próprio cartão é um relatório separado, não exatamente o título da entrada atual.

**Evidência literal:** “**Total Parameters** | \~29.6B”. [Markdown original](../../sources/meta2026museglimmer/card.md), linha 29; autoria/data nas linhas 8–9. [HTML](../../sources/meta2026museglimmer/card.html), [API com versão SHA](../../sources/meta2026museglimmer/metadata.json) e [proveniência](../../sources/meta2026museglimmer/manifest.json).

**Ação sugerida:** manter a referência ao cartão como cartão, com data de acesso; não confundir sua autoria institucional com a do relatório sugerido. Informar 29,6B aproximados na coluna total ou declarar a classe nominal 30B. O cartão diz incluir o encoder visual na contagem; não somei novamente seu tamanho.

#### M08 — ornithteam2026ornith15 — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:67–68`: `Ornith 1.5 \citep{ornithteam2026ornith15}`; tabela, linha 36: `Ornith 1.5 35B & 35B & Generation, detection, teacher`.

**Fonte real:** [relatório oficial](https://ornith.ai/ornith_1_5.html), título e ano correspondem, datado de agosto de 2026.

**Evidência literal:** “Ornith-1.5 spans three model scales: 397B MoE, 35B MoE, and 9B Dense.” [Texto extraído](../../sources/ornithteam2026ornith15/release.html.txt), linha 10; [HTML recebido](../../sources/ornithteam2026ornith15/release.html) e [proveniência](../../sources/ornithteam2026ornith15/manifest.json).

**Decisão:** confirma existência e escala nominal 35B. A fonte também distingue a ativação de aproximadamente 3B por token; a tabela não deve trocar essa medida pelo total. O papel como teacher é configuração deste estudo, não uma propriedade comprovada pela página.

#### M09 — hui2024qwen25coder — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:68`: `Qwen 2.5 Coder \citep{hui2024qwen25coder}`; tabela, linhas 37–38: checkpoints 7B e 32B.

**Fonte real:** [arXiv:2409.12186](https://arxiv.org/abs/2409.12186), Qwen2.5-Coder Technical Report, v3 de 12/11/2024. Título, ano e primeiros autores correspondem.

**Evidência literal:** “Qwen2.5-Coder-(0.5B/1.5B/3B/7B/14B/32B).” [PDF](../../sources/hui2024qwen25coder/paper.pdf), resumo na página 1; [texto](../../sources/hui2024qwen25coder/paper.txt), linhas 24–27. [Registro](../../sources/hui2024qwen25coder/arxiv.html.txt) e [proveniência](../../sources/hui2024qwen25coder/manifest.json).

**Decisão:** sustenta diretamente ambas as escalas da família. O nome da variante Instruct/base e a quantização executada dependem do identificador local, não apenas desse relatório.

#### M10 — yang2025qwen3 — PARTIAL: referência genérica sem checkpoint correspondente

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:68–69`: `Qwen 3 \citep{yang2025qwen3}`. A tabela não apresenta um checkpoint genérico Qwen3: apresenta Qwen3-Coder 30B e Qwen 3.8 27B. As linhas 71–72 declaram: `Qwen 3.8 27B is identified by the stored evaluation records; no checkpoint-specific public card is asserted.`

**Fonte real:** [arXiv:2505.09388](https://arxiv.org/abs/2505.09388), Qwen3 Technical Report, de 14/05/2025. Título, ano e primeiros autores correspondem.

**Evidência literal:** “parameter scales ranging from 0.6 to 235 billion.” [PDF](../../sources/yang2025qwen3/paper.pdf), resumo, página 1; [texto](../../sources/yang2025qwen3/paper.txt), linhas 13–17. [Registro](../../sources/yang2025qwen3/arxiv.html.txt) e [proveniência](../../sources/yang2025qwen3/manifest.json).

**Ação sugerida:** indicar que a citação é apenas contexto da família, ou vinculá-la a um checkpoint realmente avaliado. Não usá-la como prova de Qwen3.8 27B nem substituir esse modelo por outro de nome parecido. A existência do rótulo em registros locais prova o rótulo armazenado, não a identidade pública dos pesos. O suplemento S01 oferece agora a fonte correta para a identidade pública.

#### M11 — qwenteam2025qwen3coder — PARTIAL: lançamento de outro tamanho

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:69`: `Qwen 3 Coder \citep{qwenteam2025qwen3coder}`; tabela, linha 39: `Qwen 3 Coder 30B & 30B & Generation, detection`.

**Fonte real:** [lançamento oficial](https://qwenlm.github.io/blog/qwen3-coder/), 22/07/2025, Qwen Team. A URL mantém o conteúdo e anuncia migração para qwen.ai; não é link inexistente.

**Evidência literal do lançamento:** “Qwen3-Coder-480B-A35B-Instruct”. [Página preservada](../../sources/qwenteam2025qwen3coder/release.html.txt), linha 18. **Evidência complementar do checkpoint correto:** “Number of Parameters: 30.5B in total and 3.3B activated”. [Cartão original específico](../../sources/qwenteam2025qwen3coder/checkpoint.md), linha 28; URL de obtenção no [manifesto](../../sources/qwenteam2025qwen3coder/manifest.json).

**Ação sugerida:** acrescentar o cartão [Qwen/Qwen3-Coder-30B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct) para a identidade específica e corrigir a convenção de tamanho da legenda. Não atribuir as propriedades 480B/35B do lançamento ao checkpoint 30B.

#### M12 — deepseekai2026deepseekv41flash — PARTIAL: backbone não é total universal

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:69–70`: `DeepSeek V4.1 Flash \citep{deepseekai2026deepseekv41flash}`; tabela, linha 57: `DeepSeek V4.1 Flash & 552B & Detection comparator`.

**Fonte real:** [cartão oficial](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash), título/autoria/ano reproduzidos na seção Citation do próprio cartão (linhas 188–193). O repositório oficial foi criado em setembro de 2026.

**Evidência literal:** “552B backbone parameters”; “Engram conditional memory (196B parameters”. [Markdown recebido](../../sources/deepseekai2026deepseekv41flash/card.md), linhas 45 e 51; a tabela comparativa identifica novamente backbone na linha 77. [HTML](../../sources/deepseekai2026deepseekv41flash/card.html), [API](../../sources/deepseekai2026deepseekv41flash/metadata.json) e [proveniência](../../sources/deepseekai2026deepseekv41flash/manifest.json).

**Ação sugerida:** qualificar 552B como backbone, explicando a convenção adotada; a legenda atual de total não reproduz a qualificação da fonte. A fonte também informa ativações diferentes no prefill e no decode. A página confirma que o modelo existe; não demonstra qual revisão o endpoint hospedado serviu em cada requisição.

#### M13 — xiaomimimo2026mimov26flash — PARTIAL: sufixo do checkpoint

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:70–71`: `MiMo V2.6 Flash \citep{xiaomimimo2026mimov26flash}`; tabela, linha 58: `MiMo V2.6 Flash & 309B & Detection comparator`.

**Fonte real:** [cartão oficial](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL). O BibTeX sugerido pelo cartão usa MiMo-V2.6-Flash-RL, Xiaomi MiMo Team, 2026; a entrada local omite RL no título.

**Evidência literal:** “Sparse MoE (Mixture of Experts), 309B total / 15B activated parameters”. [Cartão original](../../sources/xiaomimimo2026mimov26flash/card.md), linha 80; citação recomendada nas linhas 214–220. [HTML](../../sources/xiaomimimo2026mimov26flash/card.html), [API](../../sources/xiaomimimo2026mimov26flash/metadata.json) e [proveniência](../../sources/xiaomimimo2026mimov26flash/manifest.json).

**Ação sugerida:** usar o título exato do documento citado e documentar a relação entre o endpoint MiMo-V2.6-Flash e o checkpoint público `-RL`. O total 309B e os 15B ativos estão diretamente sustentados para esse cartão. Não afirmar que o modelo hospedado corresponde bit a bit aos pesos públicos sem registro do provedor.

#### Limites de interpretação comuns

As fontes oficiais confirmam identidades e propriedades declaradas pelos criadores. Não provam os papéis que os modelos exerceram neste experimento, o uso de 4 bits, a temperatura, a ausência de raciocínio interno ou a igualdade entre um alias Ollama/API e um checkpoint público. Esses pontos precisam dos arquivos de configuração, hashes/digests e logs da execução. A auditoria de citações não os promoveu a fatos externos confirmados.

Os 13 links não são todos artigos revisados por pares: há preprints, páginas de lançamento e cartões de modelo. Descrevê-los dessa forma é mais preciso do que tratar todo o bloco como artigos publicados.

#### S01 — Qwen3.8-27B: fonte suplementar encontrada na revisão cética

Este item não está na bibliografia atual e não entra nas contagens de 13 referências. [O cartão oficial Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) existe, responde HTTP 200 e contém o modelo pós-treinado específico, com seção Citation indicando Qwen Team e 2026.

**Evidência literal:** “Number of Parameters: 27B”. [Cartão original](../../sources/qwen38_27b_supplement/card.md), linha 37, sob Language Model. [HTML recebido](../../sources/qwen38_27b_supplement/card.html), [metadados oficiais e SHA da revisão](../../sources/qwen38_27b_supplement/metadata.json) e [proveniência de obtenção](../../sources/qwen38_27b_supplement/manifest.json).

**Recomendação:** acrescentar uma referência própria a esse cartão para a linha 40 da tabela e revisar a frase das linhas 71–72. Como 27B está sob Language Model, definir se a legenda inclui também o encoder visual antes de chamar essa medida de total multimodal. Nenhuma nova entrada foi inserida em `refs.bib` nesta auditoria.

#### Conferência separada das afirmações da tabela

Todas as linhas referem-se a `sqj/sections/03_experimental_setup.tex`. Esta tabela avalia os tamanhos declarados pela fonte; os papéis experimentais requerem os registros locais.

| Linha | Afirmação do manuscrito | Veredito sobre tamanho | Evidência / limite |
|---|---|---|---|
| 30 e 44 | Gemma 3 4B / 4B IT, 4B | CONFIRMED como designação nominal | M04, Tabela 1 e resumo. Definir o que a contagem inclui. |
| 31 | Gemma 4 31B, 31B | CONFIRMED | M05, Tabela 1 e seção 2. |
| 32 | GPT-OSS 20B, total 20B | PARTIAL | M06, total oficial 20,91B. |
| 33 | Devstral Small 2, 24B | CONFIRMED | M02, lançamento e cartão específico. |
| 34 | GLM 4.7 Flash, 30B | PARTIAL | M03, classe 30B-A3B; API de safetensors conta 31,22B. Explicitar convenção. |
| 35 | Muse Glimmer 30B, total 30B | PARTIAL | M07, total aproximado 29,6B no cartão. |
| 36 | Ornith 1.5 35B, 35B | CONFIRMED como escala nominal | M08, 35B MoE, cerca de 3B ativos. |
| 37 e 38 | Qwen2.5 Coder 7B / 32B | CONFIRMED como escalas nominais | M09, ambas as variantes constam no resumo do relatório. |
| 39 | Qwen3 Coder 30B, total 30B | PARTIAL | M11, lançamento citado enfatiza 480B; cartão específico informa 30,5B totais. |
| 40 | Qwen3.8 27B, total 27B | PARTIAL | S01, cartão real informa 27B para o Language Model; falta citar e definir componentes. |
| 45–46 e 50–53 | Gemma 4 E2B / E4B | CONFIRMED como designações | M05: 2,3B/4,5B efetivos e 5B/8B totais; legenda já as trata como designações. |
| 57 | DeepSeek V4.1 Flash, total 552B | PARTIAL | M12, fonte diz backbone 552B e descreve separadamente Engram. |
| 58 | MiMo V2.6 Flash, total 309B | CONFIRMED para checkpoint público `-RL`; PARTIAL para equivalência ao endpoint | M13, 309B totais / 15B ativos. |


## Fichas de evidência: benchmarks, adaptação e ferramentas

### Benchmarks, adaptação e ferramentas

Data da consulta: 27 de novembro de 2026. As ocorrências Cxxx são transcritas integralmente em `OCORRENCIAS.md`. Existência do documento, correção bibliográfica e suporte à afirmação são avaliados separadamente. Nenhuma alteração foi aplicada ao manuscrito.

#### hu2022lora — LoRA

**Existência e metadados: confirmados.** A [página dos autores na Microsoft Research](https://www.microsoft.com/en-us/research/publication/lora-low-rank-adaptation-of-large-language-models/) informa ICLR 2022 e os oito autores da entrada. O preprint é de 2021; isso não invalida o ano da conferência. A URL OpenReview devolveu uma verificação de navegador; seu `landing.html` não é evidência do artigo. O PDF e o fonte editável foram obtidos no arXiv, com essa diferença de versão registrada.

**Texto do manuscrito:** C013, `sections/01_background_related_work.tex:32–33`: “Parameter-efficient fine-tuning adapts compact models at modest cost”; C034, `sections/03_experimental_setup.tex:137–138`: “quantization and LoRA adapters”. **CONFIRMED** nas duas ocorrências: LoRA sustenta adaptação com menos parâmetros treináveis; não comprova os custos efetivos deste experimento.

**Evidência literal:** “greatly reducing the number of trainable parameters for downstream tasks.” Localização: resumo, p. 1, [paper.txt, linhas 22–25](../../sources/hu2022lora/paper.txt). A transcrição une a palavra quebrada `pa-` / `rameters` ao fim da linha no PDF; não altera o conteúdo. Documento: [PDF do preprint](../../sources/hu2022lora/arxiv-paper.pdf); [fonte original compactado](../../sources/hu2022lora/source.tar); [página da publicação](../../sources/hu2022lora/publication.html); [proveniência](../../sources/hu2022lora/manifest.json).

#### dettmers2023qlora — QLoRA

**Existência e metadados: confirmados.** A [publicação oficial NeurIPS 2023](https://papers.neurips.cc/paper_files/paper/2023/hash/1feb87871436031bdc0f2beaa62a049b-Abstract-Conference.html) confirma título, autores, ano e volume 36. A bibliografia aponta para o preprint correto, mas pode acrescentar o endereço da publicação e o DOI editorial, se desejado; isso não é um erro de identidade.

**Texto do manuscrito:** C013, `sections/01_background_related_work.tex:32–33`, redução do custo da adaptação; C034, `sections/03_experimental_setup.tex:137–138`, QLoRA, NF4 de 4 bits e adaptadores LoRA. **CONFIRMED** em ambas. A fonte descreve a técnica; a confirmação de que ela foi usada neste estudo exige a configuração e os registros locais.

**Evidência literal:** “a frozen, 4-bit quantized pretrained language model”; “4-bit NormalFloat (NF4)”. Localização: resumo, p. 1, [published-paper.txt, linhas 17–23](../../sources/dettmers2023qlora/published-paper.txt). Documentos: [PDF publicado](../../sources/dettmers2023qlora/published-paper.pdf), [PDF preprint](../../sources/dettmers2023qlora/paper.pdf), [fonte original do preprint](../../sources/dettmers2023qlora/source.tar), [proveniência](../../sources/dettmers2023qlora/manifest.json).

#### akiba2019optuna — Optuna

**Existência e metadados: confirmados.** [Crossref](https://api.crossref.org/works/10.1145/3292500.3330701) confirma os cinco autores, KDD 2019, páginas 2623–2631 e DOI. O registro usa título abreviado “Optuna” e o preprint contém o subtítulo completo; não são obras diferentes. O JSON não contém `update-to` nem relação de retratação, o que não constitui uma busca exaustiva de retratações.

**Texto do manuscrito:** C014, `sections/01_background_related_work.tex:33–34`: “Optuna supports reproducible hyperparameter search.” **CONFIRMED, como capacidade condicionada**: “supports” não promete reprodução automática. A ferramenta permite estudos persistidos e amostragem com semente. A [FAQ oficial](https://optuna.readthedocs.io/en/stable/faq.html#how-can-i-obtain-reproducible-optimization-results) exige semente no sampler e determinismo do objetivo, e ressalva execução distribuída/paralela. Manter a afirmação de capacidade; documentar separadamente as condições efetivamente usadas neste experimento.

C035, `sections/03_experimental_setup.tex:138–142`: busca com Tree-structured Parzen Estimator. **CONFIRMED** para a capacidade da ferramenta. A grade, o total de trials e sua utilização neste projeto são informações dos artefatos locais, não resultados do artigo de Optuna.

**Evidência literal:** “methods including TPE”; da FAQ: “it is very difficult to reproduce the same results”. Localizações: §3.1, p. 3, [paper.txt, linhas 263–273](../../sources/akiba2019optuna/paper.txt); seção de reprodutibilidade em [FAQ arquivada](../../sources/akiba2019optuna/reproducibility.html.txt). Documentos: [PDF](../../sources/akiba2019optuna/paper.pdf), [fonte original](../../sources/akiba2019optuna/source.tar), [metadados](../../sources/akiba2019optuna/metadata.json), [proveniência](../../sources/akiba2019optuna/manifest.json).

#### chen2021humaneval — HumanEval

**Existência e metadados: confirmados.** [arXiv:2107.03374](https://arxiv.org/abs/2107.03374) corresponde ao título, autores e ano da entrada. Foi obtida a versão v2, de julho de 2021.

**Texto do manuscrito:** C020, `sections/02_methodology.tex:9–10`: “EvalPlus tasks from HumanEval+ and MBPP+”; C033, `sections/03_experimental_setup.tex:92–93`: “HumanEval+ and MBPP+ task specifications”. **PARTIAL** nas duas ocorrências: esta fonte define o HumanEval original; o sufixo `+`, os testes adicionais e o recorte de tarefas pertencem ao EvalPlus e à versão do conjunto usada no estudo. A citação é pertinente para a origem, mas não deve carregar sozinha essas extensões.

**Evidência literal:** “we create a dataset of 164 original programming problems with unit tests.” Localização: §2.1, p. 2, coluna esquerda do [PDF](../../sources/chen2021humaneval/paper.pdf); [paper.txt, linhas 115–117](../../sources/chen2021humaneval/paper.txt). A extração com layout intercala a coluna direita; a [extração alternativa em ordem de leitura](../../sources/chen2021humaneval/paper.raw.txt) permite conferir a frase contínua. Documentos: [fonte original](../../sources/chen2021humaneval/source.tar), [proveniência](../../sources/chen2021humaneval/manifest.json). Recomendação: manter a referência de origem e acrescentar versão/commit do EvalPlus para a população efetivamente usada. A classificação PARTIAL limita o papel desta fonte individual e não exige excluir a referência de origem de uma chamada agrupada.

#### austin2021mbpp — MBPP

**Existência e metadados: confirmados.** [arXiv:2108.07732](https://arxiv.org/abs/2108.07732) confirma título, autores e ano.

**Texto do manuscrito:** as mesmas C020 e C033, agora para MBPP+. **PARTIAL** nas duas: o artigo apresenta o MBPP original de 974 tarefas, não o MBPP+ nem o subconjunto de 399 tarefas que, somado às 164 do HumanEval, explica 563. Essa soma é uma identificação do recorte histórico, não uma medida publicada por Austin et al.

**Evidência literal:** “contains 974 short Python programs constructed by crowd-sourcing”; “three test cases”. Localização: §2.1, p. 3, [paper.txt, linhas 220–224](../../sources/austin2021mbpp/paper.txt). Documentos: [PDF](../../sources/austin2021mbpp/paper.pdf), [fonte original](../../sources/austin2021mbpp/source.tar), [proveniência](../../sources/austin2021mbpp/manifest.json). Recomendação: distinguir benchmark original, extensão EvalPlus e seleção congelada deste estudo.

#### pythoncompile — documentação de compile()

**Existência: confirmada.** A [URL oficial Python 3.13](https://docs.python.org/3.13/library/functions.html#compile) está acessível. A documentação consultada é mutável; `year=2026` deve ser entendido como ano de consulta, não como data de criação da função. Acrescentar data de acesso à referência.

**Texto do manuscrito:** C017, `sections/01_background_related_work.tex:48–50`: “Compilation and type checking provide deterministic, partial evidence about source text”; a frase imediatamente seguinte diz “Compilation answers a grammar and import-level question”. **PARTIAL** para o conjunto; **REJECTED** para a alegação de verificação de imports por `compile()`. Compilação produz um objeto de código; executar esse objeto é uma etapa distinta. Não testa a existência de um módulo importado. O próprio `sections/03_experimental_setup.tex:164–166` já explica isso corretamente, criando uma inconsistência interna.

**Evidência literal:** “Compile the source into a code or AST object.” Localização: seção `compile`, [texto arquivado, linhas 698–705](../../sources/pythoncompile/landing.html.txt). Documento: [HTML original](../../sources/pythoncompile/landing.html); [proveniência](../../sources/pythoncompile/manifest.json). Contraprova local reproduzível: [compile_import_check.json](../../compile_import_check.json). Recomendação: substituir a frase por Compilation checks whether the normalized source can be compiled; it does not execute imports.

#### microsoftpyright — Pyright

**Existência e identidade: confirmadas.** [Repositório oficial Microsoft](https://github.com/microsoft/pyright), README, documentação de tipos e resposta da API foram arquivados. `year=2026` é ano de consulta; a data do software deve ser acompanhada por versão/commit para fixar o material. O commit consultado é um registro da documentação atual, não prova da versão que executou os experimentos.

**Texto do manuscrito:** C017, `sections/01_background_related_work.tex:48–51`, evidência parcial por análise de tipos sem observar execução. **CONFIRMED**: a fonte identifica a ferramenta como analisador estático; não promete detectar todos os erros de execução ou provar correção funcional. Determinismo requer fixar versão, ambiente e configuração; não foi inferido como garantia universal do README.

**Evidência literal:** “Pyright is a full-featured, standards-based static type checker for Python.” Localização: [README.md, linha 5](../../sources/microsoftpyright/README.md). Documentos: [README original](../../sources/microsoftpyright/README.md), [documentação](../../sources/microsoftpyright/type-concepts.md), [metadados do repositório](../../sources/microsoftpyright/repository.json), [commit consultado](../../sources/microsoftpyright/commit.json), [proveniência](../../sources/microsoftpyright/manifest.json).


## Sínteses do autor que não são resultados diretamente publicados nas fontes

A frase “Generated code is usually judged by executing it” afirma frequência no campo; exemplos selecionados não medem essa frequência. Formulação mais precisa: Execution-based benchmarks assess generated code against finite tests. A frase sobre execução ter se tornado “the reference” também é mais ampla que a evidência apresentada.

A frase da introdução “What they do not establish jointly...” é uma síntese sobre o conjunto de trabalhos discutidos, não uma ausência universal comprovada por esta auditoria. Pode ser substituída por uma afirmação positiva sobre a contribuição: We examine these dimensions together on matched candidates with execution-derived labels, including matched specialization and paired static-diagnostic conditions.

A frase sobre supervisão poder alterar limiar e categoria preferida é interpretação metodológica; não foi tratada como resultado causal de Hsieh no corpus deste estudo. Da mesma forma, referências de LoRA/QLoRA/Optuna não validam os trials, checkpoints e configurações efetivamente executados. Esses fatos exigem artefatos locais.

## Revisão cética e decisões de consolidação

A [revisão cética independente](REVISAO_CETICA.md) conferiu 15 afirmações de maior risco: 8 confirmadas, 4 parciais e 3 rejeitadas. Os critérios, populações e documentos consultados estão registrados separadamente. Houve também contestação independente das fichas de métodos. Aceitamos duas melhorias de rastreabilidade: extração alternativa de HumanEval para evitar mistura de colunas e declaração explícita da união de palavra quebrada em LoRA. Reclassificamos a frase “Optuna supports reproducible...” como capacidade confirmada sob condições, pois “supports” não promete reprodução automática.

As citações agrupadas podem distribuir os componentes da afirmação entre as fontes: a marcação PARTIAL por fonte individual não exige que cada trabalho prove sozinho a frase inteira. O problema central de EvalPlus permanece porque o componente MBPP+ não está documentado pelo artigo de 2023.

## Limites da validação automatizada e de retratações

O verificador bibliográfico foi executado **online**, após o fornecimento do contato solicitado. Resultado literal da rodada:

```text
VERDICT-LINE: PARTIAL-PASS: 27/36 verified, 0 errors, 5 warnings (0 checks skipped) — 3 MISSING_DOI, 2 ENTRY_TYPE_MISMATCH, 1 AUTHOR_LIST_DIFFERS, 1 CANONICAL_INSTANCE, 1 VENUE_MISMATCH
```

O resultado original está em [bibliography_online.json](bibliography_online.json) e [bibliography_online.log](bibliography_online.log). A [triagem dos alertas](VALIDACAO_ONLINE.md) distingue divergências reais, limitações de índices e alertas não confirmados pelas fontes primárias. O veredicto automático não foi promovido a uma aprovação mais limpa que a registrada pelo programa.

Apesar do contador literal `0 checks skipped`, o programa registra buscas auxiliares indisponíveis no Semantic Scholar por HTTP 429. Esse contador mede entradas sem resolução marcada como CHECK_SKIPPED, não todas as consultas auxiliares. As cinco entradas com WARN acumulam oito alertas; “5 warnings” é a contagem original por entrada. Por essas razões, a rodada não é apresentada como aprovação completa.

A validação estrutural anterior foi offline: `VERDICT-LINE: PASS: 0/36 verified, 0 errors, 0 warnings (0 checks skipped)`. Esse resultado anterior apenas verifica sintaxe e duplicatas, e não substitui a rodada online.

A verificação automatizada de retratações permaneceu habilitada. A cobertura e as consultas que não puderam ser concluídas estão no resultado original e na triagem. Não foi encontrada indicação positiva de retratação nos registros primários anteriormente consultados; a ausência de aviso não garante a inexistência de retratações. Fontes Web sem DOI/arXiv, cartões e documentação foram conferidos manualmente contra os documentos oficiais arquivados.

## Apêndice: todas as exemplificações literais do manuscrito

A matriz acima associa um veredicto e uma fonte a cada ocorrência abaixo. Os contextos foram extraídos automaticamente do texto ativo e aparecem uma vez por comando, preservando a grafia do original.

### Todas as ocorrências de citação no manuscrito

Inventário automático dos arquivos efetivamente incluídos por `sqj/main.tex`. `shortcites` apenas configura a apresentação dos nomes; não é uma citação. Comentários e seções não incluídas foram excluídos.

36 entradas; 36 chaves citadas; 35 comandos; 52 associações ocorrência–fonte.

Chaves ausentes: []. Entradas não citadas: [].

#### C001 — sections/00_introduction.tex:9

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

#### C002 — sections/00_introduction.tex:25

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

#### C003 — sections/00_introduction.tex:27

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

#### C004 — sections/00_introduction.tex:28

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

#### C005 — sections/00_introduction.tex:30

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

#### C006 — sections/00_introduction.tex:32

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

#### C007 — sections/00_introduction.tex:33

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

#### C008 — sections/00_introduction.tex:59

Fontes: `liu2023evalplus`.

Trecho literal do manuscrito:

```latex
EvalPlus supplies 563 Python tasks from HumanEval+ and MBPP+ with executable
reference tests \citep{liu2023evalplus}; detector comparisons use 1,243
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

#### C009 — sections/01_background_related_work.tex:11

Fontes: `liu2023evalplus`.

Trecho literal do manuscrito:

```latex
Generated code is usually judged by executing it. EvalPlus augments HumanEval
and MBPP with additional tests and reports pass or fail per candidate
\citep{liu2023evalplus}, and execution-derived outcomes have become the
reference for studying hallucinated or incorrect code
\citep{tian2025codehalu,dou2026wrongcode,lee2025hallucination}. Execution is
also the basis of performance and quality studies of generated programs
\citep{liu2024evalperf,kowalczuk2027codetrans,patcas2026codequality,
huang2024effibench}. The reference is finite: it records whether a candidate
passed the available tests, not whether it is correct for every input.
```

#### C010 — sections/01_background_related_work.tex:13

Fontes: `tian2025codehalu`, `dou2026wrongcode`, `lee2025hallucination`.

Trecho literal do manuscrito:

```latex
Generated code is usually judged by executing it. EvalPlus augments HumanEval
and MBPP with additional tests and reports pass or fail per candidate
\citep{liu2023evalplus}, and execution-derived outcomes have become the
reference for studying hallucinated or incorrect code
\citep{tian2025codehalu,dou2026wrongcode,lee2025hallucination}. Execution is
also the basis of performance and quality studies of generated programs
\citep{liu2024evalperf,kowalczuk2027codetrans,patcas2026codequality,
huang2024effibench}. The reference is finite: it records whether a candidate
passed the available tests, not whether it is correct for every input.
```

#### C011 — sections/01_background_related_work.tex:15

Fontes: `liu2024evalperf`, `kowalczuk2027codetrans`, `patcas2026codequality`, `huang2024effibench`.

Trecho literal do manuscrito:

```latex
Generated code is usually judged by executing it. EvalPlus augments HumanEval
and MBPP with additional tests and reports pass or fail per candidate
\citep{liu2023evalplus}, and execution-derived outcomes have become the
reference for studying hallucinated or incorrect code
\citep{tian2025codehalu,dou2026wrongcode,lee2025hallucination}. Execution is
also the basis of performance and quality studies of generated programs
\citep{liu2024evalperf,kowalczuk2027codetrans,patcas2026codequality,
huang2024effibench}. The reference is finite: it records whether a candidate
passed the available tests, not whether it is correct for every input.
```

#### C012 — sections/01_background_related_work.tex:25

Fontes: `tong2024codejudge`, `jin2026reviewers`, `zhan2026judge`.

Trecho literal do manuscrito:

```latex
A pre-test validator is a different instrument. It sees the specification and
the candidate, not the tests or their outcomes, and its output can be an exact
diagnosis, a binary failure alert, or a category prediction. These endpoints
can disagree. A detector may alert on a failing program while naming the wrong
category, or stay silent on a program that fails a test it never saw. Work on
LLM code review and judgment shows that models can reason about code but are
sensitive to presentation and may over-reject \citep{tong2024codejudge,
jin2026reviewers,zhan2026judge}. We therefore report exact-set agreement,
binary interception, category recall, and unsupported alerts separately rather
than collapsing them.
```

#### C013 — sections/01_background_related_work.tex:33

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

#### C014 — sections/01_background_related_work.tex:34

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

#### C015 — sections/01_background_related_work.tex:35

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

#### C016 — sections/01_background_related_work.tex:38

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

#### C017 — sections/01_background_related_work.tex:49

Fontes: `pythoncompile`, `microsoftpyright`.

Trecho literal do manuscrito:

```latex
Compilation and type checking provide deterministic, partial evidence about
source text \citep{pythoncompile,microsoftpyright}. Compilation answers a
grammar and import-level question; a type checker reports possible faults
without observing execution. Static analysis has been combined with model
judgment and repair in agentic workflows \citep{dolcetti2026feedback}, and
execution feedback can improve self-debugging \citep{chen2024selfdebug}. The
evidence is incomplete in a specific way: a clean static report does not
establish functional correctness, and a warning may be unsupported by the
tests. Supplying diagnostics to a detector is not the same as a deployed
ensemble, and iterative revision is not the same as one classification call.
We keep standalone tools, retrospective combinations, detector feedback, and
revision as separate interventions with separate cohorts and units.
```

#### C018 — sections/01_background_related_work.tex:52

Fontes: `dolcetti2026feedback`.

Trecho literal do manuscrito:

```latex
Compilation and type checking provide deterministic, partial evidence about
source text \citep{pythoncompile,microsoftpyright}. Compilation answers a
grammar and import-level question; a type checker reports possible faults
without observing execution. Static analysis has been combined with model
judgment and repair in agentic workflows \citep{dolcetti2026feedback}, and
execution feedback can improve self-debugging \citep{chen2024selfdebug}. The
evidence is incomplete in a specific way: a clean static report does not
establish functional correctness, and a warning may be unsupported by the
tests. Supplying diagnostics to a detector is not the same as a deployed
ensemble, and iterative revision is not the same as one classification call.
We keep standalone tools, retrospective combinations, detector feedback, and
revision as separate interventions with separate cohorts and units.
```

#### C019 — sections/01_background_related_work.tex:53

Fontes: `chen2024selfdebug`.

Trecho literal do manuscrito:

```latex
Compilation and type checking provide deterministic, partial evidence about
source text \citep{pythoncompile,microsoftpyright}. Compilation answers a
grammar and import-level question; a type checker reports possible faults
without observing execution. Static analysis has been combined with model
judgment and repair in agentic workflows \citep{dolcetti2026feedback}, and
execution feedback can improve self-debugging \citep{chen2024selfdebug}. The
evidence is incomplete in a specific way: a clean static report does not
establish functional correctness, and a warning may be unsupported by the
tests. Supplying diagnostics to a detector is not the same as a deployed
ensemble, and iterative revision is not the same as one classification call.
We keep standalone tools, retrospective combinations, detector feedback, and
revision as separate interventions with separate cohorts and units.
```

#### C020 — sections/02_methodology.tex:10

Fontes: `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`.

Trecho literal do manuscrito:

```latex
The study uses EvalPlus tasks from HumanEval+ and MBPP+
\citep{chen2021humaneval,austin2021mbpp,liu2023evalplus}. The corpus contains
6,193 execution-verified candidates from 11 local generators and 563 tasks.
A deterministic, task-grouped split assigns whole tasks to training,
validation, and test; the test side has 113 tasks and 1,243 unique candidates
(11 per task). All detector conditions are evaluated on those same 1,243
candidates, so conditions are matched at the candidate level while tasks, not
candidates, are the clustering unit. The 6,193-candidate corpus also supports
rationale records and specialization training; those records never enter the
held-out detector evaluation.
```

#### C021 — sections/03_experimental_setup.tex:64

Fontes: `gemmateam2025gemma3`, `gemmateam2026gemma4`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C022 — sections/03_experimental_setup.tex:65

Fontes: `openai2025gptoss`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C023 — sections/03_experimental_setup.tex:66

Fontes: `rastogi2025devstral`, `mistralai2025devstral2`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C024 — sections/03_experimental_setup.tex:67

Fontes: `zai2025glm47flash`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C025 — sections/03_experimental_setup.tex:67

Fontes: `meta2026museglimmer`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C026 — sections/03_experimental_setup.tex:68

Fontes: `ornithteam2026ornith15`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C027 — sections/03_experimental_setup.tex:68

Fontes: `hui2024qwen25coder`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C028 — sections/03_experimental_setup.tex:69

Fontes: `yang2025qwen3`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C029 — sections/03_experimental_setup.tex:69

Fontes: `qwenteam2025qwen3coder`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C030 — sections/03_experimental_setup.tex:70

Fontes: `deepseekai2026deepseekv41flash`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C031 — sections/03_experimental_setup.tex:71

Fontes: `xiaomimimo2026mimov26flash`.

Trecho literal do manuscrito:

```latex
Model identities follow the official reports or model cards for Gemma 3 and
Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}, GPT-OSS
\citep{openai2025gptoss}, Devstral
\citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash
\citep{zai2025glm47flash}, Muse Glimmer \citep{meta2026museglimmer}, Ornith 1.5
\citep{ornithteam2026ornith15}, Qwen 2.5 Coder \citep{hui2024qwen25coder}, Qwen 3
\citep{yang2025qwen3}, Qwen 3 Coder \citep{qwenteam2025qwen3coder}, DeepSeek
V4.1 Flash \citep{deepseekai2026deepseekv41flash}, and MiMo V2.6 Flash
\citep{xiaomimimo2026mimov26flash}. Qwen 3.8 27B is identified by the stored
evaluation records; no checkpoint-specific public card is asserted.
```

#### C032 — sections/03_experimental_setup.tex:75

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

#### C033 — sections/03_experimental_setup.tex:93

Fontes: `chen2021humaneval`, `austin2021mbpp`.

Trecho literal do manuscrito:

```latex
Generation used HumanEval+ and MBPP+ task specifications
\citep{chen2021humaneval,austin2021mbpp}. HumanEval+ prompts supplied the
target signature and requested the body; MBPP+ requested a complete function.
A system instruction asked for Python code without explanations, tests, or
usage examples. Responses were stored as delivered. The oracle recovered a
candidate through the extraction contract, compiled it, and executed the
available tests under a 30-second limit per launched process. The resulting
labels are the reference outcomes in Table~\ref{tab:outcomes}.
```

#### C034 — sections/03_experimental_setup.tex:138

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

#### C035 — sections/03_experimental_setup.tex:142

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


