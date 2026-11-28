# HalluCodeDetection: guia completo de implementação

**Especificação para o agente executor.** Leitura do checkout `2744923`, ramo `evalplus`, em 28/11/2026. Destino: <https://github.com/rubdelima/HalluCodeDetection>, o repositório informado no artigo.

Este documento substitui o guia preliminar. Define a arquitetura, os arquivos, seus contratos, o trabalho dos agentes e as condições de conclusão. Os caminhos identificados como **origem** pertencem ao projeto pesquisado; a **árvore proposta** e os comandos novos são requisitos de entrega, não funcionalidades já existentes.

**Instrução ao agente que recebe este arquivo:** sua tarefa é implementar e testar o repositório descrito aqui, na máquina em que você recebeu o guia. O usuário já escolheu este documento como especificação de execução. Comece pela preparação da seção 17 e prossiga até os critérios finais; não devolva apenas outro plano, esqueletos ou uma solicitação rotineira de autorização para começar. Preserve artigo, dados congelados, modelos existentes e histórico; não publique no remoto sem instrução para publicação.

**Ambiente de execução:** o autor entregará este guia a um agente em um computador com capacidade para executar os modelos. Faça a implementação e os testes nesse ambiente. Não use como restrição informações sobre a máquina na qual o documento foi escrito. Perfis pequenos reduzem o custo da verificação funcional e não representam um teto de hardware. Nenhum modelo está incluído no guia ou deverá ser distribuído pelo repositório.

**Fronteira do artigo:** o paper serve exclusivamente como fonte para entender quais operações e resultados o código deve representar. Não editar o paper e não incluí-lo no produto de código. Não transportar LaTeX, PDF, bibliografia, template, figuras prontas do manuscrito, pacote Overleaf ou histórico de revisão. A única ponte pública necessária é documentação curta que indique como encontrar no repositório os experimentos e resultados discutidos no artigo.

## 1. Produto final e decisões

O repositório deve permitir gerar e executar código, produzir justificativas, dividir os dados, treinar detectores, realizar classificação sem/com ferramentas, executar análise estática e revisar gerações nos protocolos individual e Developer/Analyzer. Também deve preservar os cálculos científicos necessários para trabalhar com as respostas existentes.

O autor quer dados disponíveis em arquivos, acessíveis diretamente. **Não construir uma infraestrutura de verificação de dados:** nenhum portal, catálogo de manifests, comando de certificação do corpus, plataforma de auditoria ou bateria obrigatória de aprovação dos arquivos para abri-los. Validação das entradas que o programa consome e testes dos algoritmos são responsabilidades normais do software e permanecem no escopo.

| Tema | Decisão |
|---|---|
| Guia | Este arquivo na raiz; não em `sqj/guia/`. |
| Etapas | Nomes curtos por atividade, até duas palavras; evitar organização pública por `phase1` etc. |
| Módulos | Até 200 linhas físicas por arquivo de código, incluindo testes e scripts. |
| Configuração | YAMLs completos, portáveis e consumidos de fato pelo programa. |
| Dados brutos | Arquivos `.tar.gz` versionados em `data/raw/`. |
| Processados | Todo o conteúdo de `data/processed/` ignorado; sem `.gitkeep`, README ou exceções. |
| Pesos | Nenhum modelo, adapter ou checkpoint no Git ou nos pacotes de dados. |
| Interface | CLI e painel Rich único; também funcionar sem terminal interativo. |
| Diagnóstico | Logs detalhados de cada operação em saídas locais ignoradas. |
| Teste real | Exemplos pequenos de todas as operações, incluindo treino, salvamento, recarga e inferência. |
| LLMs | Não exigir igualdade textual nem de pontuação em novas inferências. |
| Paralelismo | Equipe de implementação em ondas; uso da GPU em fila exclusiva. |
| Encerramento | Código integrado e testes executados, não apenas compilação ou mocks. |

Não devolver ao autor perguntas sobre como dividir módulos, quais exemplos pequenos escolher ou como coordenar agentes: este guia resolve essas escolhas. Uma dependência realmente indisponível precisa ser descrita com precisão, sem simular aprovação.

## 2. Leitura técnica do projeto atual

### 2.1. Fontes utilizadas

- `sqj/main.tex`, `sqj/sections/02_methodology.tex` e `03_experimental_setup.tex`: desenho atual, entradas e condições.
- `sqj/tables/` e seções de resultados: métricas, populações e unidades de análise.
- `main.py`, `src/`, testes e YAMLs: implementação e parâmetros declarados.
- `data/results/evalplus/`: observações existentes, com diferentes coletas que não podem ser misturadas.
- `analysis/supervisor_feedback_existing_data/`, `analysis/rq2_evidence_investigation/` e `analysis/rq3_writing/`: cálculos e exibições da versão SQJ.
- `scripts/run_statistical_analysis.py`: implementação histórica; não presumir que produz todas as tabelas atuais.
- `AGENTS.md`: regras de preservação e operação, distinguindo instruções atuais de contexto de versões antigas.

O artigo SQJ atual tem três RQs: detectores gerais, especialização e ferramentas/feedback/revisão. A CLI antiga tem sete atividades; seus números não são os números das RQs atuais.

### 2.2. Onde a refatoração é necessária

Contagem física na revisão inspecionada:

| Origem | Linhas | Responsabilidades a separar |
|---|---:|---|
| `src/models/base.py` | 552 | Transporte, mensagens, parsing e serviços de inferência. |
| `src/models/prompts.py` | 233 | Prompts de geração, professor, detector e agentes. |
| `src/evaluations/classify.py` | 415 | Recuperação, adaptação, subprocesso, comparação e rótulos. |
| `src/static_analysis/tools.py` | 387 | Registro, execução e parsers de seis ferramentas. |
| `src/core/ui.py` | 266 | Menu, streaming, tabelas e progresso. |
| `src/dataset/judge_dataset.py` | 286 | Join, amostragem, split e balanceamento. |
| `src/phase6/run.py` | 604 | Ciclos, protocolos, persistência, interface e resumos. |
| `src/phase7/run.py` | 301 | Seleção, ferramentas e detecção compartilhável. |
| `src/training/runner.py` | 301 | Carregamento, treino, validação e seleção. |
| `src/evaluations/run.py` | 350 | Inferência, retomada, métricas e interface. |
| `scripts/run_statistical_analysis.py` | 808 | Entradas, coortes e análises de diferentes perguntas. |

Há duplicação de seleção de modelos, construção da fonte candidata, parsing, retomada e atualização visual. A solução é extrair responsabilidades reais, não criar `utils.py` gigantesco, `part1.py`/`part2.py` ou um framework genérico de fases.

### 2.3. Diferenças que precisam ficar explícitas

| Achado | Evidência de origem | Consequência para o executor |
|---|---|---|
| O artigo descreve professores recebendo detalhes de execução; o prompt inspecionado fornece nomes dos rótulos. | `sqj/sections/03_experimental_setup.tex:60`; `src/models/prompts.py:157`; `src/models/base.py:260`. | Preservar o prompt efetivamente implementado. Adicionar traces/inputs seria mudança experimental, não refatoração. Registrar a divergência para decisão científica separada. |
| A narrativa diz que extração não adiciona indentação/instruções; o construtor atual adapta o corpo e pode inserir `pass` para corpo vazio. | `sqj/sections/02_methodology.tex`; `src/evaluations/classify.py:43`, `:66`. | Separar extração e adaptação; caracterizar o comportamento atual antes de mover. Não relabelar dados. |
| Configuração base menciona coleta de temperatura zero, mas o loader de treino lê o arquivo histórico de `results_dir`. | `config.yaml:132`; `src/dataset/judge_dataset.py:234`. | YAML novo aponta para arquivo concreto. Não inferir a configuração da coleta por uma edição posterior no YAML. |
| Há taxonomia alternativa com sete desfechos. | `src/dataset/taxonomy.py`; `tests/test_taxonomy_v2.py`. | Não substituir silenciosamente o alvo multilabel de quatro labels do estudo atual. |
| HF atual ignora efetivamente a temperatura e força geração determinística. | `src/models/gemma.py:28`; `src/models/loading.py`. | Expor opções por backend, preservando o perfil histórico. Não prometer parâmetros idênticos entre provedores. |
| Logging é inicializado apenas na geração e não troca destino quando já há handlers. | `src/core/log.py:13`; `src/dataset/build.py:133`. | Criar sessão de logs para qualquer comando, com abertura e fechamento explícitos. |

Esses achados não autorizam alterar o texto científico nesta tarefa. No código novo, corrigir infraestrutura e tipos sem inventar equivalência de um procedimento científico diferente.

## 3. Organização das atividades

| Nome | Função | Entradas principais |
|---|---|---|
| `01_generation` | Geração e avaliação executável | Tarefas e gerador. |
| `02_rationales` | Justificativas para supervisão | Candidatos e labels de execução. |
| `03_training` | Especialização | Exemplos supervisionados e split por tarefa. |
| `04_detection` | Detecção sem ferramentas | Candidatos originais de teste. |
| `05_static` | Compilação e análise estática | Fonte candidata reconstruída. |
| `06_feedback` | Detecção com diagnósticos | Mesmos candidatos originais e ferramentas. |
| `07_revision` | Geração e revisão individual/dupla | Tarefas, modelos e feedback estático. |
| `08_statistics` | Cálculos científicos | Resultados armazenados; sem nova inferência. |

A numeração orienta a leitura, não impõe uma pipeline serial. Detecção e estática compartilham candidatos; revisão cria outra população. Os agentes experimentais Developer/Analyzer são diferentes dos subagentes de engenharia que implementarão o repositório.

## 4. Árvore proposta e responsabilidade dos arquivos

Os comentários definem o conteúdo de cada arquivo. `__init__.py` pequenos ou vazios foram omitidos. Nenhum módulo deve ser criado apenas para preencher uma pasta. Os arquivos opcionais preservam capacidades existentes; não são dependências obrigatórias para as demais operações.

```text
HalluCodeDetection/
├── README.md                         # instalação, dados e comandos essenciais
├── AGENTS.md                         # manutenção e limites do projeto novo
├── GUIA_REPOSITORIO.md                # esta especificação de implementação
├── pyproject.toml                    # pacote, entry point, extras e ferramentas
├── uv.lock                           # dependências resolvidas e testadas
├── .gitignore                        # processados, runs, modelos, segredos e caches
├── .env.example                      # nomes de variáveis, sem valores reais
├── .github/workflows/tests.yml       # qualidade/testes CPU, sem baixar pesos
├── configs/
│   ├── base.yaml                     # defaults compartilhados e caminhos portáveis
│   ├── models.yaml                   # IDs estáveis e referências dos modelos
│   ├── experiments/
│   │   ├── 01_generation.yaml         # condição científica original
│   │   ├── 02_rationales.yaml         # professores e supervisão
│   │   ├── 03_training.yaml           # especialização original
│   │   ├── 03_weighted.yaml           # loss com peso em tokens de classe
│   │   ├── 03_balanced.yaml           # balanceamento apenas do treino
│   │   ├── 03_accuracy.yaml           # repetição isolada orientada à accuracy
│   │   ├── 04_detection.yaml          # seleção de condições de detecção
│   │   ├── 05_static.yaml             # ferramentas e regras de diagnóstico
│   │   ├── 06_feedback.yaml           # detecção com bloco adicional
│   │   ├── 07_single.yaml             # revisão individual
│   │   └── 07_dual.yaml               # Developer/Analyzer
│   └── smoke/
│       ├── base.yaml                 # exemplos curtos e concorrência local 1
│       ├── 01_generation.yaml         # duas tarefas reais
│       ├── 02_rationales.yaml         # poucas justificativas
│       ├── 03_training.yaml           # base HF configurada, poucos passos
│       ├── 03_search.yaml             # um trial real e prova de retomada
│       ├── 04_detection.yaml          # poucas amostras sem vazamento
│       ├── 05_static.yaml             # compile/Pyright reais
│       ├── 06_feedback.yaml           # detecção com ferramentas
│       ├── 07_single.yaml             # até dois ciclos individuais
│       └── 07_dual.yaml               # até dois ciclos de dois papéis
├── data/
│   ├── raw/
│   │   ├── 01_generation.tar.gz       # candidatos originais selecionados
│   │   ├── 02_rationales.tar.gz       # justificativas existentes
│   │   ├── 03_training.tar.gz         # registros de busca, sem pesos
│   │   ├── 04_detection.tar.gz        # julgamentos sem ferramentas
│   │   ├── 05_static.tar.gz           # diagnósticos utilizados
│   │   ├── 06_feedback.tar.gz         # julgamentos com ferramentas
│   │   └── 07_revision.tar.gz         # ciclos dos protocolos e insumos usados
│   └── processed/                    # criada em execução; tudo ignorado
├── src/hallucode/
│   ├── __main__.py                   # python -m hallucode
│   ├── cli.py                        # argumentos/subcomandos, sem ciência
│   ├── application.py                # monta as dependências da operação
│   ├── config/
│   │   ├── load.py                   # YAML, extends, merge, ciclos e caminhos
│   │   ├── common.py                 # caminhos, execução, recursos e interface
│   │   ├── models.py                 # catálogo e opções por backend
│   │   ├── data.py                   # entradas, amostragem e split
│   │   ├── training.py               # LoRA/QLoRA, busca e retenção
│   │   └── experiments.py            # geração, detecção, estática e revisão
│   ├── domain/
│   │   ├── tasks.py                  # tarefa pública e dados do oracle separados
│   │   ├── candidates.py             # candidato, labels e resultado executado
│   │   ├── judgments.py              # justificativa, previsão e parsing
│   │   ├── diagnostics.py            # achados e feedback composto
│   │   ├── revisions.py              # decisão, ciclo e resultado final
│   │   └── training.py               # parâmetros concretos e resultado de trial
│   ├── storage/
│   │   ├── jsonl.py                  # leitura iterativa e escrita serializada
│   │   ├── resume.py                 # chaves, pendências e retry de linhas falhas
│   │   └── legacy.py                 # tradução dos formatos existentes
│   ├── runtime/
│   │   ├── context.py                # ciclo de vida, cancelamento e recursos
│   │   ├── scheduling.py             # concorrência limitada e escritor único
│   │   └── retry.py                  # retry transitório limitado
│   ├── observability/
│   │   ├── events.py                 # eventos pequenos e tipados
│   │   ├── state.py                  # estado visual derivado dos eventos
│   │   ├── logging.py                # fila, arquivo, níveis e sanitização
│   │   ├── dashboard.py              # Rich Live único e modo sem TTY
│   │   └── tables.py                 # renderização comum de métricas/status
│   ├── providers/
│   │   ├── protocol.py               # Message/Request/Response e contrato
│   │   ├── registry.py               # ID estável -> adaptador configurado
│   │   ├── ollama.py                 # transporte e normalização do streaming
│   │   ├── huggingface.py            # geração HF com adapter opcional
│   │   ├── hf_loading.py             # tokenizer, classe do modelo e quantização
│   │   └── opencode.py               # HTTP hospedado e erros normalizados
│   ├── prompts/
│   │   ├── generation.py             # mensagens da geração inicial
│   │   ├── rationales.py             # tarefa/código/supervisão do professor
│   │   ├── detection.py              # núcleo único, com/sem bloco de ferramentas
│   │   └── revision.py               # self-review, Developer e Analyzer
│   ├── parsing/
│   │   ├── code.py                   # recuperação textual, sem executar
│   │   ├── judgments.py              # JSON de labels/justificativas
│   │   └── reviews.py                # submit/revise e substituição de código
│   ├── datasets/
│   │   ├── benchmarks.py             # HumanEval+/MBPP+ e seleção de tarefas
│   │   ├── records.py                # joins e amostragem preservando ordem
│   │   ├── split.py                  # agrupamento determinístico por task_id
│   │   ├── balance.py                # downsampling só do treino
│   │   └── views.py                  # candidatos únicos e registros por professor
│   ├── oracle/
│   │   ├── candidate.py              # adapta corpo/assinatura explicitamente
│   │   ├── runner.py                 # compilação e processo com timeout
│   │   ├── worker.py                 # execução no subprocesso, sem UI
│   │   ├── matching.py               # tolerâncias e comparações do benchmark
│   │   └── outcomes.py               # resultado -> labels/evidências
│   ├── generation/
│   │   └── run.py                    # tarefa -> geração -> oracle -> arquivo
│   ├── rationales/
│   │   └── run.py                    # candidato -> professor -> justificativa
│   ├── detection/
│   │   ├── run.py                    # executor comum sem/com feedback
│   │   └── requests.py               # somente entradas autorizadas no prompt
│   ├── tools/
│   │   ├── protocol.py               # contrato da ferramenta e resultado
│   │   ├── process.py                # subprocessos e temporários
│   │   ├── compile.py                # compile(), sem executar/importar candidato
│   │   ├── pyright.py                # chamada JSON e mapeamento de regras
│   │   ├── feedback.py               # compile -> Pyright e bloco textual único
│   │   ├── run.py                    # análise em lote
│   │   ├── ruff.py                   # integração opcional e parser
│   │   ├── pylint.py                 # integração opcional e parser
│   │   ├── semgrep.py                # integração opcional e parser
│   │   ├── crosshair.py              # integração opcional e limites
│   │   └── semgrep.yml               # regras utilizadas
│   ├── revision/
│   │   ├── run.py                    # tarefas/modelos, persistência e oracle final
│   │   ├── engine.py                 # estados, ciclos e condição de parada
│   │   ├── single.py                 # protocolo individual
│   │   ├── dual.py                   # Developer/Analyzer
│   │   └── history.py                # históricos independentes por tarefa/papel
│   ├── training/
│   │   ├── run.py                    # coordena treino único ou estudo
│   │   ├── examples.py               # conversa de SFT e target
│   │   ├── adapters.py               # LoRA/QLoRA e parâmetros treináveis
│   │   ├── loss.py                   # causal loss e ponderação opcional
│   │   ├── trainer.py                # SFTConfig, SFTTrainer e callbacks
│   │   ├── validation.py             # inferência/seleção só na validação
│   │   ├── search.py                 # TPE, ask/tell e retomada
│   │   ├── objective.py              # ciclo de um trial
│   │   ├── checkpoints.py            # save/reload de adapter; merge opcional
│   │   └── retention.py              # seleção e limpeza confinada
│   └── metrics/
│       ├── multilabel.py             # TP/FP/FN/TN, macro e exact-set
│       ├── alerts.py                 # alerta, false alarm, miss, informedness
│       └── aggregation.py            # regras de maiorias distintas
├── analysis/
│   ├── inputs.py                     # abre caminhos explícitos, sem GPU
│   ├── cohorts.py                    # seleção e pareamento científico
│   ├── bootstrap.py                  # reamostragem por tarefa
│   ├── rq1.py                        # detectores gerais e always-Correct
│   ├── rq2.py                        # especialização e transições
│   ├── static.py                     # ferramentas e grupos de diagnóstico
│   ├── feedback.py                   # antes/depois e sensibilidade
│   ├── revision.py                   # inicial/final por protocolo
│   ├── export.py                     # CSV/JSON; arredondar só na saída
│   └── figures.py                    # figuras necessárias, dividir se crescer
├── tests/
│   ├── conftest.py                   # fixtures e dependências simuladas pequenas
│   ├── fixtures/
│   │   ├── tasks.jsonl               # tarefas sintéticas de contrato
│   │   ├── judgments.jsonl           # respostas e casos de agregação
│   │   ├── tool_outputs.json         # saídas reduzidas de ferramentas
│   │   └── training.jsonl            # exemplos curtos de treino/val/teste
│   ├── test_config.py                # merge, ciclos, caminhos e erros
│   ├── test_storage.py               # resume, retry, escrita e interrupção
│   ├── test_providers.py             # contratos sem rede paga
│   ├── test_prompts.py               # conteúdo e ausência de vazamento
│   ├── test_parsing.py               # JSON, labels, fences e review
│   ├── test_datasets.py              # joins, split e balanceamento
│   ├── test_oracle.py                # execução real pequena e timeout
│   ├── test_detection.py             # serviço comum sem/com feedback
│   ├── test_tools.py                 # parsers e compile/Pyright
│   ├── test_revision_single.py       # transições individuais
│   ├── test_revision_dual.py         # papéis, históricos e último ciclo
│   ├── test_training.py              # formatação e loss numérica
│   ├── test_search.py                # Optuna e retenção isolada
│   ├── test_metrics.py               # respostas calculadas à mão
│   ├── test_analysis.py              # pares e bootstrap pequeno
│   ├── test_observability.py         # eventos, logs e sem TTY
│   ├── test_structure.py             # limite de linhas e imports básicos
│   └── integration/
│       ├── test_ollama.py            # chamadas locais reais
│       ├── test_hf_training.py       # treino -> adapter -> reload -> geração
│       ├── test_static.py            # executáveis reais
│       ├── test_hosted.py            # uma chamada opt-in, nunca automática
│       └── test_smoke.py             # operações locais encadeadas
├── docs/
│   ├── architecture.md               # contratos públicos e fluxo
│   ├── data.md                       # conteúdo dos pacotes e abertura
│   ├── models.md                     # referências e obtenção dos modelos
│   ├── experiments.md                # YAMLs científicos e diferenças do smoke
│   ├── results.md                    # mapa artigo -> operações/dados/resultados, sem copiar o paper
│   └── implementation.md             # relatório final dos testes executados
└── runs/                             # ignorado: saídas, logs, adapters e estudos
```

Esta árvore é a base de implementação, não obrigação de criar centenas de wrappers vazios. Se um arquivo exceder 200 linhas, dividir por responsabilidade, atualizar a árvore na documentação e manter os contratos. Não remover capacidades para caber no limite.

## 5. Camadas e reuso

Dependências permitidas:

```text
cli -> application -> serviços das atividades
serviços -> domain + interfaces + storage + eventos
providers/tools -> bibliotecas externas e tipos compartilhados
training -> datasets + hf_loading + métricas
analysis -> leitores + métricas; nunca treinamento ou serviços de LLM
observability -> eventos/estado; nunca executores científicos
domain/config -> tipos leves; sem GPU, Rich ou chamadas de rede
```

Regras de projeto:

1. `--help`, import do pacote e leitura de JSONL não carregam Torch/TRL/bitsandbytes.
2. O provider recebe mensagens, não o dataset, a referência ou o painel.
3. Prompts são funções puras, separados do transporte e do parsing.
4. O serviço de detecção recebe `feedback=None` ou diagnósticos. Não duplicar o executor de avaliação para implementar feedback.
5. Compilação/Pyright são um único serviço compartilhado por estática, detecção assistida e revisão.
6. Uma implementação de recuperação/adaptação produz a fonte usada por ferramentas e oracle; o detector pode continuar lendo a resposta entregue conforme o contrato histórico.
7. Métricas são funções puras reutilizadas pela UI, validação e análise; o renderer não recalcula F1.
8. Persistência, retomada e seleção de modelos têm uma implementação compartilhada por atividade, com chave específica passada explicitamente.
9. Serviços recebem dependências por argumento. Substituir um backend por objeto de teste não requer alterar globais.
10. Preferir composição e funções pequenas. Não introduzir BasePhase/BasePipeline, event bus distribuído, servidor web, banco geral de resultados ou plugin dinâmico sem uma necessidade real.

## 6. Limite de 200 linhas e equivalência

Contar todas as linhas físicas de arquivos de código, incluindo testes, comentários e docstrings. Não minificar, juntar instruções com `;`, usar `exec` ou esconder programas em strings para contornar o limite. Markdown e YAML não estão sujeitos ao teto, mas não devem carregar lógica Python disfarçada.

Procedimento para cada monólito:

1. Listar funções públicas, efeitos de arquivo e dependências.
2. Caracterizar os limites que serão movidos: mensagem, parsing, fonte candidata, resultado, chave de retomada e contagens.
3. Extrair primeiro funções puras, mantendo comportamento nas entradas caracterizadas.
4. Separar I/O, interface e cálculo; mover a orquestração por último.
5. Atualizar consumidores e retirar a implementação duplicada.
6. Testar o comportamento afetado e o limite físico antes de integrar.

Não exigir igualdade literal de novas respostas de LLM. Exigir igualdade de prompts caracterizados, parsing determinístico, split, construção do candidato, contagens e política de retomada quando a entrada é a mesma.

Exemplo: `BaseModelHandler` se divide em providers, prompts, parsing e serviços. Não criar uma classe base com cinquenta métodos vazios. O contrato de transporte pode ser um `Protocol` com `generate(request) -> response` e `close()`; streaming normalizado pode emitir eventos opcionais.

Exemplo: o harness embutido vira subprocesso real com `oracle/worker.py`, comparação em `matching.py` e classificação em `outcomes.py`. Preservar tolerâncias numéricas e particularidades MBPP. Se o comparador crescer, separar regras numéricas de regras específicas do benchmark; não omiti-las.

Uma função recebe os campos de que precisa, não sempre o objeto global de configuração. Imports tardios ficam nas fronteiras das dependências opcionais pesadas; não devem esconder dependências circulares.


## 7. Dados brutos, extração e formato novo

### 7.1. Arquivos concretos para selecionar

| Pacote | Origem encontrada em `data/results/evalplus/` | Conteúdo |
|---|---|---|
| `01_generation.tar.gz` | `dataset_base.json` | 6.193 candidatos, 11 geradores, 563 tarefas; JSONL apesar do sufixo. |
| `02_rationales.tar.gz` | `judge/dataset_judge.jsonl` | 18.579 linhas de professores. |
| `03_training.tar.gz` | `trained_models.jsonl`, estudos SQLite disponíveis e parâmetros utilizados | Registros de busca e seleção; nenhum peso. |
| `04_detection.tar.gz` | `evaluation_results.jsonl` | 74.580 julgamentos de 20 detectores. |
| `05_static.tar.gz` | `phase5/static_analysis_results.jsonl` | 37.158 linhas: seis ferramentas × 6.193 candidatos. |
| `06_feedback.tar.gz` | `phase7_local_tools/classification_with_tools.jsonl` e `phase7/classification_with_tools.jsonl` | 22.374 linhas locais e 2.486 hospedadas. |
| `07_revision.tar.gz` | `phase6_local_tools_legacy_direct/generation_with_tools.jsonl` e `phase6_local_agentic/generation_with_tools.jsonl` | 6.193 registros por protocolo, incluindo ciclos. |

Incluir também os insumos mínimos já calculados que a análise realmente utiliza: relação histórica `sample_index`→candidato, partição por tarefa e resultados retrospectivos do primeiro candidato da revisão. Isso são dados necessários para ler os resultados, não uma plataforma de auditoria.

O corpus de candidatos não traz necessariamente o enunciado completo. Incluir no pacote de geração um arquivo comum `original/tasks.jsonl` com as especificações públicas das tarefas utilizadas: IDs, enunciado, assinatura, entry point e modo de completion. Isso permite ler/treinar/classificar a partir dos arquivos sem um download implícito só para recuperar o prompt. Identificar a versão do benchmark no YAML/documentação. As entradas e soluções do oracle são carregadas separadamente por EvalPlus compatível; nunca entram nessa visão pública passada ao detector. Se o snapshot histórico do enunciado não estiver disponível, não afirmar identidade textual com uma versão nova obtida depois.

Os arquivos de revisão não contêm, por si só, o resultado retrospectivo do candidato inicial. Para calcular o contraste inicial/final sem executar novamente os testes, incluir os resultados correspondentes de `analysis/rq3_evidence_investigation/revision/RQ3-revision-effects.csv`, ou sua representação mínima fiel. A tabela agregada do artigo não substitui dados pareados por candidato/tarefa.

Há outra coleta de 6.193 candidatos em `phase1_temp0/ollama/dataset_base.json`, suas análises estáticas e baselines hospedados separados. Só publicar essas coletas se houver experimentos oferecidos que as consumam, em arquivos separados. Não substituir o corpus antigo pelo de temperatura zero nem misturar ambos para completar contagens. MiMo V2.5 e V2.6 também permanecem condições diferentes.

`trained_models.jsonl` contém 21 registros e não comprova sozinho os 54 trials descritos no artigo. Incluir os registros disponíveis efetivamente utilizados pela seleção; documentar a ausência de estados externos sem inventar um SQLite completo. O SSD original não pode ser tratado como montado ou incluído só porque há um caminho no YAML.

O arquivo de detecção tem aproximadamente 86,1 MiB; uma compactação gzip anteriormente medida produziu 10.485.512 bytes. Medir os pacotes reais antes de publicá-los. Não criar multipartes, LFS ou dependência de armazenamento externo sem necessidade demonstrada pelo tamanho final.

### 7.2. Conteúdo da extração

Estrutura proposta dentro dos pacotes, relativa a `data/processed/`:

```text
original/candidates.jsonl
original/tasks.jsonl
original/rationales.jsonl
original/task_splits.json
original/sample_indices.csv
training/trials.jsonl
training/studies/*.db                 # apenas estudos disponíveis selecionados
detection/judgments.jsonl
static/diagnostics.jsonl
feedback/local.jsonl
feedback/hosted.jsonl
revision/single.jsonl
revision/dual.jsonl
revision/initial_outcomes.csv
```

Os arquivos de identidade e partição são pequenos dados de entrada, não manifests ou relatórios de validação. `task_splits.json` relaciona cada task_id a train, validation ou test; não contém apenas a lista de teste.

Abertura documentada, sem ferramenta própria:

```bash
mkdir -p data/processed
tar -xzf data/raw/01_generation.tar.gz -C data/processed
```

Documentar os demais pacotes e os arquivos que cada operação exige. A pessoa pode abrir JSONL/CSV diretamente. O leitor informa caminho e linha quando não consegue consumir uma entrada; não pede um certificado prévio dos dados.

### 7.3. Campos essenciais

Preferir compactar os arquivos históricos selecionados preservando seus campos. A redução de metadados deve orientar principalmente o formato novo, evitando uma migração destrutiva desnecessária.

| Tipo | Manter no formato novo | Não repetir por padrão |
|---|---|---|
| Candidato | ID, tarefa, gerador, resposta entregue, referência e evidências usadas. | Horário de inferência, nome `v1/v2/final`, caminho pessoal e YAML inteiro por linha. |
| Justificativa | Candidato, professor, label, explicação e status. | Cópias completas da tarefa/código quando há vínculo explícito. |
| Detecção | Candidato, detector, índice da resposta, labels previstas, parsing/erro e resposta necessária à inspeção. | Campos deriváveis como `correct` obrigatório novo; pensamentos sem consumidor. |
| Ferramenta | Candidato, ferramenta, achados, status, tempo se utilizado. | Versão e comando repetidos em milhares de linhas quando são únicos no experimento. |
| Feedback | Candidato, detector, previsão e diagnóstico fornecido ou vínculo inequívoco com ele. | Testes, labels verdadeiras e racional do professor no pedido ao detector. |
| Revisão | Protocolo, tarefa, modelo, códigos inicial/final, ciclos, diagnósticos, decisões e resultado final. | Cópias idênticas do parecer em campos novos diferentes. |
| Treino | Trial, parâmetros, estado, objetivo e métricas de validação. | Pesos, caminhos absolutos e métrica de teste usada como seleção. |

Não eliminar falhas de inferência como linhas desnecessárias. Não deduplicar candidatos de geradores distintos apenas porque produziram o mesmo texto. Não recalcular Pyright para substituir os diagnósticos históricos que foram mostrados ao modelo. Quando a versão/comando de ferramenta não estiver repetido nas linhas, registrar uma vez no YAML e na documentação do experimento; não perder essa informação nem criar um sistema de manifests para guardá-la.

### 7.4. Git e saídas locais

Regras mínimas de ignorados:

```gitignore
/data/processed/
/runs/
/models/
/checkpoints/
/.cache/
.env
.env.*
!.env.example
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.mypy_cache/
.ruff_cache/
```

O programa cria as pastas locais. Nenhum arquivo dentro de `data/processed/` é versionado, incluindo README e `.gitkeep`. Fixtures pequenas vão em `tests/fixtures/`. Logs, novos resultados, estudos e adapters ficam em `runs/<nome>/`.

Não copiar `.bak`, logs antigos, auditorias, detectores de prosa, ZIPs de revisão, LaTeX, PDFs do paper, bibliografia, templates, figuras prontas do manuscrito, Overleaf, caches e pesos para o pacote novo. Selecionar não significa apagar esses materiais da origem. Não executar `git rm` indiscriminado no projeto atual.

## 8. Contratos de dados e interfaces

### 8.1. Tipos e identidades

| Tipo | Deve conter | Não deve carregar para prompts |
|---|---|---|
| `TaskSpec` | task_id, benchmark, enunciado, assinatura, entry point, modo corpo/completo. | Testes, solução canônica, respostas esperadas. |
| `OracleTask` | TaskSpec + inputs, solução e tolerâncias de execução. | Não passar esse objeto inteiro ao provider. |
| `Candidate` | Identidade, tarefa, gerador, resposta entregue e fonte recuperada quando materializada. | Labels não fazem parte da visão entregue ao detector. |
| `ReferenceOutcome` | Labels, sucesso base/plus, testes corretos/incorretos, exceção/estágio/evidências. | Não entrar em detecção ou revisão. |
| `Prediction` | Detector, candidato, índice da resposta, labels, parsing e resposta bruta útil. | Não preencher usando o resultado esperado. |
| `ToolResult` | Ferramenta, status, diagnósticos estruturados e duração. | Não inferir Correct por ausência de diagnóstico. |
| `RevisionRound` | Número, código analisado, feedback, decisão e parecer. | Não incluir resultados do oracle durante o loop. |
| `TrialResult` | Parâmetros concretos, estado, objetivo, validação e referência do adapter. | Não usar teste para escolher trial. |

Na origem, feedback usa `benchmark:benchmark_id:model` como ID de candidato (`src/phase7/run.py:58`). Preservar essa identidade na leitura legada. Para múltiplas novas respostas da mesma combinação, adicionar um índice explícito de candidato. A identidade não pode ser apenas hash do código ou posição mutável numa lista.

`sample_index` da avaliação antiga é posição na visão repetida por justificativas. Não é ID da tarefa. A origem gera três registros por programa e a ordem depende do join/amostragem/split. O leitor legado traduz isso uma vez. Novos julgamentos persistem `candidate_id` e `response_index`, dispensando dependência implícita da ordem.

A referência usa quatro labels: `correct`, `functional`, `runtime`, `syntax`. Functional e Runtime podem coexistir. Correct é exclusivo de erros na referência e significa sucesso relativo aos testes disponíveis. Syntax histórico inclui entrega/formato e Runtime inclui timeout; preservar os dados antigos. A taxonomia alternativa não vira alvo principal.

### 8.2. Parsing: não confundir vazio, inválido e correto

- Preservar a regra atual de `{"levels": []}` explícito normalizado para Correct.
- Texto vazio, ausência de JSON e ausência da chave não são esse mesmo caso.
- Manter os tratamentos tolerantes existentes que forem caracterizados, indicando quando houve recuperação/fallback. Não inserir a referência como saída do detector.
- Labels desconhecidas, tipos incorretos e conjuntos contraditórios não devem desaparecer sem status. Preservar o texto e a política aplicada.
- Justificativa de professor tem um fallback histórico pelo rótulo primário (`src/models/base.py:287`); isso deve ser visível e testado, sem afirmar que o professor retornou JSON válido.
- Um conjunto agregado vazio após votação por rótulo é possível mesmo quando as três respostas individuais são válidas. Não normalizá-lo automaticamente como Correct: a regra de vazio explícito é do parser individual.
- Distinguir `backend_error`, `parse_error`, previsão válida e falha executada do candidato.

### 8.3. Backend de chat

Contrato mínimo conceitual:

```python
class ChatBackend(Protocol):
    def generate(self, request: ChatRequest) -> ChatResponse: ...
    def close(self) -> None: ...
```

`ChatRequest`: mensagens e opções suportadas de temperatura, contexto e limite de saída. `ChatResponse`: texto e campos opcionais realmente oferecidos pelo backend, como stop reason e uso de tokens. Streaming normalizado emite eventos opcionais; o serviço não depende do dicionário específico do Ollama.

`providers/registry.py` resolve ID em referência real de backend. ID público estável, nome de apresentação, ID remoto e caminho local são campos diferentes. Modelos adaptados usam ID como `trained/<nome>` e resolvem um caminho local; não procurar esse ID automaticamente no Hub.

O adaptador não escolhe label, não monta prompt, não renderiza Rich, não calcula F1 e não grava dataset. Segredos vêm do ambiente. As opções de Ollama, HF e OpenCode Go permanecem distintas. Um parâmetro ignorado silenciosamente pode invalidar um experimento; reconhecer suporte ou rejeitar com explicação.

## 9. Configuração e comandos

### 9.1. Política de configuração

- `extends` relativo ao YAML filho; mappings se fundem recursivamente, listas substituem listas e escalares substituem valores.
- Detectar ciclos de herança e referências inexistentes, com cadeia de arquivos no erro.
- Usar uma cadeia simples: `models.yaml` é a base do catálogo; `base.yaml` a estende; YAML de atividade estende a base; smoke pode estender uma base própria. Não implementar merge múltiplo desnecessário.
- IDs duplicados ou selecionados mas desconhecidos são erro. Não terminar com sucesso após filtrar todos os modelos silenciosamente.
- Chaves desconhecidas são erro, inclusive `max_steps` que não tenha consumidor. Não oferecer YAML decorativo.
- Resolver caminhos de projeto consistentemente pela raiz configurada; `extends` continua relativo ao arquivo. Testar execução a partir de outra pasta.
- Catálogo novo pode ser mapping por ID para evitar listas repetidas. A leitura das configurações antigas fica isolada, documentando a tradução; preservar semântica de merge/listas quando aceitar um YAML legado.
- Validar somente a operação escolhida; `detect --help` não exige token HF, Pyright ou pesos de treinamento.
- Temperatura, limite de contexto, geração, estratégia de extração, Python alvo do Pyright e regras de diagnóstico são parâmetros explícitos por perfil.
- Separar configuração científica de smoke. Redução de contexto, rank, dados ou passos no smoke não altera a configuração publicada do experimento.

### 9.2. Esquema de exemplo a implementar

Exemplo reduzido de smoke de treino; os nomes abaixo são o contrato proposto para os YAMLs novos. O executor futuro implementa e testa seu consumo na máquina de destino. Gemma 3 4B é um exemplo de base, não um teto de capacidade nem substituto obrigatório da Gemma 4 E4B científica. Oferecer também smoke com a base científica quando ela estiver disponível.

```yaml
extends: base.yaml
run:
  name: smoke_training
  output_dir: runs/smoke/training
  seed: 42
  strict: true
model_ids: [google/gemma-3-4b-it]
data:
  training_file: tests/fixtures/training.jsonl
  split_field: split
training:
  mode: single
  strategy: qlora
  max_steps: 2
  max_seq_length: 256
  batch_size: 1
  gradient_accumulation_steps: 1
  gradient_checkpointing: true
  learning_rate: 0.0001
  loss: standard
  quantization:
    bits: 4
    type: nf4
    double_quant: true
  lora:
    r: 4
    alpha: 8
    dropout: 0.0
    bias: none
    target_modules: [q_proj, v_proj]
    modules_to_save: []
  save_format: adapter
  validation_limit: 2
```

Resolver `q_proj/v_proj` contra os nomes reais da arquitetura antes de treinar. Se não existirem, falhar com explicação e corrigir o perfil de smoke; não treinar zero parâmetros. Não generalizar essa seleção econômica para o perfil científico all-linear sem decisão separada. `max_seq_length` precisa comportar tarefa, código e target completo. A fixture contém um campo `split` com train/validation/test por registro, consistente por task_id; não recalcular sua partição. `save_format` é a única opção para a decisão de persistência: enum adapter/merged/both; sem outro booleano merge que possa contradizê-la.

Exemplo reduzido de revisão:

```yaml
extends: base.yaml
run:
  name: smoke_dual
  output_dir: runs/smoke/revision_dual
  strict: true
model_ids: [gemma3:4b]
revision:
  protocol: dual
  task_limit: 1
  max_rounds: 2
  generation_temperature: 0.0
  review_temperature: 0.0
  oracle_timeout_seconds: 30
tools:
  enabled: [compile, pyright]
  pyright_after_compile: true
resources:
  local_concurrency: 1
```

O nome do modelo é exemplo de modelo local permitido, não prova de que ele está instalado. O catálogo deve aceitar GPT-OSS 20B quando disponível e modelos menores sem alterar o fluxo. Limites de smoke sempre resultam em destino isolado.

### 9.3. Interface pública proposta

Entry point em `pyproject.toml`: `hallucode = hallucode.cli:main`. Um subcomando por invocação; manter as funções Python como API reutilizável. A CLI antiga pode ter um wrapper temporário no ramo de migração, mas não duplicar a lógica nem manter duas interfaces indefinidamente no produto final.

```bash
uv run hallucode --help
uv run hallucode generate --config configs/smoke/01_generation.yaml
uv run hallucode rationalize --config configs/smoke/02_rationales.yaml
uv run hallucode train --config configs/smoke/03_training.yaml
uv run hallucode train --config configs/smoke/03_search.yaml
uv run hallucode detect --config configs/smoke/04_detection.yaml
uv run hallucode static --config configs/smoke/05_static.yaml
uv run hallucode feedback --config configs/smoke/06_feedback.yaml
uv run hallucode revise --config configs/smoke/07_single.yaml
uv run hallucode revise --config configs/smoke/07_dual.yaml
```

Opções comuns: `--config`, `--model` repetível, `--limit`, `--retry`, `--no-ui`, `--log-level`. O YAML define defaults; override explícito de seleção/limite não pode escrever no destino do experimento completo. Nomear a execução limitada como smoke ou exigir `output_dir` próprio antes de iniciar. Evitar dezenas de flags específicas de fases antigas.

Nenhum comando próprio para certificar dados congelados. `analysis/` contém scripts científicos ordinários com `--input/--output` ou argumentos equivalentes claros; quem quiser pode abrir os arquivos ou chamar suas funções. Não esconder uma nova execução de EvalPlus ou uma chamada de LLM dentro de uma análise de resultados armazenados.

Códigos de saída propostos: `0` operação concluída conforme política, `1` falha operacional, `2` configuração/entrada inválida e `130` interrupção. Execução completa com algumas falhas por amostra pode persistir e informar sucesso parcial, mas `run.strict: true` no smoke exige zero falhas inesperadas. Todos os trials falharem ou nenhum modelo ser selecionado nunca é sucesso.

## 10. Contrato operacional de cada atividade

### 10.1. Geração

`generation/run.py` seleciona tarefas e modelos; constrói mensagens; recebe a resposta; chama o oracle; persiste um registro por candidato. Não deve conter implementação de cliente, harness ou tabela Rich. Reutilizar tarefas já carregadas e fechar o modelo em `finally`.

HumanEval+ pode pedir corpo; MBPP+ função completa. Separar `parsing/code.py`, que recupera texto, de `oracle/candidate.py`, que adapta à assinatura. Detector lê resposta entregue; ferramentas/oracle recebem fonte construída. Preservar comportamento caracterizado e registrar o perfil quando houver mudança experimental futura.

O worker de execução tem protocolo de entrada/saída próprio e é lançado em subprocesso, com diretório temporário, timeout e captura. Não executar candidato no processo da CLI. Preservar serialização compatível com os tipos reais de inputs do benchmark; não assumir que substituir o payload atual por JSON puro preserva tuplas, arrays e demais valores. Nunca desserializar payload arbitrário fornecido por rede como se fosse benchmark confiável.

Timeout é por processo lançado, não por teste individual. Falha do harness, sintaxe do candidato, exceção executada e resposta funcional errada são estados distintos. O leitor histórico preserva as convenções antigas; o formato novo identifica falha de infraestrutura sem atribuí-la silenciosamente ao modelo.

### 10.2. Justificativas

`rationales/run.py` recebe candidato e referência para supervisão. Professor não é oracle. Sua explicação não muda os labels executados. O construtor de prompt deve refletir o procedimento caracterizado, observando a divergência descrita na seção 2.

Chave de retomada: candidato + professor. Persistir também status de parsing/fallback. Descarregar respostas concluídas em saída normal, exceção e Ctrl+C; a origem atual só garante isso em alguns caminhos. Não mostrar justificativas ou labels a um detector posterior.

### 10.3. Split, amostragem e balanceamento

Preservar a ordem do join, amostragem e split para ler `sample_index` legado. O algoritmo atual usa shuffle com seed, ordenação estável por tamanho do grupo e desempates pela ordem das partições; não substituir por `train_test_split` por linha.

Split por `task_id`, com todas as gerações e justificativas de uma tarefa na mesma partição. O estudo usa seed 42 e proporções 65/15/20, com 366/84/113 tarefas. A aproximação de distribuição do algoritmo guloso usa rótulo primário e contagem de registros; não descrevê-la como estratificação multilabel exata.

Balanceamento ocorre após o split e apenas no treino. Razões são runtime:functional:correct, por exemplo `[1,3,3]`. Excluir Syntax somente do treino quando configurado; downsampling sem reposição e sem duplicação; manter validação e teste. Essa redução para amostragem não altera a avaliação multilabel.

Novas execuções podem consumir a partição histórica diretamente, sem exigir todos os professores para descobrir quais tarefas são teste. A relação explícita em arquivo é suficiente; não criar serviço de catálogo de splits.

### 10.4. Detecção sem/com ferramentas

`detection/requests.py` aceita somente tarefa pública, resposta entregue e feedback estático opcional. Não deve aceitar o objeto completo de referência. Ground truth é ligado depois da previsão para calcular métricas.

Visão científica sem ferramentas: três julgamentos por candidato no perfil histórico. Visão com ferramentas: candidatos originais únicos de teste e um julgamento por condição. Isso é explícito na seleção, não um efeito colateral de deduplicar uma lista. Novos smokes podem usar uma resposta, mas não devem chamar isso de reprodução dos três julgamentos antigos.

Com feedback não há reparo de código. Chama-se compile/Pyright e uma classificação; não usar `final_code` da revisão. Filtros como somente erros são auxiliares de análise/smoke, nunca redefinição da população completa de teste.

Persistir falha por amostra, continuar quando a política permitir e oferecer retry somente dos erros selecionados. Resposta não parseável continua tentativa com status; não confundir com CUDA OOM. Testar que recomeçar um comando reutiliza resultados concluídos e calcula resumo a partir do que está salvo.

### 10.5. Ferramentas

`tools/feedback.py` constrói exatamente a fonte do oracle, compila e só chama Pyright quando compile passa. Nesse encadeamento, Pyright não executado tem estado `not_run`, não resultado limpo nem negativo. Falha de instalação/execução é erro de infraestrutura.

Pyright usa grupos fixos de diagnósticos, não qualquer warning como Runtime. A origem fixa Python 3.13 em `src/static_analysis/tools.py:212`, embora o projeto aceite Python 3.12; explicitar versão alvo no YAML científico e diferença do smoke se necessário. Preservar regras e testar seus IDs.

Os executáveis têm códigos de saída diferentes: Pyright/Ruff podem retornar achados com código não zero, Pylint usa máscara de bits e Semgrep tem convenções próprias. O adaptador interpreta o contrato da sua ferramenta; o subprocesso genérico não transforma todo código não zero em falha científica.

Separar tempo real por chamada de tempo médio de lote. Na origem, parte das ferramentas usa duração do lote dividida pelo tamanho; não apresentar isso como medição individual precisa. O estudo principal precisa compile/Pyright; as outras quatro ferramentas são extras opcionais com parsers e testes próprios.


### 10.6. Revisão individual e Developer/Analyzer

O motor não é uma execução recursiva de agentes de programação. É uma máquina de estados pequena, com dois protocolos experimentais. Cada tarefa recebe seu próprio estado, histórico e candidato; não compartilhar conversas entre tarefas ou workers.

```text
iniciar tarefa
  -> gerar candidato inicial
  -> recuperar/adaptar fonte
  -> compilar
  -> se compila: executar Pyright
  -> registrar ciclo e diagnósticos
  -> protocolo decide submit/revise conforme limite
  -> se revise permitido: obter próximo candidato e repetir
  -> congelar candidato submetido
  -> executar oracle UMA vez, fora do ciclo
  -> persistir resultado final e concluir tarefa
```

Contrato histórico a preservar (`src/phase6/run.py:201`):

| Aspecto | Individual | Duplo |
|---|---|---|
| Primeiro código | Geração pelo modelo. | Developer gera e inicia sua história. |
| Quem analisa | Mesmo modelo em chamada de self-review. | Analyzer, com história independente. |
| Quem escreve substituição | Resposta de self-review, quando permitido. | Developer após a crítica do Analyzer. |
| Quem decide | Self-review em rodadas anteriores ao limite. | Analyzer decide submit/revise. |
| Última rodada | Ferramentas rodam, sem nova chamada de review. | Analyzer ainda decide, sem nova revisão do Developer. |
| Quantidade de ciclos | Até o máximo configurado, cinco no perfil histórico. | Mesmo teto, sem um candidato extra após o limite. |
| Oracle | Somente no candidato final. | Somente no candidato final. |

No individual, `submit` conserva o candidato atual, mesmo que a resposta contenha outro código. Substituição vazia não apaga um candidato válido. No dual, Analyzer não implementa código; o parser de seu parecer não pode assumir papel de Developer.

Não trocar esses detalhes por um loop aparentemente mais simétrico: isso muda chamadas, orçamento e candidatos. No smoke usar até dois ciclos, e nos testes determinísticos forçar os caminhos de revisão para exercitá-los mesmo quando um modelo real escolhe submit de primeira.

`revision/history.py` mantém duas listas separadas, reiniciadas a cada tarefa. Uma chamada dependente da crítica anterior é sequencial. Aumentar paralelismo entre tarefas não autoriza gerar várias revisões concorrentes para a mesma tarefa e escolher a que passa nos testes.

Não inserir testes, referência, solução canônica, resultados de execução ou labels nos prompts do ciclo. Ferramentas estáticas são a informação permitida. O callable de oracle só é invocado ao encerrar; uma verificação de testes dentro de `single.py` ou `dual.py` é defeito de contrato.

Falha de parsing de decisão deve seguir a política histórica caracterizada, persistir status e respeitar o limite. Retry de transporte não é uma rodada extra de revisão. Não apagar históricos para esconder que ocorreu falha. Não resumir/truncar histórias silenciosamente; validar o orçamento de contexto, registrar a falha ou usar política explicitamente configurada em outra condição.

`run.py` cuida de modelos, tarefas e escrita; `engine.py` cuida de estados; `single.py`/`dual.py` cuidam das interações; `history.py` só da história. Retornos tipados devem refletir o valor real: a origem contém métodos anotados como texto que devolvem objeto de review e o inverso. Corrigir a anotação não autoriza mudar o valor entregue.

## 11. Treinamento, busca e checkpoints

### 11.1. Caminho funcional obrigatório

```text
ler exemplos e split
  -> aplicar seleção/balanceamento SOMENTE no treino
  -> construir conversas SFT
  -> carregar tokenizer e base HF compatível
  -> preparar quantização e LoRA
  -> treinar configuração concreta
  -> salvar adapter e tokenizer
  -> liberar recursos
  -> recarregar base + adapter salvo
  -> avaliar validação
  -> registrar objetivo/seleção
  -> disponibilizar checkpoint local ao detector
```

Treinar requer pesos no formato Hugging Face compatível com PEFT/TRL. `gemma3:4b` do Ollama não é caminho de treino; `google/gemma-3-4b-it` ou diretório HF equivalente é. A base científica atual é Gemma 4 E4B; os exemplos com Gemma 3 não renomeiam esse experimento nem substituem seus checkpoints.

Usar `providers/hf_loading.py` para centralizar tokenizer, classe do modelo, dtype e opções. A origem distingue classes multimodais para Gemma 3 e Gemma 4 e usa tokenizer textual; não assumir `AutoModelForCausalLM` para toda a família. Testar a classe compatível com as versões instaladas na máquina de destino antes da execução real.

O agente que recebeu este guia deve executar os testes de treinamento abaixo na máquina de destino, durante a etapa de validação, depois de integrar os componentes necessários. Não iniciar a busca científica completa para provar que um treino curto funciona.

### 11.2. SFT e loss

A conversa de treino usa tarefa pública, código do candidato e resposta assistant com label e justificativa. A resposta supervisionada não pode aparecer na entrada da inferência. O mesmo construtor base de tarefa/código deve ser reaproveitado para reduzir divergências entre treino e detector.

A loss `standard` é entropia cruzada causal. `label_weighted` aumenta o peso dos tokens cujos IDs pertencem à união das codificações das palavras de classe com/sem espaço inicial. Na origem esses IDs podem aparecer em outras partes da resposta; não substituir por máscara baseada apenas na posição do campo label e chamar isso de objetivo equivalente.

Preservar shift de logits/targets, máscara `-100` e normalização pela soma dos pesos válidos. O peso não otimiza Macro-F1 diretamente. Optuna usa Macro-F1 como critério de validação depois do treino. Não acrescentar cabeça de classificação ou outra loss sem uma decisão experimental nova.

Configurar sequência máxima, batch, acumulação, precision, checkpointing, optimizer, epochs e `max_steps`; não manter números fixos escondidos em `get_trainer`. `max_steps` positivo prevalece sobre epochs no smoke. O teste deve confirmar que o target assistant completo permanece após tokenização e que há tokens supervisionados; uma sequência truncada antes da label não é teste válido de treinamento.

### 11.3. Perfis científicos e perfis funcionais

| Perfil | Objetivo | Condições |
|---|---|---|
| `experiments/03_*` | Representar as condições estudadas. | Hiperparâmetros, objetivos, sampling, loss e bases correspondentes aos registros. |
| `smoke/03_training` | Provar treino real, persistência e uso do resultado. | Poucos exemplos curtos e dois a quatro optimizer steps, sem exigência de boa acurácia. |
| `smoke/03_search` | Provar Optuna ligado ao treino real e retomada. | Um trial real e segunda invocação que não o repete. |

O smoke pode usar a própria base científica em poucos passos na máquina de destino. Um perfil alternativo Gemma 3 4B também é útil por ser uma base citada pelo autor, mas não deve ser apresentado como limitação obrigatória do equipamento. Não decidir disponibilidade por inspeção da GPU deste computador.

Conjunto mínimo sugerido: 8–12 exemplos curtos de treino, 2–4 de validação e 2–4 reservados para inferência posterior, com tarefas distintas entre partições. Fixtures sintéticas pequenas são suficientes para provar o mecanismo; um subconjunto real pode complementar. Para preservar a divisão histórica, selecionar o subconjunto depois da partição, não recortar o corpus e recalcular outro split fingindo ser o original.

Configuração curta: batch 1, acumulação 1, dois optimizer steps, seed explícita e sequência suficiente para exemplos completos. LoRA rank 4 e targets reduzidos são uma opção de smoke, não obrigação do perfil científico. Em máquina capaz, executar também o caminho de targets/loss do perfil científico em poucos passos. Documentar as diferenças reais.

A origem treina `all-linear`, salva `lm_head` e `embed_tokens` e faz merge antes de validar. São decisões relevantes, não defaults universais. Tornar `save_format` e merge explícitos. O caminho adapter deve funcionar; o caminho merged deve funcionar se for oferecido e utilizado pelo perfil científico. Não remover merge do suporte apenas porque o smoke básico pode dispensá-lo.

### 11.4. Prova real do treinamento

O agente validador deve confirmar, na execução futura:

1. A base correta foi carregada e há parâmetros LoRA treináveis, com base congelada conforme a estratégia.
2. Ocorreram pelo menos duas atualizações do optimizer; loss é finito e foi registrado por callback.
3. Ao menos um tensor do adapter mudou; não aceitar somente mensagens do trainer ou criação de pasta.
4. Foram salvos pesos do adapter, configuração e tokenizer necessários à recarga.
5. A instância em memória foi fechada; outra instância carregou base + adapter a partir do disco.
6. Essa instância fez inferência em exemplo reservado e produziu saída não vazia.
7. O adapter pôde ser selecionado no mesmo caminho de detecção usado pelos demais modelos.
8. Se o modo merged faz parte da entrega, salvar/recarregar o merge e inferir também, em teste separado.

Dois passos não comprovam qualidade científica nem garantem JSON perfeito. A recarga e geração provam o artefato treinado; o teste do detector deve igualmente exercitar seu parser e persistir status real. Nunca corrigir a saída usando a label esperada para fazer o smoke passar.

Não exigir igualdade literal de tokens entre base e adaptado, nem aumento de F1 em poucos passos. Exigir ausência de falha operacional inesperada, perda finita, pesos atualizados, recarga efetiva e contrato de saída observado.

### 11.5. Optuna e retenção

Preservar busca finita dos hiperparâmetros efetivamente suportados. TPE usa SQLite persistente, seed e objetivo explícitos. Não trocar por distribuição contínua ou reiniciar estudo a cada comando sem justificativa.

- Um coordenador por estudo/SQLite. Não executar dois processos que marcam trials RUNNING enquanto o outro ainda trabalha.
- RUNNING órfão pode virar FAIL após confirmar posse exclusiva da execução; não fazer isso indiscriminadamente em estudo ativo.
- COMPLETE/FAIL participam do budget histórico; PRUNED por sugestão repetida tem tratamento distinto. Testar esgotamento do espaço finito para não entrar em loop sem fim.
- Cada objetivo, amostragem ou espaço incompatível usa estudo e pasta próprios.
- Não importar resultados legados com uma métrica inventada para outro objetivo.
- Todos os trials falharem resulta em falha clara; não imprimir conclusão normal com zero modelos treinados.
- O teste de retomada reabre o mesmo estudo, reconhece o trial concluído e não treina novamente.
- Seleção usa apenas validação. Teste permanece reservado; evitar até construir suas conversas no caminho de seleção.

Retenção só pode agir dentro de diretórios criados pela execução atual, após resolver caminhos e rejeitar links que escapem desse escopo. Não expor função genérica de apagar diretórios arbitrários. Nunca remover base HF, cache, SSD ou modelos retidos de outro experimento. Checkpoints externos históricos continuam protegidos pelas regras de aprovação existentes.

Manter logs fora de temporários que a retenção limpa. Um adapter selecionado não pode desaparecer antes da prova de recarga. Em falha, preservar diagnóstico útil e não destruir um checkpoint bom anterior. Não versionar resultados locais de treino nem enviar automaticamente para Hub.

## 12. Persistência, retomada e concorrência

### 12.1. Escrita simples e durável

Usar JSONL para resultados por amostra e SQLite apenas onde Optuna já precisa. Não introduzir banco geral ou ORM. Um escritor central recebe registros concluídos dos workers; threads não escrevem simultaneamente no mesmo arquivo.

Chaves por atividade:

| Operação | Chave lógica nova |
|---|---|
| Geração | tarefa + gerador + índice do candidato, no contexto da coleta. |
| Professor | candidato + professor. |
| Detecção | candidato + detector + índice da resposta + condição. |
| Ferramenta | candidato + ferramenta, no contexto da configuração. |
| Feedback | candidato original + detector + condição. |
| Revisão | tarefa + gerador + protocolo + índice da geração. |
| Trial | estudo + parâmetros concretos, com ID do trial. |

Não colocar timestamp na identidade científica. A configuração identifica a coleta no nível do arquivo/execução. IDs históricos continuam aceitos pela camada legada.

Retomada carrega a visão mais recente por chave; retry de linha falha pode acrescentar outro registro, mas o resumo conta somente a versão efetiva. Não duplicar métricas. Arquivos pequenos de estado reescritos devem usar temporário + substituição atômica. Flush regular e fechamento em `finally`; definir o intervalo de persistência, sem prometer durabilidade que o processo não oferece.

Linha JSONL inválida no meio do arquivo gera erro com caminho/linha. Uma última linha incompleta de saída da própria execução pode ser tratada como interrupção: registrar o fragmento no diagnóstico local, restaurar o último limite de linha válido antes de fazer append e reexecutar a unidade faltante. Apenas ignorar o fragmento na leitura deixaria a próxima escrita corrompida. Testar essa recuperação; nunca truncar ou consertar um bruto congelado automaticamente. Não silenciar qualquer JSON inválido como o leitor atual faz em parte dos caminhos.

Antes de retomar um resultado existente, comparar os parâmetros efetivos relevantes com a configuração salva: fontes/partição, modelo/base/adapter, prompt, temperatura, ferramentas e protocolo; em treino, objetivo/loss/targets/espaço de busca. Configuração incompatível exige outra pasta/estudo, sem mesclar saídas. É uma proteção local de retomada, não infraestrutura de verificação dos dados públicos.

### 12.2. Retry e cancelamento

Retry de HTTP/serviço tem tentativas limitadas, backoff e respeito a respostas transitórias. Autenticação inválida, modelo inexistente e YAML inválido não são tentativas infinitas. Uma única política compartilhada coordena retries; não multiplicar três camadas de três tentativas sem controle.

Retry de erro persistido por amostra é outra função: `--retry` seleciona apenas falhas elegíveis. Falha de formato de uma resposta não é, automaticamente, autorização para pedir outra resposta com prompt modificado. Preservar a convenção do experimento.

Em Ctrl+C: parar de submeter trabalho, sinalizar cancelamento, persistir resultados já concluídos, fechar writer/provider/logs e retornar interrupção. Processo de ferramenta/oracle deve ter timeout e encerramento dos filhos que ele criou. Não apagar resultados concluídos nem marcar pendentes como completos.

### 12.3. Política de recursos

Concorrência é capacidade do backend + limite de configuração, não apenas `threads > 1`. Defaults locais conservadores não são um teto da máquina de destino. Permitir ajustar quando suportado, com testes de isolamento.

- HF carregado para treino ou geração não é presumido thread-safe.
- Na validação funcional, não concorrer treino e inferência de outros modelos na mesma GPU; liberar um antes de iniciar o outro.
- Hosted pode usar paralelismo limitado, cada requisição com mensagens independentes e rate limit respeitado.
- Ferramentas têm pool próprio pequeno; não lançar milhares de subprocessos.
- Não agendar todos os futures de um corpus grande de uma vez; usar fila limitada.
- Históricos são locais por candidato/tarefa. Nenhum worker reutiliza lista mutável de outro.
- Um coordenador escreve e atualiza métricas/painel. O worker retorna dados e eventos.

Não iniciar serviços do usuário, descarregar modelos de outra pessoa ou matar processos alheios silenciosamente. Fechar recursos criados pela execução e documentar a preparação necessária do backend.

## 13. Observabilidade com Rich e logs

### 13.1. Uma sessão observável por comando

`runtime/context.py` monta a sessão, abre logs e observador, administra recursos e fecha tudo em `finally`. Deve funcionar para geração, professor, treino, detecção, ferramentas e revisão isoladamente. Não depender de a geração ter sido executada antes para existir um arquivo de log.

Saídas locais propostas:

```text
runs/<nome>/
  config.yaml                        # configuração efetivamente resolvida, sem segredos
  logs/
    generation.log                   # ou o nome da operação correspondente
    training.log
  results.jsonl                      # resultado da operação
  training/                          # quando aplicável
    study.db
    trials.jsonl
    adapters/<trial>/
```

Usar somente os arquivos aplicáveis àquela execução; não criar pastas vazias de todas as atividades. Nomes e timestamps operacionais podem diferenciar logs locais, sem poluir os arquivos públicos de dados. Não adicionar uma plataforma de tracking para guardar a configuração resolvida.

### 13.2. Eventos mínimos

| Evento | Informação útil | Efeito no painel |
|---|---|---|
| `run_started` | atividade, total planejado, destino. | Inicializa resumo. |
| `model_loading` / `model_ready` | modelo/backend e duração. | Explica espera antes das amostras. |
| `request_started` | unidade, modelo e tentativa. | Incrementa em voo. |
| `request_retry` | motivo, tentativa e atraso. | Conta retry, sem concluir amostra. |
| `tools_finished` | compile/Pyright, estado e duração. | Mostra subtarefa e diagnóstico resumido. |
| `cycle_finished` | tarefa, protocolo, ciclo e decisão. | Atualiza ciclos sem concluir tarefa. |
| `training_step` | optimizer step, loss, LR e duração. | Progresso de treino. |
| `validation_finished` | quantidade e métricas. | Mostra seleção sem misturar teste. |
| `record_saved` | chave/status da unidade concluída. | Avança conclusão após persistência. |
| `sample_failed` | tipo de falha e chave. | Falha separada de predição de erro. |
| `checkpoint_saved` | trial e caminho local. | Prova o estágio atual. |
| `run_finished` / `run_interrupted` | contagens finais e estado. | Fecha com resumo e caminho do log. |

Eventos são objetos pequenos em memória; não são um segundo corpus com todos os prompts. Duração usa relógio monotônico. A UI reduz eventos em estado; não chama funções de domínio para decidir labels, revisão ou retry.

### 13.3. Painel Rich

Manter **um único `Live`** controlado pelo thread principal. Providers não abrem painéis de streaming. Workers colocam eventos em fila; a UI atualiza em frequência limitada, sem redesenhar a cada token ou concatenar indefinidamente todo o conteúdo.

Blocos comuns: atividade/configuração curta, modelo/backend, concluídos/total, em voo, falhas, retries, tempo decorrido, taxa/ETA quando mensurável e caminho do log. Durante carga/primeira requisição, mostrar atividade atual mesmo com zero tarefas concluídas.

| Atividade | Campos específicos |
|---|---|
| Geração | Tarefa e benchmark; contagens dos outcomes sem fingir exclusividade onde há sobreposição. |
| Professores | Professor, candidatos concluídos e fallbacks de parsing. |
| Detecção | Exact-set, MF1 e recalls por classe; quantidade realmente pontuada. |
| Estática | Ferramenta, compila/não compila/não executado e duração. |
| Feedback | Candidato e diagnóstico usado; métrica da condição separada. |
| Revisão | Tarefa em andamento, ciclo/max, papel atual, decisão e ciclos acumulados. |
| Treino | Trial, step/max_steps ou epoch, loss, LR, adapter salvo e validação quando disponível. |

O contador de tarefa da revisão só avança após avaliação final e escrita. O contador de ciclos é separado; zero tarefas concluídas pode coexistir com trabalho ativo. Métricas por resposta e por candidato agregado têm rótulos diferentes. Não mostrar uma Accuracy de três respostas como se fosse a tabela de votação do artigo.

Métricas internas ficam em escala 0–1; a UI pode usar percentuais com uma casa, conforme convenção existente, e deixar a unidade clara. Não multiplicar duas vezes nem confundir Macro-F1 0,55 da tabela com 55%. Nomes/caminhos longos de checkpoints não devem destruir a largura do painel.

Interação mínima suficiente: seleção inicial opcional de atividade/configuração/modelo por menu e acompanhamento vivo; Ctrl+C cancela com preservação. O modo por argumentos nunca exige menu ou confirmação interativa. Não adicionar Textual apenas para implementar uma tela mais complexa; Rich atende este escopo.

### 13.4. Logs detalhados e modo sem terminal

Usar `logging` da biblioteca padrão, com contexto (`LoggerAdapter` ou equivalente), `QueueHandler/QueueListener` quando houver threads e arquivo gerenciado por sessão. Não acumular handlers entre comandos/testes nem manter o destino do primeiro comando para sempre.

INFO: início/fim, parâmetros operacionais resumidos, progresso por unidade, decisões e resultados de persistência. DEBUG: tempos e detalhes técnicos necessários. WARNING: retry/fallback/sucesso parcial. ERROR: falha com tipo e traceback. O painel mostra uma frase curta e o arquivo correspondente.

Contexto mínimo por mensagem pertinente: atividade, model_id, task_id/candidate_id, trial/ciclo/tentativa e duração. Não repetir tudo em mensagens às quais esses campos não se aplicam. Segredos, Authorization, tokens HF, `.env` e payloads HTTP sensíveis não aparecem nem no traceback sanitizado. Testar sanitização com um token artificial.

Resposta bruta necessária à pesquisa fica no resultado; não duplicar milhares de respostas completas no log. Preview em tela deve ser limitado. Pensamentos opcionais do backend não são exigência do log nem novo campo obrigatório do corpus.

Sem TTY ou com `--no-ui`, emitir linhas periódicas e resumo final, sem animação, `console.clear`, códigos de cursor ou leitura de teclado. Mesmo resultado científico e arquivo detalhado. Capturar stdout/stderr das ferramentas sem misturar com o JSONL do resultado. Manter retenção/rotação simples de logs; nunca usar retenção de logs para apagar dados científicos.


## 14. Métricas e análises científicas simples

### 14.1. Compartilhar os cálculos, preservar as unidades

`metrics/multilabel.py` calcula TP/FP/FN/TN por label e exact-set por candidato. `metrics/alerts.py` calcula alerta pela presença de qualquer label de erro. Não confundir interceptar uma falha com nomear seu subtipo: prever Functional para referência Runtime pode acertar o alerta e errar Runtime.

Referências de população do artigo atual: 1.243 candidatos de 113 tarefas; 900 Correct e 343 com erro; Runtime tem 79 referências e Functional 272. As labels de erro podem se sobrepor. Esses números orientam a interpretação dos arquivos; não são motivo para filtrar dados até a contagem bater.

Always-Correct é baseline analítico, não Gemma base. Sem alertas, sua precisão de alerta é indefinida; não escrever zero ou apresentar melhoria contra Gemma como melhoria contra o baseline trivial. Informedness usa sensibilidade + especificidade − 1, com população e denominadores explícitos.

Definir comportamento de denominador zero por métrica. Precisão de alerta indefinida permanece `None`/valor nulo e ganha apresentação apropriada. Convenções históricas de F1 por classe sem suporte devem ser caracterizadas separadamente; não trocar todos os indefinidos por zero nem excluir classes do macro sem declarar.

### 14.2. Três agregações diferentes

| Função proposta em `metrics/aggregation.py` | Regra | Uso |
|---|---|---|
| `majority_labels` | Label presente em pelo menos duas das três respostas. | RQ1/RQ2; alerta calculado sobre esse conjunto. |
| `majority_alert` | Votação direta dos três indicadores binários de erro. | Apenas análises históricas explicitamente identificadas. |
| `majority_set` | Dois conjuntos inteiros iguais; sem vencedor quando todos diferem. | Braço antes do feedback histórico. |

Exemplo obrigatório de teste: `{functional}`, `{runtime}`, `{syntax}` produz conjunto agregado vazio por label, alerta binário majoritário verdadeiro e nenhum conjunto inteiro majoritário. São três resultados diferentes válidos. Não criar função `aggregate()` com default que esconda essa diferença.

O feedback histórico compara maioria de conjunto no braço antes com uma resposta no braço depois, excluindo pares sem maioria/saída válida conforme o contrato. O artigo relata 24.835 pares válidos de 24.860 tentados. Não aplicar por conveniência a votação de RQ1 nesse contraste. Sensibilidade usando a primeira resposta é outro cálculo nomeado.

### 14.3. Scripts que devem ser portados com discernimento

| Resultado | Origem útil para a matemática/regras | Destino proposto |
|---|---|---|
| Identidade de candidato e índice legado | `analysis/supervisor_feedback_existing_data/verification/v00_split_map.py` | Leitor legado + relação de dados publicada. |
| RQ1 e baseline | `analysis/rq1_evidence_investigation/scripts/A01_build_canonical.py` e cálculos em `analysis/supervisor_feedback_existing_data/scripts/explore.py` | `analysis/rq1.py` + métricas compartilhadas. |
| Especialização/transições | `analysis/rq2_evidence_investigation/scripts/S1_metrics_audit.py`, `S2_transition_audit.py`, `S3_stat_audit.py` | `analysis/rq2.py`. |
| Ferramentas e combinações fixas | `analysis/rq3_evidence_investigation/scripts/E02_static.py`, `E03_complementarity.py` | `analysis/static.py`. |
| Feedback pareado | `E04_feedback.py`, `final_verification/scripts/V01_pairing.py` e bootstrap global em `explore.py` | `analysis/feedback.py`. |
| Revisão | `E07_revision.py`, `E10b_audit_revision.py` e resultados pareados já persistidos | `analysis/revision.py`, sem executar oracle por efeito colateral. |
| Figuras | `sqj/figures/generate_column_figures.py` e CSVs utilizados | `analysis/figures.py`. |

Os nomes abreviados E04/E07 acima se referem ao mesmo diretório `analysis/rq3_evidence_investigation/scripts/`. Esses programas são fontes para portar funções; não copiar relatórios, manifests, hashes, crosschecks editoriais e auditorias como dependências do produto.

Cuidados concretos: `explore.py:138` tem comentário de contraste com always-Correct enquanto subtrai a Gemma base. `v01_recompute.py:145` usa maioria binária de alertas em um helper; as tabelas atuais de RQ1 usam alerta do conjunto agregado. Um comentário ou título de arquivo não comprova que a fórmula corresponde ao objetivo. Testar exemplos numéricos pequenos, com resultado calculado à mão.

### 14.4. Bootstrap e coortes

- RQ1/RQ2: 10.000 draws, agrupamento por tarefa; manter todos os candidatos da tarefa sorteada. Contrastes pareados usam o mesmo sorteio nos dois braços.
- Feedback global reamostra tarefas e condições de detector; não confundir com bootstrap por detector. A análise histórica global usa 2.000 draws.
- Revisão usa coorte separada e resultados retrospectivos do primeiro candidato versus final arquivado; não presumir que ambos foram avaliados simultaneamente ou mostrados ao modelo.
- A revisão publicada usa 542 tarefas avaliáveis, 5.962 registros individuais e 5.957 duplos. O total de 6.193 linhas de cada origem não é seu denominador automático.
- Preservar sementes e ordem relevante do RNG quando a meta for equivalência da análise congelada. Separar isso de smoke com poucos draws, que só prova execução.
- O artigo atual é exploratório e não alega inferência ajustada por multiplicidade. Não importar automaticamente Holm/McNemar de outra versão como se fosse a análise atual.
- Não inventar controle iteration-only ou atribuição causal da especialização a racional, balanceamento ou tamanho do modelo se o experimento não isolou isso.

`analysis/cohorts.py` explicita joins e seleções para as análises que realmente existem. Não é um catálogo de dados. `analysis/bootstrap.py` implementa somente os estimadores necessários, sem um framework estatístico genérico. `analysis/export.py` arredonda no final; cálculos usam valores não arredondados. `analysis/figures.py` pode gerar visualizações dos resultados em `runs/` para exploração; não deve copiar figuras do paper nem gerar/manter seu pacote editorial.

Exemplos de interface ordinária a implementar, opcionais ao usuário dos dados:

```bash
uv run python -m analysis.rq1 --input data/processed --output runs/analysis/rq1
uv run python -m analysis.rq2 --input data/processed --output runs/analysis/rq2
uv run python -m analysis.static --input data/processed --output runs/analysis/static
uv run python -m analysis.feedback --input data/processed --output runs/analysis/feedback
uv run python -m analysis.revision --input data/processed --output runs/analysis/revision
```

Cada script documenta os arquivos exatos que lê sob `--input`. Não ter GPU, conta HF ou chave hospedada deve ser irrelevante para esses cálculos. Nada de injetar módulos falsos em `sys.modules` para impedir import de Torch: corrigir as dependências de camadas.

A integração matemática é trabalho do executor futuro. Não afirmar neste guia que todos esses scripts novos já reproduzem os resultados: eles ainda serão escritos. Não transformar essa tarefa em uma nova revisão editorial ou bibliográfica.

## 15. Ambiente e referências dos modelos

### 15.1. Pacote e dependências

Usar Python compatível com o projeto e lockfile testado com `uv`. Não copiar todos os pacotes do ambiente atual para dependências obrigatórias. Organizar extras por capacidade, por exemplo:

| Grupo/extra | Conteúdo |
|---|---|
| Core | Tipos/validação, YAML, Rich, configuração e bibliotecas leves usadas diretamente. |
| `ollama` | Cliente local necessário ao adaptador. |
| `hf` | Torch/Transformers e suporte à geração HF. |
| `training` | Suporte HF + PEFT, TRL, Accelerate, bitsandbytes, datasets e Optuna. |
| `oracle` | EvalPlus e dependências de execução do benchmark. |
| `tools` | Pyright e dependências mínimas de estática principal. |
| `tools-extra` | Ruff/Pylint/Semgrep/CrossHair, conforme compatibilidade. |
| `analysis` | Bibliotecas numéricas/estatísticas e figuras realmente usadas. |
| Grupo `dev` | pytest, linter, type checker e tipos das dependências quando necessários. |

Instalação futura ilustrativa, após o executor criar esses extras:

```bash
uv sync --extra ollama --extra training --extra oracle --extra tools --extra analysis --group dev
```

O lockfile fixa a resolução Python, não driver CUDA, servidor Ollama ou disponibilidade de API. Documentar os requisitos externos em poucas instruções concretas. Na execução deste guia, instalar as dependências necessárias e obter modelos ausentes apropriados aos testes, respeitando acesso, espaço e os recursos existentes. Não baixar todos os modelos do estudo por padrão.

A CI deve ter um job CPU leve para core e outro, se necessário, para testes numéricos da parte de treinamento com dependências instaladas. Nenhum job padrão baixa pesos ou usa API paga. Não montar matriz enorme de combinações que não representa o suporte do projeto.

### 15.2. Documento de modelos

`docs/models.md` e `configs/models.yaml` devem relacionar, por condição:

- ID estável do resultado e nome apresentado no artigo;
- backend e identificador exato aceito por ele;
- referência oficial/model card correspondente, sem trocar variante;
- base de um adapter e procedimento de obtenção/treinamento;
- quantização/opções efetivamente usadas, quando conhecidas;
- modo de acesso e variável de ambiente necessária;
- eventual indisponibilidade de checkpoint especializado, sem prometer download inexistente.

Usar IDs e fontes existentes no artigo/configuração como ponto de partida. Caso a origem não identifique exatamente um checkpoint, registrar a lacuna em vez de escolher um de nome parecido. O histórico de confusão entre variantes Qwen de 30B e referências de modelos muito maiores não pode reaparecer no catálogo.

Exemplos conhecidos do projeto: `gpt-oss:20b` e `gemma3:4b` são referências Ollama; `google/gemma-3-4b-it` é referência HF; modelos especializados têm ID `trained/...` e caminho local configurável. Modelo do Ollama não se torna checkpoint PEFT por renomeação.

Ninguém recebe pesos neste repositório. Não incluir adapters mesmo que sejam menores, modelos mesclados, tokens, arquivos `.env` ou caches nos `.tar.gz`. Documentar comandos de obtenção apropriados ao backend e as condições que dependem de acesso do replicador. Não baixar automaticamente todos os modelos ao abrir o CLI.

## 16. Testes mínimos e exemplos que comprovam funcionamento

### 16.1. Princípio de teste

Separar três tipos de evidência:

1. **Caracterização determinística:** mesma entrada produz o mesmo prompt, split, parser, fonte candidata ou contagem nas funções portadas.
2. **Teste de controle de fluxo:** provider/oracle simulados forçam decisões e falhas que o modelo real talvez não produza no smoke.
3. **Integração real:** serviço/modelo/ferramenta executado na máquina de destino, com saída persistida e encerramento observado.

Mock não substitui integração real. Integração real não substitui teste determinístico do caminho que ela não percorreu. Não exigir que um LLM escolha revise para o teste funcionar: forçar essa decisão em fixture, e rodar o protocolo real à parte.

### 16.2. Fixtures de código

Usar funções simples, legíveis e sem dados privados. Exemplos suficientes:

```python
# correto para a tarefa de somar dois valores
def add(a, b):
    return a + b

# funcionalmente incorreto para a mesma tarefa
def add(a, b):
    return a - b

# exceção de execução
def add(a, b):
    return missing_name + a

# sintaxe inválida: guardar como TEXTO na fixture
# def add(a, b)
#     return a + b

# timeout: executar apenas em subprocesso de teste com prazo curto
# def add(a, b):
#     while True:
#         pass
```

Adicionar caso de coocorrência Runtime/Functional em inputs distintos, corpo HumanEval indentado, função MBPP completa, múltiplos fences, prosa ao redor, resposta vazia e atribuição na primeira linha do corpo. Fixtures inválidas são strings/JSONL, não módulos Python que quebram a coleta do pytest.

### 16.3. Matriz de testes de software

| Área/arquivo | Caso mínimo significativo | Aceite |
|---|---|---|
| `test_config.py` | Herança de duas camadas, lista substituída, ciclo, ID desconhecido e caminho relativo. | Valores corretos; erros localizados; sem execução com zero modelos. |
| `test_storage.py` | Gravar duas linhas, interromper, retomar e fazer retry de uma falha. | Concluídas não repetem, métricas não duplicam, JSONL válido. |
| `test_providers.py` | Resposta normal, timeout transitório, autenticação inválida e fechamento. | Contrato uniforme; retries finitos; erro permanente não repetido indevidamente. |
| `test_prompts.py` | Capturar mensagens com sentinelas exclusivas em testes, labels e racional. | Sentinelas ausentes em detecção/revisão; feedback só estático. |
| `test_parsing.py` | JSON puro/fence/tolerado, chave ausente, vazio explícito e resposta vazia. | Estados distintos, sem label inventada. |
| `test_datasets.py` | Vários geradores/justificativas por tarefa e treino desbalanceado. | Tarefa nunca cruza split; só treino muda; sem duplicação. |
| `test_oracle.py` | Função correta, saída errada, exceção, sintaxe e timeout em processo real. | Labels/evidências conforme contrato; processo encerrado e temporários limpos. |
| `test_detection.py` | Mesmos candidatos com/sem feedback e uma falha por amostra. | Fluxo compartilhado, código original preservado e erro persistido. |
| `test_tools.py` | Compile falha, Pyright não roda; compile passa, diagnóstico filtrado. | `not_run` distinto de clean; somente regras previstas contam. |
| `test_revision_single.py` | Submit cedo, revise, replacement vazio e limite. | Candidato correto submetido; última rodada sem review extra. |
| `test_revision_dual.py` | Históricos por papel/tarefa e revise no último ciclo. | Nenhuma história cruzada nem Developer extra após limite. |
| Testes de revisão | Spy do oracle e captura completa de mensagens. | Exatamente uma avaliação final; nenhum teste no loop. |
| `test_training.py` | Target completo e loss ponderada em tensores pequenos. | Shift/máscara/peso/normalização corretos e loss finita. |
| `test_search.py` | Estudo temporário com COMPLETE/FAIL/PRUNED e reabertura. | Budget/retomada corretos; zero treino falso; retenção confinada. |
| `test_metrics.py` | Falso alarme, miss, diagnóstico errado e baseline trivial. | Contagens calculadas à mão e indefinidos preservados. |
| `test_analysis.py` | Duas condições idênticas e tarefas com vários candidatos. | Delta zero, clusters inteiros e pareamento por identidade. |
| `test_observability.py` | Eventos concorrentes, duas sessões e segredo artificial em erro. | Rich único, logs separados/fechados e segredo redigido. |
| `test_structure.py` | Contagem física e imports de ajuda/análise. | Código ≤200 linhas; sem carregamento de modelo por import. |

Para retenção, criar diretório temporário com uma pasta externa protegida e testar que nenhum caminho configurado ou link permite apagá-la. Não usar modelos reais para testar deleção. Para interrupção, simular entre unidades já gravadas; não matar processos do usuário.

### 16.4. Matriz de integração real para o agente validador

Executar futuramente na máquina de destino, depois da integração de código:

| Operação | Entrada pequena | Prova exigida |
|---|---|---|
| Instalação/CLI | Clone de trabalho limpo e ambiente `uv`. | Ajuda e import funcionam, dependências selecionadas resolvidas. |
| Geração | Uma tarefa HumanEval+ e uma MBPP+. | Chamada real, resposta, construção do candidato e oracle final persistidos. |
| Professor | Dois candidatos de treino, ao menos um com erro. | Chamada real e justificativas ligadas às labels; parsing/fallback visível. |
| Detecção | Dois a quatro candidatos originais. | Modelo real classifica; ao menos uma saída estruturada válida atravessa parser e escrita. |
| Estática | Casos corretos, syntax e undefined name. | Compile e Pyright reais; skip de Pyright após compile inválido. |
| Feedback | Dois candidatos da mesma origem da detecção. | Diagnósticos reais fornecidos; uma decisão por candidato, sem reparo. |
| Revisão individual | Uma tarefa, até dois ciclos. | Geração, ferramentas, decisão e avaliação final reais. |
| Revisão dual | Uma tarefa, até dois ciclos. | Developer/Analyzer com históricos separados e oracle apenas final. |
| Treino | Exemplos curtos e dois optimizer steps. | Pesos de adapter mudam, save/reload efetivo e inferência posterior. |
| Busca | Um trial real e segunda invocação. | Estado persiste e trial concluído não se repete. |
| HF detector | Base/adapter local de smoke. | Mesmo caminho de detecção resolve ID e usa o modelo recarregado. |
| Modelo merged | Base científica + adapter de smoke, em save_format merged/both. | Merge salvo, instância fechada, pesos mesclados recarregados e inferência real. |
| Hosted | Uma requisição curta, quando acesso autorizado/disponível. | Transporte real e persistência; sem dados secretos nos logs. |
| Extras estáticos | Um exemplo por ferramenta oferecida. | Executável e parser integram, com códigos de saída interpretados. |
| Cálculos | Fixtures pequenas de resultados. | Métricas/pares/bootstrap/export terminam sem LLM ou oracle. |
| Retomada | Segunda invocação de uma etapa já concluída. | Nenhuma chamada extra para unidades concluídas. |
| Sem TTY | Um comando com saída capturada. | Sem menu obrigatório nem animação; mesmo resultado salvo. |

Usar um modelo local suportado por backend, sem exigir a reprodução integral das tabelas. O destino tem capacidade para modelos; não restringir por inventário deste computador. Testar as particularidades de famílias/formatos oferecidos quando impactarem o carregador, especialmente HF e adapters, em vez de tratar uma chamada Ollama como prova universal.

Integração hospedada só consome créditos se houver autorização e credencial disponíveis no contexto de implementação. Sem acesso, declarar esse item não testado; os testes locais podem estar completos, mas não afirmar que o backend hospedado foi verificado ao vivo. A máquina capaz não substitui autenticação ou disponibilidade do provedor.

### 16.5. Comandos de qualidade futuros

Depois de criar o pacote e seus testes:

```bash
uv run ruff check src tests analysis
uv run python -m compileall -q src tests analysis
uv run pytest -m "not integration and not training"
uv run pytest -m "training and not integration"
uv run mypy src/hallucode
```

Marcar testes que exigem dependências de treinamento; instalar o extra correspondente no job que os executa. Testes de integração exigem opt-in explícito, por exemplo `--live`, implementado em `conftest.py` e documentado. Ao receber esse opt-in, ausência de serviço/modelo exigido é falha de pré-condição, não skip silencioso aprovado.

```bash
uv run pytest tests/integration/test_static.py --live
uv run pytest tests/integration/test_ollama.py --live
uv run pytest tests/integration/test_hf_training.py --live
uv run pytest tests/integration/test_smoke.py --live
```

O teste de smoke deve chamar os mesmos serviços da CLI, sem uma implementação paralela simplificada. O validador também executa ao menos os comandos de uso documentados para confirmar o entry point. Não rodar treinamento duas vezes sem necessidade: uma execução pode fornecer evidência tanto ao teste integrado quanto à cadeia de smoke, se usar as mesmas condições e o resultado for mantido para recarga.


## 17. Preparação para o agente que recebeu este guia

### 17.1. Começar com este arquivo, sem depender da conversa

Você é o agente executor na máquina de destino. Receber este guia significa receber a tarefa de implementar sua especificação. Leia-o inteiro, abra o código de origem e inicie a execução por ondas. Não peça ao autor para explicar outra vez a arquitetura, as pastas, o teste mínimo ou o significado de cada atividade.

Se o repositório de origem já estiver disponível, leia suas instruções locais e preserve alterações existentes. Se só este Markdown tiver sido enviado, obtenha o código do repositório informado no início. A referência inspecionada é `2744923` no ramo `evalplus`; ela serve para localizar os achados, não para descartar atualizações posteriores do autor.

Preparação conceitual:

1. Localizar ou clonar o repositório de origem, sem colocar credenciais em comandos ou logs.
2. Inspecionar branch, alterações locais e instruções aplicáveis.
3. Comparar a origem disponível com a revisão usada no guia; adaptar referências de linhas que tenham mudado.
4. Preparar uma branch/worktree isolada, com prefixo `codex/` quando aplicável, preservando a árvore de trabalho do autor.
5. Manter os resultados congelados acessíveis como entrada de leitura. Não iniciar um rebuild para obter dados que já existem.
6. Criar o esqueleto real do pacote, contratos compartilhados e backlog de implementação.
7. Distribuir trabalho conforme as ondas seguintes.

Um exemplo de preparação de worktree, somente quando adequado ao ambiente recebido:

```bash
git status --short --branch
git worktree add -b codex/replication ../HalluCodeReplication HEAD
```

Não executar esse comando cegamente se a branch/worktree já existe. Reutilizar uma área apropriada ou escolher outro nome. Não usar `reset --hard`, reescrever histórico, forçar checkout sobre alterações ou enviar commits para o remoto para cumprir esta tarefa.

A árvore final é o repositório de código na raiz, não um subprojeto `replication/` enterrado dentro do projeto antigo. O worktree é mecanismo de trabalho, não parte da arquitetura pública. Artigo e materiais editoriais permanecem preservados na origem e fora da entrega de código.

### 17.2. Registro de trabalho enxuto

O coordenador pode manter `.agent-work/plan.md` e relatórios temporários ignorados. Esse material é operacional, não dado publicado. Acrescentar `/.agent-work/` aos ignorados se usar essa pasta. A entrega pública precisa apenas de `docs/implementation.md` com resultado final e instruções úteis; não publicar centenas de mensagens e relatórios de subagentes.

Cada tarefa tem ID, dono, arquivos permitidos, dependências, critérios de aceite e estado: pendente, pronta, em execução, em revisão, concluída ou bloqueada por condição externa identificada. Uma tarefa não fica concluída apenas porque o filho disse que terminou.

Registrar pendências concretas: função ausente, teste falhando, modelo inacessível, contrato incompatível. Evitar status vagos como melhorar infraestrutura ou finalizar depois. O coordenador não abandona tarefas pendentes ao terminar uma onda.

## 18. Equipe de implementação e paralelismo

### 18.1. Dois paralelismos independentes

**Engenharia:** subagentes implementam módulos e testes em paralelo, em arquivos de propriedade definida.

**Experimento:** o código executa inferência e ferramentas com limites próprios; Developer/Analyzer são papéis do experimento. A quantidade de agentes que escreve o software não define a quantidade de LLMs carregados, workers de treino ou chamadas por tarefa.

Nunca paralelizar dois trials na mesma GPU/SQLite apenas porque existem vagas para subagentes de engenharia. A validação real tem um coordenador de recursos. Outros agentes podem revisar documentação ou executar testes CPU independentes enquanto a GPU está ocupada.

### 18.2. Coordenador e contrato antes do fan-out

O coordenador é responsável pelo resultado integrado. Antes de delegar implementação, estabilizar:

- nomes de atividades e entry point;
- tipos mínimos de tarefa, candidato, resultado, previsão, diagnóstico e ciclo;
- assinaturas de backend, construtor de candidato, ferramentas e avaliação final;
- campos dos YAMLs e resolução de caminhos;
- estados de erro/parsing e convenção de retomada;
- eventos mínimos e caminho de outputs;
- ownership de arquivos compartilhados e fixtures.

Assinaturas conceituais a fixar em código tipado:

```text
build_candidate(TaskSpec, delivered_response) -> CandidateSource
backend.generate(ChatRequest) -> ChatResponse
tools.inspect(CandidateSource) -> StaticFeedback
oracle.evaluate(OracleTask, CandidateSource) -> ReferenceOutcome
detector.predict(TaskSpec, delivered_response, feedback?) -> Prediction
revision.run(TaskSpec, protocol, backend, tools) -> SubmittedCandidate
```

`revision.run` não recebe os testes. Seu runner externo avalia o `SubmittedCandidate` uma vez. O construtor não deve reconstruir novamente uma fonte já adaptada sem distinguir os tipos; testar idempotência do uso, evitando duplicar assinatura/corpo.

Definir assinaturas não significa terminar a tarefa com stubs. Interfaces mínimas permitem paralelismo; implementações e testes precisam substituí-las antes do aceite.

### 18.3. Ownership por frente

| Frente | Arquivos sob responsabilidade | Testes próprios | Dependência para começar |
|---|---|---|---|
| Coordenação | `domain/*`, `application.py`, composição final, docs principais, integração. | Contratos de integração e smoke final. | Leitura da origem. |
| Configuração/estado | `config/*`, `storage/*`, regras de saída e retomada. | `test_config.py`, `test_storage.py`. | Tipos básicos congelados. |
| Inferência | `providers/*`, `prompts/*`, `parsing/*`. | `test_providers.py`, `test_prompts.py`, `test_parsing.py`. | Request/Response e TaskSpec. |
| Observabilidade | `runtime/*`, `observability/*`; CLI quando atribuída pelo coordenador. | `test_observability.py`, testes de cancelamento/scheduler. | Eventos e estados comuns. |
| Dados/execução | `datasets/*`, `oracle/*`, `generation/*`, `rationales/*`. | `test_datasets.py`, `test_oracle.py`, integração de geração/professor. | Storage e backend mínimos. |
| Detecção/ferramentas | `detection/*`, `tools/*`. | `test_detection.py`, `test_tools.py`, integração estática. | Tipos, fonte candidata e provider. |
| Treinamento | `training/*`; solicita mudanças de carregador ao dono de HF. | `test_training.py`, `test_search.py`, teste real HF. | Split, exemplos, backend HF e métricas. |
| Revisão | `revision/*`. | `test_revision_single.py`, `test_revision_dual.py`. | Backend, prompts, ferramentas e persistência. |
| Cálculos | `metrics/*`, `analysis/*`, `docs/results.md`. | `test_metrics.py`, `test_analysis.py`. | Tipos e regras de agregação. |
| Qualidade | Revisão independente e execução dos critérios de aceite. | Integrações coordenadas; não substitui testes dos donos. | Componentes integrados. |

São frentes lógicas, não dez agentes simultâneos. A mesma vaga pode executar frentes diferentes em ondas. O dono de um pacote permanece a referência para mudanças enquanto outros o consomem.

`conftest.py`, `pyproject.toml`, lockfile, tipos compartilhados e configuração base têm um único dono designado. Pedidos de alteração passam por ele; não permitir que três agentes editem simultaneamente o mesmo catálogo ou arquivo de fixtures. O agente consumidor informa o contrato de que precisa e um exemplo mínimo, sem alterar silenciosamente o pacote de outro.

### 18.4. Limite de vagas e delegação aninhada

Consultar o limite real de concorrência da ferramenta. Plano base compatível com quatro vagas totais: coordenador + três trabalhadores. Se houver menos, serializar parte da onda mantendo a mesma divisão. Mais vagas permitem subdividir tarefas independentes, não dispensam integração.

Um pai só cria filhos se houver vagas livres. Não manter três pais esperando filhos quando todas as vagas já estão ocupadas. Terminar trabalho independente de uma frente, devolver sua vaga e então abrir a subdivisão necessária. O coordenador controla essas transições.

Padrão para uma frente grande com duas vagas livres:

```text
coordenador
  -> agente responsável por treinamento
       -> filho A: exemplos + adapters + loss + testes numéricos
       -> filho B: search + retention + testes de estado
       -> pai: trainer + objective + validation + integração da frente
```

Pai e filhos têm arquivos distintos. O pai não refaz silenciosamente tudo que delegou; verifica resultados, integra e corrige incompatibilidades. Se só houver uma vaga de trabalhador, a frente é executada sequencialmente por esse agente.

## 19. Ondas de execução e critérios de passagem

### Onda 0 — contratos e área de trabalho

**Responsável:** coordenador.

Entregar branch/worktree isolada, pacote importável mínimo, tipos/protocolos, convenções de configuração/saída e backlog com ownership. Criar fixtures pequenas de identidade/labels e chaves de retomada. Ler as implementações de origem relevantes antes de escolher comportamento.

**Passagem:** contratos existem em arquivos concretos, não apenas em texto; ajuda básica pode ser exercitada sem carregar modelos; nenhuma alteração no artigo ou bruto. Ainda não declarar produto funcional.

### Onda 1 — três frentes independentes

| Trabalhador | Implementação | Pode paralelizar internamente quando houver vaga |
|---|---|---|
| A | Configuração, storage e retomada. | Configuração versus persistência, com tipos compartilhados sob coordenação. |
| B | Providers, prompts e parsing. | Transporte versus prompts/parsing; HF loading tem dono único. |
| C | Runtime, observabilidade e CLI básica. | Estado/renderização versus logging/cancelamento. |

O coordenador mantém contratos e começa métricas puras com fixtures. Nenhum agente roda treinamento ou grandes inferências nesta onda. Testes de transporte usam respostas controladas; modelos reais virão na validação após integração.

**Passagem:** YAMLs realmente carregam, IDs inválidos falham, JSONL retoma, prompts/parsers caracterizados, provider não conhece Rich, painel sem TTY encerra e logs abrem/fecham por sessão. Integrar pequenos conjuntos de arquivos e corrigir interfaces antes de avançar.

### Onda 2 — operações científicas principais

| Trabalhador | Implementação | Dependências |
|---|---|---|
| A | Datasets, split/balance, candidate builder, oracle, geração e professores. | Config/storage/providers. |
| B | Compile/Pyright, adaptadores opcionais e executor comum de detecção/feedback. | CandidateSource, requests, parsing e eventos. |
| C | SFT, adapters, loss, validação, Optuna e checkpoints. | HF loading, split e métricas. |

O coordenador integra leituras legadas e cálculos de resultados, sem copiar sistemas de auditoria. Se a frente C precisa de exemplos/split ainda em construção, pode implementar loss/checkpoint/search sobre fixtures, mas a integração real de treino aguarda o contrato pronto. Não criar um segundo split para desbloquear o trabalho.

A frente A é grande: se outras frentes concluírem e liberarem vagas, subdividir candidate/oracle de join/split/professores. A frente B pode subdividir ferramentas opcionais em filhos por adaptador. Não abrir subagentes extras sem capacidade.

**Passagem:** testes determinísticos e subprocessos pequenos passam; detecção sem/com feedback usa o mesmo serviço; treino tem configuração consumida e não apenas wrapper vazio; erros e retomada são coerentes. Ainda não afirmar integração real de LLMs sem executá-la.

### Onda 3 — agentes experimentais e acabamento funcional

| Trabalhador | Implementação |
|---|---|
| A | Máquina de estados e protocolo individual. |
| B | Protocolo dual e históricos, sobre interfaces fixadas com A. |
| C | Scripts científicos, dados compactados selecionados e documentação de uso. |

Antes desta onda, o coordenador fixa ownership: `engine.py` pertence a A; `dual.py` e `history.py` pertencem a B; alterações no motor solicitadas por B são integradas por A. Não implementar dois motores completos em paralelo e depois escolher um.

A e B escrevem testes com sequências programadas de respostas: submit cedo, revisão, vazio, falha e limite. C mantém os arquivos selecionados como dados ordinários, documenta extração e não executa referências/LLM escondidos nos scripts de análise.

**Passagem:** todos os caminhos de revisão têm testes; oracle aparece somente no runner final; históricos isolados; nomes públicos curtos; dados compactados e processados ignorados; nenhum material editorial copiado.

### Onda 4 — revisão técnica independente

Liberar os implementadores para uma rodada de revisão por agentes que não sejam os autores do trecho. Revisões podem ocorrer em paralelo:

1. **Contratos e vazamento:** entradas de detector, professor e revisão; labels; split; populações; maioria; teste final único.
2. **Infraestrutura:** configuração, retry, escrita, retomada, concorrência, logs, UI e encerramento.
3. **Treino e aceite:** loss, targets, tokenização, validação, Optuna, adapter/merge e falsos passes.

Cada revisor entrega achado com arquivo/linha, gatilho, impacto e correção. Não basta dizer parece bom. Revisor não modifica arquivos de dono ativo; o coordenador devolve o achado ao dono e acompanha correção/teste. Divergência de opinião deve ser resolvida pela fonte e contrato, não por votação de agentes.

**Passagem:** correções materiais integradas, testes direcionados passam e não restam placeholders, retornos fabricados ou caminhos documentados sem implementação. Compilação sozinha não encerra a onda.

### Onda 5 — validação real em fila de recursos

Um agente validador recebe posse dos recursos de teste e executa a matriz da seção 16 na máquina de destino. Outros agentes podem revisar docs/testes CPU sem disputar os modelos.

Sequência sugerida:

1. Instalar ambiente e executar testes determinísticos.
2. Conferir backend local e executar geração, professor, detecção e feedback pequenos.
3. Executar ferramentas reais e revisão individual/dual.
4. Fechar recursos de inferência antes do treino quando compartilham GPU.
5. Treinar smoke, salvar/recarregar adapter e inferir; testar merge oferecido.
6. Executar trial de busca curto e provar retomada.
7. Testar caminhos HF/Ollama e hospedado quando disponível/permitido.
8. Repetir uma etapa concluída para provar que não refaz chamadas.
9. Rodar sem TTY e observar logs completos/fechados.
10. Executar cálculos sobre fixtures armazenadas, sem LLM ou oracle.

Não executar a pesquisa inteira para provar que os componentes funcionam. Não inferir aprovação de um backend porque outro passou. Se uma integração falhar, encaminhar evidência ao dono, corrigir, repetir o teste afetado e qualquer teste de integração impactado.

**Passagem:** evidência de execução real para os caminhos obrigatórios, arquivos locais válidos e relatório exato de comandos/saídas. Dependência externa ausente fica explicitamente não testada; não usar skips para anunciar conclusão completa.

### Onda 6 — fechamento da entrega

O coordenador confere a árvore final, documentação, ignorados, testes e código. A seleção pública não inclui paper, pesos, processados, segredos, logs ou lixo histórico. O programa cria diretórios necessários ao rodar, sem depender de arquivos ignorados que só existam no ambiente do desenvolvedor.

Remover duplicação temporária e wrappers de migração que não precisam permanecer. Preservar compatibilidade de leitura necessária aos arquivos publicados. Não eliminar dados da origem para limpar a branch; manter a seleção e a origem separadas durante todo o trabalho.

**Passagem:** todos os critérios da seção 22 atendidos; resumo final autossuficiente e código local pronto para revisão. Publicação remota é outra ação, executada apenas quando autorizada.

## 20. Contrato de cada delegação

Usar tarefas autossuficientes e pequenas o suficiente para um filho terminar. Exemplo de mensagem do coordenador, adaptando os campos:

```text
Objetivo: implementar [capacidade] conforme GUIA_REPOSITORIO.md, seções [números].
Origem a ler: [arquivos/funções concretos].
Arquivos permitidos: [lista fechada de código/testes].
Contratos de que depende: [tipos/assinaturas e estado atual].
Entregável: implementação real, testes relevantes e nota curta de integração.
Aceite: [comportamentos observáveis e comandos aplicáveis].
Limites: <=200 linhas físicas por arquivo; não editar paper/raw/pesos;
        não alterar arquivos de outro dono nem executar treino fora da fila.
Delegação: pode criar até [n] filhos se houver vagas, com ownership distinto.
Relato: arquivos alterados, comportamento, testes executados, falhas/lacunas.
Se precisar de outro pacote: pedir ao coordenador com exemplo do contrato;
                            não duplicar a funcionalidade para contornar.
```

Relato de conclusão do filho:

```text
Tarefa: ID e capacidade.
Arquivos: lista e pontos principais.
Comportamento: o que entrou e o que sai; diferenças intencionais.
Testes: comandos realmente executados, resultado e evidência curta.
Integração: consumidores/contratos afetados.
Pendências: concretas, ou nenhuma.
Recursos: jobs/processos abertos e estado; fechar os próprios ao terminar.
```

Não exigir relatório longo de cada subagente. Código e testes são a entrega. O coordenador lê mudanças, executa os testes de integração relevantes e atualiza o backlog. Não confiar em testes que só exercitam uma cópia simplificada escrita pelo próprio filho.

### 20.1. Quando pedir ajuda de outra frente

| Situação | Ação correta | Evitar |
|---|---|---|
| HF não carrega a família científica. | Dono de treino pede ajuste ao dono de `hf_loading.py`, com erro e caso mínimo. | Copiar outro loader em training ou trocar o modelo silenciosamente. |
| Detecção precisa de ID que o join perdeu. | Solicitar campo/vínculo explícito ao dono de dados, preservando leitor legado. | Usar índice local de enumeração como identidade universal. |
| Dual precisa de novo estado do engine. | Acordar contrato com dono do motor e adicionar teste de transição. | Criar `dual_engine.py` duplicando todo o loop. |
| UI precisa mostrar trial/loss. | Emitir evento tipado do trainer; renderer o consome. | Importar Rich no cálculo de loss. |
| Parser não aceita resposta real. | Adicionar fixture reduzida e corrigir regra compatível; preservar raw/status. | Preencher label esperada para o smoke passar. |
| Ferramenta sinaliza achado com retorno não zero. | Corrigir adaptador conforme contrato do executável. | Marcar todo retorno não zero como indisponível. |
| Bootstrap antigo executa oracle. | Portar somente cálculo sobre resultados pareados já salvos. | Rodar benchmark escondido no comando de análise. |
| Teste real usa GPU ocupada. | Aguardar liberação coordenada e seguir fila. | Abrir outro treinamento concorrente ou matar processo alheio. |

### 20.2. Continuação e tratamento de falhas

Não parar após uma onda, após gerar a árvore ou porque os testes unitários passaram. Continuar implementando, integrando e testando até o fechamento. Um agente pode terminar sua subtask; o coordenador continua com o restante.

Falha de código gera correção, teste direcionado e nova integração. Não repetir uma bateria cara inteira se a mudança afetou só um parser; repetir o necessário e ampliar apenas se houver impacto. Não deixar um erro conhecido em TODO para chamar o produto de funcional.

Uma limitação externa real — acesso a checkpoint restrito, serviço hospedado indisponível, credencial ausente — não autoriza fabricar aprovação nem trocar a condição científica. Resolver tudo o que for independente, registrar precisamente o que falta e solicitar somente a informação/acesso indispensável quando não existir nos recursos fornecidos. Não pedir aprovação para cada arquivo, teste CPU ou decisão técnica já coberta pelo guia.

Se houver limite da ferramenta/sessão que obrigue transferência, salvar estado concreto, tarefas prontas e evidências, permitindo continuação sem reiniciar. Isso não transforma trabalho pendente em concluído. Não anunciar execução em segundo plano depois de encerrar se não houver processo real acompanhável.

## 21. Documentação que deve permanecer

| Arquivo | Conteúdo necessário | Evitar |
|---|---|---|
| `README.md` | O que faz; instalação por capacidade; extração simples; comandos de uso; teste mínimo; onde ficam saídas. | História de tentativas, justificativas defensivas e um tutorial de todas as bibliotecas. |
| `docs/architecture.md` | Fluxos e interfaces, dependências entre camadas, IDs e política de erros/retomada. | Repetir este guia inteiro ou descrever cada linha do código. |
| `docs/data.md` | Cada pacote, arquivos internos, formato e ligação por IDs; como abrir/extrair. | Manifest/portal de verificação, auditorias ou certificações. |
| `docs/models.md` | Backend, referência exata, obtenção, adapter/base e variáveis de acesso. | Pesos, credenciais ou promessa de checkpoint indisponível. |
| `docs/experiments.md` | YAML de cada condição e diferenças para smoke; parâmetros que alteram o procedimento. | Termos phase/RQ usados como sinônimos ou defaults silenciosos. |
| `docs/results.md` | Mapa curto entre perguntas/resultados do artigo e operações, arquivos e métricas do repositório. | Copiar seções, tabelas, figuras, bibliografia ou texto completo do paper. |
| `docs/implementation.md` | Capacidades entregues, comandos/testes executados e limitações reais restantes. | Dizer passou sem evidência; transcrição de todos os agentes. |
| `AGENTS.md` | Regras práticas do código novo, comandos de desenvolvimento e proteção dos dados/modelos. | Contexto antigo de sete RQs apresentado como organização científica atual. |

O paper é base de consulta durante a engenharia, não entregável do repositório limpo. Não manter `sqj/`, `article/`, `sqj_final/`, template, `.bib`, PDF ou pacote Overleaf na árvore da versão limpa. Preservá-los na origem; não editá-los para adequar o código e não reescrever o histórico Git para removê-los retroativamente. `configs/experiments/` guarda apenas parâmetros dos experimentos, sem conteúdo editorial.

## 22. Definição de conclusão

### 22.1. Aceite de código

- [ ] Todas as atividades da seção 1 têm implementação real e comando utilizável.
- [ ] Nenhum módulo de código ultrapassa 200 linhas físicas; sem contorno por minificação/strings/exec.
- [ ] Há uma implementação de transporte por backend, prompts separados e parsing compartilhado.
- [ ] Há um executor de detecção reutilizado por feedback e um serviço de ferramentas reutilizado pela revisão.
- [ ] Individual e dual preservam seus contratos de último ciclo, histórico e teste final único.
- [ ] Split é por tarefa; balanceamento só afeta treino; avaliação continua multilabel.
- [ ] Treino padrão e ponderado estão implementados; Optuna persiste e retoma corretamente.
- [ ] Adapter treinado foi salvo, recarregado e usado; merge oferecido também foi testado.
- [ ] Configurações inválidas e ausência de modelos não terminam como sucesso vazio.
- [ ] Retomada impede mistura de configuração incompatível e trata saída interrompida.
- [ ] Rich e logs funcionam em todas as operações, inclusive sem TTY.
- [ ] Não há stubs, `NotImplementedError` em caminhos anunciados, métricas fabricadas ou exceções silenciadas para aprovação.

### 22.2. Aceite dos testes

- [ ] Testes determinísticos de contratos, contagens, split, parsing e transições passaram.
- [ ] Oracle e ferramentas executaram casos pequenos reais.
- [ ] Inferência real percorreu geração, professor, detecção, feedback e os dois protocolos de revisão.
- [ ] Ao menos uma resposta estruturada real atravessou parser e persistência no detector.
- [ ] Treinamento real fez atualizações, loss finita, alteração de adapter, save/reload e inferência posterior.
- [ ] Um trial real e sua retomada foram comprovados sem repetição indevida.
- [ ] Backends/famílias anunciados têm evidência adequada; o que não foi executado está explicitamente não testado.
- [ ] Não exigir igualdade de resposta de LLM nem ganho de qualidade no smoke.
- [ ] Não anunciar conclusão integral se uma operação obrigatória só foi simulada ou pulada.

### 22.3. Aceite do repositório

- [ ] Dados selecionados estão em `data/raw/` compactados e documentados.
- [ ] `data/processed/` não tem nenhum arquivo rastreado, nem exceções ocultas.
- [ ] Nenhum peso, adapter, merge, checkpoint, segredo, cache ou log foi adicionado ao Git.
- [ ] YAMLs não dependem de `/mnt/ssd`, `/home/rublima` ou outra pasta pessoal fixa.
- [ ] Saídas de smoke e novas inferências estão isoladas dos dados congelados.
- [ ] Scripts científicos não carregam LLM nem executam referências por efeito colateral.
- [ ] Não foi construída uma infraestrutura de verificação de dados.
- [ ] Nenhum conteúdo editorial do paper foi transportado; existe apenas documentação de orientação.
- [ ] A origem, alterações do autor e modelos preexistentes foram preservados.
- [ ] README descreve comandos que foram efetivamente testados.

### 22.4. Resposta final do executor

Entregar uma resposta breve, acompanhada de `docs/implementation.md`: onde está o código, quais capacidades funcionam, quais testes reais foram executados, como repetir o smoke e qualquer limitação externa concreta. Não narrar a conversa entre subagentes nem listar planos que substituam implementação.

O término normal é um repositório funcional, com treino e operações executáveis, dados disponibilizados como arquivos e documentação suficiente para outra pessoa se orientar. Esta especificação não exige reproduzir todos os resultados de LLM, redistribuir modelos, editar o artigo ou construir um sistema de certificação dos dados.
