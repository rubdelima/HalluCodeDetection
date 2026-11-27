# Revisão cética independente das citações de SQJ

> Esta é a revisão inicial, anterior às correções. A [reconferência final independente](revision_sources/FINAL_SKEPTICAL_RECHECK.md) e o [relatório atual](AUDITORIA_REFERENCIAS.md) substituem estes veredictos para o manuscrito corrigido.

Data: 27 de novembro de 2026. Escopo: 15 afirmações de maior risco, nas seções ativas em `sqj/main.tex`, com conferência direta de fontes primárias. Não consultei os pareceres dos outros verificadores. Este arquivo registra os veredictos sobre o texto lido durante a auditoria; edições posteriores do manuscrito precisam ser confrontadas com esses achados. Nenhum manuscrito foi editado por este verificador.

**Resultado: 8 CONFIRMADAS, 4 PARCIAIS e 3 REJEITADAS.** Uma rejeição pode ser do pareamento afirmação–fonte, e não da existência do fenômeno. Nenhuma das obras aqui examinadas foi classificada como inexistente. Bloqueios de acesso à versão editorial foram distinguidos da existência e do acesso a preprints.

As novas capturas independentes estão em `skeptic_sources/`, com URL, data UTC, status, tamanho e SHA-256 no `skeptic_sources/manifest.json`. Os arquivos `*.numbered.txt` têm linhas de evidência. Também li os textos primários já arquivados em `sources/`; reutilizar esses documentos não significa reutilizar conclusões dos outros agentes. A captura de Chen pelo caminho independente falhou por timeout e está assim registrada; a cópia primária em `sources/chen2024selfdebug/` foi lida. `rtk` não está instalado: as leituras foram limitadas com buscas e excertos locais.

## Registro das 15 verificações

### 1. EvalPlus amplia os testes de HumanEval — CONFIRMADA

Local: `sections/01_background_related_work.tex:9–11` e `sections/02_methodology.tex:9–10`, componente HumanEval da afirmação.

A obra de Liu, Xia, Wang e Zhang realmente apresenta EvalPlus e HumanEval+. Evidência: `sources/liu2023evalplus/alternative.numbered.txt:351–357`, seção de configuração experimental, e `:657–666`, conclusão. Trecho curto: “by adding 80× unique test-cases”. A [versão primária no arXiv](https://arxiv.org/abs/2305.01210) confirma título e quatro autores; captura independente em `skeptic_sources/liu2023.html.numbered.txt:13–17`.

### 2. A publicação de Liu de 2023 sustenta também MBPP+ — REJEITADA

Local: a mesma frase de Background e `sections/00_introduction.tex:58–59`.

O artigo de 2023 não apresenta o benchmark MBPP+ como resultado implementado. Sua conclusão posiciona a extensão como trabalho futuro: “for more code benchmarks such as MBPP.” Evidência: `sources/liu2023evalplus/alternative.numbered.txt:667–670`. O [repositório oficial](https://github.com/evalplus/evalplus) realmente contém MBPP+, portanto a afirmação sobre o software pode ser sustentada acrescentando uma referência versionada ao software/dataset. Evidência independente: `skeptic_sources/evalplus-readme.md.numbered.txt:45–46,60–62`. Não declarar que MBPP+ é inexistente nem remover o benchmark do estudo; corrigir a atribuição bibliográfica.

### 3. EvalPlus fornece precisamente 563 tarefas — PARCIAL

Local: `sections/00_introduction.tex:58–59`; o corpus de 563 reaparece em Methodology/Setup.

A citação de 2023 não demonstra esse total. O README oficial registra “399 -> 378 tasks” para a atualização de MBPP+ de abril de 2024 (`skeptic_sources/evalplus-readme.md.numbered.txt:40`). O total 563 corresponde aritmeticamente a 164 + 399; isso é uma inferência, não uma contagem publicada naquela obra. O próprio artigo confirma 164 tarefas de HumanEval (`sources/liu2023evalplus/alternative.numbered.txt:351–354`). Os autores devem definir 563 como o conjunto congelado usado neste estudo, informar versão/hash do MBPP+ e reconhecer a remoção posterior de tarefas. A atualização não invalida automaticamente a contagem do corpus congelado, mas impede atribuí-la sem qualificação à versão corrente de EvalPlus.

### 4. CodeJudge usa raciocínio estruturado para julgar código — CONFIRMADA

Local: `sections/00_introduction.tex:25`.

O método divide avaliação em análise e sumarização, ou usa taxonomia de falhas. Trecho: “two subtasks: analysis and summarization”. Evidência: `sources/tong2024codejudge/paper.numbered.txt:220–233`, seção 3.1, e figura 2. [Registro primário ACL](https://aclanthology.org/2024.emnlp-main.1118/) confirma autores Weixi Tong e Tianyi Zhang, EMNLP 2024 e páginas 20032–20051. Não confundir esse protocolo estruturado com prova de que explicações são fiéis ou que raciocínio sempre melhora um detector.

### 5. CodeJudge pode rejeitar em excesso — CONFIRMADA COM ESCOPO

Local: a citação agrupada em `sections/01_background_related_work.tex:24–26`.

O artigo relata demandas indevidas de tratamento de entrada inválida e diz que isso o torna “over-conservative when evaluating some partially correct code.” Evidência: `sources/tong2024codejudge/paper.numbered.txt:545–554`, análise de falhas. Isto sustenta a cautela sobre excesso de exigência. A prova mais direta de rejeição de programas inteiramente corretos é Jin, e não este trecho sobre código parcialmente correto. A frase agrupada pode permanecer desde que não atribua todos os seus componentes exclusivamente a Tong.

### 6. Jin demonstra rejeição de código correto e dependência do detalhamento do prompt — CONFIRMADA

Local: `sections/00_introduction.tex:26–27` e Background 24–26.

Trecho primário: “correct code implementation as non-compliant or defective.” O preprint também relata que prompts exigindo explicações e correções elevam erros. Evidência: `skeptic_sources/jin2026.pdf.numbered.txt:23–28`, resumo; `:134–145`, introdução. [Preprint dos próprios autores](https://arxiv.org/abs/2603.00539): Haolin Jin e Huaming Chen, submetido em fevereiro de 2026. O título/autores da entrada bibliográfica conferem.

A [página editorial](https://link.springer.com/article/10.1007/s10515-026-00638-5) aparece no índice do publisher com volume 33, artigo 90, publicação em 26 de junho de 2026. O primeiro acesso direto retornou timeout e a captura original em `sources/jin2026reviewers/landing.html` era uma página de bloqueio: ver `provenance.json`, 3.038 bytes. Uma tentativa posterior **obteve o PDF editorial**, arquivado em `sources/jin2026reviewers/published.pdf`, com proveniência em `published.pdf.fetch.json`. Conferi independentemente a primeira página e o resumo em `published.numbered.txt:1–37`: título, autores, DOI, volume, artigo, data e as duas afirmações centrais conferem. Esse sucesso supera o bloqueio inicial para estes pontos; não implica identidade integral de todas as versões. Preservar ambos os registros de acesso.

### 7. Zhan demonstra sensibilidade à evidência apresentada — CONFIRMADA COM ESCOPO

Local: `sections/00_introduction.tex:26–27` e Background 24–26.

Evidência primária: “providing a developer reference patch leads to substantial and statistically significant improvements”. A mesma fonte informa ausência de viés significativo por declarar que todos os testes passaram. Ver `skeptic_sources/zhan2026.html.numbered.txt:136–140`; [registro e resumo oficiais do ESEM](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.21). A população é 326 patches de 163 bugs de Defects4J, julgados por GPT-4o/DeepSeek-V3; não são os candidatos Python nem os SLMs deste estudo. A frase geral é defensável, mas não autoriza dizer que toda alteração de apresentação causa viés ou piora.

### 8. Andriushchenko apresenta detectores especializados para localização — CONFIRMADA

Local: `sections/00_introduction.tex:28` e Background 35.

Trecho: “a lightweight Transformer-based detector that uses LLM internal representations”. Evidência: `sources/andriushchenko2026efficient/paper.numbered.txt:23–39,71–88`; [registro primário ACL](https://aclanthology.org/2026.findings-acl.2143/). A localização é por linha, com representações internas, e não simplesmente a mesma tarefa de julgamento externo de quatro rótulos do manuscrito. A redação atual restrita a localização é adequada. Não extrapolar para superioridade de um SLM como detector binário independente, nem para benefício causal de fine-tuning neste corpus.

### 9. Hsieh sustenta ganho de modelos compactos com explicações em outras tarefas — CONFIRMADA

Local: `sections/00_introduction.tex:29–30` e Background 36–38.

Trecho: “extracts LLM rationales as additional supervision for training small models within a multi-task framework.” Evidência: resumo e `sources/hsieh2023distilling/paper.numbered.txt:21–42`; [registro primário ACL](https://aclanthology.org/2023.findings-acl.507/). A evidência vem de quatro benchmarks de NLP e inclui comparação de T5 770M com PaLM 540B. A expressão atual “in other tasks” conserva esse limite. Não sustenta benefício de rationale no HalluCodeDetection sem ablação local; concatenar explicação e rótulo em SFT também não reproduz automaticamente o objetivo multitarefa do artigo.

### 10. Chen sustenta melhoria por self-debugging com execução — CONFIRMADA

Local: `sections/00_introduction.tex:32–33` e Background 53.

Trecho: “utilizing unit tests along with code explanation boosts the accuracy by up to 12%”. Evidência: `sources/chen2024selfdebug/paper.numbered.txt:69–80`, e resumo `:21–31`. [Proceedings primários de ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html) confirmam título e os quatro autores da entrada. O resultado depende de protocolos com execução/explicação e, em MBPP/TransCoder, testes disponíveis. Não é evidência de que feedback exclusivamente estático ou ferramentas deste manuscrito necessariamente melhoram programas.

### 11. `compile` responde a uma questão de gramática e de importação — REJEITADA

Local: `sections/01_background_related_work.tex:49–50`, expressão “grammar and import-level question”.

A [documentação primária Python 3.13](https://docs.python.org/3.13/library/functions.html#compile) diz: “Compile the source into a code or AST object.” Objetos de código podem depois ser executados. Evidência: `skeptic_sources/pythoncompile.html.numbered.txt:277–289,312–313`. Compilar não executa importações nem verifica disponibilidade de módulos/símbolos. Um teste local seguro compilou `import module_that_definitely_does_not_exist_892_735` e `from missing_892735 import missing_symbol` sem erro. A correção deve falar em compilabilidade/sintaxe; conferir importação exige uma etapa distinta. A possibilidade de `SyntaxError` em uma instrução `import` malformada não equivale à resolução de imports.

### 12. Todos os tamanhos da tabela são contagens totais exatas reportadas — PARCIAL

Local: `sections/03_experimental_setup.tex:19–20,30–59`.

A restrição operacional de modelos locais até 35B permanece plausível nas fontes conferidas, porém o cabeçalho promete uma precisão que as linhas não entregam. O [card oficial GPT-OSS](https://huggingface.co/openai/gpt-oss-20b) informa “21B parameters with 3.6B active parameters” (`sources/openai2025gptoss/card.md.numbered:26`), enquanto a tabela põe 20B. O card de Qwen3-Coder informa 30,5B totais (`sources/qwenteam2025qwen3coder/checkpoint.md.numbered:25–28`), enquanto a tabela põe 30B. Gemma E2B/E4B são designações efetivas: o [card oficial Gemma](https://huggingface.co/google/gemma-4-E4B-it) distingue aproximadamente 5,1B/8B com embeddings; o relatório arquivado distingue aproximadamente 5B/8B totais (`sources/gemmateam2026gemma4/paper.txt.numbered:93–99`).

O [card DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) chama 552B de parâmetros do backbone e descreve memória condicional Engram separada de 196B (`sources/deepseekai2026deepseekv41flash/card.md.numbered:45–51`). Não somar automaticamente esses valores nem chamar o primeiro de total completo sem definição arquitetural. Sugestão: declarar tamanhos nominais/designações na tabela ou fornecer colunas separadas de total, ativo/efetivo e componente contado.

### 13. Qwen3.8 27B tem identidade verificável apenas pelos registros internos — PARCIAL

Local: `sections/03_experimental_setup.tex:71–72`; linha da tabela de Qwen3.8.

Há [card público oficial do checkpoint Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B), acessado diretamente. Trecho: “Number of Parameters: 27B”. Evidência independente: `skeptic_sources/qwen38-card.md.numbered.txt:7,32–40`, captura raw oficial. A ressalva atual não afirma literalmente inexistência, mas não há razão bibliográfica para omitir a fonte pública; adicionar a entrada. O card prova identidade e tamanho do produto oficial, não que o alias local congelado corresponda ao mesmo revision/digest. Essa última ligação requer registro de execução/modelo, não outra citação.

### 14. Fontes oficiais identificam os pesos exatos de todas as condições — PARCIAL

Local: `sections/03_experimental_setup.tex:63–77`, tabela e identidade dos comparadores.

Os documentos oficiais consultados sustentam as famílias e os produtos nomeados: Devstral Small 2 24B, GLM-4.7-Flash, Muse Glimmer 30B, Ornith-1.5-35B, Qwen3-Coder-30B-A3B-Instruct, Gemma e GPT-OSS existem. Por exemplo, Ornith tem escalas 397B/35B/9B (`sources/ornithteam2026ornith15/release.html.txt.numbered:10–18`; [fonte oficial](https://ornith.ai/ornith_1_5.html)). Mas nomes comerciais/aliases não demonstram a versão precisa dos pesos usados.

O card de [MiMo-V2.6-Flash-RL](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL) especifica “309B total / 15B activated parameters” (`sources/xiaomimimo2026mimov26flash/card.md.numbered:59–80`). Isso não prova, por si, que um endpoint hospedado com outro alias entregou exatamente o checkpoint RL. O mesmo vale para os nomes de API DeepSeek e para tags Ollama. Preservar um mapa verificável entre ID persistido, nome de exibição, endpoint/checkpoint, digest/revision quando disponível e data de execução. Se o provedor não revela revision, declarar essa indisponibilidade, sem inventar equivalência exata.

### 15. O card específico GLM-4.7-Flash é uma publicação de 2025 — REJEITADA COMO METADADO NÃO COMPROVADO

Local: entrada `zai2025glm47flash` em `refs.bib`, `year = 2025`.

A [API primária do repositório oficial](https://huggingface.co/api/models/zai-org/GLM-4.7-Flash) registra `createdAt` em 19 de janeiro de 2026. Evidência arquivada em `skeptic_sources/glm47-metadata.json` e versão numerada; hash no manifesto. O vínculo do card ao relatório geral GLM de 2025 não faz do card específico uma publicação de 2025. Não inferir automaticamente a data exata de lançamento apenas da criação do repositório, mas 2025 não está sustentado pelo material primário consultado. Conferir changelog oficial e corrigir para 2026 quando aplicável; a chave BibTeX pode permanecer estável.

## Conferência de metadados bibliográficos

As identidades e os títulos de **Liu/EvalPlus, Tong/CodeJudge, Andriushchenko/Efficient Hallucination Detection, Hsieh/Distilling Step-by-Step, Chen/Self-Debug, Zhan/Patch Correctness e Jin/Reliable Code Reviewers** conferem com os registros primários acima. Não encontrei autor ou título fabricado nesses sete itens. Anos e páginas de Tong, Andriushchenko, Hsieh e Zhan conferem com ACL/Dagstuhl; Chen é ICLR 2024. Jin requer a distinção de versão descrita no item 6. O principal problema de metadado diretamente demonstrado nesta amostra é o ano do card GLM, não a existência dos trabalhos de 2026.

Esta amostra não certifica as demais entradas da bibliografia. Não transferir estes sete resultados às obras fora do escopo. Não tratar a indisponibilidade de um PDF Springer como prova de falsidade.

## Duas sínteses autorais que não devem receber selo de verificação factual

Estes comentários de escopo não entram nas 15 verificações de pareamento acima.

**“Generated code is usually judged by executing it”**, em Background:9, faz uma afirmação de frequência sobre o campo. Exemplos de benchmarks por execução não demonstram o quantificador “usually”; CodeJudge, citado no próprio texto, é um exemplo de avaliação sem testes. Isso não torna execução incomum, mas impede confirmar uma frequência sem um levantamento representativo. Redação sustentada e suficiente: “Execution-based benchmarks assess generated code against finite tests.” O exemplo concreto de EvalPlus continua sujeito à distinção HumanEval+/MBPP+ dos itens 1–3.

**“What they do not establish jointly...”**, em Introduction:35–39, pode ser interpretada como síntese autoral do conjunto finito de obras imediatamente citadas. Não equivale necessariamente à afirmação universal de que nenhum trabalho anterior existe. Entretanto, a auditoria não produziu uma matriz integral que exclua cada uma das três dimensões em cada obra e não leu todas as versões editoriais integrais. Não classificar essa ausência como um resultado factual confirmado pelas citações nem estendê-la a toda a literatura. A justificativa positiva do desenho evita esse ônus: “We examine these dimensions together on matched candidates with execution-derived labels, including matched specialization and paired static-diagnostic conditions.” Isso apresenta o objetivo do estudo; sua adequação depende do método e dos dados locais, não de uma prova bibliográfica de inexistência.

## Pendências que impedem uma confirmação integral

1. Acrescentar fonte versionada do software/dataset para MBPP+ e proveniência exata das 399 tarefas congeladas. Liu 2023 não é suficiente para ambos.
2. Retirar ou corrigir “import-level” na descrição de `compile`.
3. Definir a convenção dos tamanhos e corrigir o ano do card GLM com fonte primária de lançamento.
4. Citar o card oficial de Qwen3.8 e demonstrar o vínculo dos aliases locais/hospedados aos checkpoints que o estudo nomeia.
5. Preservar a diferença entre full text editorial lido, preprint lido, resumo editorial consultado e página de bloqueio arquivada.

Classes das três rejeições: **pareamento fonte–afirmação insuficiente** (MBPP+ atribuído ao artigo de 2023), **afirmação técnica contradita pela fonte e pelo comportamento** (`compile`/imports) e **metadado temporal não comprovado** (card GLM em 2025). As quatro parciais são escopo/versionamento do dataset, convenção de tamanho, cobertura bibliográfica de Qwen3.8 e rastreabilidade dos checkpoints efetivamente executados.
