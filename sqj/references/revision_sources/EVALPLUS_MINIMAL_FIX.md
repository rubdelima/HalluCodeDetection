# EvalPlus: revisão da atribuição e correção mínima

Verificado em 27/11/2026, sem alterar o manuscrito, `refs.bib` ou a auditoria original.

## Conclusão

O usuário está correto: **o software EvalPlus estende tanto HumanEval quanto MBPP**. O paper original de 2023 apresenta HumanEval+, mas a versão oficial do software v0.2.0 já anunciou MBPP+ em 24/11/2023. O README dessa versão recomenda citar o mesmo trabalho de 2023. Portanto, não se deve classificar a atribuição ao projeto como referência falsa. A questão inicial era a cobertura documental do paper isolado.

A solução mínima e mais forte usa **uma referência já existente**, `liu2024evalperf`, que apresenta explicitamente HumanEval+ e MBPP+ e suas contagens. Nenhuma referência nova é necessária; podem ser mantidas as 36 entradas atuais.

## Evidência no paper já citado

Fonte: Liu et al., *Evaluating Language Models for Efficient Code Generation*, COLM 2024. PDF de autores arquivado em [alternative.pdf](../sources/liu2024evalperf/alternative.pdf), SHA-256 `539fd3c5ec589c2e400cf9b258f3de51fdca5faf99082417bb046a1a80cfced9`.

Trecho literal da página PDF 6, [texto numerado, linha 351](../sources/liu2024evalperf/alternative.numbered.txt):

> We put HumanEval+ (164 tasks) and MBPP+ (399 tasks) together as the initial tasks to DPE,

A soma 164 + 399 = 563 é cálculo explícito a partir das contagens impressas. Além disso, as linhas 402–403 apresentam a avaliação de correção com essa mesma soma; as linhas 519–520 enunciam o total 563, e as linhas 580–584 atribuem a criação de HumanEval+ e MBPP+ à ampliação de testes pelo EvalPlus. A versão efetivamente usada nesta pesquisa continua sendo fato da própria pesquisa, verificável nos dados congelados, não uma inferência sobre o software mais recente.

## Evidência oficial do software

- [Release v0.2.0](evalplus_software/release-v0.2.0.html), também obtido como [registro JSON da API GitHub](evalplus_software/release-v0.2.0.json), declara 399 problemas MBPP+ e aumento de 35 vezes nos testes.
- Data do campo `published_at`: `2023-11-24T22:12:33Z`; tag `v0.2.0`.
- [README v0.2.0](evalplus_software/README-v0.2.0.md) apresenta as duas famílias e recomenda o artigo de 2023 como citação do software.
- [Site oficial](evalplus_software/official-site.html) apresenta HumanEval+ e MBPP+ como extensões de testes do projeto.
- [Proveniência dos downloads](evalplus_software/provenance.json): URLs, horário UTC, resposta HTTP e SHA-256 dos arquivos originais.

## Alterações mínimas propostas ao responsável pelo manuscrito

1. Introdução, frase das 563 tarefas: substituir `\citep{liu2023evalplus}` por `\citep{liu2023evalplus,liu2024evalperf}`.
2. Background, frase que diz que EvalPlus amplia HumanEval e MBPP: fazer a mesma adição de `liu2024evalperf`, preservando a frase.
3. Metodologia, primeira descrição de HumanEval+/MBPP+: acrescentar `liu2024evalperf` ao grupo existente `chen2021humaneval,austin2021mbpp,liu2023evalplus`.

Essas mudanças fortalecem a associação entre texto e evidência sem substituir trabalho real, adicionar entrada bibliográfica ou alterar as contagens do estudo.

## Demais observações de escopo: o que exige mudança

**CodeJudge/Jin/Zhan:** a citação agrupada sustenta conjuntamente raciocínio estruturado, sobre-rejeição e sensibilidade à apresentação de evidências. Não há necessidade de alterar a frase apenas porque cada referência sustenta uma parte. Manter notas de escopo por fonte na auditoria evita confundir apoio parcial de uma fonte com falta de apoio do grupo.

**Dolcetti:** a versão editorial completa confirma geração, avaliação por modelos, análise estática e reparo iterativo (§5.1/§5.2, até seis iterações). O uso da referência é sustentado. Se desejada precisão terminológica, remover apenas o adjetivo `agentic` da expressão `agentic workflows`; não é necessário reescrever o conteúdo do workflow ou tratar a fonte como inválida. O protocolo combina testes e Infer, o que deve permanecer distinguido dos experimentos Python/Pyright do manuscrito.

**Execução como referência da área:** a frase é uma síntese contextual plausível dos trabalhos agrupados, não uma estatística de adoção. Para reduzir sua abrangência com alteração pequena, pode-se substituir `execution-derived outcomes have become the reference for studying hallucinated or incorrect code` por `execution-derived outcomes are used to study hallucinated or incorrect code`. Isso é ajuste de precisão, não correção de referência inventada.

## BibTeX canônico já compatível com a entrada existente

O README atual do projeto fornece a seguinte entrada dos autores, com chave local adaptável para `liu2024evalperf` (não é necessário adicionar nova entrada):

```bibtex
@inproceedings{evalperf,
  title = {Evaluating Language Models for Efficient Code Generation},
  author = {Liu, Jiawei and Xie, Songrun and Wang, Junhao and Wei, Yuxiang and Ding, Yifeng and Zhang, Lingming},
  booktitle = {First Conference on Language Modeling},
  year = {2024},
  url = {https://openreview.net/forum?id=IBCBMeAhmC},
}
```

Fonte original preservada em [README-current.md](evalplus_software/README-current.md). O uso de `(COLM)` na entrada atual é apenas explicitação do acrônimo, não divergência de obra.
