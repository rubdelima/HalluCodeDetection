# METHODOLOGY_QA.md

**Seção:** `sqj/sections/02_methodology.tex`
**Data:** 2026-11-23
**Guia:** `sqj/guia/04-methodology-guide.md`
**Contrato de estilo:** `sqj/guia/03-writing-contract.md`

## 1. Estado

| Item | Resultado |
|---|---|
| Estrutura | abertura com as três RQs e subseções 3.1 a 3.7 |
| Palavras de prosa | 1.480 |
| Tabela | `tab:outcomes`, quatro rótulos com subtipos |
| Algoritmo | `alg:labels`, rotulagem baseada em execução |
| Citações | `liu2023evalplus`, `hsieh2023distilling` |
| Compilação | 19 páginas, 0 citação indefinida, 0 overfull |
| Em dash / en dash | 0 / 0 |
| `\texttt` | 0 |
| Caminhos, fases, scripts | 0 |
| ProseQA | 2/100, faixa A |

## 2. Decisões aplicadas do guia 04

- **Quatro rótulos no detector:** Syntax, Runtime, Functional, Correct.
- **Mismatch de entrega como subtipo de Syntax**, e não como quinta classe.
- **Timeout como subtipo de Runtime**, com limite de 30 segundos.
- **Temperatura 0.0** declarada uma vez, sem narrar valores anteriores.
- **Sem histórico de correções, execuções anteriores ou versões do corpus.**
- **Parser como extração e normalização**, sem reparar gramática, indentação,
  strings ou lógica. Falha de gramática causada pelo modelo continua sendo erro
  de sintaxe.
- **Multilabel preservado:** Runtime e Functional podem coexistir entre testes;
  Correct é exclusivo.
- **Detector sem oráculo:** recebe especificação e código normalizado, não recebe
  rótulos nem resultados de teste.
- **JSON inválido como conjunto vazio**, mantido no denominador.
- **Três professores com a mesma evidência**, variando apenas o texto da
  justificativa; 18.579 registros para 6.193 candidatos.
- **Sem ablação label-only**, com a diferença atribuída ao procedimento completo.
- **Pyright com escopo de mapeamento**, não como oráculo de runtime.
- **RQ3 com três condições separadas**, incluindo revisão em até cinco ciclos sem
  oráculo de teste e sem controle de iteração declarado como ausente.
- **Bootstrap por tarefa e McNemar exato com Holm**, sem tratar justificativas
  repetidas como candidatos independentes.

## 3. Checklist do guia (seção 13)

| Item | Onde |
|---|---|
| Objetivo é confiabilidade e complementaridade, não ranking de geração | abertura |
| Exatamente três RQs | abertura |
| Temperatura 0.0 | 3.1 |
| 563 tarefas, 6.193 candidatos, 18.579 registros | 3.1 |
| Split por tarefa, 366/84/113 | 3.1 |
| Vocabulário de predição com quatro rótulos | 3.2, tabela |
| Mismatch sob Syntax e timeout sob Runtime | 3.2, tabela |
| Parser não repara sintaxe | 3.2 |
| Runtime + Functional coexistem | 3.2 |
| Correct relativo à suíte e exclusivo | 3.2 |
| Limite de 30 s | 3.2, tabela e algoritmo |
| Detector sem resultados de referência | 3.3 |
| JSON inválido como conjunto vazio | 3.3 |
| Três professores com evidência idêntica | 3.4 |
| Sem alegação de superioridade sobre label-only | 3.4 |
| Subtipos não são saídas treinadas | 3.4 |
| Pyright descrito pelo mapeamento | 3.5 |
| Condições com e sem feedback separadas | 3.5 |
| Revisão iterativa como protocolo observado | 3.5 |
| Sem p-valor ou causalidade não verificada | 3.6 |
| Sem narrativa de versões anteriores | todo o texto |
| Seção 3 desenho, seção 4 implementação | 3.1 e 3.7 apontam para a seção 4 |

## 4. Itens de verificação em aberto (guia, seção 14)

Estes itens não entram no artigo como especulação; ficam para conferência contra
os registros finais.

1. **Fronteira do mismatch recuperável:** para respostas que violam o contrato mas
   são recuperadas pelo parser, confirmar se a anotação registra subtipo de
   Syntax, atributo auxiliar ou nenhum dos dois.
2. **Unidade dos 67 timeouts:** confirmar se são eventos de teste, candidatos ou
   pares modelo-tarefa antes de usar o número em tabela.
3. **Estatística:** confirmar os arquivos de origem dos ICs, do McNemar e dos
   p-valores ajustados por Holm; recalcular se necessário.
4. **Contagem de subtipos:** confirmar que as contagens de erro de gramática e de
   mismatch vêm da auditoria qualitativa com critérios registrados.
5. **Metadados finais:** conferir tabela de modelos, versões de execução e
   referências de artefato antes de imprimir versões.

## 5. Contagens usadas e revalidação

O texto usa 563 tarefas, 6.193 candidatos, 18.579 registros e o split 366/84/113,
conforme o guia 04. Quando o corpus final for carregado, esses valores devem ser
reconferidos; qualquer mudança exige atualização em 3.1, no abstract e nas
tabelas de resultados, sem alterar a definição dos rótulos.

## 6. Verificações executadas

```text
latexmk main.tex      exit 0, 19 páginas
citações indefinidas  0
overfull              0
em dash / en dash     0 / 0
\texttt               0
caminhos / fases      0
proseqa_audit         2/100, faixa A
```

Os três itens que o ProseQA marca como "sem evidência" são um texto de RQ, uma
frase com `\citet` cujo comando o extrator remove e uma regra metodológica; não
há afirmação empírica sem suporte.
