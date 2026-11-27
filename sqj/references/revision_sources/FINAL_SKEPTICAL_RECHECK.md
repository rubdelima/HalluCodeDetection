# Reconferência cética final das referências revisadas

Data: 27 de novembro de 2026. Escopo: versão atual de `sqj/main.tex`, suas nove seções ativas e `sqj/refs.bib`. Releitura independente das fontes primárias arquivadas e das alterações mínimas, sem tratar os pareceres históricos como verdade sobre a versão atual.

**Resultado: 36/36 referências reais, identificáveis e válidas para os papéis que exercem na redação atual; 35/35 comandos e 57/57 associações ocorrência–fonte conferidos. Não restou incompatibilidade bloqueante de metadados ou de sustentação dos grupos.**

A confirmação é feita no nível do grupo quando uma frase tem várias referências: a fonte do benchmark original não precisa provar a extensão posterior, e cada artigo pode sustentar um componente diferente. Contagens de experimentos, parâmetros concretos de treino e resultados locais não foram indevidamente exigidos de artigos externos. Tamanhos nominais ou aproximados são válidos conforme a legenda revisada; GPT-OSS 20B não é um erro por esse motivo.

Os PDFs/preprints, cards oficiais, registros de publisher/Crossref e suas proveniências foram consultados diretamente. Páginas de bloqueio preservadas não foram usadas como texto integral. Para metadados editoriais de Dou/Patcas e outros itens com preprint lido, o registro editorial arquivado foi conferido separadamente do texto científico. O PDF editorial de Jin está disponível e supera o bloqueio inicial. Esta reconferência substitui os veredictos históricos apenas quanto ao texto agora revisado.

## Alterações resolvidas

- Liu 2024/EvalPerf documenta literalmente as 164 tarefas HumanEval+ e 399 MBPP+; em conjunto com Liu 2023 sustenta a composição de 563 usada no estudo. Isso não afirma que todas as versões futuras do software tenham esse mesmo total.
- `compile` responde agora por compilabilidade. A alegação anterior sobre resolver imports foi retirada.
- A legenda permite tamanhos nominais/aproximados, explica E2B/E4B e define os 552B do DeepSeek como backbone.
- Qwen3.8-27B e Qwen3-Coder-30B-A3B-Instruct têm cards oficiais exatos, com revisions arquivadas. GLM-4.7-Flash tem ano 2026 confirmado no resumo oficial de treinamento.
- O card público MiMo Flash-RL é distinguido explicitamente do alias de inferência hospedado; não se promete identidade não revelada de pesos.
- CodeHalu usa o tipo bibliográfico canônico; Schärli corresponde ao PDF; QLoRA tem metadados editoriais/DOI conferidos. As sete listas anteriormente truncadas coincidem integralmente com as exportações oficiais arXiv após apenas normalizar chaves e espaços: 11, 58, 216, 323, 24, 126 e 103 nomes.
- As generalizações sobre uso de execução foram restringidas. A descrição de Dolcetti como workflow iterativo é sustentada pelo PDF editorial.

## Conferência por referência

A evidência abaixo contém um excerto curto por fonte. O JSON acompanhante registra também URLs primárias, linhas e observações de escopo. As aspas foram verificadas contra os arquivos, com junção de linhas/de-hifenização quando o extrator de PDF quebrava uma palavra.

| Referência | Veredicto | Evidência primária arquivada | Escopo conferido |
|---|---|---|---|
| `liu2023evalplus` | CONFIRMADA | [sources/liu2023evalplus/alternative.numbered.txt](../sources/liu2023evalplus/alternative.numbered.txt), linhas 351–357; 939–945: “80× unique test-cases” | C001, C008, C009, C020, C033. HumanEval+, testes adicionais e timeout. Nos grupos com MBPP+ e 563 tarefas, EvalPerf fornece a evidência complementar; não se atribui tudo ao artigo de 2023. |
| `tian2025codehalu` | CONFIRMADA | [sources/tian2025codehalu/alternative.numbered.txt](../sources/tian2025codehalu/alternative.numbered.txt), linhas 19–40; 179–190: “syntactically correct” | C001, C010. Código sintaticamente correto pode falhar em execução ou requisitos. Tipo article e metadados editoriais coincidem com o BibTeX canônico Crossref arquivado. |
| `dou2026wrongcode` | CONFIRMADA | [sources/dou2026wrongcode/paper.numbered.txt](../sources/dou2026wrongcode/paper.numbered.txt), linhas 5–15; 30–45; 77–85: “passing rate” | C010. Estudo empírico de código incorreto com testes de execução. Metadados editoriais conferidos em crossref.json; o texto primário lido é o preprint. |
| `lee2025hallucination` | CONFIRMADA | [sources/lee2025hallucination/paper.numbered.txt](../sources/lee2025hallucination/paper.numbered.txt), linhas 1–18; 28–35; 72–77: “specific execution paths” | C010. Survey real com seis autores, benchmarks e avaliação dinâmica. Com Tian e Dou, sustenta o grupo sem atribuir ao survey a taxonomia deste estudo. |
| `liu2024evalperf` | CONFIRMADA | [sources/liu2024evalperf/alternative.numbered.txt](../sources/liu2024evalperf/alternative.numbered.txt), linhas 6–9; 20–38; 356–357; 407–408; 588–591: “HumanEval+ (164 tasks) and MBPP+ (399 tasks)” | C008, C009, C011, C020, C033. COLM 2024, seis autores e título conferem. Documenta explicitamente 164 + 399 = 563, testes ampliados e avaliação de eficiência. |
| `kowalczuk2027codetrans` | CONFIRMADA | [sources/kowalczuk2027codetrans/published.numbered.txt](../sources/kowalczuk2027codetrans/published.numbered.txt), linhas 1–13; 171–180: “compiles, executes, and tests these translations” | C011. PDF editorial real: volume 32, artigo 55, ano editorial 2027. A nota distingue a publicação online em 2026. Compila e executa testes das traduções. |
| `tong2024codejudge` | CONFIRMADA | [sources/tong2024codejudge/paper.numbered.txt](../sources/tong2024codejudge/paper.numbered.txt), linhas 220–233; 545–554: “Analyze then Summarize” | C002, C012. Autores, título, EMNLP 2024 e páginas conferem. Sustenta raciocínio estruturado e, no grupo com Jin/Zhan, conservadorismo por requisitos indevidos. |
| `jin2026reviewers` | CONFIRMADA | [sources/jin2026reviewers/published.numbered.txt](../sources/jin2026reviewers/published.numbered.txt), linhas 1–12; 23–29: “leads to higher misjudgment rates” | C003, C012. PDF editorial obtido e lido: dois autores, ASE 33:90 (2026), DOI e data conferem. Sustenta falsas rejeições e dependência das exigências do prompt. |
| `zhan2026judge` | CONFIRMADA | [sources/zhan2026judge/landing.numbered.txt](../sources/zhan2026judge/landing.numbered.txt), linhas 136–140: “providing a developer reference patch” | C003, C012. Página primária Dagstuhl confirma quatro autores, ESEM 2026, LIPIcs 394 e páginas 21:1–21:20. Sustenta efeitos da evidência; não implica que toda apresentação tenha efeito. |
| `andriushchenko2026efficient` | CONFIRMADA | [sources/andriushchenko2026efficient/paper.numbered.txt](../sources/andriushchenko2026efficient/paper.numbered.txt), linhas 1–4; 23–39; 71–88: “line-level hallucinations” | C004, C015. Título, cinco autores, ACL 2026 e páginas conferem. Especialização usa representações internas e localização por linha; a redação conserva esse escopo. |
| `hsieh2023distilling` | CONFIRMADA | [sources/hsieh2023distilling/paper.numbered.txt](../sources/hsieh2023distilling/paper.numbered.txt), linhas 21–42: “rationales as additional supervision” | C005, C016. Título, nove autores, ACL Findings 2023 e páginas conferem. Benefício de rationales em tarefas externas/NLP; não constitui uma ablação local. |
| `dolcetti2026feedback` | CONFIRMADA | [sources/dolcetti2026feedback/published.numbered.txt](../sources/dolcetti2026feedback/published.numbered.txt), linhas 1–12; 28–40; 86–97: “code generation, self-evaluation and repair” | C006, C018. PDF editorial confirma seis autores e DAI 6:314 (2026). Integra geração, avaliação, análise estática e reparo repetido, sustentando a descrição como workflow iterativo. |
| `chen2024selfdebug` | CONFIRMADA | [sources/chen2024selfdebug/paper.numbered.txt](../sources/chen2024selfdebug/paper.numbered.txt), linhas 1–11; 21–31; 69–80: “utilizing unit tests along with code explanation” | C007, C019. ICLR 2024 e quatro autores conferem. Schärli é a grafia do PDF. Sustenta self-debugging com execução; não implica benefício universal de feedback estático. |
| `patcas2026codequality` | CONFIRMADA | [sources/patcas2026codequality/alternative.numbered.txt](../sources/patcas2026codequality/alternative.numbered.txt), linhas 1–8; 19–29; 944–968: “test-suite-based validation protocol” | C011. Metadados de EMSE 31:118 (2026) conferem. Além de SonarQube, há protocolo explícito de execução de suítes para avaliar os reparos. |
| `huang2024effibench` | CONFIRMADA | [sources/huang2024effibench/alternative.numbered.txt](../sources/huang2024effibench/alternative.numbered.txt), linhas 1–15; 22–38; 59: “execution time and total memory usage” | C011. NeurIPS 2024 e cinco autores conferem; Jie M. Zhang aparece no PDF. Tempo de execução e memória sustentam o componente de desempenho. |
| `rastogi2025devstral` | CONFIRMADA | [sources/rastogi2025devstral/paper.txt.numbered](../sources/rastogi2025devstral/paper.txt.numbered), linhas 1–19: “Devstral-Small” | C023. Relatório de família real; a referência Mistral completa a identidade do Small 2. Lista integral de 103 autores e classe cs.SE coincidem com a exportação oficial arXiv. |
| `mistralai2025devstral2` | CONFIRMADA | [sources/mistralai2025devstral2/release.html.txt.numbered](../sources/mistralai2025devstral2/release.html.txt.numbered), linhas 51–64: “Devstral Small 2 (24B)” | C023. Release oficial de 9 de dezembro de 2025 e card do Small 2 24B confirmam a versão exata. O grupo distribui os papéis de família e versão. |
| `zai2026glm47flash` | CONFIRMADA | [revision_sources/glm_release_summary.pdf.txt](../revision_sources/glm_release_summary.pdf.txt), linhas 15–22: “GLM-4.7-Flash — January 2026” | C024. Resumo oficial comprova lançamento em janeiro de 2026; card confirma a designação 30B-A3B. Ano corrigido e tamanho nominal são válidos. |
| `gemmateam2025gemma3` | CONFIRMADA | [sources/gemmateam2025gemma3/paper.txt.numbered](../sources/gemmateam2025gemma3/paper.txt.numbered), linhas 6–23: “Gemma 3 Technical Report” | C021. Família 4B confirmada. Lista integral de 216 autores coincide com a exportação oficial arXiv após normalizar apenas chaves e espaços. |
| `gemmateam2026gemma4` | CONFIRMADA | [sources/gemmateam2026gemma4/paper.txt.numbered](../sources/gemmateam2026gemma4/paper.txt.numbered), linhas 6–12; 72–99: “5B and 8B total parameters” | C021. Família 31B, E2B e E4B confirmada; a legenda declara as designações. Lista integral de 323 autores coincide com a exportação oficial arXiv. |
| `openai2025gptoss` | CONFIRMADA | [sources/openai2025gptoss/card.md.numbered](../sources/openai2025gptoss/card.md.numbered), linhas 25–32: “gpt-oss-20b” | C022. Identidade e designação nominal 20B são válidas sob a legenda revisada. Lista integral de 126 autores coincide com a exportação oficial arXiv. |
| `meta2026museglimmer` | CONFIRMADA | [sources/meta2026museglimmer/card.md.numbered](../sources/meta2026museglimmer/card.md.numbered), linhas 6–12; 25–32: “August 2026” | C025. Card oficial declara Meta Superintelligence Lab, agosto de 2026 e aproximadamente 29,6B parâmetros, compatíveis com a designação 30B. |
| `ornithteam2026ornith15` | CONFIRMADA | [sources/ornithteam2026ornith15/release.html.txt.numbered](../sources/ornithteam2026ornith15/release.html.txt.numbered), linhas 1–10: “397B MoE, 35B MoE, and 9B Dense” | C026. Título oficial, instituição e data de agosto de 2026 conferem. A escala 35B é identificada e distinta dos produtos 397B/9B e dos parâmetros ativos. |
| `hui2024qwen25coder` | CONFIRMADA | [sources/hui2024qwen25coder/paper.txt.numbered](../sources/hui2024qwen25coder/paper.txt.numbered), linhas 6–26: “Qwen2.5-Coder-(0.5B/1.5B/3B/7B/14B/32B)” | C027. Relatório identifica as escalas 7B e 32B da tabela. Lista integral de 24 autores coincide com a exportação oficial arXiv. |
| `qwenteam2026qwen38` | CONFIRMADA | [revision_sources/qwen38_pinned_card.md](../revision_sources/qwen38_pinned_card.md), linhas 7–20; 32–40: “Number of Parameters: 27B” | C028. Card oficial exato Qwen3.8-27B; revision 37561816e66b5b9153b1b64c10968c18c1e6f4a0 arquivada. Metadados primários confirmam o ano 2026. |
| `qwenteam2025qwen3coder30b` | CONFIRMADA | [revision_sources/qwen30_pinned_card.md](../revision_sources/qwen30_pinned_card.md), linhas 8–28: “Number of Parameters: 30.5B in total and 3.3B activated” | C029. Card oficial exato Qwen3-Coder-30B-A3B-Instruct; revision b2cff646eb4bb1d68355c01b18ae02e7cf42d120 arquivada. Ano 2025 e tamanho nominal 30B são válidos. |
| `deepseekai2026deepseekv41flash` | CONFIRMADA | [sources/deepseekai2026deepseekv41flash/card.md.numbered](../sources/deepseekai2026deepseekv41flash/card.md.numbered), linhas 45–51; 188–191: “552B backbone parameters” | C030. Autor, título e ano coincidem com a citação recomendada no card. A legenda define 552B como backbone, sem o confundir com um total completo incluindo memória condicional. |
| `xiaomimimo2026mimov26flash` | CONFIRMADA | [sources/xiaomimimo2026mimov26flash/card.md.numbered](../sources/xiaomimimo2026mimov26flash/card.md.numbered), linhas 59–80: “MiMo-V2.6-Flash-RL” | C031. Título corresponde ao card público Flash-RL. O texto distingue o alias hospedado mimo-v2.6-flash; não promete identidade não demonstrada de pesos. O card documenta 309B totais. |
| `hu2022lora` | CONFIRMADA | [sources/hu2022lora/paper.numbered.txt](../sources/hu2022lora/paper.numbered.txt), linhas 4–5; 22–34: “rank decomposition matrices” | C013, C034. Método real, autores, título e registro ICLR 2022 conferem. Sustenta adaptação por baixo posto e eficiência, sem prometer ganhos locais independentemente do treino. |
| `dettmers2023qlora` | CONFIRMADA | [sources/dettmers2023qlora/published-paper.numbered.txt](../sources/dettmers2023qlora/published-paper.numbered.txt), linhas 1–6; 14–25; 55: “4-bit NormalFloat (NF4)” | C013, C034. PDF NeurIPS 2023, quatro autores e metadados editoriais/DOI conferem. NF4, quantização de 4 bits e adaptadores sustentam o grupo com LoRA. |
| `akiba2019optuna` | CONFIRMADA | [sources/akiba2019optuna/reproducibility.html.numbered.txt](../sources/akiba2019optuna/reproducibility.html.numbered.txt), linhas 563–609: “To make the parameters suggested by Optuna reproducible” | C014, C035. Metadados do artigo conferem. A capacidade reprodutível tem condições explícitas na FAQ; TPE consta do paper. A frase não garante determinismo universal do treino. |
| `chen2021humaneval` | CONFIRMADA | [sources/chen2021humaneval/paper.numbered.txt](../sources/chen2021humaneval/paper.numbered.txt), linhas 1–18; 31–37: “synthesizing programs from docstrings” | C020, C033. Fonte original de HumanEval no grupo com Austin e EvalPlus. Os 58 autores completos coincidem com a exportação oficial arXiv. |
| `austin2021mbpp` | CONFIRMADA | [sources/austin2021mbpp/paper.numbered.txt](../sources/austin2021mbpp/paper.numbered.txt), linhas 1–10; 22–28: “short Python programs from natural language descriptions” | C020, C033. Fonte original de MBPP; os trabalhos EvalPlus do grupo cobrem a extensão. Os 11 autores completos coincidem com a exportação oficial arXiv. |
| `pythoncompile` | CONFIRMADA | [sources/pythoncompile/landing.html.numbered.txt](../sources/pythoncompile/landing.html.numbered.txt), linhas 677–721; 796–805: “into a code or AST object” | C017. Documentação oficial Python 3.13. A redação atual se limita a compilabilidade; a alegação anterior de resolução de imports foi removida. |
| `microsoftpyright` | CONFIRMADA | [sources/microsoftpyright/README.md](../sources/microsoftpyright/README.md), linhas 1–7: “static type checker for Python” | C017. Repositório oficial Microsoft confirma análise estática de tipos. No grupo, Python sustenta compilação e Pyright sustenta tipos; os componentes não precisam de fontes idênticas. |
| `giagnorio2026quantization` | CONFIRMADA | [sources/giagnorio2026quantization/paper.numbered.txt](../sources/giagnorio2026quantization/paper.numbered.txt), linhas 1–12; 30–44: “4-bit precision” | C032. Cinco autores, título, ICPC 2026, páginas 195–206 e DOI conferem. Estuda quantização de 4 bits para geração; a frase apenas atribui esse precedente. |

## Cobertura dos grupos de citações

| Comando | Local | Referências do grupo | Veredicto e distribuição da evidência |
|---|---|---|---|
| C001 | `sections/00_introduction.tex:9` | `tian2025codehalu`, `liu2023evalplus` | CONFIRMADO. Tian cobre falhas sem erro de sintaxe, execução/requisitos/recursos; Liu cobre testes e timeout. |
| C002 | `sections/00_introduction.tex:25` | `tong2024codejudge` | CONFIRMADO. Tong: protocolo de análise e sumarização para avaliação sem testes. |
| C003 | `sections/00_introduction.tex:27` | `jin2026reviewers`, `zhan2026judge` | CONFIRMADO. Jin: rejeição excessiva/prompt; Zhan: sensibilidade ao tipo de evidência em patches. |
| C004 | `sections/00_introduction.tex:28` | `andriushchenko2026efficient` | CONFIRMADO. Andriushchenko: especialização com localização por linha. |
| C005 | `sections/00_introduction.tex:30` | `hsieh2023distilling` | CONFIRMADO. Hsieh: melhoria por rationales em tarefas externas/NLP. |
| C006 | `sections/00_introduction.tex:32` | `dolcetti2026feedback` | CONFIRMADO. Dolcetti: geração, avaliação, análise estática e reparo no mesmo workflow. |
| C007 | `sections/00_introduction.tex:33` | `chen2024selfdebug` | CONFIRMADO. Chen: self-debugging com execução, explicação e, em parte dos benchmarks, testes. |
| C008 | `sections/00_introduction.tex:59` | `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO. Liu 2023 fundamenta HumanEval+; Liu 2024 documenta explicitamente 164 + 399 = 563. |
| C009 | `sections/01_background_related_work.tex:11` | `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO. Liu 2023 e 2024, coletivamente, fundamentam as duas extensões por testes. |
| C010 | `sections/01_background_related_work.tex:13` | `tian2025codehalu`, `dou2026wrongcode`, `lee2025hallucination` | CONFIRMADO. Tian/Dou: estudos de falhas avaliadas por execução; Lee: survey de benchmarks e avaliação dinâmica. |
| C011 | `sections/01_background_related_work.tex:15` | `liu2024evalperf`, `kowalczuk2027codetrans`, `patcas2026codequality`, `huang2024effibench` | CONFIRMADO. Liu/Huang: desempenho; Kowalczuk: correção de traduções; Patcas: reparos e preservação comportamental por suíte executada. |
| C012 | `sections/01_background_related_work.tex:26` | `tong2024codejudge`, `jin2026reviewers`, `zhan2026judge` | CONFIRMADO. Tong: raciocínio estruturado/conservadorismo; Jin: falsas rejeições; Zhan: apresentação da evidência. |
| C013 | `sections/01_background_related_work.tex:33` | `hu2022lora`, `dettmers2023qlora` | CONFIRMADO. Hu: baixo posto/eficiência de adaptação; Dettmers: adaptação quantizada econômica. |
| C014 | `sections/01_background_related_work.tex:34` | `akiba2019optuna` | CONFIRMADO. Optuna permite busca reprodutível; documentação explicita condições e não promete determinismo universal. |
| C015 | `sections/01_background_related_work.tex:35` | `andriushchenko2026efficient` | CONFIRMADO. Andriushchenko: detector especializado e localização, sem equipará-lo ao protocolo de quatro rótulos. |
| C016 | `sections/01_background_related_work.tex:38` | `hsieh2023distilling` | CONFIRMADO. Hsieh: explicações como supervisão adicional; benefício local de rationale não é afirmado. |
| C017 | `sections/01_background_related_work.tex:49` | `pythoncompile`, `microsoftpyright` | CONFIRMADO. Python: compilabilidade; Pyright: tipos e análise estática. Componentes distribuídos no grupo. |
| C018 | `sections/01_background_related_work.tex:52` | `dolcetti2026feedback` | CONFIRMADO. Dolcetti: workflow iterativo com análise estática, julgamento e reparo. |
| C019 | `sections/01_background_related_work.tex:53` | `chen2024selfdebug` | CONFIRMADO. Chen: melhora por execução/explicação em protocolos específicos. |
| C020 | `sections/02_methodology.tex:10` | `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO. Chen/Austin: tarefas originais; Liu 2023/2024: conjuntos ampliados. Contagens locais são dados do estudo. |
| C021 | `sections/03_experimental_setup.tex:65` | `gemmateam2025gemma3`, `gemmateam2026gemma4` | CONFIRMADO. Relatórios oficiais identificam Gemma 3 e Gemma 4 e seus tamanhos/designações. |
| C022 | `sections/03_experimental_setup.tex:66` | `openai2025gptoss` | CONFIRMADO. Identidade GPT-OSS; tamanho nominal 20B permitido pela legenda. |
| C023 | `sections/03_experimental_setup.tex:67` | `rastogi2025devstral`, `mistralai2025devstral2` | CONFIRMADO. Rastogi identifica família Devstral; release Mistral identifica Small 2 24B. |
| C024 | `sections/03_experimental_setup.tex:68` | `zai2026glm47flash` | CONFIRMADO. Card GLM e resumo oficial confirmam modelo e ano 2026. |
| C025 | `sections/03_experimental_setup.tex:68` | `meta2026museglimmer` | CONFIRMADO. Card oficial Muse Glimmer, instituição e tamanho nominal 30B. |
| C026 | `sections/03_experimental_setup.tex:69` | `ornithteam2026ornith15` | CONFIRMADO. Release Ornith identifica a versão 1.5 e escala 35B. |
| C027 | `sections/03_experimental_setup.tex:69` | `hui2024qwen25coder` | CONFIRMADO. Relatório Qwen2.5-Coder identifica escalas 7B e 32B. |
| C028 | `sections/03_experimental_setup.tex:70` | `qwenteam2026qwen38` | CONFIRMADO. Card oficial exato Qwen3.8-27B, com revision arquivada. |
| C029 | `sections/03_experimental_setup.tex:71` | `qwenteam2025qwen3coder30b` | CONFIRMADO. Card oficial exato Qwen3-Coder-30B-A3B-Instruct, com revision arquivada. |
| C030 | `sections/03_experimental_setup.tex:72` | `deepseekai2026deepseekv41flash` | CONFIRMADO. DeepSeek V4.1 Flash; legenda define 552B como backbone. |
| C031 | `sections/03_experimental_setup.tex:73` | `xiaomimimo2026mimov26flash` | CONFIRMADO. Card público MiMo Flash-RL é explicitamente distinguido do alias hospedado. |
| C032 | `sections/03_experimental_setup.tex:77` | `giagnorio2026quantization` | CONFIRMADO. Giagnorio avaliou quantização 4-bit para geração; só esse precedente é atribuído. |
| C033 | `sections/03_experimental_setup.tex:95` | `chen2021humaneval`, `austin2021mbpp`, `liu2023evalplus`, `liu2024evalperf` | CONFIRMADO. Fontes originais e EvalPlus cobrem origem das tarefas e versões ampliadas; prompts concretos são o método local. |
| C034 | `sections/03_experimental_setup.tex:140` | `dettmers2023qlora`, `hu2022lora` | CONFIRMADO. QLoRA: 4-bit/NF4 e adaptadores; LoRA: mecanismo de baixo posto. |
| C035 | `sections/03_experimental_setup.tex:144` | `akiba2019optuna` | CONFIRMADO. Optuna/TPE como método; espaço de busca e contagens de trials são resultados locais. |

A soma das chaves nas 35 linhas é 57. Não se exige que cada uma dessas 57 associações, isoladamente, sustente todos os componentes da frase agrupada.

## Limites de interpretação preservados

A frase introdutória “What they do not establish jointly...” foi lida como síntese do conjunto finito de obras imediatamente discutidas e como motivação do desenho conjunto. Não a transformo em resultado de uma busca exaustiva nem em prova de que inexiste qualquer trabalho semelhante em toda a literatura. Nos trabalhos lidos, os componentes e as populações diferem: localização por linha/representações internas, NLP com rationales, avaliação de patches, geração/avaliação/reparo em C e self-debugging com execução. O manuscrito não precisa acrescentar uma pretensão universal para apresentar sua combinação de condições.

Optuna “supports reproducible” é uma afirmação de capacidade sustentada pela FAQ, sujeita a seed, comportamento do objetivo e condições de paralelismo; não certifica repetição determinística de todo treino. Analogamente, fontes de modelos identificam produtos e designações: a redação atual não é uma prova causal de efeito de tamanho nem uma certificação de revision oculta de provedores.

**Questões de grupo bloqueantes: nenhuma. Referências rejeitadas nesta reconferência: zero.** O arquivo `final_skeptic_checks.json` contém exatamente os 36 registros atuais, sem chaves históricas removidas.

## Estado auditado

Hashes SHA-256 calculados diretamente dos arquivos finais, sem depender dos campos de entradas potencialmente antigos de `inventory.json`:

| Arquivo | SHA-256 |
|---|---|
| `main.tex` | `e0df93dec0c217452acd805ebc715f4d57eb18a45b8219b0fffa5c0c88c48ce9` |
| `sections/00_introduction.tex` | `1828f6da6a3d22c5e3898901784b9ef208ddb09c9d21784db6d2535d51a30128` |
| `sections/01_background_related_work.tex` | `697000759a6d446c86cc6dc19059124fe149cbc968ae987307683b475a1a7fd8` |
| `sections/02_methodology.tex` | `662dbab6befaf282512de8d58740b08a212d7dd939de2e9d6ffc679ce7a0c0ef` |
| `sections/03_experimental_setup.tex` | `52c19e759b986a239295f0063e51db54af44c3c637cfea92cb17931cd3c15828` |
| `sections/04_results_rq1.tex` | `82e75e07f6fe77381eab63c1217fb4859c7cdb79d77adc294e8e7bdd3a5bc476` |
| `sections/05_results_rq2.tex` | `bff01afa9539877f8d753e4ee10690e6ded5b6a17093db7c0a94b4e24c5c1db5` |
| `sections/06_results_rq3.tex` | `ac11450282573560e2ebb5dced1515361c46ffe14017f58f0727bcc8ad5f7756` |
| `sections/08_threats_to_validity.tex` | `9ee1246c4032762f3ccd7bd32f29f4f49115a0775a1753c0f9dd1b56b30ae432` |
| `sections/09_conclusion.tex` | `db1425ca49c2ab5b18affe27e7cc546b441d9a99c3a3b585dfb8d28cf78f6cd9` |
| `refs.bib` | `684093127b6b3146abdc5c3808f5d20200acde6c3bf54e1b42e0e988df31b613` |

