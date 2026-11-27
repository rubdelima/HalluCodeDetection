# Benchmarks, adaptação e ferramentas

> Registro histórico anterior às correções autorizadas pelo autor. Os veredictos atuais estão em [AUDITORIA_REFERENCIAS.md](AUDITORIA_REFERENCIAS.md); compile() e as referências coletivas aos benchmarks já foram corrigidos.

Data da consulta: 27 de novembro de 2026. As ocorrências Cxxx são transcritas integralmente em `OCORRENCIAS.md`. Existência do documento, correção bibliográfica e suporte à afirmação são avaliados separadamente. Nenhuma alteração foi aplicada ao manuscrito.

## hu2022lora — LoRA

**Existência e metadados: confirmados.** A [página dos autores na Microsoft Research](https://www.microsoft.com/en-us/research/publication/lora-low-rank-adaptation-of-large-language-models/) informa ICLR 2022 e os oito autores da entrada. O preprint é de 2021; isso não invalida o ano da conferência. A URL OpenReview devolveu uma verificação de navegador; seu `landing.html` não é evidência do artigo. O PDF e o fonte editável foram obtidos no arXiv, com essa diferença de versão registrada.

**Texto do manuscrito:** C013, `sections/01_background_related_work.tex:32–33`: “Parameter-efficient fine-tuning adapts compact models at modest cost”; C034, `sections/03_experimental_setup.tex:137–138`: “quantization and LoRA adapters”. **CONFIRMED** nas duas ocorrências: LoRA sustenta adaptação com menos parâmetros treináveis; não comprova os custos efetivos deste experimento.

**Evidência literal:** “greatly reducing the number of trainable parameters for downstream tasks.” Localização: resumo, p. 1, [paper.txt, linhas 22–25](sources/hu2022lora/paper.txt). A transcrição une a palavra quebrada `pa-` / `rameters` ao fim da linha no PDF; não altera o conteúdo. Documento: [PDF do preprint](sources/hu2022lora/arxiv-paper.pdf); [fonte original compactado](sources/hu2022lora/source.tar); [página da publicação](sources/hu2022lora/publication.html); [proveniência](sources/hu2022lora/manifest.json).

## dettmers2023qlora — QLoRA

**Existência e metadados: confirmados.** A [publicação oficial NeurIPS 2023](https://papers.neurips.cc/paper_files/paper/2023/hash/1feb87871436031bdc0f2beaa62a049b-Abstract-Conference.html) confirma título, autores, ano e volume 36. A bibliografia aponta para o preprint correto, mas pode acrescentar o endereço da publicação e o DOI editorial, se desejado; isso não é um erro de identidade.

**Texto do manuscrito:** C013, `sections/01_background_related_work.tex:32–33`, redução do custo da adaptação; C034, `sections/03_experimental_setup.tex:137–138`, QLoRA, NF4 de 4 bits e adaptadores LoRA. **CONFIRMED** em ambas. A fonte descreve a técnica; a confirmação de que ela foi usada neste estudo exige a configuração e os registros locais.

**Evidência literal:** “a frozen, 4-bit quantized pretrained language model”; “4-bit NormalFloat (NF4)”. Localização: resumo, p. 1, [published-paper.txt, linhas 17–23](sources/dettmers2023qlora/published-paper.txt). Documentos: [PDF publicado](sources/dettmers2023qlora/published-paper.pdf), [PDF preprint](sources/dettmers2023qlora/paper.pdf), [fonte original do preprint](sources/dettmers2023qlora/source.tar), [proveniência](sources/dettmers2023qlora/manifest.json).

## akiba2019optuna — Optuna

**Existência e metadados: confirmados.** [Crossref](https://api.crossref.org/works/10.1145/3292500.3330701) confirma os cinco autores, KDD 2019, páginas 2623–2631 e DOI. O registro usa título abreviado “Optuna” e o preprint contém o subtítulo completo; não são obras diferentes. O JSON não contém `update-to` nem relação de retratação, o que não constitui uma busca exaustiva de retratações.

**Texto do manuscrito:** C014, `sections/01_background_related_work.tex:33–34`: “Optuna supports reproducible hyperparameter search.” **CONFIRMED, como capacidade condicionada**: “supports” não promete reprodução automática. A ferramenta permite estudos persistidos e amostragem com semente. A [FAQ oficial](https://optuna.readthedocs.io/en/stable/faq.html#how-can-i-obtain-reproducible-optimization-results) exige semente no sampler e determinismo do objetivo, e ressalva execução distribuída/paralela. Manter a afirmação de capacidade; documentar separadamente as condições efetivamente usadas neste experimento.

C035, `sections/03_experimental_setup.tex:138–142`: busca com Tree-structured Parzen Estimator. **CONFIRMED** para a capacidade da ferramenta. A grade, o total de trials e sua utilização neste projeto são informações dos artefatos locais, não resultados do artigo de Optuna.

**Evidência literal:** “methods including TPE”; da FAQ: “it is very difficult to reproduce the same results”. Localizações: §3.1, p. 3, [paper.txt, linhas 263–273](sources/akiba2019optuna/paper.txt); seção de reprodutibilidade em [FAQ arquivada](sources/akiba2019optuna/reproducibility.html.txt). Documentos: [PDF](sources/akiba2019optuna/paper.pdf), [fonte original](sources/akiba2019optuna/source.tar), [metadados](sources/akiba2019optuna/metadata.json), [proveniência](sources/akiba2019optuna/manifest.json).

## chen2021humaneval — HumanEval

**Existência e metadados: confirmados.** [arXiv:2107.03374](https://arxiv.org/abs/2107.03374) corresponde ao título, autores e ano da entrada. Foi obtida a versão v2, de julho de 2021.

**Texto do manuscrito:** C020, `sections/02_methodology.tex:9–10`: “EvalPlus tasks from HumanEval+ and MBPP+”; C033, `sections/03_experimental_setup.tex:92–93`: “HumanEval+ and MBPP+ task specifications”. **PARTIAL** nas duas ocorrências: esta fonte define o HumanEval original; o sufixo `+`, os testes adicionais e o recorte de tarefas pertencem ao EvalPlus e à versão do conjunto usada no estudo. A citação é pertinente para a origem, mas não deve carregar sozinha essas extensões.

**Evidência literal:** “we create a dataset of 164 original programming problems with unit tests.” Localização: §2.1, p. 2, coluna esquerda do [PDF](sources/chen2021humaneval/paper.pdf); [paper.txt, linhas 115–117](sources/chen2021humaneval/paper.txt). A extração com layout intercala a coluna direita; a [extração alternativa em ordem de leitura](sources/chen2021humaneval/paper.raw.txt) permite conferir a frase contínua. Documentos: [fonte original](sources/chen2021humaneval/source.tar), [proveniência](sources/chen2021humaneval/manifest.json). Recomendação: manter a referência de origem e acrescentar versão/commit do EvalPlus para a população efetivamente usada. A classificação PARTIAL limita o papel desta fonte individual e não exige excluir a referência de origem de uma chamada agrupada.

## austin2021mbpp — MBPP

**Existência e metadados: confirmados.** [arXiv:2108.07732](https://arxiv.org/abs/2108.07732) confirma título, autores e ano.

**Texto do manuscrito:** as mesmas C020 e C033, agora para MBPP+. **PARTIAL** nas duas: o artigo apresenta o MBPP original de 974 tarefas, não o MBPP+ nem o subconjunto de 399 tarefas que, somado às 164 do HumanEval, explica 563. Essa soma é uma identificação do recorte histórico, não uma medida publicada por Austin et al.

**Evidência literal:** “contains 974 short Python programs constructed by crowd-sourcing”; “three test cases”. Localização: §2.1, p. 3, [paper.txt, linhas 220–224](sources/austin2021mbpp/paper.txt). Documentos: [PDF](sources/austin2021mbpp/paper.pdf), [fonte original](sources/austin2021mbpp/source.tar), [proveniência](sources/austin2021mbpp/manifest.json). Recomendação: distinguir benchmark original, extensão EvalPlus e seleção congelada deste estudo.

## pythoncompile — documentação de compile()

**Existência: confirmada.** A [URL oficial Python 3.13](https://docs.python.org/3.13/library/functions.html#compile) está acessível. A documentação consultada é mutável; `year=2026` deve ser entendido como ano de consulta, não como data de criação da função. Acrescentar data de acesso à referência.

**Texto do manuscrito:** C017, `sections/01_background_related_work.tex:48–50`: “Compilation and type checking provide deterministic, partial evidence about source text”; a frase imediatamente seguinte diz “Compilation answers a grammar and import-level question”. **PARTIAL** para o conjunto; **REJECTED** para a alegação de verificação de imports por `compile()`. Compilação produz um objeto de código; executar esse objeto é uma etapa distinta. Não testa a existência de um módulo importado. O próprio `sections/03_experimental_setup.tex:164–166` já explica isso corretamente, criando uma inconsistência interna.

**Evidência literal:** “Compile the source into a code or AST object.” Localização: seção `compile`, [texto arquivado, linhas 698–705](sources/pythoncompile/landing.html.txt). Documento: [HTML original](sources/pythoncompile/landing.html); [proveniência](sources/pythoncompile/manifest.json). Contraprova local reproduzível: [compile_import_check.json](compile_import_check.json). Recomendação: substituir a frase por Compilation checks whether the normalized source can be compiled; it does not execute imports.

## microsoftpyright — Pyright

**Existência e identidade: confirmadas.** [Repositório oficial Microsoft](https://github.com/microsoft/pyright), README, documentação de tipos e resposta da API foram arquivados. `year=2026` é ano de consulta; a data do software deve ser acompanhada por versão/commit para fixar o material. O commit consultado é um registro da documentação atual, não prova da versão que executou os experimentos.

**Texto do manuscrito:** C017, `sections/01_background_related_work.tex:48–51`, evidência parcial por análise de tipos sem observar execução. **CONFIRMED**: a fonte identifica a ferramenta como analisador estático; não promete detectar todos os erros de execução ou provar correção funcional. Determinismo requer fixar versão, ambiente e configuração; não foi inferido como garantia universal do README.

**Evidência literal:** “Pyright is a full-featured, standards-based static type checker for Python.” Localização: [README.md, linha 5](sources/microsoftpyright/README.md). Documentos: [README original](sources/microsoftpyright/README.md), [documentação](sources/microsoftpyright/type-concepts.md), [metadados do repositório](sources/microsoftpyright/repository.json), [commit consultado](sources/microsoftpyright/commit.json), [proveniência](sources/microsoftpyright/manifest.json).
