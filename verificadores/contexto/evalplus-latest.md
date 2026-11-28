# EvalPlus: commit mais recente baixado (2026-11-27)

## Clone local

- Caminho: `verificadores/.runtime/evalplus` (fora do Git versionado).
- Origem: https://github.com/evalplus/evalplus.git
- Clone completo (822 commits), com todas as tags.

## Identidade do commit

| Campo | Valor |
|---|---|
| Commit (HEAD) | `26d6d00bb1fd0fa37f39c99d5290da67891d1c5e` |
| Data | 2025-10-03 00:56:38 +0200 |
| Mensagem | `feat: enable Intel Gaudi platform (#283)` |
| `git describe` | `v0.3.1-44-g26d6d00` |
| Tag mais recente | `v0.3.1` = `e5d0ed0bab96280b60b637ec7f15b5e4841b0cb2` |
| Versão derivada | `0.3.2.dev44` (setuptools_scm; 44 commits após v0.3.1) |

O projeto declara `evalplus>=0.2.1` em `pyproject.toml` e resolve a versão pelo
`uv.lock`. O HEAD baixado é posterior à v0.3.1 e, portanto, também posterior ao
piso `>=0.2.1`. Nada foi alterado em `pyproject.toml`, `uv.lock` ou `.venv`.

## O que mudou desde v0.2.1

`git log --oneline v0.2.1..HEAD` tem 154 commits. Os grupos relevantes para o
uso neste projeto:

- **Sanitização/extração**: `evalplus/sanitize.py` reescrito (+345/-…), novo
  `syncheck.py`, sanitizador legado preservado em `lecacy_sanitize.py`, e
  `tests/test_treesitter_sanitizer.py`. Isso afeta a recuperação de código
  gerado, que é justamente o insumo do corpus.
- **Provedores de inferência**: `evalplus/provider/` (OpenAI, Anthropic,
  Bedrock, Google, HF, vLLM, Ollama, GPTQModel, Gaudi) e `hf.py` corrigido.
- **Performance**: `evalplus/perf/` (profiling, sampling, SAS, seleção de
  entradas/tarefas), que sustenta o EvalPerf.
- **Execução/CLI**: opção de execução insegura no Windows, `device_map` como
  argumento, correção de posicionamento de device e integração com Ollama.
- **Resultados**: renomeação de `eval_results`, opção de `output_file`,
  verificação de certificado em provedores OpenAI.

## Implicação para o manuscrito

- O artigo descreve o EvalPlus como benchmark de execução, não como dependência
  de uma versão específica. O commit baixado serve como referência de
  rastreabilidade e para conferir o sanitizador usado na extração.
- Se o corpus foi gerado/avaliado com uma versão anterior do sanitizador, a
  diferença entre versões é uma limitação de medição já discutida nas ameaças à
  validade; este clone não altera os números congelados.
- Não há recomendação de atualizar o `pyproject.toml` neste momento: o pedido
  foi baixar e documentar o commit, não trocar a dependência.

## Comandos usados

```powershell
git clone --depth 1 https://github.com/evalplus/evalplus.git verificadores\.runtime\evalplus
git -C verificadores\.runtime\evalplus fetch --unshallow
git -C verificadores\.runtime\evalplus rev-parse HEAD
git -C verificadores\.runtime\evalplus describe --tags --always
git -C verificadores\.runtime\evalplus log --oneline v0.2.1..HEAD
git -C verificadores\.runtime\evalplus diff --stat v0.2.1..HEAD -- evalplus tests
```
