# ProseQA — QA local de prosa acadêmica (anti-AI-slop)

Servidor local de verificação de escritura para o DeepSeek Harness. Não chama modelo, não chama rede:
toda métrica aponta para um trecho de texto que o autor pode inspecionar.

Escopo: **diagnóstico** (encontra enchimento, afirmação sem evidência, ritmo mecânico) — não é detector de
autoria e não serve para "passar" em detector nenhum.

## O que ele faz

| Ferramenta (plugin) | Comando (CLI) | Para que serve |
| --- | --- | --- |
| `proseqa_audit` | `node cli.mjs audit <arq>` | score 0–100, frases sinalizadas com regra + ação, afirmações de resultado sem número/estatística/`\cite`, CV de frase, TTR, densidade de hedges/conectivos |
| `proseqa_tex` | `node cli.mjs tex main.tex` | expande `\input`, audita a prosa, valida `\ref`/`\label`/`\caption`, caminho absoluto em figura, TODO/lorem, ordem do hyperref, `.bib` (cite sem entrada, entrada não citada, sem DOI/ano/autor) e triagem do `.log` |
| `proseqa_gates` | `node cli.mjs gates <path>` | roda `latexmk`, `chktex`, `lacheck`, `biber --validate-datamodel`, `checkcites`, `latexindent` e devolve PASS/FAIL por gate |
| `proseqa_rules` | `node cli.mjs rules` | imprime a rubrica (regex, severidade, ação) ou um checklist markdown |
| `proseqa_detect` | `node cli.mjs detect <arq>` | sinal de AI-likeness: modelo local em GPU + heurística PT/EN (informativo, nunca veredito) |
| — | `node cli.mjs bib main.tex` | só a parte de bibliografia |
| — | `node cli.mjs diff old.tex new.tex` | frases adicionadas/removidas entre versões |

## Como o score é construído

Soma de penalidades explicáveis, limitada a 100:

| componente | teto | quando penaliza |
| --- | --- | --- |
| léxico de slop (peso por severidade) | 38 | ocorrências por 1k palavras (normalizado em no mínimo 350 palavras) |
| afirmações de resultado sem evidência | 22 | verbo de resultado **sem** número, estatística ou `\cite` na mesma frase |
| uniformidade de comprimento de frase | 12 | CV < 0,35 |
| frases quase do mesmo tamanho | 8 | > 55% das frases a ±3 palavras da média |
| densidade de conectivos | 10 | > 8 por 1k palavras |
| hedges | 8 | > 12 por 1k palavras |
| intensificadores vazios | 8 | > 6 por 1k palavras |
| tríades retóricas | 8 | > 1,5 por 1k palavras |
| travessões/parentéticos | 8 | > 4 por 1k palavras |
| parágrafos uniformes | 8 | CV < 0,25 |
| listas decorativas | 6 | > 1 item por parágrafo |

Faixas: A ≤ 8 · B ≤ 18 · C ≤ 32 · D ≤ 48 · E ≤ 65 · F > 65.

## Uso

```powershell
cd C:\Users\rubenslima\OneDrive\Documentos\deepseek-harness\default-workspace\plano\proseqa
node cli.mjs audit ..\artigo\secao.md --max-hits 40
node cli.mjs audit - --json < secao.md          # stdin, saída JSON
node cli.mjs tex ..\artigo\main.tex --json
node cli.mjs gates ..\artigo\ --json
node cli.mjs audit ..\artigo\secao.md --fail-over 30   # gate de CI: exit 1 se score > 30
node cli.mjs detect ..\artigo\secao.md --device cuda  # sinal de AI-likeness (opcional, exige o laboratorio)
node cli.mjs detect draft.tex --model desklib --device cuda   # DeBERTa-large: separa de verdade em EN
```

Saída humana: score, veredito, componentes ordenados por penalidade, métricas, ocorrências com a ação de
correção e a lista de afirmações sem evidência. `--json` devolve o objeto completo.

## Limites honestos

- Heurística lexical não entende ironia nem contexto: falso positivo é esperado (ex.: "portanto" pode ser
  necessário). Cada achado tem que ser julgado no contexto.
- `burstiness`/TTR são sensíveis ao tamanho do trecho; audite seções (> 350 palavras) para números estáveis.
- Detector de IA de verdade (Binoculars, desclassificador HF, GPTZero) é **informativo, nunca bloqueante**:
  RAID 2024 mostra que paráfrase derruba detector; Liang et al. 2023 achou 61% de falsos positivos com
  não-nativos. Reescrever para enganar detector piora o texto e é má prática editorial.
- O objetivo do score é achar prosa vazia. Zerar contador sem adicionar número, citação ou condição é
  gaming — e o relatório diz isso explicitamente.

## Instalação como plugin do DSH

**Status nesta máquina: já instalado** no perfil `desktop` como dependência `link:` e listado em
`dsh.profile.bundles`. Falta apenas **reiniciar o DeepSeek Harness** para as ferramentas aparecerem.

Instalação (feita, e repetível):

```powershell
# via gerenciador de plugins do DSH (aceita spec local)
# alvo: file:C:/Users/rubenslima/OneDrive/Documentos/deepseek-harness/default-workspace/plano/proseqa
# depois convertido para link: para que o código-fonte seja sempre a versão em uso
```

Estado atual do perfil:

- `package.json` → `"@local/proseqa": "link:C:/.../plano/proseqa"` e `dsh.profile.bundles` contendo `@local/proseqa`
- `node_modules/@local/proseqa` → symlink para este diretório (edições aqui valem no próximo start)
- `cordis.patch.yml` deste pacote → `- insert: [{ id: proseqa, name: '@local/proseqa' }]`

Sem o plugin, use o CLI — a capacidade é a mesma.

As ferramentas aparecem como `proseqa_audit`, `proseqa_tex`, `proseqa_gates`, `proseqa_rules`.

## Testes

```powershell
node --test "test/*.test.mjs"    # 20 testes: engine, LaTeX, bib, log, calibração slop vs evidência
pnpm test                        # equivale a: node --test test/
```
