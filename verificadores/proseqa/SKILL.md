---
name: proseqa-anti-slop
description: "Verificação local e determinística de prosa acadêmica (PT/EN) contra AI-slop: roda o ProseQA para medir score 0-100, frases com enchimento, afirmações de resultado sem número/estatística/\\cite e ritmo mecânico, e aplica o contrato de evidência. Use ao escrever/revisar abstract, introdução, resultados, discussão, conclusão, resposta a revisor, ou antes de submeter um .tex."
whenToUse: "O texto vai ser entregue, submetido ou enviado a orientador/coautor; ou o usuário pergunta se o texto 'parece IA', 'está genérico', 'tem enchimento' ou pede para deixar a escrita mais densa e verificável."
---

# ProseQA — escrita acadêmica verificável (anti-slop)

Ferramenta local: `C:\Users\rubenslima\OneDrive\Documentos\deepseek-harness\default-workspace\plano\proseqa\cli.mjs`
(plugin DSH: `proseqa_audit`, `proseqa_tex`, `proseqa_gates`, `proseqa_rules`)

## 1. Regra de trabalho (não negociável)

Toda frase empírica carrega **número, estatística ou `\cite`**. Sem isso:
ou vira hipótese explícita ("esperamos que", "sob a condição X"), ou é deletada.
O alvo nunca é "zerar o score": é substituir enfeite por evidência. Reescrever para
disfarçar detector é proibido — piora o texto e engana o leitor.

## 2. Quando rodar

| momento | comando |
| --- | --- |
| antes de entregar qualquer seção | `node cli.mjs audit <arquivo> --max-hits 30` |
| dúvida sobre trecho curto (colar texto) | `node cli.mjs audit - --json < trecho.txt` |
| manuscrito LaTeX completo | `node cli.mjs tex main.tex` |
| antes de submeter | `node cli.mjs gates <pasta>` |
| revisão de versão | `node cli.mjs diff old.tex new.tex` |
| dúvida "isso parece IA?" | `node cli.mjs detect <arq> --model desklib --device cuda` (EN) / `--no-model` (PT) |

Gate sugerido em CI/rotina: `--fail-over 30` (falha o comando se o score passar de 30).

## 3. Como ler o resultado

- **componentes ordenados por penalidade** = onde está o problema. Corrija de cima para baixo.
- **ocorrências com `acao`** = instrução objetiva para aquela frase; não é sugestão de estilo.
- **afirmações sem evidência** = prioridade máxima. Cada uma precisa de número, citação ou
  rebaixamento para hipótese.
- **CV de frase < 0,35** = todas as frases com ~o mesmo tamanho; quebre o metrônomo com uma
  frase curta de resultado e uma longa só quando a causalidade exigir.
- **TTR/MATTR baixos** = repetição; verifique `ngramRepeats` (frases repetidas).

Faixas: A ≤ 8 · B ≤ 18 · C ≤ 32 · D ≤ 48 · E ≤ 65 · F > 65.
Alvo para submissão: **C ou melhor, com zero afirmação sem evidência**.

## 4. Formas de corrigir (sem "humanizar" artificialmente)

1. **Moldura vazia** ("é importante notar", "vale destacar", "nesta seção veremos") → delete.
   A afirmação seguinte já é o conteúdo.
2. **Adjetivo de venda** ("robusto", "abrangente", "inovador", "crucial") → substitua por medida:
   "reduz o erro de 3,4 % para 1,1 % (n = 24, IC 95 % ...)".
3. **Atribuição vaga** ("diversos estudos", "experts say") → autor-ano. Não sabe o autor? Então
   não cite; descreva o que os seus dados mostram.
4. **Hedge** → um por frase, com escopo: "em n=40, sob 25 °C, o efeito desaparece".
5. **Conectivo de enfeite** ("além disso", "ademais", "nesse sentido") → só quando a relação
   lógica não estiver óbvia; ~1 a cada 120 palavras é o teto.
6. **Tríade e paralelismo** ("não apenas X, mas Y", "A, B e C") → se os três itens não têm dado,
   ficam dois ou viram prosa.
7. **Conclusão genérica** ("desafios e oportunidades") → nomeie os desafios e o que o estudo
   estabeleceu, com número.

## 5. Inegociáveis de honestidade

- Detectores de IA (GPTZero, Binoculars, classificador HF) são **informativos, nunca bloqueantes**:
  RAID 2024 mostra que paráfrase derruba detector; Liang et al. 2023 encontrou 61 % de falso
  positivo em não-nativos. Não reescreva "para não ser pego".
- Não invente número, citação, DOI ou ano para satisfazer o contrato de evidência. Se falta dado,
  escreva `TODO dado: <qual>` e sinalize ao usuário.
- Declare uso de LLM quando o venue exigir (NeurIPS checklist, ACL/ARR, políticas de periódico).
- Ao entregar, informe: score antes/depois, o que foi reescrito e quais pendências de dado restaram.

## 6. Fluxo completo recomendado

```
1. escrever com o contrato de evidência (skill scientific-argumentative-writing)
2. node cli.mjs audit secao.md --max-hits 40        # corrigir componente mais pesado
3. node cli.mjs audit secao.md --json --out rel.md  # guardar evidência da revisão
4. node cli.mjs tex main.tex                        # estrutura + bib + prosa
5. node cli.mjs gates .                             # latexmk/chktex/biber/checkcites
6. revisar manualmente a lista de afirmações sem evidência (a máquina não sabe o que você mediu)
```
