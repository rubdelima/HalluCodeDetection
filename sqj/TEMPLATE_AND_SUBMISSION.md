# Template e submissão ao Software Quality Journal

Verificação: 25/11/2026. O destino é o **Software Quality Journal (SQJ)**,
coleção **Artificial Intelligence and agentic-based automation for software testing**.
O prazo oficial é **15/01/2027**. A chamada LLMTrust/ASE não rege esta versão.

## Fontes oficiais

- [Chamada e prazo](https://link.springer.com/collections/fhbcieibih)
- [Instruções do SQJ](https://link.springer.com/journal/11219/submission-guidelines)
- [Página oficial do template Springer Nature](https://www.springernature.com/gp/authors/campaigns/latex-author-support)
- [ZIP indicado nessa página](https://cms-resources.apps.public.k8s.springernature.io/springer-cms/rest/v1/content/18782940/data/v12)
- [Manual oficial disponível neste projeto](template-reference/user-manual.pdf)

## Configuração aplicada

```latex
\documentclass[pdflatex,iicol,sn-apa]{sn-jnl}
```

`iicol` é a opção documentada para duas colunas; não foram alteradas as margens,
as fontes ou a classe. A tipografia do corpo permanece a padrão, de 10 bp.
As instruções específicas consultadas do SQJ não fixam uma coluna obrigatória.
Assim, duas colunas são uma opção suportada pelo template, sem garantia de que
o artigo publicado terá a mesma aparência. O manual distingue a diagramação
de autoria da diagramação final e também descreve `referee` para entrelinha
dupla na revisão; conferir eventual exigência adicional do portal no envio.

O template já existente era oficial. A cópia baixada em 13/11/2026 permanece
idêntica à classe usada no manuscrito. A página oficial consultada nesta rodada
continua indicando o pacote de dezembro de 2024. Não foi possível repetir o
download binário nesta sessão; foi utilizada a cópia local verificada.

| Arquivo | SHA-256 da cópia oficial usada |
|---|---|
| `sn-jnl.cls` | `36d0c3273a59d48dc6a9c7b080dfa1ec50dc10229d8751568d1f2e490ffa5ecc` |
| `bst/sn-apacite.bst` | Verificação byte a byte com o pacote local oficial |

O SQJ exige autor-ano e orienta referências APA. `\citep` é apropriado para
citações entre parênteses; `\citet` integra o autor à frase. A lista em
`\shortcites` evita enumerar todos os autores na primeira ocorrência das
referências com três ou mais autores. Atualizar essa lista ao incluir novas
referências desse tipo. `hidelinks` mantém links clicáveis sem cores ou bordas
nas citações. O e-mail é formatado separadamente pela própria classe.

Os campos URL de `refs.bib` usam `\url` para permitir quebras de linha com o
estilo oficial `sn-apacite`. Quando já havia DOI no registro, sua URL persistente
foi usada; nenhum DOI foi inventado. Isso também evita que o estilo omita DOIs
de trabalhos de conferência. Os arquivos oficiais `.cls` e `.bst` estão intactos.

## Alterações editoriais

- Removidos o algoritmo de rotulagem e sua chamada; as regras continuam na prosa.
- A seção vazia de declarações saiu do PDF de trabalho. O arquivo permanece
  disponível para preenchimento; ela precisa voltar antes da submissão.
- A discussão separada já estava desativada e continua assim.
- Tabelas largas usam floats de duas colunas. As quatro figuras foram
  redesenhadas para uma coluna de 76 mm, com letras de pelo menos 8 pt,
  legendas reorganizadas e fontes sans serif embutidas.
- Removidos os pontos finais das quatro legendas de figuras.
- Expandido o termo artificial intelligence no abstract.

## Compilação e entrega

```bash
cd sqj
latexmk -interaction=nonstopmode -halt-on-error main.tex
```

A edição cotidiana continua separada em `sections/`. O pacote
`submission-draft.zip` reúne um único `main.tex` expandido, a bibliografia,
o `.bbl`, a classe, o estilo usado, o PDF e as figuras `Fig1.pdf` a `Fig4.pdf`
na mesma pasta. Essa estrutura atende à orientação técnica de entregar um
único TeX e evita dependências de caminhos locais.

**O pacote ainda é um rascunho:** preencher autoria e declarações, confirmar
disponibilidade dos dados e revisar as pendências de `COMPLIANCE_REPORT.md`
antes de enviar. Nenhuma submissão foi realizada.
