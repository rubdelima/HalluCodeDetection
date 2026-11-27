# Validação bibliográfica automatizada online

```text
VERDICT-LINE: PARTIAL-PASS: 27/36 verified, 0 errors, 5 warnings (0 checks skipped) — 3 MISSING_DOI, 2 ENTRY_TYPE_MISMATCH, 1 AUTHOR_LIST_DIFFERS, 1 CANONICAL_INSTANCE, 1 VENUE_MISMATCH
```

O contato solicitado foi fornecido pelo autor e usado nas consultas. Não se incluiu a credencial de nenhum serviço. Este relatório preserva o veredicto do programa, inclusive alertas e consultas não concluídas. A conferência de existência e suporte das fontes primárias é um resultado separado, em `AUDITORIA_REFERENCIAS.md`.

## Resultado original

Modo: `online`; consulta registrada pelo programa: `2026-11-27T13:56:23Z`.

Contagens originais:

```json
{
  "total": 36,
  "verified": 27,
  "errors": 0,
  "warnings_only": 5,
  "warnings_by_flag": {
    "MISSING_DOI": 3,
    "ENTRY_TYPE_MISMATCH": 2,
    "AUTHOR_LIST_DIFFERS": 1,
    "CANONICAL_INSTANCE": 1,
    "VENUE_MISMATCH": 1
  },
  "unresolved": 0,
  "retracted": 0,
  "canonical_instance": 1,
  "low_relevance": 0,
  "checks_skipped": 0
}
```

Os tipos Web sem DOI/arXiv não são resolvidos automaticamente por esse programa. Isso inclui cartões de modelos, páginas de lançamento e documentação; suas URLs e seu conteúdo foram conferidos separadamente nas fontes oficiais arquivadas.

## Índices e verificações que não puderam ser concluídos

```json
[
  "title fallback, citation counts & co-citation (Semantic Scholar)"
]
```

O texto literal informa `0 checks skipped`, mas o próprio programa lista acima a indisponibilidade parcial do Semantic Scholar. Esse contador registra entradas sem resolução marcada CHECK_SKIPPED; ele não conta todas as consultas auxiliares de comparação de instâncias e contagens de citações. Portanto, zero nesse campo não significa cobertura completa. As consultas bem-sucedidas do mesmo índice permanecem válidas; as falhas HTTP 429 também estão preservadas no log.

Os “5 warnings” da linha literal são cinco entradas com WARN. A soma dos alertas por tipo é oito, porque uma mesma referência pode ter vários alertas. Nenhum desses contadores foi reescrito.

## Triagem por referência

Alertas são transcritos como produzidos pelo programa. A avaliação humana aparece separadamente: uma falha de acesso ou de cobertura do índice não demonstra que uma referência seja falsa.

### `liu2023evalplus` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.52202/075280-0943); DOI retornado: `10.52202/075280-0943`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `tian2025codehalu` — VERIFIED*

Resolução automática: [Crossref](https://doi.org/10.1609/aaai.v39i24.34717); DOI retornado: `10.1609/aaai.v39i24.34717`.

- **WARN ENTRY_TYPE_MISMATCH**: @inproceedings but Crossref type 'journal-article' indicates @article; set the correct BibTeX type and pull author/journal/booktitle from the canonical record

**Triagem contra as fontes primárias arquivadas:** O DOI e o registro correspondem ao CodeHalu correto. O Crossref classifica os Proceedings of the AAAI Conference on Artificial Intelligence como journal-article, enquanto o BibTeX local usa inproceedings. Trata-se de representação do veículo em BibTeX, não de outro trabalho. Revisar o tipo conforme a exportação do editor e o estilo bibliográfico escolhido; nenhuma mudança automática foi aplicada. O acesso direto ao site AAAI voltou a devolver bloqueio de robô. Autores, ano, volume, número e páginas já foram confrontados com o registro editorial/Crossref arquivado em sources/tian2025codehalu/.

### `dou2026wrongcode` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.1007/s11432-025-4632-8); DOI retornado: `10.1007/s11432-025-4632-8`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `lee2025hallucination` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2504.20799); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `liu2024evalperf` — VERIFIED*

Resolução automática: [Semantic Scholar](https://doi.org/10.48550/arXiv.2408.06450); DOI retornado: `10.48550/arXiv.2408.06450`.

- **INFO RESOLVED_VIA_SEARCH**: matched by title in Semantic Scholar: https://doi.org/10.48550/arXiv.2408.06450
- **WARN MISSING_DOI**: add doi = {10.48550/arXiv.2408.06450} so the entry is unambiguous
- **WARN VENUE_MISMATCH**: .bib venue 'First Conference on Language Modeling ({COLM})' vs Semantic Scholar 'arXiv.org' — may be an alias; see references/triage-guide.md
- **WARN ENTRY_TYPE_MISMATCH**: @inproceedings but venue class 'preprint' indicates @article/@misc/@unpublished; set the correct BibTeX type and pull author/journal/booktitle from the canonical record

**Triagem contra as fontes primárias arquivadas:** O programa encontrou o preprint por busca de título, e não a instância COLM. Por isso recomendou DOI arXiv e classificou venue/tipo como preprint. A primeira linha do PDF original arquivado em sources/liu2024evalperf/alternative.txt identifica explicitamente a publicação no COLM 2024, coerente com a entrada atual e o link OpenReview. Não alterar para misc/article nem trocar COLM por arXiv com base nesse fallback. O DOI arXiv pode ser identificado como versão adicional, sem fingir que é DOI editorial do COLM. Os três alertas não demonstram que a referência seja falsa.

### `kowalczuk2027codetrans` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.1007/s10664-026-10968-3); DOI retornado: `10.1007/s10664-026-10968-3`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `tong2024codejudge` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.18653/v1/2024.emnlp-main.1118); DOI retornado: `10.18653/v1/2024.emnlp-main.1118`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `jin2026reviewers` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.1007/s10515-026-00638-5); DOI retornado: `10.1007/s10515-026-00638-5`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `zhan2026judge` — VERIFIED

Resolução automática: [DataCite](https://doi.org/10.4230/LIPIcs.ESEM.2026.21); DOI retornado: `10.4230/LIPIcs.ESEM.2026.21`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `andriushchenko2026efficient` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.18653/v1/2026.findings-acl.2143); DOI retornado: `10.18653/v1/2026.findings-acl.2143`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `hsieh2023distilling` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.18653/v1/2023.findings-acl.507); DOI retornado: `10.18653/v1/2023.findings-acl.507`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `dolcetti2026feedback` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.1007/s44163-026-01009-5); DOI retornado: `10.1007/s44163-026-01009-5`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `chen2024selfdebug` — VERIFIED*

Resolução automática: [Semantic Scholar](https://doi.org/10.48550/arXiv.2304.05128); DOI retornado: `10.48550/arXiv.2304.05128`.

- **INFO RESOLVED_VIA_SEARCH**: matched by title in Semantic Scholar: https://doi.org/10.48550/arXiv.2304.05128
- **WARN MISSING_DOI**: add doi = {10.48550/arXiv.2304.05128} so the entry is unambiguous
- **WARN AUTHOR_LIST_DIFFERS**: not in source record: schaerli

**Triagem contra as fontes primárias arquivadas:** O título retornou o preprint do mesmo trabalho. O PDF oficial em sources/chen2024selfdebug/paper.pdf declara ICLR 2024 na primeira linha; ano e veículo locais são corretos para a publicação citada. O DOI sugerido é o do preprint, não um DOI editorial obrigatório. O nome do terceiro autor aparece como Schärli no PDF e Schaerli no BibTeX: é transliteração do mesmo nome, não um autor inexistente. Para preservar a grafia, pode-se usar Sch{\"a}rli no BibTeX. Nenhuma substituição foi aplicada.

### `patcas2026codequality` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.1007/s10664-026-10858-8); DOI retornado: `10.1007/s10664-026-10858-8`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `huang2024effibench` — VERIFIED*

Resolução automática: [Crossref](https://doi.org/10.52202/079017-0367); DOI retornado: `10.52202/079017-0367`.

- **WARN CANONICAL_INSTANCE**: this title also exists as a more-cited artifact the field may prefer — cited instance has ~17 citations, alternative(s): journal [Neural Information Processing Systems, 2024; 161 citations]: https://doi.org/10.48550/arXiv.2402.02037. Confirm you are citing the instance your readers cite (see references/triage-guide.md#canonical_instance).

**Triagem contra as fontes primárias arquivadas:** O registro alternativo do Semantic Scholar é o preprint arXiv do mesmo trabalho e não comprova uma publicação diferente em periódico. A página oficial dos anais NeurIPS 2024, novamente consultada, confirma título, cinco autores, volume 37 e o DOI 10.52202/079017-0367 já usado. Os números de citações são os retornados pelo índice, mas não demonstram que se deva trocar a versão publicada pelo preprint. Manter a referência editorial é a recomendação desta auditoria; a escolha final de instância permanece explícita, sem alteração automática.

### `rastogi2025devstral` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2509.25193); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `mistralai2025devstral2` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** O programa não tenta validar misc sem DOI/arXiv. A página oficial e o cartão específico foram obtidos e conferidos: Devstral Small 2 24B é distinto de Devstral 2 123B. Evidências em sources/mistralai2025devstral2/ e na ficha M02. Ausência de resolução automática não significa referência inexistente.

### `zai2025glm47flash` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** O programa não verifica a data deste cartão Web. A fonte oficial é real e foi arquivada, mas o ano 2025 continua não demonstrado: o repositório específico foi criado em 19/01/2026 e a citação interna de 2025 refere-se a GLM-4.5. Essa ressalva manual permanece na ficha M03 e não é anulada pelo resultado sem ERROR do programa.

### `gemmateam2025gemma3` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2503.19786); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `gemmateam2026gemma4` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2607.02770); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `openai2025gptoss` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2508.10925); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `meta2026museglimmer` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** Cartão oficial real, preservado em sources/meta2026museglimmer/. O programa não avalia esse tipo Web. Permanecem as ressalvas manuais sobre tamanho nominal 30B versus aproximadamente 29,6B e sobre distinguir cartão de relatório; ver M07.

### `ornithteam2026ornith15` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** Relatório oficial real de 2026, arquivado em sources/ornithteam2026ornith15/, com a escala 35B explicitamente indicada. A entrada não tem identificador indexado que o programa processe. Ver M08 para o limite entre propriedades públicas e o papel experimental de teacher.

### `hui2024qwen25coder` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2409.12186); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `yang2025qwen3` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2505.09388); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `qwenteam2025qwen3coder` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** O lançamento oficial é real, mas enfatiza o checkpoint 480B-A35B. O cartão específico 30B-A3B foi arquivado como evidência complementar e informa 30,5B totais. Essa ressalva de checkpoint permanece válida e não é examinada pelo programa; ver M11.

### `deepseekai2026deepseekv41flash` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** Cartão oficial real, com fontes e API preservadas. O programa não faz resolução de misc sem DOI/arXiv. A ficha M12 mantém a qualificação de 552B como backbone e distingue a memória condicional Engram; a equivalência com o endpoint executado depende da proveniência experimental.

### `xiaomimimo2026mimov26flash` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** Cartão oficial real do checkpoint MiMo-V2.6-Flash-RL. O programa não verifica a diferença entre o sufixo RL do cartão e o nome usado no título local/endpoint. A ficha M13 preserva essa ressalva e a evidência de 309B totais/15B ativos.

### `hu2022lora` — VERIFIED*

Resolução automática: [Semantic Scholar](https://doi.org/10.48550/arXiv.2106.09685); DOI retornado: `10.48550/arXiv.2106.09685`.

- **INFO RESOLVED_VIA_SEARCH**: matched by title in Semantic Scholar: https://doi.org/10.48550/arXiv.2106.09685
- **WARN MISSING_DOI**: add doi = {10.48550/arXiv.2106.09685} so the entry is unambiguous

**Triagem contra as fontes primárias arquivadas:** A busca resolveu o preprint arXiv de 2021 e sugeriu seu DOI. A publicação ICLR 2022 e os oito autores são confirmados pela página dos próprios autores na Microsoft Research, arquivada em sources/hu2022lora/publication.html. A entrada atual identifica a conferência correta e o OpenReview correspondente. Acrescentar DOI arXiv é opcional como identificação do preprint; não implica erro nem obrigação de mudar o ano da conferência.

### `dettmers2023qlora` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.52202/075280-0441); DOI retornado: `10.52202/075280-0441`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `akiba2019optuna` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.1145/3292500.3330701); DOI retornado: `10.1145/3292500.3330701`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `chen2021humaneval` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2107.03374); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `austin2021mbpp` — VERIFIED

Resolução automática: [arXiv](https://arxiv.org/abs/2108.07732); DOI retornado: `None`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

### `pythoncompile` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** Documentação oficial Python 3.13 acessível e arquivada; não é artigo indexado e não exige DOI. O programa não avalia o conteúdo da afirmação sobre imports. A rejeição dessa subafirmação e a contraprova local permanecem válidas na auditoria de suporte.

### `microsoftpyright` — UNVERIFIED

Resolução automática: nenhum registro retornado nesta rodada.

- **INFO UNVERIFIABLE_TYPE**: @misc without DOI/arXiv ID (website/software?) — check the URL by hand

**Triagem contra as fontes primárias arquivadas:** Repositório oficial Microsoft real; README, documentação, metadados e commit foram arquivados. A entrada é software Web sem DOI/arXiv e exige verificação manual, já realizada. A versão de documentação consultada não substitui o registro da versão efetivamente usada no experimento.

### `giagnorio2026quantization` — VERIFIED

Resolução automática: [Crossref](https://doi.org/10.1145/3794763.3794810); DOI retornado: `10.1145/3794763.3794810`.


Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.

## Arquivos de reprodução

- [JSON original do programa](bibliography_online.json).
- [Log original da execução](bibliography_online.log).
- [Respostas reais dos índices e comprovantes de origem](../../index_responses/manifest.json).
- [Relatório de afirmações e documentos primários](AUDITORIA_REFERENCIAS.md).

A verificação de avisos de retratação permaneceu habilitada no programa. Ausência de aviso não é prova de inexistência de retratação, sobretudo quando um índice esteve indisponível. Nenhum resultado parcial foi declarado como aprovação completa.
