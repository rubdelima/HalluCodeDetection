# EXPERIMENTAL_SETUP_OPEN_ITEMS.md

**Seção:** `sqj/sections/03_experimental_setup.tex`
**Data:** 2026-11-23
**Guia:** `sqj/guia/05-experimental-setup-guide.md`
**Build:** `latexmk main.tex`, 19 páginas, 0 citação indefinida, 0 overfull
**Bib:** 37 entradas, todas citadas

## 1. O que foi escrito

Seis subseções, conforme o guia:

- 4.1 Models and Inference Configuration, com a tabela de 20 condições (11
  geradores locais, 3 bases Gemma, 4 detectores especializados, 2 modelos
  hospedados).
- 4.2 Code Generation Experiment, com o protocolo de 563 tarefas, extração sem
  reparo, regra de mismatch sob Syntax e limite de 30 segundos por processo.
- 4.3 Error Detection and Self-Evaluation Experiment, com entrada sem oráculo,
  JSON estruturado e JSON inválido como conjunto vazio.
- 4.4 Specialized Detector Training, com as três subsubseções exigidas.
- 4.5 Static Analysis Configuration, com a tabela de grupos do Pyright.
- 4.6 Tool-Assisted Experiments, com detecção com feedback e revisão em cinco
  ciclos.

Tabelas: modelos, split, hiperparâmetros e grupos do Pyright. Todas com legenda
curta e referência no texto.

## 2. Decisões aplicadas do guia 05

- Temperatura 0.0 em todas as condições, declarada uma vez.
- Quatro rótulos; mismatch de entrega sob Syntax, timeout sob Runtime.
- Mismatch recebe o rótulo pai Syntax mesmo quando o parser recupera Python
  válido; o subtipo não implica gramática inválida.
- Timeout de 30 segundos por processo de execução, não por caso de teste.
- Parser sem reparo de gramática, indentação, strings ou lógica.
- Detector sem rótulos, saídas esperadas ou resultados de teste.
- JSON inválido como conjunto vazio, mantido no denominador.
- Três professores com entradas idênticas; rationales não verificados como
  verdade.
- Sem ablação label-only e sem controle de iteração sem ferramentas.
- Revisão em até cinco ciclos, compilação antes do Pyright, testes fora do loop.

## 3. Itens de verificação em aberto

### 3.1 Bloqueadores científicos

1. **Temperatura do corpus.** O guia manda reportar 0.0, mas a configuração de
   geração do repositório está em 1.0 e o corpus não guarda temperatura. É
   preciso confirmar qual corpus é a fonte de verdade antes de submeter.
2. **Regra de mismatch versus implementação.** O guia 05 fixa que o mismatch
   recebe o rótulo pai Syntax mesmo com código válido recuperável. O pipeline
   atual compila o código recuperado e não tem uma etapa explícita de contrato.
   Confirmar se o corpus final foi anotado com a regra do guia e se o código
   recuperado é executado para diagnóstico auxiliar.
3. **Unidade dos 67 timeouts.** Confirmar se são eventos de teste, candidatos ou
   pares modelo-tarefa antes de qualquer tabela.

### 3.2 Metadados e configuração

4. **Tamanhos dos modelos.** 552B para DeepSeek V4.1 Flash e 310B para MiMo V2.5
   vieram do manuscrito anterior e precisam de confirmação no cartão do modelo.
   E2B e E4B estão na tabela como designações de checkpoint, não como contagem
   de parâmetros.
5. **Papéis e variantes.** Confirmar que as 20 condições da tabela correspondem
   ao registro final de inferência, incluindo variantes base e instruct.
6. **Hardware e decodificação.** Não foram registrados de forma reportável.
   O texto declara apenas o que foi controlado: temperatura e desativação de
   raciocínio interno quando disponível.
7. **Optuna.** Confirmar sampler, orçamento de trials, semente e critério de
   seleção por adaptador; confirmar em quais execuções o peso de classe 3.0 foi
   ativado.
8. **Pyright.** Confirmar identificadores exatos, severidades e regra de
   inclusão do mapeamento para runtime.
9. **Professores.** Confirmar os campos exatos enviados aos três professores e
   se os prompts registrados correspondem ao texto.

### 3.3 Artefatos

10. **Figuras dos protocolos.** As figuras de feedback e de revisão em cinco
    ciclos não foram criadas. O texto descreve os fluxos; as figuras ficam
    pendentes.
11. **Contagens.** 563 tarefas, 6.193 candidatos, 18.579 registros e o split
    366/84/113 devem ser reconferidos no corpus final. 12.078, 2.772 e 3.729
    são os registros por partição.

## 4. Verificação de citações

- 23 entradas novas vieram de `article/refs.bib`: 15 fontes de modelos e 8 de
  métodos e ferramentas.
- Duplicatas por DOI foram removidas: `hsieh-etal-2023-distilling`,
  `andriushchenko-etal-2026-efficient` e as versões antigas de Lee, Tian e
  EvalPlus não foram duplicadas.
- `glm45team2025glm45` foi removida: é o relatório do GLM-4.5, não do GLM 4.7
  Flash; a citação do 4.7 usa apenas o cartão do modelo.
- `pythoncompile` teve o `\texttt` removido do título para respeitar a regra do
  autor.
- URLs com sublinhado ou fragmento foram envolvidas em `\url{}` para não quebrar
  o estilo APA.
- Todas as 37 entradas estão citadas; nenhuma citação está indefinida.
- Antes da submissão, reconferir DOI, ano e venue de cada entrada no registro
  primário.

## 5. Verificações executadas

```text
latexmk main.tex      exit 0, 19 páginas
citações indefinidas  0
entradas no .bib      37, todas citadas
overfull              0
em dash / en dash     0 / 0
\texttt               0
caminhos / fases      0
proseqa_audit         6/100, faixa A
```

O ProseQA aponta apenas duas tríades retóricas que correspondem a três condições
experimentais reais (geral, especializado, com ferramentas) e às três entradas
dos professores. Não são enchimento.
