# Contrato de figuras (SQJ)

Regras operacionais derivadas de `sqj/guia/02-sqj-writing-guide.md`, seções 3.1 a 3.4.
Valem para toda figura submetida com o manuscrito.

## Versão atual de uma coluna

As quatro figuras do artigo têm largura de 76 mm, correspondente à coluna
real do `sn-jnl` com `iicol`, e letras de no mínimo 8 pt. Os gráficos usam
DejaVu Sans embutida e conservam os valores das tabelas de evidência.

Para regenerar apenas as figuras, sem reexecutar experimentos ou reescrever
as tabelas de entrada, executar da raiz do projeto:

```bash
uv run python sqj/figures/generate_column_figures.py
```

O manifesto `column-figure-sources.json` registra os hashes SHA-256 dos cinco
CSVs de entrada. Esse gerador substitui as configurações de apresentação dos
scripts históricos para a versão atual do manuscrito.

## Formato e nomes

- Vetor: EPS é o formato vetorial preferido da revista. PDF é prático para
  compilar, mas não é o formato preferido declarado. Guardar o original editável
  e exportar EPS quando possível.
- Raster: TIFF para halftone; arte de escritório também é aceita.
- Nomear `Fig1.eps`, `Fig2.eps`, e assim por diante. Nada de nome opaco.
- Embutir fontes no vetor.

## Resolução mínima

| Tipo de arte | Resolução |
|---|---|
| Traço em preto e branco | 1200 dpi |
| Halftone | 300 dpi |
| Combinação de halftone e traço | 600 dpi |
| Cor | RGB, 8 bits por canal |

## Legibilidade e acessibilidade

- Letras de gráfico em Helvetica ou Arial, 8 a 12 pt no tamanho final.
- Traço mínimo de 0,1 mm (0,3 pt).
- Contraste mínimo de 4,5:1 para texto de figura.
- Não codificar distinção apenas por cor: usar hachura, padrão de linha, marcador
  ou anotação. Conferir em preto e branco.
- Sem título nem legenda dentro da imagem; a legenda fica no `.tex`.

## Dimensões

- Testar com a largura real de coluna do `sn-jnl` usado, não com uma largura
  suposta.
- Referência geral da revista: 84 mm (duas colunas) ou 174 mm (uma coluna), altura
  máxima 234 mm em formato grande; 119 mm e 195 mm em formato pequeno.

## Legendas e numeração

- Numeração arábica, na ordem de citação no texto.
- Deixar o template gerar o prefixo `Fig. N`; não escrever o número à mão.
- Multippartes com rótulos `(a)`, `(b)`, `(c)`, explicados na legenda.
- A legenda informa o que é mostrado, unidades, tamanho da amostra, normalização
  e o que cada rótulo significa; diz se a porcentagem é por tarefa ou por código.
- Material reproduzido exige fonte e permissão.

## Conteúdo científico

- A escolha do gráfico é ditada pela RQ, não pela variedade visual.
- Distribuição de desfechos: contar candidatos e cobertura de tarefas, indicar
  sobreposição de classes.
- Precisão e recall por classe: mostrar TP/FP/FN absolutos, prevalência e
  incerteza.
- Matriz de confusão: declarar a redução multilabel para rótulo primário, a
  precedência e a direção da normalização.
- Sobreposição entre ferramenta estática e SLM: mesmos candidatos, distinguir
  verdadeiros positivos de falsos alarmes.
- Efeito de feedback: separar corrigidos, novos erros e persistentes.
- Nenhum número inventado. Se a classificação mudou, regenerar a figura. Cada
  figura publicada deve apontar para o script e o hash da fonte.
