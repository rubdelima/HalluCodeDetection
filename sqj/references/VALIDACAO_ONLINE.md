# Validação final nos índices bibliográficos

```text
VERDICT-LINE: PARTIAL-PASS: 26/36 verified, 0 errors, 6 warnings (0 checks skipped) — 3 MISSING_DOI, 2 CANONICAL_INSTANCE, 1 AUTHOR_LIST_DIFFERS, 1 ENTRY_TYPE_MISMATCH, 1 VENUE_MISMATCH
```

Esta é a saída original do verificador de índices. A [auditoria final de fontes primárias](AUDITORIA_REFERENCIAS.md) confirma 36/36 referências mediante 26 registros indexados e dez documentos oficiais Web consultados, com revisão cética independente. São métodos com coberturas diferentes, descritos explicitamente.

O programa não consulta URLs de itens Web sem DOI/arXiv. Portanto, sua parcela 26/36 não significa que dez fontes sejam inválidas ou não tenham sido abertas. As dez foram obtidas ao vivo e confrontadas com identidade e conteúdo em [web_recheck.json](web_recheck.json). A substituição do relatório Qwen3 genérico pelo cartão Qwen3.8 específico explica a mudança da parcela indexada, anteriormente 27/36.

## Contagens originais e limitações

```json
{
  "total": 36,
  "verified": 26,
  "errors": 0,
  "warnings_only": 6,
  "warnings_by_flag": {
    "MISSING_DOI": 3,
    "CANONICAL_INSTANCE": 2,
    "AUTHOR_LIST_DIFFERS": 1,
    "ENTRY_TYPE_MISMATCH": 1,
    "VENUE_MISMATCH": 1
  },
  "unresolved": 0,
  "retracted": 0,
  "canonical_instance": 6,
  "low_relevance": 0,
  "checks_skipped": 0
}
```

Limitações registradas pelo próprio programa:

```json
[
  "title fallback, citation counts & co-citation (Semantic Scholar)"
]
```

Apesar do contador literal “0 checks skipped”, o programa registra acima falhas HTTP 429 em consultas auxiliares ao Semantic Scholar. O contador contabiliza entradas sem resolução marcada CHECK_SKIPPED, não todas as consultas auxiliares sobre instâncias ou contagens de citações. A limitação foi mantida, sem transformar PARTIAL-PASS em PASS.

Os avisos de índices abaixo foram confrontados com a instância efetivamente citada. Não se acrescentaram DOI de outra instância apenas para silenciar um aviso. A consulta de avisos de retratação permaneceu habilitada; nenhum aviso positivo de retratação foi retornado nesta rodada. Ausência de aviso é uma verificação de melhor esforço, não uma garantia universal.

## Triagem de cada entrada

### `liu2023evalplus` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.52202/075280-0943).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Origem de EvalPlus/HumanEval+; as citações sobre MBPP+ e 563 tarefas são agora acompanhadas de Liu 2024. O software oficial de 2023 já recomendava este artigo para citar o projeto.

### `tian2025codehalu` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1609/aaai.v39i24.34717).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Estudo de alucinações de código com verificação por execução; o tipo BibTeX foi alinhado à exportação Crossref, sem mudar a obra.

### `dou2026wrongcode` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1007/s11432-025-4632-8).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Estudo de código incorreto e taxonomia de bugs; usado como exemplo de resultados derivados de execução, sem alegar prevalência universal.

### `lee2025hallucination` — programa: VERIFIED

Registro retornado: [arXiv](https://arxiv.org/abs/2504.20799).

- **INFO CANONICAL_INSTANCE**: this title exists as multiple artifacts; citation counts unavailable to rank them: journal [arXiv.org, 2025; 24 citations]: https://doi.org/10.48550/arXiv.2504.20799. Verify you cite the instance the field cites.

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Survey pertinente à taxonomia e avaliação de alucinações; integra uma citação coletiva, sem atribuição de um novo experimento primário a este survey.

### `liu2024evalperf` — programa: VERIFIED*

Registro retornado: [Semantic Scholar](https://doi.org/10.48550/arXiv.2408.06450).

- **INFO RESOLVED_VIA_SEARCH**: matched by title in Semantic Scholar: https://doi.org/10.48550/arXiv.2408.06450
- **WARN MISSING_DOI**: add doi = {10.48550/arXiv.2408.06450} so the entry is unambiguous
- **WARN VENUE_MISMATCH**: .bib venue 'First Conference on Language Modeling ({COLM})' vs Semantic Scholar 'arXiv.org' — may be an alias; see references/triage-guide.md
- **WARN ENTRY_TYPE_MISMATCH**: @inproceedings but venue class 'preprint' indicates @article/@misc/@unpublished; set the correct BibTeX type and pull author/journal/booktitle from the canonical record

**Conclusão da conferência da fonte primária:** O programa resolveu um registro do preprint, que chama o veículo de arXiv e recomenda seu DOI. A primeira linha do PDF arquivado identifica COLM 2024, coerente com a entrada publicada e a citação canônica dos autores no README do EvalPlus. Não se substitui uma conferência real por arXiv nem se apresenta o DOI de preprint como DOI editorial para satisfazer esse fallback. Os avisos são de instância/cobertura do índice, não de obra falsa ou veículo inventado.

### `kowalczuk2027codetrans` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1007/s10664-026-10968-3).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Tradução e reparo avaliados por critérios/testes de execução. Ano 2027 é o ano real do volume, com publicação online em novembro de 2026.

### `tong2024codejudge` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.18653/v1/2024.emnlp-main.1118).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Julgamento de código com análise e sumarização estruturadas. Nas citações agrupadas, Jin cobre sobre-rejeição e Zhan os efeitos da evidência.

### `jin2026reviewers` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1007/s10515-026-00638-5).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Sobrecorreção e rejeição de código correto em julgamento de conformidade; componente correspondente das citações agrupadas.

### `zhan2026judge` — programa: VERIFIED

Registro retornado: [DataCite](https://doi.org/10.4230/LIPIcs.ESEM.2026.21).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Efeitos da evidência fornecida ao juiz na correção de patches; não se extrapola sua população de patches Java para uma medição neste corpus Python.

### `andriushchenko2026efficient` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.18653/v1/2026.findings-acl.2143).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Detector especializado e localização de alucinações; não é apresentado como o mesmo classificador externo de quatro rótulos deste estudo.

### `hsieh2023distilling` — programa: VERIFIED*

Registro retornado: [Crossref](https://doi.org/10.18653/v1/2023.findings-acl.507).

- **WARN CANONICAL_INSTANCE**: this title also exists as a more-cited artifact the field may prefer — cited instance has ~335 citations, alternative(s): conference [Annual Meeting of the Association for Computational Linguistics, 2023; 1306 citations]: https://doi.org/10.48550/arXiv.2305.02301. Confirm you are citing the instance your readers cite (see references/triage-guide.md#canonical_instance).

**Conclusão da conferência da fonte primária:** A entrada cita a publicação oficial Findings of ACL 2023, DOI 10.18653/v1/2023.findings-acl.507. O outro DOI mostrado pelo índice identifica o preprint arXiv do mesmo trabalho. A contagem de citações no índice não torna incorreta a versão publicada nos anais, que foi mantida deliberadamente.

### `dolcetti2026feedback` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1007/s44163-026-01009-5).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Pipeline de geração, avaliação, análise estática e reparo iterativo; a fonte combina testes e análise estática, sem isolar o efeito de Pyright.

### `chen2024selfdebug` — programa: VERIFIED*

Registro retornado: [Semantic Scholar](https://doi.org/10.48550/arXiv.2304.05128).

- **INFO RESOLVED_VIA_SEARCH**: matched by title in Semantic Scholar: https://doi.org/10.48550/arXiv.2304.05128
- **WARN MISSING_DOI**: add doi = {10.48550/arXiv.2304.05128} so the entry is unambiguous

**Conclusão da conferência da fonte primária:** A publicação ICLR 2024 está nos anais oficiais arquivados. O DOI sugerido pelo programa é do preprint, não um DOI editorial obrigatório. A grafia Schärli foi corrigida para a forma do PDF; não permanece uma divergência real de autor. Não se inventa um DOI de conferência.

### `patcas2026codequality` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1007/s10664-026-10858-8).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Avaliação de questões de qualidade com protocolo de testes executáveis na versão editorial; sustenta o exemplo de estudo de qualidade baseado em execução.

### `huang2024effibench` — programa: VERIFIED*

Registro retornado: [Crossref](https://doi.org/10.52202/079017-0367).

- **WARN CANONICAL_INSTANCE**: this title also exists as a more-cited artifact the field may prefer — cited instance has ~17 citations, alternative(s): journal [Neural Information Processing Systems, 2024; 161 citations]: https://doi.org/10.48550/arXiv.2402.02037. Confirm you are citing the instance your readers cite (see references/triage-guide.md#canonical_instance).

**Conclusão da conferência da fonte primária:** A versão publicada e seu DOI são confirmados pelos anais oficiais NeurIPS 2024. O preprint alternativo do mesmo trabalho pode ter uma contagem maior no Semantic Scholar, o que não o torna outra publicação de periódico nem invalida o DOI editorial. A preferência pela instância publicada foi mantida explicitamente; nenhum aviso automático de popularidade é ocultado ou usado para trocar a obra.

### `rastogi2025devstral` — programa: VERIFIED

Registro retornado: [arXiv](https://arxiv.org/abs/2509.25193).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Relatório da família Devstral-Small; o lançamento Small 2 é documentado pela outra referência da mesma chamada.

### `mistralai2025devstral2` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Fonte específica de Devstral Small 2 24B, distinto de Devstral 2 123B.

### `zai2026glm47flash` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Ano corrigido para 2026, confirmado também pelo resumo oficial de treinamento GLM. 30B é a designação nominal da família.

### `gemmateam2025gemma3` — programa: VERIFIED

Registro retornado: [arXiv](https://arxiv.org/abs/2503.19786).

- **INFO CANONICAL_INSTANCE**: this title exists as multiple artifacts; citation counts unavailable to rank them: journal [arXiv.org, 2025; 2329 citations]: https://doi.org/10.48550/arXiv.2503.19786; journal [arXiv.org, 2025; 122 citations]: https://doi.org/10.48550/arXiv.2507.15493. Verify you cite the instance the field cites.

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Família Gemma 3 e variante 4B IT; preservada a designação nominal. A palavra Gemma3- está separada desse fragmento por um cabeçalho na extração; o PDF conserva a leitura.

### `gemmateam2026gemma4` — programa: VERIFIED

Registro retornado: [arXiv](https://arxiv.org/abs/2607.02770).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Família Gemma 4 31B e designações E2B/E4B; a legenda explicita que as últimas são nomes de checkpoints.

### `openai2025gptoss` — programa: VERIFIED*

Registro retornado: [arXiv](https://arxiv.org/abs/2508.10925).

- **WARN AUTHOR_LIST_DIFFERS**: .bib lists 126 authors, arXiv lists 127

**Conclusão da conferência da fonte primária:** A lista de 126 nomes foi transcrita da exportação BibTeX oficial do arXiv arquivada em revision_sources/author_lists/openai2025gptoss.bib. O feed Atom do arXiv lista 127 elementos author, mas um deles contém apenas dois-pontos (:) após OpenAI, sem nome de pessoa. Assim, o alerta de contagem inclui esse elemento espúrio; nenhum autor foi removido da exportação BibTeX. O feed original está preservado na pasta index_responses.

### `meta2026museglimmer` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Muse Glimmer 30B é nome nominal compatível com cerca de 29,6B. O item bibliográfico descreve o cartão, não outro relatório.

### `ornithteam2026ornith15` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Relatório oficial com a escala nominal 35B; o papel de teacher é uma configuração local, não propriedade inferida do relatório.

### `hui2024qwen25coder` — programa: VERIFIED

Registro retornado: [arXiv](https://arxiv.org/abs/2409.12186).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Relatório confirma as duas escalas usadas, 7B e 32B. Lista completa de autores obtida do arXiv.

### `qwenteam2026qwen38` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Cartão específico Qwen3.8-27B substitui a referência genérica ao Qwen3 original; não foi acrescentada uma 37ª entrada.

### `qwenteam2025qwen3coder30b` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Cartão específico Qwen3-Coder-30B-A3B-Instruct substitui o lançamento centrado em 480B. 30B é a escala nominal usada no estudo.

### `deepseekai2026deepseekv41flash` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. A legenda qualifica corretamente a contagem de backbone. Não se inventou uma soma com a memória condicional Engram.

### `xiaomimimo2026mimov26flash` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Título do documento corrigido para Flash-RL. O texto distingue o cartão público do alias de inferência mimo-v2.6-flash, confirmado pelos registros e API do provedor.

### `hu2022lora` — programa: VERIFIED*

Registro retornado: [Semantic Scholar](https://doi.org/10.48550/arXiv.2106.09685).

- **INFO RESOLVED_VIA_SEARCH**: matched by title in Semantic Scholar: https://doi.org/10.48550/arXiv.2106.09685
- **WARN MISSING_DOI**: add doi = {10.48550/arXiv.2106.09685} so the entry is unambiguous

**Conclusão da conferência da fonte primária:** A referência de ICLR 2022 é confirmada pelo OpenReview e pela página dos próprios autores na Microsoft Research. O registro recuperado pelo programa aponta para o preprint de 2021 e sugere o DOI desse preprint. A conferência foi mantida; ausência de DOI editorial não invalida a entrada nem exige trocar a instância citada.

### `dettmers2023qlora` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.52202/075280-0441).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. NF4 de 4 bits e adaptadores LoRA; DOI editorial NeurIPS acrescentado a partir do registro canônico.

### `akiba2019optuna` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1145/3292500.3330701).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Capacidade de busca com TPE e reprodução condicionada a sementes/objetivo determinístico; não é garantia automática do experimento.

### `chen2021humaneval` — programa: VERIFIED

Registro retornado: [arXiv](https://arxiv.org/abs/2107.03374).

- **INFO CANONICAL_INSTANCE**: this title exists as multiple artifacts; citation counts unavailable to rank them: journal [arXiv.org, 2021; 13054 citations]: https://doi.org/10.48550/arXiv.2107.03374. Verify you cite the instance the field cites.

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Origem do HumanEval; as extensões + são sustentadas pelas referências EvalPlus/EvalPerf na mesma chamada.

### `austin2021mbpp` — programa: VERIFIED

Registro retornado: [arXiv](https://arxiv.org/abs/2108.07732).

- **INFO CANONICAL_INSTANCE**: this title exists as multiple artifacts; citation counts unavailable to rank them: journal [arXiv.org, 2021; 5202 citations]: https://doi.org/10.48550/arXiv.2108.07732; journal [Algorithms, 2024; 26 citations]: https://doi.org/10.3390/a17070287; conference [International Conference on Computer Aided Verification, 2024; 25 citations]: https://doi.org/10.48550/arXiv.2403.03997. Verify you cite the instance the field cites.

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Origem do MBPP; não se atribui a este artigo o recorte de 399 MBPP+. As referências EvalPlus/EvalPerf cobrem a extensão.

### `pythoncompile` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Documentação da compilação; corrigida a frase sobre imports para compilabilidade. O documento é Web e não exige DOI.

### `microsoftpyright` — programa: UNVERIFIED

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Conclusão da conferência da fonte primária:** Documento oficial Web conferido ao vivo e confirmado independentemente. Identidade de analisador estático; não implica cobertura completa de erros de execução ou prova de correção funcional.

### `giagnorio2026quantization` — programa: VERIFIED

Registro retornado: [Crossref](https://doi.org/10.1145/3794763.3794810).

**Conclusão da conferência da fonte primária:** Registro real e identidade conferida. Estudo de quantização pós-treinamento para geração de código; usado apenas como precedente dessa configuração, sem validar sua execução local.

## Arquivos originais

- [JSON da rodada final](bibliography_final_online.json).
- [Log da rodada final](bibliography_final_online.log).
- [Respostas reais dos índices](index_responses/manifest.json).
- [Documentos adicionais e metadados canônicos](revision_sources/).
- [Checagem independente das 36 referências](revision_sources/FINAL_SKEPTICAL_RECHECK.md).
