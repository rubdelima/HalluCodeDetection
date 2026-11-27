# Auditoria das referências de modelos

Consulta às fontes oficiais em 27/11/2026. Escopo: as 13 entradas de modelos de `sqj/refs.bib`, suas ocorrências no texto ativo e a Tabela 1. Nenhuma alteração foi aplicada ao manuscrito ou ao BibTeX.

**Resultado de existência:** as 13 referências remetem a fontes reais e pertinentes à família nomeada. Todas as URLs foram obtidas por HTTP 200 e os arquivos foram preservados. Isso não demonstra que o checkpoint servido por um provedor seja idêntico ao checkpoint público, nem valida automaticamente a coluna de tamanhos.

**Resultado conjunto (existência, metadados e uso no artigo):** 6 CONFIRMED, 7 PARTIAL, 0 REJECTED, 0 BLOCKED. PARTIAL identifica uma limitação concreta descrita abaixo; não significa referência inventada. As datas de criação dos repositórios são evidência sobre aquele repositório, não uma prova universal da primeira divulgação do modelo.

Os caminhos abaixo são relativos a esta pasta. Cada subpasta tem `manifest.json` com URL solicitada/final, data UTC, HTTP, bytes e SHA-256 dos arquivos recebidos. PDFs e HTML/Markdown são os documentos-fonte efetivamente recebidos, não reconstituições. `paper.txt` é a extração por `pdftotext -layout`; `.numbered` acrescenta números de linha para inspeção. Não se baixaram pesos de modelos.

Também foram obtidos os **fontes editáveis originais do arXiv**, preservados sem extração. São seis relatórios: [Devstral](../../sources/rastogi2025devstral/source.tar), [Gemma 3](../../sources/gemmateam2025gemma3/source.tar), [Gemma 4](../../sources/gemmateam2026gemma4/source.tar), [GPT-OSS](../../sources/openai2025gptoss/source.tar), [Qwen2.5-Coder](../../sources/hui2024qwen25coder/source.tar) e [Qwen3](../../sources/yang2025qwen3/source.tar). O `source-download.json` de cada pasta registra a URL, horário, SHA-256 e lista de membros `.tex`; todos foram reconhecidos como arquivos TAR válidos contendo LaTeX, e não PDFs ou páginas de bloqueio. O script `fetch_model_editable_sources.py` reproduz essas seis obtenções. Cartões e páginas de lançamento têm seus originais Markdown/HTML preservados, em vez de um projeto LaTeX inexistente.

## Achados que requerem atenção

1. A legenda da tabela promete **contagens totais**, mas usa designações nominais. GPT-OSS 20B tem 20,91B totais; Muse Glimmer 30B informa aproximadamente 29,6B; o cartão específico de Qwen3-Coder-30B informa 30,5B totais. A designação nominal pode ser mantida no nome, mas a coluna/legenda precisa explicar o arredondamento.
2. A fonte de DeepSeek qualifica 552B como **backbone**, e discrimina ainda memória condicional Engram de 196B. Não apresentar 552B como contagem de todos os componentes sem definir a convenção. Não somei esses campos como um novo total oficial.
3. `zai2025glm47flash` traz ano 2025, enquanto o registro do repositório específico começa em 19/01/2026. A referência de 2025 dentro do cartão é o relatório **GLM-4.5**, não uma data de publicação comprovada de GLM-4.7-Flash. Verificar e corrigir a data do item citado; o link em si está correto.
4. O lançamento de Qwen3-Coder citado no artigo apresenta principalmente o checkpoint **480B-A35B**. O cartão oficial específico de **30B-A3B** foi obtido como evidência complementar e deveria acompanhar a identidade usada na tabela.
5. O cartão de MiMo citado é explicitamente **MiMo-V2.6-Flash-RL**, mas a entrada e o artigo omitem `-RL`. Sua equivalência com o serviço usado precisa vir do registro do provedor, não de semelhança dos nomes.
6. O relatório Qwen3 é real, mas não valida o checkpoint **Qwen 3.8 27B**. A revisão cética encontrou um cartão oficial específico real e acessível, arquivado como suplemento abaixo. O texto diz apenas que não afirma um cartão específico; pode agora citá-lo. A correspondência entre o alias executado e esses pesos ainda exige proveniência local/provedor.

## M01 — rastogi2025devstral — CONFIRMED, com limite de versão

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:65–66`: `GPT-OSS \citep{openai2025gptoss}, Devstral \citep{rastogi2025devstral,mistralai2025devstral2}, GLM 4.7 Flash`. A linha 33 da tabela registra `Devstral Small 2 & 24B & Generation, detection`.

**Fonte real:** [arXiv:2509.25193](https://arxiv.org/abs/2509.25193). Título, ano e os primeiros autores listados no BibTeX correspondem ao registro. O relatório refere-se a Devstral-Small, não sozinho à segunda geração; o artigo cita também o lançamento específico M02, que resolve essa diferença.

**Evidência literal:** “Devstral-Small is a small 24B model”. Localização: [PDF](../../sources/rastogi2025devstral/paper.pdf), resumo na página 1; [texto extraído](../../sources/rastogi2025devstral/paper.txt), linhas 18–21. [Registro bibliográfico](../../sources/rastogi2025devstral/arxiv.html.txt) e [proveniência](../../sources/rastogi2025devstral/manifest.json).

**Decisão:** sustenta a família e sua escala; para identificar Small 2, preservar M02 ou usar o cartão do checkpoint. Sem evidência de fabricação.

## M02 — mistralai2025devstral2 — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:65–66`: `Devstral \citep{rastogi2025devstral,mistralai2025devstral2}`; tabela, linha 33: `Devstral Small 2 & 24B & Generation, detection`.

**Fonte real:** [lançamento Mistral](https://mistral.ai/news/devstral-2-vibe-cli/), datado de 09/12/2025; autoria institucional e ano correspondem. O título do site acrescenta pontuação, sem alteração de identidade.

**Evidência literal:** “Devstral Small 2: 24B parameter model”. Está na seção Highlights da [página arquivada em texto](../../sources/mistralai2025devstral2/release.html.txt); o [cartão do checkpoint](../../sources/mistralai2025devstral2/checkpoint.md), linha 14, identifica Small 2 24B Instruct 2512. [HTML original](../../sources/mistralai2025devstral2/release.html) e [proveniência](../../sources/mistralai2025devstral2/manifest.json).

**Decisão:** a página distingue Small 2 24B de Devstral 2 123B e sustenta o tamanho nominal usado.

## M03 — zai2025glm47flash — PARTIAL: data não demonstrada

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:66–67`: `GLM 4.7 Flash \citep{zai2025glm47flash}`; tabela, linha 34: `GLM 4.7 Flash & 30B & Generation, detection`.

**Fonte real:** [cartão oficial](https://huggingface.co/zai-org/GLM-4.7-Flash). Identidade e organização correspondem.

**Evidência literal:** “GLM-4.7-Flash is a 30B-A3B MoE model.” [Cartão original](../../sources/zai2025glm47flash/card.md), linha 27; [HTML](../../sources/zai2025glm47flash/card.html); [metadados da API](../../sources/zai2025glm47flash/metadata.json); [proveniência](../../sources/zai2025glm47flash/manifest.json).

**Limite:** o campo `createdAt` da API é `2026-01-19T06:28:10.000Z`. O ano 2025 do BibTeX não está sustentado pelo cartão específico; sua seção Citation aponta para o relatório GLM-4.5 de 2025. O valor 30B é nominal: a API conta 31.221.488.576 parâmetros de safetensors, possivelmente sob convenção diferente. Não substituir cegamente uma contagem pela outra.

**Ação sugerida:** citar o cartão como recurso de 2026 com data de acesso, após confirmar a divulgação inicial; manter a distinção total/ativo e explicitar que 30B é a classe nominal.

## M04 — gemmateam2025gemma3 — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:63–64`: `Model identities follow the official reports or model cards for Gemma 3 and Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}`. Tabela: linhas 30 e 44, Gemma 3 4B e Gemma 3 4B IT.

**Fonte real:** [arXiv:2503.19786](https://arxiv.org/abs/2503.19786), Gemma 3 Technical Report, 2025. Os primeiros autores do BibTeX correspondem ao registro. O PDF é v1, submetido em 25/03/2025; a data interna do relatório é 12/03/2025.

**Evidência literal:** “Gemma3-4B-IT competitive with Gemma2-27B-IT”. [PDF](../../sources/gemmateam2025gemma3/paper.pdf), página 1; [texto](../../sources/gemmateam2025gemma3/paper.txt), linha 23. A Tabela 1, página 2, apresenta os componentes do 4B (texto extraído, linha 72). [Registro](../../sources/gemmateam2025gemma3/arxiv.html.txt) e [proveniência](../../sources/gemmateam2025gemma3/manifest.json).

**Decisão:** sustenta a família, a versão instruction-tuned e o nome nominal 4B. Não prova que dois rótulos locais Gemma 3 4B/4B IT sejam checkpoints distintos; isso requer os identificadores dos artefatos executados.

## M05 — gemmateam2026gemma4 — CONFIRMED, com ressalva explícita da legenda

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:63–64`: `Gemma 3 and Gemma 4 \citep{gemmateam2025gemma3,gemmateam2026gemma4}`. Tabela: linha 31, 31B; linhas 45–46 e 50–53, E2B/E4B.

**Fonte real:** [arXiv:2607.02770](https://arxiv.org/abs/2607.02770), Gemma 4 Technical Report, 2026, v2 de 24/07/2026; título e primeiros autores conferem.

**Evidência literal:** “out of 5B and 8B total parameters respectively.” [PDF](../../sources/gemmateam2026gemma4/paper.pdf), seção 2, página 2; [texto](../../sources/gemmateam2026gemma4/paper.txt), linhas 92–98. O mesmo trecho discrimina 2,3B/4,5B efetivos e a família 31B. [Registro](../../sources/gemmateam2026gemma4/arxiv.html.txt) e [proveniência](../../sources/gemmateam2026gemma4/manifest.json).

**Decisão:** fonte correta. O artigo já declara que E2B/E4B são designações, o que evita tratá-los como totais de 2B/4B. Caso acrescente números, separar os 5B/8B totais dos efetivos e informar os componentes incluídos.

## M06 — openai2025gptoss — PARTIAL: nome nominal apresentado como total

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:64–65`: `GPT-OSS \citep{openai2025gptoss}`; tabela, linha 32: `GPT-OSS 20B & 20B & Generation, detection`; legenda, linhas 19–20, declara contagens totais.

**Fonte real:** [arXiv:2508.10925](https://arxiv.org/abs/2508.10925), gpt-oss-120b & gpt-oss-20b Model Card, 2025; título e autores iniciais conferem.

**Evidência literal:** “Total Parameters 116.83B 20.91B”. A extração contém espaços de alinhamento na tabela. [PDF](../../sources/openai2025gptoss/paper.pdf), Tabela 1, página 4; [texto](../../sources/openai2025gptoss/paper.txt), linhas 176–188; [cartão oficial complementar](../../sources/openai2025gptoss/card.md), linha 26. [Registro](../../sources/openai2025gptoss/arxiv.html.txt) e [proveniência](../../sources/openai2025gptoss/manifest.json).

**Ação sugerida:** manter gpt-oss-20b como nome; usar 20,91B na coluna total ou mudar a legenda para tamanhos nominais/aproximados. Os 3,61B ativos são outra medida.

## M07 — meta2026museglimmer — PARTIAL: tamanho arredondado e instância bibliográfica

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:67`: `Muse Glimmer \citep{meta2026museglimmer}`; tabela, linha 35: `Muse Glimmer 30B & 30B & Generation, detection, teacher`.

**Fonte real:** [cartão oficial](https://huggingface.co/meta-models/Muse-Glimmer-30B), autoria Meta Superintelligence Lab, lançamento agosto de 2026. O título bibliográfico é uma descrição reconhecível do cartão, mas a citação recomendada no próprio cartão é um relatório separado, não exatamente o título da entrada atual.

**Evidência literal:** “**Total Parameters** | \~29.6B”. [Markdown original](../../sources/meta2026museglimmer/card.md), linha 29; autoria/data nas linhas 8–9. [HTML](../../sources/meta2026museglimmer/card.html), [API com versão SHA](../../sources/meta2026museglimmer/metadata.json) e [proveniência](../../sources/meta2026museglimmer/manifest.json).

**Ação sugerida:** manter a referência ao cartão como cartão, com data de acesso; não confundir sua autoria institucional com a do relatório sugerido. Informar 29,6B aproximados na coluna total ou declarar a classe nominal 30B. O cartão diz incluir o encoder visual na contagem; não somei novamente seu tamanho.

## M08 — ornithteam2026ornith15 — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:67–68`: `Ornith 1.5 \citep{ornithteam2026ornith15}`; tabela, linha 36: `Ornith 1.5 35B & 35B & Generation, detection, teacher`.

**Fonte real:** [relatório oficial](https://ornith.ai/ornith_1_5.html), título e ano correspondem, datado de agosto de 2026.

**Evidência literal:** “Ornith-1.5 spans three model scales: 397B MoE, 35B MoE, and 9B Dense.” [Texto extraído](../../sources/ornithteam2026ornith15/release.html.txt), linha 10; [HTML recebido](../../sources/ornithteam2026ornith15/release.html) e [proveniência](../../sources/ornithteam2026ornith15/manifest.json).

**Decisão:** confirma existência e escala nominal 35B. A fonte também distingue a ativação de aproximadamente 3B por token; a tabela não deve trocar essa medida pelo total. O papel como teacher é configuração deste estudo, não uma propriedade comprovada pela página.

## M09 — hui2024qwen25coder — CONFIRMED

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:68`: `Qwen 2.5 Coder \citep{hui2024qwen25coder}`; tabela, linhas 37–38: checkpoints 7B e 32B.

**Fonte real:** [arXiv:2409.12186](https://arxiv.org/abs/2409.12186), Qwen2.5-Coder Technical Report, v3 de 12/11/2024. Título, ano e primeiros autores correspondem.

**Evidência literal:** “Qwen2.5-Coder-(0.5B/1.5B/3B/7B/14B/32B).” [PDF](../../sources/hui2024qwen25coder/paper.pdf), resumo na página 1; [texto](../../sources/hui2024qwen25coder/paper.txt), linhas 24–27. [Registro](../../sources/hui2024qwen25coder/arxiv.html.txt) e [proveniência](../../sources/hui2024qwen25coder/manifest.json).

**Decisão:** sustenta diretamente ambas as escalas da família. O nome da variante Instruct/base e a quantização executada dependem do identificador local, não apenas desse relatório.

## M10 — yang2025qwen3 — PARTIAL: referência genérica sem checkpoint correspondente

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:68–69`: `Qwen 3 \citep{yang2025qwen3}`. A tabela não apresenta um checkpoint genérico Qwen3: apresenta Qwen3-Coder 30B e Qwen 3.8 27B. As linhas 71–72 declaram: `Qwen 3.8 27B is identified by the stored evaluation records; no checkpoint-specific public card is asserted.`

**Fonte real:** [arXiv:2505.09388](https://arxiv.org/abs/2505.09388), Qwen3 Technical Report, de 14/05/2025. Título, ano e primeiros autores correspondem.

**Evidência literal:** “parameter scales ranging from 0.6 to 235 billion.” [PDF](../../sources/yang2025qwen3/paper.pdf), resumo, página 1; [texto](../../sources/yang2025qwen3/paper.txt), linhas 13–17. [Registro](../../sources/yang2025qwen3/arxiv.html.txt) e [proveniência](../../sources/yang2025qwen3/manifest.json).

**Ação sugerida:** indicar que a citação é apenas contexto da família, ou vinculá-la a um checkpoint realmente avaliado. Não usá-la como prova de Qwen3.8 27B nem substituir esse modelo por outro de nome parecido. A existência do rótulo em registros locais prova o rótulo armazenado, não a identidade pública dos pesos. O suplemento S01 oferece agora a fonte correta para a identidade pública.

## M11 — qwenteam2025qwen3coder — PARTIAL: lançamento de outro tamanho

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:69`: `Qwen 3 Coder \citep{qwenteam2025qwen3coder}`; tabela, linha 39: `Qwen 3 Coder 30B & 30B & Generation, detection`.

**Fonte real:** [lançamento oficial](https://qwenlm.github.io/blog/qwen3-coder/), 22/07/2025, Qwen Team. A URL mantém o conteúdo e anuncia migração para qwen.ai; não é link inexistente.

**Evidência literal do lançamento:** “Qwen3-Coder-480B-A35B-Instruct”. [Página preservada](../../sources/qwenteam2025qwen3coder/release.html.txt), linha 18. **Evidência complementar do checkpoint correto:** “Number of Parameters: 30.5B in total and 3.3B activated”. [Cartão original específico](../../sources/qwenteam2025qwen3coder/checkpoint.md), linha 28; URL de obtenção no [manifesto](../../sources/qwenteam2025qwen3coder/manifest.json).

**Ação sugerida:** acrescentar o cartão [Qwen/Qwen3-Coder-30B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct) para a identidade específica e corrigir a convenção de tamanho da legenda. Não atribuir as propriedades 480B/35B do lançamento ao checkpoint 30B.

## M12 — deepseekai2026deepseekv41flash — PARTIAL: backbone não é total universal

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:69–70`: `DeepSeek V4.1 Flash \citep{deepseekai2026deepseekv41flash}`; tabela, linha 57: `DeepSeek V4.1 Flash & 552B & Detection comparator`.

**Fonte real:** [cartão oficial](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash), título/autoria/ano reproduzidos na seção Citation do próprio cartão (linhas 188–193). O repositório oficial foi criado em setembro de 2026.

**Evidência literal:** “552B backbone parameters”; “Engram conditional memory (196B parameters”. [Markdown recebido](../../sources/deepseekai2026deepseekv41flash/card.md), linhas 45 e 51; a tabela comparativa identifica novamente backbone na linha 77. [HTML](../../sources/deepseekai2026deepseekv41flash/card.html), [API](../../sources/deepseekai2026deepseekv41flash/metadata.json) e [proveniência](../../sources/deepseekai2026deepseekv41flash/manifest.json).

**Ação sugerida:** qualificar 552B como backbone, explicando a convenção adotada; a legenda atual de total não reproduz a qualificação da fonte. A fonte também informa ativações diferentes no prefill e no decode. A página confirma que o modelo existe; não demonstra qual revisão o endpoint hospedado serviu em cada requisição.

## M13 — xiaomimimo2026mimov26flash — PARTIAL: sufixo do checkpoint

**Como está no artigo:** `sqj/sections/03_experimental_setup.tex:70–71`: `MiMo V2.6 Flash \citep{xiaomimimo2026mimov26flash}`; tabela, linha 58: `MiMo V2.6 Flash & 309B & Detection comparator`.

**Fonte real:** [cartão oficial](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL). O BibTeX sugerido pelo cartão usa MiMo-V2.6-Flash-RL, Xiaomi MiMo Team, 2026; a entrada local omite RL no título.

**Evidência literal:** “Sparse MoE (Mixture of Experts), 309B total / 15B activated parameters”. [Cartão original](../../sources/xiaomimimo2026mimov26flash/card.md), linha 80; citação recomendada nas linhas 214–220. [HTML](../../sources/xiaomimimo2026mimov26flash/card.html), [API](../../sources/xiaomimimo2026mimov26flash/metadata.json) e [proveniência](../../sources/xiaomimimo2026mimov26flash/manifest.json).

**Ação sugerida:** usar o título exato do documento citado e documentar a relação entre o endpoint MiMo-V2.6-Flash e o checkpoint público `-RL`. O total 309B e os 15B ativos estão diretamente sustentados para esse cartão. Não afirmar que o modelo hospedado corresponde bit a bit aos pesos públicos sem registro do provedor.

## Limites de interpretação comuns

As fontes oficiais confirmam identidades e propriedades declaradas pelos criadores. Não provam os papéis que os modelos exerceram neste experimento, o uso de 4 bits, a temperatura, a ausência de raciocínio interno ou a igualdade entre um alias Ollama/API e um checkpoint público. Esses pontos precisam dos arquivos de configuração, hashes/digests e logs da execução. A auditoria de citações não os promoveu a fatos externos confirmados.

Os 13 links não são todos artigos revisados por pares: há preprints, páginas de lançamento e cartões de modelo. Descrevê-los dessa forma é mais preciso do que tratar todo o bloco como artigos publicados.

## S01 — Qwen3.8-27B: fonte suplementar encontrada na revisão cética

Este item não está na bibliografia atual e não entra nas contagens de 13 referências. [O cartão oficial Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) existe, responde HTTP 200 e contém o modelo pós-treinado específico, com seção Citation indicando Qwen Team e 2026.

**Evidência literal:** “Number of Parameters: 27B”. [Cartão original](../../sources/qwen38_27b_supplement/card.md), linha 37, sob Language Model. [HTML recebido](../../sources/qwen38_27b_supplement/card.html), [metadados oficiais e SHA da revisão](../../sources/qwen38_27b_supplement/metadata.json) e [proveniência de obtenção](../../sources/qwen38_27b_supplement/manifest.json).

**Recomendação:** acrescentar uma referência própria a esse cartão para a linha 40 da tabela e revisar a frase das linhas 71–72. Como 27B está sob Language Model, definir se a legenda inclui também o encoder visual antes de chamar essa medida de total multimodal. Nenhuma nova entrada foi inserida em `refs.bib` nesta auditoria.

## Conferência separada das afirmações da tabela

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
