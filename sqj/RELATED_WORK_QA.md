# RELATED_WORK_QA.md

**Seção:** `sqj/sections/01_background_related_work.tex`
**Data:** 2026-11-23
**Guias:** `03-related-work-guide.md`, `03-writing-contract.md`, `02-sqj-writing-guide.md`
**Build:** `latexmk main.tex`, manuscrito com 19 páginas, 0 citação indefinida, 0 overfull

## 1. Estado da seção

| Item | Resultado |
|---|---|
| Subseções | 4, na ordem prevista pelo guia |
| Parágrafos por subseção | 4, 4, 4, 4 e um fechamento de posicionamento |
| Palavras (prosa) | 1.510 |
| Comandos de citação | 24 (14 `\citep`, 10 `\citet`) |
| Entradas no `.bib` | 15, todas citadas |
| Citações indefinidas | 0 |
| Referências renderizadas | 15 |
| Em dash / en dash | 0 / 0 |
| `\texttt` | 0 |
| Caminhos, fases, scripts | 0 |
| ProseQA | 11/100, faixa B |
| Overfull / underfull | 0 / 23 (9 vbox de páginas curtas, 14 hbox com folga; sem corte de texto) |

## 2. Mapa de citações

| Chave | Subseção | Alegação sustentada | RQ |
|---|---|---|---|
| `tian2025codehalu` | 2.1 P1 | verificação por execução e taxonomia de falhas observáveis | RQ1 |
| `lee2025hallucination` | 2.1 P1 | terminologia, benchmarks e mitigação | RQ1 |
| `dou2026wrongcode` | 2.1 P2 | taxonomia de bugs e autocrítica com feedback do compilador | RQ1, contexto |
| `liu2023evalplus` | 2.1 P3 | referência de execução e oráculo finito | RQ1, método |
| `liu2024evalperf` | 2.1 P3 | eficiência separada de correção; timeout como desfecho | RQ1, método |
| `huang2024effibench` | 2.1 P3 | benchmark de eficiência | RQ1, método |
| `kowalczuk2027codetrans` | 2.1 P3 | extração de código como decisão de medição | método |
| `tong2024codejudge` | 2.2 P1 | julgamento semântico sem testes no juiz | RQ1 |
| `jin2026reviewers` | 2.2 P2 | sobrecorreção e rejeição de código correto | RQ1 |
| `zhan2026judge` | 2.2 P2 | julgamento de patch, evidência e falso positivo | RQ1, contexto |
| `andriushchenko2026efficient` | 2.2 P3, 2.3 P1 | detector de linha e especialização | RQ1, RQ2 |
| `hsieh2023distilling` | 2.3 P2 | supervisão com rationales em modelos compactos | RQ2 |
| `dolcetti2026feedback` | 2.4 P1 | fluxo combinado de geração, avaliação, análise e reparo | RQ3 |
| `chen2024selfdebug` | 2.4 P2 | iteração com feedback de execução e confusão causal | RQ3 |
| `patcas2026codequality` | 2.4 P2 | reparo a partir de relatório estático e novos problemas | RQ3 |

## 3. Log de evidência: Dolcetti et al. (2026)

- **Fonte:** https://doi.org/10.1007/s44163-026-01009-5, *Discover Artificial Intelligence* 6, artigo 314, publicado online em 5 de março de 2026.
- **Problema:** geração de código C, autoavaliação e avaliação cruzada de correção e segurança, e reparo com feedback de testes e da análise estática Infer.
- **Unidade e benchmark:** 100 problemas MBPP adaptados para C.
- **Modelos:** Llama 3 8B e 70B, Gemma 7B, Mixtral 8x7B, conforme a configuração relatada.
- **Entrada do avaliador:** código e especificação; o reparo recebe resultados de teste, o que difere da classificação pré-execução estudada aqui.
- **Oráculo:** testes unitários para correção; Infer para segurança em C, com investigação manual de falsos positivos.
- **Métricas:** precisão, recall, F1 e matrizes de confusão; o artigo discute falsos positivos do analisador.
- **Achados relatados:** avaliação unilateral, autoavaliação fraca e reparo que pode introduzir novos problemas. Nenhum percentual foi importado para este artigo.
- **O que não estabelece:** não avalia Python, nem Pyright, nem categorias de desfecho por candidato; não isola o efeito causal do feedback no reparo.
- **Papel aqui:** DIRECT para RQ3, com sobreposição substancial.
- **Diferença real:** linguagem, alvo (categoria de falha por candidato, não veredito binário), momento (pré-execução), ferramenta (compilador e Pyright, não Infer) e treinamento especializado.
- **Risco de comparação enganosa:** tratar Infer como equivalente a Pyright, ou tratar feedback de teste no reparo como feedback estático na detecção.

## 4. Log dos revisores e detectores mais próximos

| Trabalho | Unidade e entrada | Evidência principal | Diferença aqui |
|---|---|---|---|
| CodeJudge (`tong2024codejudge`) | correção semântica de programa; sem testes no juiz | juiz de código com raciocínio estruturado | categorias de desfecho por candidato e comparação com sinais estáticos |
| Jin e Chen (`jin2026reviewers`) | conformidade de requisito sem oráculo | sobrecorreção sistemática e rejeição de código correto | mesma pergunta de falso positivo, outro alvo e outro corpus |
| Zhan et al. (`zhan2026judge`) | correção de patch, com metadados e explicações | FPR e confiabilidade de explicações | patch não é classificação de candidato gerado |
| Andriushchenko et al. (`andriushchenko2026efficient`) | linha de código, representações internas | detector leve supera baselines de incerteza | nível de candidato, entrada explícita de tarefa e código |
| Hsieh et al. (`hsieh2023distilling`) | tarefas de NLP, modelos compactos | rationales como supervisão auxiliar | não avalia detecção de falha em código |

## 5. Alegações e limites

- **Nenhum número de terceiros foi citado.** A seção descreve desenhos e achados sem importar percentuais, evitando comparar denominadores diferentes.
- **Nenhuma alegação de prioridade.** O texto afirma explicitamente que Dolcetti et al. já combinam geração, avaliação, análise estática e reparo, e que a diferença é de alvo e evidência.
- **Nenhum efeito causal atribuído a rationales.** O texto declara que não há variante label-only e que a diferença observada descreve o procedimento combinado.
- **Nenhum efeito causal atribuído ao feedback.** O texto trata a revisão iterativa como protocolo composto.
- **Pyright não é oráculo.** A seção não afirma que o verificador de tipos cobre falhas de runtime ou funcionais.

## 6. Problemas de citação e bib

- **URLs com sublinhado:** três entradas tinham URL com `_`, que quebrava o campo de URL do estilo APA. Em duas, a URL foi removida e o DOI mantido; na terceira, a URL foi envolvida em `\url{}`. Nenhum identificador foi perdido.
- **Duplicatas:** nenhuma entrada duplicada por DOI ou título.
- **Metadados:** mantidos os do arquivo verificado pelo guia, incluindo Dou 2026 (versão final de periódico), CodeJudge em EMNLP 2024, Andriushchenko em Findings ACL 2026, Hsieh em Findings ACL 2023, Zhan em ESEM 2026.
- **Pendência antes da submissão:** reconferir cada DOI e página no registro primário, como o guia exige.

## 7. ProseQA

- **Score:** 11/100, faixa B, sem léxico de slop remanescente.
- **9 "afirmações sem evidência":** todas são frases com `\citep` ou `\citet` cujo extrator remove o comando e mantém a chave, por isso a métrica de citações fica em zero. Cada uma das nove frases tem citação na própria frase; nenhuma precisa de número em uma seção de literatura.
- **Ação:** nenhuma reescrita para satisfazer o contador. O texto foi ajustado por qualidade real (atribuições vagas e tríade), não para zerar score.

## 8. Verificações executadas

```text
latexmk main.tex                  exit 0, 9 páginas
citações indefinidas              0
entradas no .bib                  15, todas citadas
referências no PDF                15
U+2014 / U+2013                   0 / 0
\texttt                           0
caminhos / fases / scripts        0
overfull                          0
underfull                         23 (9 vbox de páginas curtas, 14 hbox com folga, sem corte)
proseqa_audit                     11/100 (B)
```

## 9. Pendências

1. Reconfirmar metadados e DOI de todas as 15 referências antes da submissão.
2. Decidir se a Introduction vai enunciar RQ1 a RQ3 antes desta seção, já que a seção as referencia.
3. Atualizar o mapa de citações se algum trabalho opcional for removido ou acrescentado.
