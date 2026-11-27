# Correções propostas para as referências de modelos

Estas propostas atendem à orientação posterior do autor: nomes nominais como 20B/30B são aproximações legítimas, não erros bibliográficos. Não modificar os números nominais da tabela. Arquivos do manuscrito e `refs.bib` não foram editados por este agente.

## Alterações bibliográficas exatas

### 1. Qwen3-Coder: substituir a página do lançamento 480B pelo cartão 30B-A3B

Manter a chave existente evita alterações desnecessárias nas citações; mudar o conteúdo da entrada para:

```bibtex
@misc{qwenteam2025qwen3coder,
  title        = {{Qwen3-Coder-30B-A3B-Instruct}},
  author       = {{Qwen Team}},
  year         = {2025},
  howpublished = {Hugging Face model card},
  url          = {\url{https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct}},
  note         = {Accessed 27 November 2026}
}
```

Evidência primária: [cartão fixado na revisão](qwen30_pinned_card.md), título na linha 8 e propriedades na seção Model Overview; [API oficial](qwen30_metadata.json) identifica a organização Qwen e criação em 31/07/2025. SHA da revisão: `b2cff646eb4bb1d68355c01b18ae02e7cf42d120`. URL imutável já obtida com HTTP 200: `https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/raw/b2cff646eb4bb1d68355c01b18ae02e7cf42d120/README.md`. A fonte distingue 30,5B totais de 3,3B ativos; isso é compatível com o nome nominal 30B. O mês julho da entrada original continua verdadeiro, mas é dispensável para citar o cartão e não a página de 22/07.

### 2. Qwen3.8: citar o cartão específico, não o relatório genérico Qwen3

Adicionar esta entrada e substituir a citação `yang2025qwen3` do bloco de identidades por ela:

```bibtex
@misc{qwenteam2026qwen38,
  title        = {{Qwen3.8-27B}},
  author       = {{Qwen Team}},
  year         = {2026},
  howpublished = {Hugging Face model card},
  url          = {\url{https://huggingface.co/Qwen/Qwen3.8-27B}},
  note         = {Accessed 27 November 2026}
}
```

Evidência primária: [cartão fixado](qwen38_pinned_card.md), título linha 7, identidade pós-treinada e Model Overview; [API](qwen38_metadata.json), organização Qwen, criação em 05/08/2026, revisão `37561816e66b5b9153b1b64c10968c18c1e6f4a0`. URL imutável obtida: `https://huggingface.co/Qwen/Qwen3.8-27B/raw/37561816e66b5b9153b1b64c10968c18c1e6f4a0/README.md`. O cartão apresenta 27B sob Language Model; manter nome nominal 27B sem afirmar uma soma exata de componentes multimodais.

O BibTeX sugerido pelo cartão refere-se a outro documento, intitulado Qwen3.8-Max: A New Bar for Coding and Cowork. Para evitar misturar instâncias, a entrada acima descreve o cartão efetivamente lido. Se `yang2025qwen3` ficar sem nenhuma ocorrência após a substituição, removê-la da bibliografia é uma substituição da fonte genérica pela específica, não uma alegação de que o relatório Qwen3 fosse inexistente.

### 3. GLM-4.7-Flash: corrigir o ano de 2025 para 2026

Na entrada `zai2025glm47flash`, alterar somente `year = {2026}` e acrescentar `note = {Accessed 27 November 2026}` se adotada data de acesso nas fontes web. A chave interna pode permanecer sem significado cronológico normativo. Título, autoria Z.ai e URL atuais são pertinentes.

Prova primária mais forte que a data de criação do repositório: [The Public Summary of Training Content for the GLM-4 Family](glm_release_summary.pdf), versão 1.0, atualizado em 20/10/2026, p. 1, §1.2, inclui a divulgação pública de GLM-4.7-Flash em janeiro de 2026. [Extração](glm_release_summary.pdf.txt) e [proveniência](glm_release_summary.pdf.fetch.json). O [registro HF previamente arquivado](../sources/zai2025glm47flash/metadata.json) inicia em 19/01/2026. O item de 2025 dentro da seção Citation do cartão é sobre GLM-4.5; não mudar o título do cartão para essa obra diferente.

### 4. MiMo: citar exatamente o cartão Flash-RL e preservar a identidade do endpoint

Na entrada `xiaomimimo2026mimov26flash`, alterar o título para `{{MiMo-V2.6-Flash-RL}}`; autoria Xiaomi MiMo Team, ano 2026 e URL atual já correspondem à seção Citation do documento. Acrescentar data de acesso se adotada para as demais fontes web.

O nome do modelo avaliado pode permanecer **MiMo V2.6 Flash**, porque os resultados e o provedor usam o alias `mimo-v2.6-flash`. O título do documento citado precisa nomear o cartão real `-RL`; isso não autoriza renomear retrospectivamente as chamadas API para `-RL`.

Proveniência observada sem executar inferência:

- `config.yaml:114–115` seleciona o alias `mimo-v2.6-flash`.
- `src/models/opencode_go_handler.py:19` define o endpoint OpenCode Go e o método `_generate_with_request_policy` envia `model=self.model`; a resposta é reduzida a conteúdo/raciocínio, sem persistir um hash de pesos ou revisão do provedor.
- `data/results/evalplus/evaluation_results.jsonl` contém **3.729** linhas com `model_id=mimo-v2.6-flash`.
- [API pública oficial OpenCode](opencode_models.json) retorna esse ID com nome MiMo-V2.6-Flash, `canonical_id=xiaomi/mimo-v2.6-flash`, `release_date=2026-09-22`, organização do serviço OpenCode e pesos abertos. Essa resposta não especifica um hash de checkpoint nem o sufixo RL.
- [Cartão oficial previamente arquivado](../sources/xiaomimimo2026mimov26flash/card.md) confirma o título Flash-RL e a arquitetura 309B totais / 15B ativos. Isso sustenta o contexto da família pública, sem provar identidade bit a bit com o endpoint.

Não há fundamento para inventar um DOI, um hash do serviço ou uma equivalência exata com RL. Uma frase curta de proveniência é suficiente se o artigo precisar distinguir as duas instâncias.

## Mudanças mínimas no texto

Legenda sugerida, preservando os valores nominais:

> Models and roles. Sizes are nominal or approximate parameter counts reported by the model sources; E2B and E4B are checkpoint designations. DeepSeek's 552B denotes backbone parameters.

No bloco de fontes, substituir o segmento `Qwen 3 \citep{yang2025qwen3}` por `Qwen 3.8 \citep{qwenteam2026qwen38}` e retirar a frase de que nenhum cartão específico é afirmado. O restante do bloco pode permanecer, pois a URL de Qwen3-Coder agora identifica a variante correta.

Possível frase mínima de proveniência junto da descrição dos modelos hospedados:

> Hosted models were accessed through provider aliases, including \texttt{mimo-v2.6-flash}; the MiMo reference describes the public Flash-RL model card.

Essa frase documenta o que é comprovado. O artigo não deve afirmar que o endpoint executou um hash específico de Flash-RL sem um registro correspondente. A documentação/API atuais provam a existência e nomenclatura do serviço, não sua revisão histórica.

## Conferência independente das 13 fontes originais

| Entrada original | Fonte primária obtida | Identidade/metadados | Ação |
|---|---|---|---|
| rastogi2025devstral | arXiv 2509.25193, PDF, fonte LaTeX e registro | Título, primeiros autores e 2025 conferem. Trata do Devstral-Small original. | Manter; Small 2 está sustentado pela entrada de lançamento também citada. |
| mistralai2025devstral2 | Página oficial Mistral de 09/12/2025 e cartão Small 2 24B | Identidade, autoria institucional, data e tamanho nominal conferem. | Manter. |
| zai2025glm47flash | Cartão oficial Z.ai, API HF e resumo oficial de treinamento | Identidade/URL corretas; ano específico é 2026. | Corrigir ano. |
| gemmateam2025gemma3 | arXiv 2503.19786, PDF, fonte LaTeX e registro | Título, primeiros autores e 2025 conferem. | Manter. |
| gemmateam2026gemma4 | arXiv 2607.02770, PDF v2, fonte LaTeX e registro | Título, primeiros autores e 2026 conferem. | Manter; E2B/E4B são designações, não totais literais. |
| openai2025gptoss | arXiv 2508.10925, PDF, fonte LaTeX e cartão oficial | Título, primeiros autores e 2025 conferem; 20B é nome nominal válido. | Manter nome/número nominal; ajustar apenas a legenda. |
| meta2026museglimmer | Cartão Meta, API HF | Autoria Meta Superintelligence Lab, agosto/2026 e nome conferem. | Manter nome nominal 30B; não confundir o cartão com o relatório separado sugerido em Citation. |
| ornithteam2026ornith15 | Página oficial Ornith de agosto/2026 | Título e ano conferem; família inclui 35B MoE. | Manter. |
| hui2024qwen25coder | arXiv 2409.12186 v3, PDF, fonte LaTeX e registro | Título, primeiros autores e 2024 conferem; contém variantes 7B/32B. | Manter. |
| yang2025qwen3 | arXiv 2505.09388, PDF, fonte LaTeX e registro | Obra real e metadados corretos, mas é o Qwen3 original. | Substituir na identidade Qwen3.8 pelo cartão específico acima. |
| qwenteam2025qwen3coder | Lançamento oficial e cartão específico 30B-A3B | Lançamento real com destaque para 480B; cartão específico real e de 2025. | Trocar a instância citada pelo cartão 30B-A3B. |
| deepseekai2026deepseekv41flash | Cartão oficial DeepSeek e API HF | Título/autoria/2026 correspondem à seção Citation. | Manter; qualificar 552B como backbone. |
| xiaomimimo2026mimov26flash | Cartão oficial Xiaomi e API HF | Fonte real, ano/autoria corretos; título inclui RL. | Corrigir título; manter alias do experimento e sua proveniência. |

Os DOI arXiv já existentes pertencem aos relatórios correspondentes; não foram inventados DOI para cartões ou páginas. Todos os 13 documentos originais foram de fato abertos e preservados, como registrado em `../sources/<chave>/manifest.json`. Um verificador que depende de índices de artigos pode não indexar cartões de modelo; isso é limitação de cobertura, não motivo para criar um identificador inexistente.
