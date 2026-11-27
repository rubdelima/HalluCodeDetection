# Auditoria das fontes científicas e das afirmações citadas

> Registro histórico anterior às correções autorizadas pelo autor. Os veredictos atuais estão em [AUDITORIA_REFERENCIAS.md](AUDITORIA_REFERENCIAS.md); a reconferência final considera o apoio conjunto das citações agrupadas.

Verificação em 27/11/2026. Escopo: 16 referências de literatura, todos os seus usos no manuscrito ativo, incluindo o estudo de quantização. As demais referências de modelos/métodos são examinadas em arquivos separados. Não houve alteração no manuscrito ou na bibliografia.

**Cobertura:** 16 trabalhos reais; 27 associações ocorrência–fonte: 17 CONFIRMED, 10 PARTIAL. Nenhuma fonte deste lote foi demonstrada fabricada. PARTIAL significa escopo ou atribuição incompleta, não falsificação da referência.

Cada ficha separa existência/metadados, trecho verificável e interpretação. As citações externas são deliberadamente curtas (máximo de 25 palavras por fonte); contexto completo está no arquivo local. Os números de linha referem-se ao texto extraído, não ao LaTeX do autor. Os arquivos `.numbered.txt` tornam a localização independente do editor. Os PDFs não são fontes editáveis TeX: onde disponível, o original editável está no arquivo `arxiv-source.tar`, cujo tipo real consta no manifesto.

As pastas também preservam respostas de bloqueio e erros de download; uma resposta HTTP 200 com desafio JavaScript não foi aceita como artigo. `provenance.json`, `fallback-provenance.json` e `*.fetch.json` registram URL, momento, conteúdo e SHA-256 de cada tentativa. `web-extract.txt` é uma extração da ferramenta de navegação, não HTML original ou substituto de PDF.

## Problemas que merecem revisão

1. **EvalPlus/563 tarefas:** a publicação de 2023 trata HumanEval+ com 164 tarefas. Referenciar também o release/dataset que contém as 399 MBPP+ usadas no corpus. A contagem do estudo pode ser correta e ainda assim não estar documentada pela referência bibliográfica citada.
2. **Escopo das citações coletivas:** CodeJudge sustenta julgamento estruturado; Jin sustenta sobrecorreção; Zhan sustenta efeitos da evidência apresentada. Separar essas atribuições evita fazer cada fonte carregar todas as partes da frase.
3. **Lee e predominância da execução:** é survey e não mede a adoção histórica de execução como referência da área; prefira dizer que vários estudos usam execução.
4. **Dolcetti:** usa C, Infer e feedback de testes, até seis iterações. A existência de reparo iterativo está confirmada; isso não demonstra efeito isolado de diagnósticos estáticos no protocolo Python/Pyright.
5. **Metadados:** não classificar CodeTransBenchmark/2027 como inventado: a publicação online de 03/11/2026 está no volume 2027. Tampouco interpretar DOI DataCite ausente do Crossref como DOI falso.

## Fichas por referência

### `liu2023evalplus`

**Existência e metadados:** Título, quatro autores, NeurIPS 36/2023 e DOI conferem. Crossref fornece páginas 21558–21572, ausentes no BibTeX; adição opcional.

**Versão realmente consultada:** PDF arXiv 2305.01210v2, 2023, versão do mesmo trabalho; metadados da publicação confirmados nos anais e Crossref.

**Fonte primária:** [registro oficial](https://proceedings.neurips.cc/paper_files/paper/2023/hash/43e9d647ccd3e4b7b5baab53f0368686-Abstract-Conference.html). Documento local: [alternative.txt](sources/liu2023evalplus/alternative.txt), linha 31, página PDF 1.

> the popular H UMAN E VAL benchmark by 80×

**Avaliação:** O artigo de 2023 amplia HumanEval para HumanEval+ e discute incorreções não detectadas por testes insuficientes; Apêndice A, linhas 925–931 do texto local, define timeout. Não apresenta avaliação MBPP+ nem conjunto combinado de 563 tarefas; menciona MBPP como extensão futura na conclusão (linhas 667–670). A atribuição do conjunto combinado exige também a versão histórica do software/dataset EvalPlus, além da referência do artigo.

**Usos no manuscrito:**

- **C001**, `sqj/sections/00_introduction.tex:9` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C008**, `sqj/sections/00_introduction.tex:59` — **PARTIAL**. O paper original não documenta MBPP+ nem a soma 563; requer versão histórica do dataset/software.
- **C009**, `sqj/sections/01_background_related_work.tex:11` — **PARTIAL**. HumanEval+ confirmado; extensão MBPP+ não está no artigo de 2023.
- **C020**, `sqj/sections/02_methodology.tex:10` — **PARTIAL**. A referência cobre EvalPlus/HumanEval+; MBPP+ exige citação/versionamento suplementar.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C001:**

```tex
Generated Python can compile and still fail: it may raise an exception, return
a value that contradicts the task, or exhaust the execution budget
\citep{tian2025codehalu,liu2023evalplus}. A validation stage that inspects a
candidate before its tests run must decide whether to accept, investigate, or
revise it. A missed failure lets defective code proceed, and an unsupported
alert interrupts code the available tests would accept. Neither error is
visible in a single accuracy score.
```

**C008:**

```tex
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

**C009:**

```tex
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

**C020:**

```tex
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

### `tian2025codehalu`

**Existência e metadados:** Nove autores, título, AAAI 39(24), 25300–25308, 2025 e DOI correspondem ao registro Crossref.

**Versão realmente consultada:** PDF arXiv 2405.00253v4 de janeiro de 2025; página AAAI protege download por desafio. Metadados da publicação conferidos independentemente.

**Fonte primária:** [registro oficial](https://arxiv.org/abs/2405.00253). Documento local: [landing.txt](sources/tian2025codehalu/landing.txt), linha 18.

> propose a classification method for code hallucination based on execution verification

**Avaliação:** Confirma código sintaticamente plausível que não executa ou não satisfaz requisitos, classificação por execução e categorias de recursos/lógica. O PDF local, linhas 181–188, discute limites de tempo/memória e laços infinitos. Sua taxonomia é mapping/naming/resource/logic, não os quatro rótulos deste manuscrito. É evidência de uma abordagem baseada em execução; não mede adoção dessa abordagem em toda a área.

**Usos no manuscrito:**

- **C001**, `sqj/sections/00_introduction.tex:9` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C010**, `sqj/sections/01_background_related_work.tex:13` — **PARTIAL**. Exemplo primário de execução confirmado; adoção como referência de toda a área não foi medida.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C001:**

```tex
Generated Python can compile and still fail: it may raise an exception, return
a value that contradicts the task, or exhaust the execution budget
\citep{tian2025codehalu,liu2023evalplus}. A validation stage that inspects a
candidate before its tests run must decide whether to accept, investigate, or
revise it. A missed failure lets defective code proceed, and an unsupported
alert interrupts code the available tests would accept. Neither error is
visible in a single accuracy score.
```

**C010:**

```tex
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

### `dou2026wrongcode`

**Existência e metadados:** Os 17 autores, título, revista, volume 69, artigo 112107, ano 2026 e DOI conferem no Crossref e na página editorial. Não é uma referência fabricada.

**Versão realmente consultada:** Texto completo: arXiv 2407.06153v2, 17/10/2025. Publicação: Science China Information Sciences, 04/01/2026; PDF editorial indisponível, resposta HTML preservada como falha.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s11432-025-4632-8). Documento local: [paper.txt](sources/dou2026wrongcode/paper.txt), linha 37, página PDF 1.

> a taxonomy of bugs

**Avaliação:** Estudo empírico de código incorreto e taxonomia de três categorias/dez subcategorias. A versão final está sob assinatura; foi obtido o preprint dos autores, que sustenta o conteúdo geral citado, e os metadados da versão final. Não foi presumida identidade integral entre preprint e versão editorial nem uma medida de predominância da execução no campo.

**Usos no manuscrito:**

- **C010**, `sqj/sections/01_background_related_work.tex:13` — **PARTIAL**. Estudo de código incorreto confirmado; inferência histórica sobre predominância não é resultado medido.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C010:**

```tex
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

### `lee2025hallucination`

**Existência e metadados:** Título, seis autores, ano e identificador arXiv conferem. DOI 10.48550 é do DataCite/arXiv; retorno 404 no Crossref não prova inexistência.

**Versão realmente consultada:** PDF arXiv 2504.20799; o endpoint /src retornou PDF em vez de arquivo TeX. Essa limitação está registrada, sem tratar PDF como fonte editável.

**Fonte primária:** [registro oficial](https://arxiv.org/abs/2504.20799). Documento local: [paper.txt](sources/lee2025hallucination/paper.txt), linha 29, página PDF 1.

> there remains a lack of standardized methods

**Avaliação:** É um survey real e pertinente, mas não é uma nova avaliação primária por execução. Sua introdução afirma falta de métodos padronizados para alucinações e limitações de benchmarks gerais. Apoia contexto e diversidade de formas de avaliação; isoladamente, não estabelece que resultados de execução se tornaram a referência universal da área.

**Usos no manuscrito:**

- **C010**, `sqj/sections/01_background_related_work.tex:13` — **PARTIAL**. Survey apoia contexto; enfatiza falta de padronização e não estabelece referência universal.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C010:**

```tex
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

### `liu2024evalperf`

**Existência e metadados:** Título, seis autores, COLM 2024 e ID OpenReview correspondem. O PDF de autores identifica explicitamente a publicação no COLM 2024.

**Versão realmente consultada:** PDF arXiv 2408.06450v1, identificado como paper COLM 2024. Download direto OpenReview respondeu 403; falha mantida no manifesto.

**Fonte primária:** [registro oficial](https://openreview.net/forum?id=IBCBMeAhmC). Documento local: [alternative.txt](sources/liu2024evalperf/alternative.txt), linha 29, página PDF 1.

> DPE profiles the new solution

**Avaliação:** Mede eficiência executando/profilando soluções contra referências e define EvalPerf com 121 tarefas. Sustenta a frase geral sobre estudos de desempenho baseados em execução. Não é avaliação de detector de falhas sem testes.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C011:**

```tex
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

### `kowalczuk2027codetrans`

**Existência e metadados:** Quatro autores, título, volume 32, artigo 55 e DOI conferem. Ano 2027 está correto para o volume; publicação online ocorreu em 03/11/2026. Não é evidência de referência futura inventada.

**Versão realmente consultada:** PDF editorial completo, 53 páginas, publicado online em 2026 e alocado ao volume 2027. Preprint também preservado para distinguir versões.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s10664-026-10968-3). Documento local: [published.txt](sources/kowalczuk2027codetrans/published.txt), linha 176, página PDF 4.

> framework compiles, executes, and tests these translations

**Avaliação:** A avaliação compila, executa e testa traduções com casos dos datasets. Sustenta uso de execução para avaliar qualidade, com escopo de tradução/reparo entre linguagens. Não é estudo de detecção de código Python original sem execução.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C011:**

```tex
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

### `tong2024codejudge`

**Existência e metadados:** Título, dois autores, EMNLP 2024, páginas 20032–20051 e DOI conferem na ACL Anthology e Crossref.

**Versão realmente consultada:** PDF oficial ACL/EMNLP 2024, com metadados e HTML originais arquivados.

**Fonte primária:** [registro oficial](https://aclanthology.org/2024.emnlp-main.1118/). Documento local: [landing.txt](sources/tong2024codejudge/landing.txt), linha 53.

> We investigate different ways to guide the LLM in performing “slow thinking” to arrive at an in-depth and reliable evaluation.

**Avaliação:** Sustenta julgamento sem testes guiado por análise estruturada da funcionalidade. A frase conjunta sobre sensibilidade e sobre-rejeição precisa de Jin/Zhan para essas outras partes; não atribuir todos esses resultados a CodeJudge isoladamente.

**Usos no manuscrito:**

- **C002**, `sqj/sections/00_introduction.tex:25` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C012**, `sqj/sections/01_background_related_work.tex:25` — **PARTIAL**. Sustenta análise estruturada; sobre-rejeição/sensibilidade dependem das outras fontes do grupo.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C002:**

```tex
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

**C012:**

```tex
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

### `jin2026reviewers`

**Existência e metadados:** Título, dois autores, Automated Software Engineering 33, artigo 90, 2026 e DOI conferem. Publicação online: 26/06/2026.

**Versão realmente consultada:** PDF editorial completo obtido com link oficial de download; preprint arXiv 2603.00539 também arquivado e identificado separadamente.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s10515-026-00638-5). Documento local: [published.txt](sources/jin2026reviewers/published.txt), linha 26, página PDF 1.

> LLMs frequently misclassify correct code

**Avaliação:** Confirma rejeição indevida de implementações corretas e sensibilidade a prompts que pedem explicações/correções. É a fonte mais direta para sobrecorreção no conjunto citado. Não estender os resultados dos modelos/benchmarks estudados a todos os modelos.

**Usos no manuscrito:**

- **C003**, `sqj/sections/00_introduction.tex:27` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C012**, `sqj/sections/01_background_related_work.tex:25` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C003:**

```tex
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

**C012:**

```tex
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

### `zhan2026judge`

**Existência e metadados:** Título, quatro autores, ESEM 2026/LIPIcs 394, páginas 21:1–21:20, DOI e data 05/10/2026 conferem no editor. Crossref retornou 404; usar registro primário Dagstuhl, não declarar DOI inexistente.

**Versão realmente consultada:** PDF oficial Dagstuhl de 20 páginas; página editorial original e metadados BibTeX preservados no HTML.

**Fonte primária:** [registro oficial](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.21). Documento local: [alternative.txt](sources/zhan2026judge/alternative.txt), linha 32, página PDF 1.

> providing a developer reference patch leads to substantial and statistically significant

**Avaliação:** Demonstra sensibilidade à apresentação de evidências em 326 patches de 163 bugs Defects4J, GPT-4o e DeepSeek-V3. O resultado significativo refere-se à referência de patch; declarar testes passados não produziu viés significativo. Seu FPR mede aceitar patch incorreto como correto; não confundir com a sobre-rejeição de código correto examinada por Jin.

**Usos no manuscrito:**

- **C003**, `sqj/sections/00_introduction.tex:27` — **PARTIAL**. Sustenta mudança com evidência; sobrecorreção/rejeição de código correto é sustentada sobretudo por Jin.
- **C012**, `sqj/sections/01_background_related_work.tex:25` — **PARTIAL**. Sustenta apresentação de evidência; seu FPR é aceitar patch incorreto, não sobre-rejeitar correto.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C003:**

```tex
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

**C012:**

```tex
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

### `andriushchenko2026efficient`

**Existência e metadados:** Título, cinco autores, Findings ACL 2026, páginas 43197–43220 e DOI conferem. O V. consta nos metadados ACL/Crossref; PDF abrevia o nome do último autor.

**Versão realmente consultada:** PDF oficial ACL 2026, com HTML original e Crossref; não é apenas um resultado de busca.

**Fonte primária:** [registro oficial](https://aclanthology.org/2026.findings-acl.2143/). Documento local: [landing.txt](sources/andriushchenko2026efficient/landing.txt), linha 56.

> we train a lightweight Transformer-based detector that uses LLM internal representations to identify hallucinations

**Avaliação:** Confirma detector Transformer leve e localização de alucinações em nível de linha, usando representações internas do gerador. Não é o mesmo desenho do classificador por prompt e quatro rótulos deste estudo. A frase atual apenas diz que detectores especializados existem, o que é sustentado.

**Usos no manuscrito:**

- **C004**, `sqj/sections/00_introduction.tex:28` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C015**, `sqj/sections/01_background_related_work.tex:35` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C004:**

```tex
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

**C015:**

```tex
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

### `hsieh2023distilling`

**Existência e metadados:** Nove autores, título, Findings ACL 2023, páginas 8003–8017 e DOI conferem. Alex Ratner é a forma do nome registrada na ACL; BibTeX usa a mesma forma.

**Versão realmente consultada:** PDF e HTML oficiais ACL 2023. Método original multi-task: não presumir equivalência com a SFT causal concatenada utilizada aqui.

**Fonte primária:** [registro oficial](https://aclanthology.org/2023.findings-acl.507/). Documento local: [landing.txt](sources/hsieh2023distilling/landing.txt), linha 60.

> Our method extracts LLM rationales as additional supervision for training small models within a multi-task framework.

**Avaliação:** Confirma supervisão por rationale e label em multi-task e ganhos em quatro benchmarks NLP. O próprio manuscrito delimita a extrapolação como outras tarefas/elsewhere, adequadamente. Não comprova que racionales causaram ganho neste experimento; esse estudo não tem a ablação necessária.

**Usos no manuscrito:**

- **C005**, `sqj/sections/00_introduction.tex:30` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C016**, `sqj/sections/01_background_related_work.tex:38` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C005:**

```tex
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

**C016:**

```tex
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

### `dolcetti2026feedback`

**Existência e metadados:** Título, seis autores, Discover Artificial Intelligence 6, artigo 314, 2026 e DOI conferem. Publicação online: 05/03/2026.

**Versão realmente consultada:** PDF editorial oficial de 47 páginas; preprint arXiv 2412.14841v2 de 2025 arquivado separadamente. Use o editorial para afirmações sobre iteração.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s44163-026-01009-5). Documento local: [published.txt](sources/dolcetti2026feedback/published.txt), linha 35, página PDF 1.

> static analysis and incorrectness evaluation phases

**Avaliação:** Confirma pipeline de geração C, testes, Infer, avaliação por modelos e reparo iterativo (até seis iterações; linhas 482 e 507). O feedback inclui testes de correção e análise estática. Portanto sustenta a existência do workflow, mas não efeito causal isolado de feedback estático nem equivalência com o protocolo Python/Pyright de cinco ciclos deste estudo. Agentic é interpretação do manuscrito, não denominação necessária da fonte.

**Usos no manuscrito:**

- **C006**, `sqj/sections/00_introduction.tex:32` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C018**, `sqj/sections/01_background_related_work.tex:52` — **PARTIAL**. Pipeline e reparo são confirmados; agentic é interpretação e feedback inclui testes além de análise estática.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C006:**

```tex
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

**C018:**

```tex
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

### `chen2024selfdebug`

**Existência e metadados:** Título, quatro autores, ICLR 2024 e endereço dos anais conferem. Schärli/Schaerli é transliteração, não troca de autor.

**Versão realmente consultada:** PDF oficial ICLR 2024 e página dos anais; fonte arXiv 2304.05128 também preservada como versão anterior.

**Fonte primária:** [registro oficial](https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html). Documento local: [paper.txt](sources/chen2024selfdebug/paper.txt), linha 22, página PDF 1.

> investigating the execution results

**Avaliação:** Confirma auto-debug por execução e explicação e melhora nos benchmarks estudados. Em MBPP/TransCoder há testes disponíveis; no Spider, explicação de execução funciona sem testes de correção. Não usar esse trabalho para justificar que o protocolo atual empregou feedback dos testes de avaliação.

**Usos no manuscrito:**

- **C007**, `sqj/sections/00_introduction.tex:33` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.
- **C019**, `sqj/sections/01_background_related_work.tex:53` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C007:**

```tex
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

**C019:**

```tex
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

### `patcas2026codequality`

**Existência e metadados:** Título, dois autores, Empirical Software Engineering 31, artigo 118, 2026 e DOI conferem. Editora/Crossref usa Rares Patcas; nome expandido no DBLP não torna a entrada incorreta.

**Versão realmente consultada:** PDF editorial oficial completo de 45 páginas obtido; não se inferiu protocolo apenas do resumo ou do título.

**Fonte primária:** [registro oficial](https://link.springer.com/article/10.1007/s10664-026-10858-8). Documento local: [alternative.txt](sources/patcas2026codequality/alternative.txt), linha 1700, página PDF 34.

> addresses RQ4 by introducing an execution-based evaluation

**Avaliação:** Embora o objetivo principal seja reparar avisos SonarQube, a versão final inclui explicitamente validação por execução (§5.4), em amostra comum aos seis modelos, com preservação do comportamento observável. A citação coletiva sobre estudos de qualidade baseados em execução é defensável. Não descrevê-lo como benchmark exclusivo de geração de funções ou como prova de correção para toda entrada.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C011:**

```tex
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

### `huang2024effibench`

**Existência e metadados:** Título, cinco autores, NeurIPS 37/2024 e DOI conferem no editor e Crossref. Páginas 11506–11544 são informação adicional opcional, ausente no BibTeX.

**Versão realmente consultada:** PDF arXiv 2402.02037v5, 2025, de trabalho publicado em NeurIPS 2024. Metadados do evento confirmados; não confundir data de revisão do preprint com ano do evento.

**Fonte primária:** [registro oficial](https://proceedings.neurips.cc/paper_files/paper/2024/hash/15807b6e09d691fe5e96cdecde6d7b80-Abstract-Datasets_and_Benchmarks_Track.html). Documento local: [alternative.txt](sources/huang2024effibench/alternative.txt), linha 37, página PDF 1.

> execution time and total memory usage

**Avaliação:** Confirma medidas de tempo e memória de execução em 1.000 problemas de eficiência, comparando soluções geradas e canônicas. Sustenta a afirmação geral de desempenho baseado em execução; não avalia confiabilidade de detector sem testes.

**Usos no manuscrito:**

- **C011**, `sqj/sections/01_background_related_work.tex:15` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C011:**

```tex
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

### `giagnorio2026quantization`

**Existência e metadados:** Cinco autores, título, ICPC 2026, páginas 195–206 e DOI conferem no registro Crossref da ACM. A lista de autores corresponde ao PDF arXiv.

**Versão realmente consultada:** PDF arXiv 2503.07103v2, janeiro de 2026. Metadados publicados ACM verificados via Crossref; PDF final ACM não obtido.

**Fonte primária:** [registro oficial](https://doi.org/10.1145/3794763.3794810). Documento local: [paper.txt](sources/giagnorio2026quantization/paper.txt), linha 39, página PDF 1.

> the new frontier for LLM quantization is 4-bit precision

**Avaliação:** O estudo examina geração de código sob quantização pós-treino, incluindo 4 bits, e assim sustenta o uso da referência para situar essa configuração. Não valida automaticamente os pesos, backends ou detecção deste manuscrito. A frase atual não afirma equivalência de desempenho, portanto permanece no escopo.

**Usos no manuscrito:**

- **C032**, `sqj/sections/03_experimental_setup.tex:75` — **CONFIRMED**. Afirmação sustentada dentro do escopo descrito na ficha da fonte.

**Como aparece no artigo (contexto literal de cada ocorrência):**

**C032:**

```tex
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
