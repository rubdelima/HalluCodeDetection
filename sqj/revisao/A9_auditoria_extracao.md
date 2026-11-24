# Auditoria da extração de código: falha nossa ou do modelo?

**Data:** 2026-11-23. **Escopo:** os 12.386 registros dos dois corpora de
Phase 1 (T=1.0 e T=0.0), 179 rótulos `syntax`.

## 1. O que o extrator antigo fazia

```python
def _remove_fences(code):
    lines = code.splitlines()
    if lines and lines[0].strip().startswith("```"):      # só a PRIMEIRA linha
        lines = lines[1:]
    if lines and lines[-1].strip().startswith("```"):     # só a ÚLTIMA linha
        lines = lines[:-1]
    return "\n".join(lines)
```

Três consequências:

1. **Preâmbulo**: "Here is the code:" antes do bloco → a cerca não está na
   primeira linha → não é removida → a prosa entra no `compile()`.
2. **Comentário posterior**: "Wait, the assertion says ..." depois do bloco → a
   cerca de fechamento não está na última linha → o bloco não é extraído e a
   prosa entra no programa.
3. **Bloco único**: com dois blocos, tudo é concatenado.

## 2. Classificação dos 179 rótulos `syntax`

| Causa | Casos | Responsável |
|---|---|---|
| Prosa sem cerca (raciocínio degenerado repetindo "Edge: ...") | 116 | modelo |
| Resposta vazia (servidor Ollama ignorava `think=False`) | 29 | infraestrutura |
| Código genuinamente inválido (indentação inconsistente, string não fechada) | 29 | modelo |
| Cerca mal removida (prosa antes/depois do bloco) | 5 | **nosso** |
| **Total** | **179** | |

Dos 179, **19 são nossos** (~11%): 5 por prosa antes da cerca e 14 por cerca
não removida quando havia texto depois do bloco.

Os 29 "código genuinamente inválido" concentram-se em `ornith-1.5:35b` (104
falhas no total, incluindo repetições): o modelo mistura indentação de 8 e 4
espaços dentro da mesma função e emite strings sem aspas de fechamento. Nada
disso é recuperável por parsing.

## 3. Extrator novo

`src/evaluations/extraction.py`:

- coleta **todos** os blocos cercados, aceitando `python`, `py`, `python3`,
  `Python` e bloco sem tag;
- escolhe o bloco que contém `def <entry_point>`; na ausência, o maior bloco;
- remove linhas de cerca órfãs (` ``` ` sozinho nunca é Python válido);
- remove apenas prosa **à esquerda** do código;
- **não** remove prosa à direita: uma continuação como `            all(...))`
  não começa com palavra-chave e seria apagada por heurística;
- `trim_prose=False` para tarefas de completion: a resposta é o corpo da
  função, e `    a, b = lst[0], lst[1]` é código, não preâmbulo (esta regra
  corrigiu 3 falsos `runtime`).

### Medição: antigo vs novo, 12.386 amostras

| Resultado | Casos |
|---|---|
| Candidato idêntico | 12.319 |
| Candidato diferente | 67 |
| compila → compila | 52 |
| **não compila → compila (recuperado)** | **12** |
| não compila → não compila | 3 |
| **compila → não compila (regressão)** | **0** |

## 4. Defeito adicional do harness (não é parser)

Duas exceções no **nosso** verificador transformavam falha de instrumento em
`runtime` do modelo:

1. `_allclose` fazia `float(a)` num inteiro gigante → `OverflowError`. O
   `MBPP/300` retorna inteiros com milhares de dígitos.
2. Mensagem de evidência com `"{!r}".format(out)` → `ValueError: Exceeds the
   limit (4300 digits) for integer string conversion` (limite do Python 3.11+).

Ambas corrigidas (`except OverflowError` com comparação exata; `_safe_repr`
truncado em 200 caracteres).

## 5. Reexecução completa (mesma condição)

Reexecução de todo o corpus T=0.0 com o extrator e o harness atuais.

**Atenção metodológica:** a primeira tentativa usou 8 processos em paralelo e
produziu **74 timeouts contra 67 originais** — a contenção de CPU cria timeouts
que não existem na execução serial. O número final usa execução **serial**, que
é a condição em que o corpus original foi gerado.

| Transição | Casos |
|---|---|
| `syntax` → `correct` | 2 |
| `syntax` → `functional` | 2 |
| `correct` → `runtime` (timeout de fronteira) | 1 |
| **Total alterado** | **5 de 6.193 (0,08%)** |

Conclusão: a extração afetava **4 amostras** do corpus T=0.0. O problema de
cobertura de 40% do gpt-oss na Phase 4 não era extração — era o parser de JSON
e a convenção `levels: []` (ver `A8_causa_raiz_e_correcoes.md`).

## 6. O que ainda é do modelo

- Raciocínio degenerado (gpt-oss repetindo "Edge: ...") — sintoma do servidor
  antigo, deve desaparecer na reexecução.
- Indentação inconsistente e strings não fechadas — erro do modelo.
- Respostas vazias — infraestrutura, agora corrigida.

## 7. Pendências

- Reexecutar o corpus T=1.0 sob a mesma condição serial.
- Substituir a heurística de timeout por um limite derivado do tempo da solução
  canônica; hoje `Mbpp/123` alterna entre `correct` e `runtime` conforme a carga
  da máquina.
- `TIMEOUT` deve ser classe própria, não `runtime`.
