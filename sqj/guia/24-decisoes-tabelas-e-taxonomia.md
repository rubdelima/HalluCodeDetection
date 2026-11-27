# Guia de revisão: taxonomia e apresentação dos modelos

Este documento reúne as decisões conversadas com o autor para orientar o agente
que fará uma revisão posterior do artigo SQJ. Ele é um guia de trabalho, não uma
alteração do manuscrito. A conversa ainda está em andamento; acrescente novas
decisões a este arquivo quando o autor as confirmar.

## Tabela 1: substituir por texto discursivo — decisão confirmada

**Decisão:** retirar a tabela de definições dos resultados e apresentar seu
conteúdo em prosa científica no corpo da seção de metodologia. O autor prefere
explicar as categorias de forma discursiva a manter uma tabela com uma coluna
de subtipos que contém, por exemplo, `None` para Functional Error.

No estado atual, a tabela é “Operational outcome labels”, em
`sqj/sections/02_methodology.tex`, identificada por `tab:outcomes`. As definições
e explicações relacionadas já aparecem antes dela na mesma subseção. Ao executar
esta decisão, o agente deve integrá-las em um texto coeso, sem simplesmente
acrescentar parágrafos duplicados e sem manter a tabela por conveniência.

### Orientação para a redação futura

- Explicar as quatro categorias, preferencialmente em parágrafos distintos:
  Syntax Error, Runtime Error, Functional Error e Correct. O autor quer que o
  leitor compreenda o significado de cada rótulo e sua relação com falhas no
  código gerado e com a discussão sobre alucinações de código.
- Explicar a relação com alucinações com precisão científica e evidência
  adequada. Uma manifestação observada não prova o estado interno, a intenção
  ou a falta de conhecimento do modelo. Não afirmar que toda falha detectada
  constitui necessariamente uma alucinação no sentido de outra taxonomia;
  distinguir a definição operacional deste estudo do conceito na literatura.
- Preservar a definição histórica de **Syntax**: inclui falhas gramaticais e
  determinadas falhas de entrega ou extração. Algumas respostas podem violar o
  contrato de entrega mesmo quando código compilável pode ser recuperado; não
  restringir silenciosamente o rótulo a sintaxe Python inválida.
- Preservar **Runtime** como exceção ou tempo esgotado durante a execução de
  código compilável. O limite de 30 segundos aplica-se a cada processo iniciado,
  não a cada teste individual.
- Preservar **Functional** como resultado divergente do esperado em um teste
  concluído. A ausência de subtipos reportados não exige escrever `None` na
  prosa; não inventar novos subtipos.
- Preservar **Correct** como compilação e aprovação nos testes disponíveis,
  sem erro registrado. Isso representa sucesso relativo à suíte de testes, não
  prova de correção universal.
- Preservar a regra multilabel: Runtime e Functional podem ocorrer juntos;
  Correct é exclusivo dos rótulos de erro. Manter também a distinção entre a
  resposta entregue ao detector e o candidato recuperado pelo procedimento de
  extração.
- Atualizar as referências cruzadas à tabela removida, inclusive as existentes
  na descrição da taxonomia e na seção de configuração experimental. Evitar
  referências quebradas e conferir a renumeração automática das demais tabelas.
- Não alterar rótulos, dados, contagens, resultados ou procedimento experimental
  para tornar a nova explicação mais simples. Verificar citações novas contra as
  fontes reais antes de incluí-las.

## Tabela 2: apresentação compacta dos modelos — decisão confirmada

O autor também apontou repetição na tabela “Models and roles”, em
`sqj/sections/03_experimental_setup.tex`: as funções “generation”, “detection”
e “teacher” se repetem, assim como o nome da mesma família de modelos nos
detectores especializados.

**Decisões confirmadas pelo autor:**

- Na coluna de funções, substituir a repetição de palavras por siglas: **G**
  para geração de código, **D** para detecção e **T** para atuação como modelo
  professor na geração de explicações. Combinar as siglas conforme as funções
  realmente desempenhadas por cada modelo e esclarecer seu significado em uma
  nota abaixo da tabela.
- Nas linhas dos detectores especializados, usar nomes compactos que
  diferenciem as quatro variantes, sem repetir o nome completo da mesma base
  em cada linha. A nota abaixo deve informar que todos são variantes
  especializadas derivadas do **Gemma 4 E4B**. As designações abreviadas devem
  permanecer consistentes com a explicação das variantes ao longo do texto.
- Escolher um título descritivo e proporcional: o autor considerou “Models
  and roles” curto demais. Ele deve comunicar claramente o conteúdo da tabela,
  sem voltar a se tornar um parágrafo. As explicações pertencem à nota abaixo.
- Acrescentar uma coluna **Reference** à tabela, junto de **Model**, **Size**
  e **Role**, para citar a fonte de cada modelo diretamente na linha ou no
  agrupamento pertinente. Assim, o parágrafo que apenas enumera identidades e
  citações de modelos na seção “Models and Inference Configuration” pode ser
  incorporado à tabela. O objetivo é reservar o texto para a discussão dos
  modelos e de suas escolhas experimentais, sem uma lista expositiva repetida.
- Após a retirada da antiga Tabela 1, esta tabela de modelos passa a ser a
  primeira; usar referências cruzadas automáticas do LaTeX, sem fixar o número
  manualmente. Em cada linha, associar o modelo à fonte correta, inclusive ao
  cartão específico do Qwen3-Coder de 30B. As quatro variantes especializadas
  são derivadas de um checkpoint base: a citação da fonte da base pode ser
  compartilhada, mas não deve ser apresentada como se documentasse os
  checkpoints ajustados produzidos neste estudo.
- Manter as informações metodológicas úteis do parágrafo ou do entorno, como
  a distinção entre o cartão público MiMo e o nome usado pelo provedor, no
  lugar mais adequado e de forma concisa. A referência pública não comprova,
  por si só, a identidade exata dos pesos servidos pelo provedor.

Na implementação, conferir cada papel com a tabela e os registros atuais; não
atribuir geração ou função de professor a um modelo apenas porque ele pertence
à mesma família de outro. As linhas de base e os comparadores hospedados devem
continuar distinguíveis. Não alterar tamanhos, identidades, papéis, resultados
ou o significado das condições para reduzir a repetição. Conferir o espaço e a
legibilidade da coluna de referências no PDF; se necessário, avaliar uma tabela
mais larga sem eliminar informações. A sugestão de mover as referências para a
tabela está aceita como direção de trabalho, sujeita ao refinamento do autor.

## Tabela atual da divisão por tarefa — manter

O autor revisou a atual Tabela 3, “Task-level split”, e considera que ela está
adequada. Não modificar seu conteúdo nem sua apresentação por iniciativa
própria. A numeração exibida deve ser atualizada automaticamente depois da
remoção da Tabela 1 e da eventual inclusão de novas tabelas.

## Treinamento dos detectores especializados — nova tabela

**Direção confirmada:** na subseção “Specialized Detector Training”, organizar
os valores hoje enumerados em texto corrido em uma tabela concisa, em vez de
deixá-los em um trecho predominantemente expositivo. Manter no texto a
explicação do método e das decisões necessárias à interpretação.

O trecho atual apresenta, entre outros itens, valores pesquisados para rank e
alpha de LoRA, dropout, taxa de aprendizagem, bias e épocas. Ao preparar a
tabela, conferir cada valor e sua aplicação nas configurações e nos registros
experimentais: não pressupor que todas as alternativas foram usadas em todos os
estudos ou que valores enumerados representam a configuração de cada checkpoint.
O formato, o título e o recorte final da nova tabela podem ser refinados com o
autor durante a conversa.

Preservar a distinção entre o espaço de busca, os valores efetivamente testados,
as configurações selecionadas e a distribuição de estados dos trials. Se
informações sobre balanceamento forem tabuladas, identificar claramente a
ordem dos rótulos e preservar que a exclusão e a amostragem ocorreram apenas no
treino. Não alterar os números, o procedimento, as fontes ou a conclusão sobre
a ausência de uma ablação isolada das explicações. Manter as referências de
LoRA, QLoRA e Optuna associadas às afirmações apropriadas.

## Tabela atual 4: confiabilidade dos modelos gerais — proposta de redução

O autor considera a tabela atual visualmente carregada e quer uma proposta com
as informações mais relevantes, sem repetir frações e totais em cada célula.
Pediu percentuais nas métricas correspondentes, Macro-F1 com duas casas
decimais, precisão apresentada de forma compacta e destaque visual para os
melhores resultados de cada métrica. Muse Glimmer é o exemplo indicado para
Macro-F1. Não tratar a quantidade de alertas como uma métrica que deva ser
maximizada indiscriminadamente.

### Proposta para discussão, ainda sem alterar o artigo

Título sugerido: **Reliability and detection performance of general-purpose
models**. A tabela abaixo mantém as métricas existentes e os comparadores, mas
retira as contagens e os intervalos das células. Os valores foram transcritos
da tabela atual; Macro-F1 foi arredondado para duas casas. Negrito indica o
melhor valor entre os 14 modelos gerais em cada coluna, não superioridade
estatisticamente comprovada. A regra e os modelos hospedados estão fora dessa
competição visual.

| Modelo | Exact-set (%) | Macro-F1 | Runtime recall (%) | Functional recall (%) | Precisão (%) |
|---|---:|---:|---:|---:|---:|
| Muse Glimmer 30B | **79,7** | **0,55** | 27,8 | 55,5 | **74,8** |
| GPT-OSS 20B | 75,8 | 0,53 | 30,4 | 56,2 | 66,1 |
| Gemma 4 31B | 72,8 | 0,49 | 24,1 | 51,1 | 57,9 |
| Qwen 2.5 Coder 32B | 65,2 | 0,44 | 12,7 | 40,4 | 43,5 |
| Qwen 3.8 27B | 63,0 | 0,43 | 12,7 | 76,1 | 45,3 |
| Qwen 2.5 Coder 7B | 62,3 | 0,34 | 2,5 | 47,1 | 41,3 |
| Qwen 3 Coder 30B | 60,7 | 0,39 | 8,9 | 65,8 | 43,2 |
| Ornith 1.5 35B | 56,2 | 0,36 | 7,6 | 77,9 | 40,7 |
| Devstral Small 2 | 54,0 | 0,39 | 17,7 | 64,0 | 37,1 |
| Gemma 4 E2B IT | 52,1 | 0,35 | 17,7 | 71,7 | 37,8 |
| GLM 4.7 Flash | 50,6 | 0,38 | 26,6 | 65,1 | 37,9 |
| Gemma 4 E4B IT | 46,3 | 0,38 | **32,9** | **87,1** | 36,5 |
| Gemma 3 4B IT | 38,5 | 0,27 | 10,1 | 82,0 | 31,8 |
| Gemma 3 4B | 33,0 | 0,24 | 6,3 | 84,6 | 30,2 |
| **Referência: sempre Correct** | 72,4 | 0,21 | 0,0 | 0,0 | Indefinida |
| DeepSeek V4.1 Flash — comparador hospedado | 76,3 | 0,52 | 13,9 | 52,2 | 68,5 |
| MiMo V2.6 Flash — comparador hospedado | 70,6 | 0,48 | 15,2 | 59,9 | 54,2 |

Nota concisa proposta para a versão final: unidade de análise é o candidato;
conjunto de 1.243 candidatos em 113 tarefas. As bases de Runtime e Functional
são, respectivamente, 79 e 272 casos. Precisão mede alertas sustentados entre
os alertas emitidos. A regra sempre Correct não emite alertas, portanto sua
precisão é indefinida. Negrito destaca o máximo observado entre os modelos
gerais; os comparadores hospedados aparecem em grupo separado. Os denominadores
e detalhes completos devem continuar disponíveis no material de apoio.

**Decisão do autor sobre intervalos e contagens:** manter no texto aqueles que
já foram apresentados para explicar e sustentar a interpretação dos resultados,
sem repeti-los em cada célula da tabela enxuta. Não transformar essa decisão
em exigência de acrescentar todos os intervalos e contagens ao texto ou de
criar outra tabela, pois isso apenas deslocaria o excesso de informação. Os
resultados completos continuam disponíveis nos artefatos existentes. Conferir
que as afirmações de incerteza conservadas no artigo permanecem sustentadas e
que a redução da tabela não apaga informações necessárias para entendê-las.

O negrito indica máximo observado, não significância estatística. Arredondar
apenas para exibição; não recalcular testes ou conclusões a partir de valores
arredondados. Verificar empates nos valores originais antes de destacar máximos.

## Tabela atual 5: desempenho dos detectores especializados

O autor também considera excessivamente carregada a tabela “Performance and
alert risk of specialized detectors”, em `sqj/sections/05_results_rq2.tex`.
Aplicar a mesma direção de simplificação discutida para a tabela de modelos
gerais: apresentar diretamente os percentuais das métricas, sem repetir em
cada célula o numerador, o denominador e o percentual correspondente.

Preservar as condições comparadas, inclusive a regra sempre Correct e o modelo
base. Propor uma disposição enxuta que permita comparar as variantes
especializadas e seu comportamento de alerta sem apagar diferenças relevantes
entre precisão, recall, falsos alarmes e falhas perdidas. Verificar com o autor
quais colunas devem permanecer quando a proposta concreta for apresentada;
não eliminar medidas silenciosamente. Usar uma nota curta quando necessário
para explicar unidades, bases ou abreviações. Simplificar também cabeçalhos
como `FA/900`: deixar a métrica legível no cabeçalho e, caso necessário para a
interpretação, informar a base uma única vez na nota da tabela.

Quando intervalos e contagens já forem usados no texto para fundamentar a
discussão, preservá-los ali sem repeti-los em todas as células. Não ampliar o
texto apenas para transferir toda a tabela para prosa. Os dados completos e os
resultados sem arredondamento permanecem nos artefatos do estudo. A precisão da
regra que não emite alertas continua indefinida, não zero. Se forem destacados
melhores valores, definir o grupo de comparação e conferir a direção de cada
métrica; destaque visual não é teste de significância.

## Regra geral para tabelas comparativas

Em todas as tabelas que comparam modelos, condições ou métodos, evidenciar o
melhor valor de cada coluna, preferencialmente em **negrito**, sempre que a
comparação fizer sentido. A regra abrange também as atuais Tabelas 5, 6 e 7,
além da tabela de modelos gerais já discutida.

- Determinar a direção antes de destacar: em métricas como F1 e recall, maior
  costuma ser melhor; em falsos alarmes, falhas perdidas e regressões, menor
  costuma ser melhor. Não presumir que totais de alertas, contagens de amostra,
  denominadores ou outros campos descritivos tenham um “melhor” universal.
- Destacar empates conforme os valores originais, sem criar ou ocultar
  empates pelo arredondamento. Não comparar diretamente blocos, populações ou
  definições de resultado diferentes.
- Definir o grupo comparado em cada tabela, preservando a separação entre
  modelos gerais, regras de referência, bases e comparadores hospedados quando
  relevante. Não deixar a regra sempre Correct esconder falhas por parecer
  melhor em uma coluna isolada.
- Explicar o significado do destaque em uma nota concisa quando necessário.
  Ele identifica o melhor valor observado, não comprova que a diferença seja
  estatisticamente significativa ou que uma condição domine todas as demais.

## Limites de execução

Por enquanto, a solicitação é **redigir e atualizar este Markdown** para o
agente que receberá as instruções ao fim da conversa. Não alterar arquivos
`.tex`, tabelas, figuras, referências ou dados com base apenas na criação deste
guia. Quando a implementação posterior for solicitada, preservar as mudanças
preexistentes do autor e validar a compilação e as referências cruzadas.
