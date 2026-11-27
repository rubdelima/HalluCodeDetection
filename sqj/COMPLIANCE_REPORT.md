# Verificação de conformidade do manuscrito SQJ

**Data:** 25/11/2026. **Arquivo:** `sqj/main.pdf`. **Situação:** rascunho formatado;
a submissão ainda depende das informações dos autores.

Este relatório substitui a verificação de esqueleto de 23/11. A referência é o
Software Quality Journal, e não a chamada LLMTrust da ASE.

## Fontes

- [Instruções do SQJ](https://link.springer.com/journal/11219/submission-guidelines)
- [Coleção: Artificial Intelligence and agentic-based automation for software testing](https://link.springer.com/collections/fhbcieibih)
- [Template oficial Springer Nature](https://www.springernature.com/gp/authors/campaigns/latex-author-support)
- Manual oficial, seção 2.1 e seções 7.3/7.9, em `template-reference/user-manual.pdf`.

A coleção está aberta e informa **15 de janeiro de 2027** como prazo.
As fontes e a configuração estão documentadas em `TEMPLATE_AND_SUBMISSION.md`.

## Resultados da inspeção

| Item | Estado | Evidência ou ação |
|---|---|---|
| Classe oficial | OK | `sn-jnl.cls` idêntica à cópia oficial local; sem alterações |
| Duas colunas | OK técnico | Opção documentada `iicol`; sem alteração manual de margens ou fontes |
| Estilo bibliográfico | OK | `sn-apa`, autor-ano, títulos de periódicos/livros em itálico |
| Citações extensas | Corrigido | Forma abreviada desde a primeira menção das 24 referências com múltiplos autores |
| Links nas citações | Corrigido | Clicáveis, sem cor ou borda |
| Abstract | OK | 199 palavras; sem citações; artificial intelligence e SLM definidos |
| Palavras-chave | OK | Seis termos |
| Conclusão | OK | Sem comandos de citação |
| Hierarquia | OK | Máximo de três níveis |
| Tabelas | OK estrutural | 12 tabelas, todas citadas, primeiras chamadas na ordem de numeração |
| Figuras | OK estrutural | Quatro figuras redesenhadas para uma coluna de 76 mm, todas citadas em ordem |
| Letras dos gráficos | OK dimensional | Mínimo de 8 pt nas quatro figuras, sem redução no LaTeX |
| Fontes embutidas | OK de incorporação | Sans serif; `pdffonts` sem avisos de tipo de fonte |
| DOI | OK de apresentação | Os 23 DOIs existentes na base aparecem na bibliografia compilada como links completos |
| Bibliografia | OK de chaves | 37 entradas, 72 usos; nenhuma chave ausente ou entrada não citada |
| Algoritmo | Removido | Sem ambiente ou referência ao algoritmo; regras preservadas na prosa |
| Seções vazias no PDF | Removidas | Declarações omitidas provisoriamente; discussão separada já estava desativada |
| Autoria e afiliações | Pendente | E-mail, instituição, departamento, cidade e país ainda são placeholders; confirmar autores e ORCID |
| Declarações | Bloqueio | Preencher dados, interesses, financiamento e contribuições; restaurar a seção no PDF |
| Ética e consentimento | Pendente | Confirmar aplicabilidade e registrar a declaração apropriada |
| Uso de IA na redação | Pendente | A metodologia ainda diz “Writing assistance, if any”; os autores precisam esclarecer o uso efetivo |
| Autores no portal | Pendente | Conferir contribuições, interesses e concordância de todos no envio |
| Dados e artefato público | Pendente | Informar acesso real, versão e identificador persistente, ou condições de acesso |
| Biografias/fotografias | Pendente | Desejadas pelo SQJ; não foram fornecidas |
| Agradecimentos | Pendente se aplicável | Confirmar bolsas, apoios e nomes completos das instituições |
| Originalidade e permissões | A confirmar | Declaração dos autores; incluir relação com publicações anteriores, se houver |
| Tipo e coleção no portal | A confirmar | Original Paper; selecionar a coleção correta |
| Pacote de fontes | Preparado como rascunho | TeX único, arquivos de suporte e figuras em pasta plana; compilação independente |
| Revisão científica | Fora desta rodada | Não foram reexecutados experimentos nem validadas novamente as alegações numéricas |

“OK técnico” para duas colunas significa suporte documentado da classe e
compilação verificada. Não significa promessa de diagramação final nem dispensa
de eventual exigência adicional do portal. O manual geral também descreve
entrelinha dupla com `referee` para revisão. As instruções específicas
consultadas não fixam uma coluna ou tamanho alternativo obrigatório.

## Ressalvas verificadas

- O estilo oficial `sn-apacite` emite oito avisos sobre `others`, porque seu
  mecanismo remete à APA 6. Não são erros de compilação. O guia atual do SQJ
  encoraja listas APA 7 e permite manter listas abreviadas; completar nomes
  disponíveis continua sendo uma revisão bibliográfica recomendada.
- As quatro figuras agora usam DejaVu Sans embutida, com tamanho mínimo de
  8 pt. A nova exportação eliminou os avisos de tipo de fonte da figura RQ3.
  A revista sugere Helvetica/Arial; a escolha atual é uma alternativa sans
  serif. O contraste de todos os elementos não foi certificado instrumentalmente.
- A biblioteca bibliográfica contém preprints e cartões de modelos. A auditoria
  de chaves não comprova publicação, aceitação ou exatidão de cada metadado;
  revisar o tratamento dessas fontes para a versão submetida.
- O acesso público aos dados e a aprovação dos coautores não podem ser
  inferidos da existência de arquivos locais.

## Verificações reproduzíveis

```bash
UV_CACHE_DIR=/tmp/hallu-uv-cache MPLCONFIGDIR=/tmp/hallu-mpl-config uv run --offline --no-sync python sqj/figures/generate_column_figures.py
cd sqj
latexmk -interaction=nonstopmode -halt-on-error main.tex
cd ..
UV_CACHE_DIR=/tmp/hallu-uv-cache uv run --offline --no-sync python scripts/check_article_references.py --main sqj/main.tex --sections sqj/sections --bib sqj/refs.bib --strict
UV_CACHE_DIR=/tmp/hallu-uv-cache uv run --offline --no-sync python -m compileall -q src
```

Resultado atual: **25 páginas**, contra 35 antes desta alteração. Nenhum
`Overfull`, erro LaTeX ou referência/citação indefinida no log final.
O verificador de referências terminou com zero erros e zero avisos.
A compilação Python passou; `config.yaml` foi lido sem alteração.
Avisos de justificação `Underfull` permanecem em linhas estreitas; houve
inspeção visual das páginas e dos floats. O conteúdo científico foi preservado,
salvo a retirada do pseudocódigo redundante e ajustes locais de apresentação.

Revisão das figuras: os cinco CSVs de entrada permaneceram idênticos por
SHA-256. O gerador grava somente os quatro gráficos e seu manifesto de fontes
em `sqj/figures/column-figure-sources.json`. As tabelas do artigo não foram
redimensionadas nesta revisão das figuras.
