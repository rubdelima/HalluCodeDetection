# OPEN_QUESTIONS.md

Perguntas abertas do manuscrito SQJ. Nenhuma deve ser respondida por suposição.
Cada item indica por que importa e quem decide.

## 1. Qual corpus é a fonte de verdade?

- **Contexto:** o guia 01 afirma que o corpus foi reprocessado com temperatura 0.0
  e que a cobertura do GPT-OSS foi corrigida. No repositório, a geração da Fase 1
  está em `model_temperature: 1.0` (`config.yaml`, linha 120), o
  `dataset_base.json` não guarda temperatura nem hash de prompt, e o build é de
  2026-08-21.
- **Impacto:** qualquer número de geração ou de detecção depende dessa definição;
  o guia proíbe reciclar resultados do PDF antigo.
- **Decisão:** autor (Rubens), antes de escrever Results.

## 2. Como os subtipos serão anotados no corpus final?

- **Contexto:** o guia 04 fixa a hierarquia (mismatch de entrega sob Syntax,
  timeout sob Runtime), mas deixa duas regras estreitas em aberto: o tratamento
  de respostas recuperáveis que violam o contrato e a unidade dos 67 timeouts
  (eventos de teste, candidatos ou pares modelo-tarefa).
- **Impacto:** define a contagem dos subtipos e a consistência entre tabela e
  texto, sem alterar as saídas do detector.
- **Decisão:** autor, ao subir os dados finais.

## 3. Os subtipos entram nas métricas?

- **Resolvido pelo guia 04:** não. O detector prevê quatro rótulos; os subtipos
  são descritivos. Não há Macro-F1 de cinco classes nem treino para subtipos.
  Resta confirmar se as anotações finais sustentam as contagens de subtipo.

## 4. Quais correções metodológicas ficam de fora?

- **Contexto:** o autor informou que parte das correções do guia 01 não será
  aplicada, sem especificar quais.
- **Impacto:** delimita o que vira limitação declarada e o que vira correção.
- **Decisão:** autor. Candidatos típicos: ablação label-only, controle sem
  ferramentas para todos os modelos, sensibilidade de temperatura.

## 5. Ablação label-only

- **Contexto:** não executável nesta máquina (sem GPU e sem `/mnt/ssd`).
- **Impacto:** sem ela, nenhum ganho pode ser atribuído aos rationales; o texto
  deve atribuir o efeito ao procedimento completo de fine-tuning.
- **Decisão:** autor confirma a redação de limitação e a inclusão em trabalho
  futuro.

## 6. Controle de iteração sem ferramentas

- **Contexto:** existe apenas para o coorte DeepSeek (542 pares com revisor
  pareado). O endpoint do MiMo responde 410 e não permite o mesmo controle.
- **Impacto:** o efeito das ferramentas só pode ser afirmado no coorte pareado;
  o coorte MiMo fica descritivo.
- **Decisão:** autor confirma o escopo da afirmação.

## 7. Disponibilidade de dados

- **Contexto:** o guia exige declaração real, com repositório/DOI ou restrição.
  Liberação proposta não conta.
- **Decisão:** autor define repositório, licença e versão.

## 8. Metadados de autoria

- **Contexto:** `main.tex` tem apenas Rubens Nascimento de Lima, com afiliação,
  ORCID e e-mail provisórios.
- **Decisão:** autor informa coautores, ordem, afiliações e e-mail correspondente.

## 9. Figuras

- **Contexto:** nenhuma figura no esqueleto. O guia 02 fixa EPS/TIFF, dpi mínimo,
  contraste, legendas fora da imagem e proíbe títulos dentro do gráfico.
- **Decisão:** autor define quais gráficos sobrevivem à reclassificação; o
  contrato está em `sqj/figures/README.md`.

## 10. Prazo e rota da chamada especial

- **Contexto:** o prazo de 15/01/2027 consta nos documentos do projeto, mas não
  apareceu no texto recuperado da chamada em 2026-11-23.
- **Decisão:** autor reconfirma no portal antes de submeter.
