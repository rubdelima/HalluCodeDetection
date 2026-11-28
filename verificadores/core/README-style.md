# Verificadores de estilo — como reproduzir

Guia para refazer a verificação de prosa do manuscrito SQJ (`sqj/`) sem tocar no artigo.
Tudo é local: nada aqui envia texto para serviço externo.

## Layout

```text
verificadores/
  proseqa/                     ProseQA copiado (cli.mjs + lib/), roda com Node >= 20
  core/
    vale/
      vale.exe                 Vale 3.25.1 (Windows 64-bit)
      .vale.ini                configuração usada
      styles/                  estilos baixados por `vale sync`
    scripts/
      vale-summary.mjs         agrega JSON do Vale por regra/severidade + top N
      vale-top-table.mjs       gera a tabela markdown de alertas representativos
    relatorios/style/          JSONs e resumo.md
  .runtime/
    chunks/manuscript.txt      texto extraído do manuscrito (6.721 palavras)
    sqj-gates-copy/            espelho de sqj/ usado só para compilar
```

## 1. ProseQA

```powershell
cd verificadores\proseqa

# documento inteiro (expande \input de sqj\sections\)
node cli.mjs tex   ..\..\sqj\main.tex --bib ..\..\sqj\refs.bib --json `
  > ..\core\relatorios\style\proseqa-tex-main.json

# prosa expandida a partir do texto extraído
node cli.mjs audit ..\..\verificadores\.runtime\chunks\manuscript.txt --format txt --lang en --json `
  > ..\core\relatorios\style\proseqa-audit-fulltext.json

# apenas o front matter (rendeu 17/100; cobre só 358 palavras)
node cli.mjs audit ..\..\sqj\main.tex --format tex --lang en --json `
  > ..\core\relatorios\style\proseqa-audit-main.json
```

`audit` em `main.tex` **não** expande `\input`: o score de 17 descreve título, resumo, palavras-chave
e pouco mais. Use `tex` ou o texto extraído para o número do documento.

### Gates LaTeX

```powershell
# 1. espelhe o artigo (nunca rode latexmk dentro de sqj/ se quiser o diretório intacto)
$src='F:\Voxar\HalluCodeDetection\sqj'
$dst='F:\Voxar\HalluCodeDetection\verificadores\.runtime\sqj-gates-copy'
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "$src\main.tex","$src\refs.bib","$src\latexmkrc","$src\sn-jnl.cls" $dst -Force
Copy-Item "$src\sections","$src\figures" $dst -Recurse -Force

# 2. tente o CLI do ProseQA
cd verificadores\proseqa
node cli.mjs gates ..\..\verificadores\.runtime\sqj-gates-copy --json

# 3. se o CLI falhar por EPERM, rode gate a gate no shell
cd verificadores\.runtime\sqj-gates-copy
latexmk -pdf -interaction=nonstopmode main.tex   # falha: cuted.sty ausente
lacheck main.tex                                 # funciona: 2 avisos, linhas 50 e 55
chktex -q -o chktex.log main.tex                 # falha: log4cxx nao escreve em %LOCALAPPDATA%
```

## 2. Vale

```powershell
cd verificadores\core\vale

# primeira vez (ou apos mudar Packages no .vale.ini)
.\vale.exe sync

# analise no texto extraido
.\vale.exe --config .vale.ini --output=JSON `
  ..\..\.runtime\chunks\manuscript.txt > ..\relatorios\style\vale-manuscript.json

# agregacao
node ..\scripts\vale-summary.mjs ..\relatorios\style\vale-manuscript.json `
  ..\..\.runtime\chunks\manuscript.txt --top 20 `
  --out ..\relatorios\style\vale-summary.json

node ..\scripts\vale-top-table.mjs ..\relatorios\style\vale-manuscript.json `
  ..\..\.runtime\chunks\manuscript.txt --top 20
```

`vale` sai com código 1 quando encontra alertas; isso é esperado, não é erro.

### `.vale.ini` usado

```ini
StylesPath = styles
MinAlertLevel = suggestion

Packages = Microsoft, proselint, write-good

[*.txt]
BasedOnStyles = Microsoft, proselint, write-good
```

A linha `Packages` é exigência do `vale sync` (Vale 3.x); sem ela o `sync` não sabe o que baixar.
Ela não estava na especificação original do projeto, que listava apenas `StylesPath`,
`MinAlertLevel` e `BasedOnStyles`.

## 3. Substituição registrada: `Academic` → Microsoft/proselint/write-good

O projeto anterior usava um estilo local `Academic.yml`, que **não existe nesta máquina**. A
substituição pelos três pacotes oficiais muda o diagnóstico de forma material:

- `Microsoft` e `write-good` foram escritos para documentação técnica e marketing, não para artigo
  científico. Daí regras como proibir toda forma de "to be" (`E-Prime`, 236 alertas), exigir
  contrações (`Contractions`, 61) e sugerir "personal digital assistant" para "agent" (`Terms`).
- `proselint` é o único dos três pensado para prosa ensaística; rendeu 1 alerta apenas porque a
  versão instalada é a **v0.3.4** (fallback), não a atual.

Consequência: as contagens absolutas não são comparáveis às de uma execução com `Academic.yml` nem
com Vale >= 3.28.1. Servem como triagem, não como nota de qualidade.

## 4. Bloqueios conhecidos nesta máquina

| Bloqueio | Erro exato | Como destravar |
|---|---|---|
| Compilação | `! LaTeX Error: File 'cuted.sty' not found.` + `Emergency stop` | instalar o pacote `cuted` no MiKTeX (Console → Packages), fora do workspace |
| `chktex` | `log4cxx: setFile(...MiKTeX\miktex\log/chktex.log) call failed. IO Exception 720005 (Acesso negado)` | liberar escrita em `%LOCALAPPDATA%\MiKTeX\miktex\log` ou rodar fora do sandbox |
| `latexindent`, e qualquer `spawnSync` do Node | `status=null`, `error.code=EPERM` | restrição de pipe do sandbox desta sessão; rodar os comandos direto no shell |
| `biber --validate-datamodel` | sem `main.bcf` | só existe depois de uma compilação bem-sucedida |

## 5. Limitações de leitura

- `manuscript.txt` **não contém citações**: 0 "et al." contra 40 `\cite` no fonte. Toda métrica de
  evidência é limite superior (13 de 19 frases "sem suporte").
- Linhas do Vale são do texto extraído, não do `.tex`; use a frase como chave.
- 6.721 palavras extraídas vs 6.542 informadas: a extração inclui afiliação, títulos e legendas.
- Nenhuma dessas ferramentas mede autoria. `Vale` e `ProseQA` medem conformidade de superfície a um
  registro; classificadores de IA medem (mal) probabilidade de autoria e têm falsos positivos
  documentados. Ver `relatorios/style/resumo.md`, seção 5.

## 6. Regra de ouro

Não edite `sqj/`, `article/`, `src/`, `configs` ou `data` para "passar" nos verificadores. Estes
relatórios são diagnóstico; qualquer correção no manuscrito é decisão do autor.
