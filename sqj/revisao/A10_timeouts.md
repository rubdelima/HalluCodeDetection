# Timeouts no EvalPlus: quais casos, quais códigos e por quê

**Data:** 2026-11-23. **Escopo:** corpus Phase 1 T=0.0 (6.193 linhas, 67 timeouts)
e T=1.0 (6.193 linhas, 65 timeouts).

## 1. Como o timeout aparece no nosso verificador

`run_evalplus_tests` executa a suíte inteira da tarefa em **um único
subprocesso** com limite de 30 s (`dataset_building.tests_timeout`). Se o
subprocesso não termina, a linha recebe:

```python
levels=[Level("runtime", ["Timeout"])]
exception_type="Timeout"
failure_stage="runtime"
```

Ou seja: hoje `Timeout` **é dobrado dentro de `runtime`**, junto com exceções
como `TypeError`, `IndexError` e `ZeroDivisionError`. São fenômenos diferentes.

## 2. Onde se concentram

67 timeouts em 6.193 linhas (1,1%), mas concentrados em **22 tarefas**. As cinco
piores respondem por 37 (55%):

| Tarefa | Timeouts | Modelos afetados | Maior input de `plus_input` |
|---|---|---|---|
| `HumanEval/163` | 9 | 9 de 11 | `b = 987.654.326` |
| `Mbpp/267` | 8 | 8 de 11 | `n = 1.234.567.893` |
| `Mbpp/765` | 7 | 7 de 11 | `n = 1.000.000.004` |
| `Mbpp/300` | 7 | 7 de 11 | `n = 1.000.006` |
| `Mbpp/126` | 6 | 6 de 11 | `min(a,b) = 987.654.324` |
| `Mbpp/260` | 5 | 5 de 11 | `n = 1.244` |
| `Mbpp/781` | 4 | 4 de 11 | `n = 987.654.328` |
| `Mbpp/255` | 3 | 3 de 11 | `n = 10` (combinações) |
| `HumanEval/25` | 2 | 2 de 11 | `n = 43.121.192.845` |
| `HumanEval/129` | 2 | 2 de 11 | `k = 5` (caminhos) |
| outras 12 | 14 | 1 cada | variados |

O fato de **9 de 11 modelos independentes** estourarem a mesma tarefa já indica
que a dificuldade está na escala do teste, não em um modelo específico.

## 3. O conjunto de testes não é lento — a solução canônica roda em ~0 s

Execução da própria `canonical_solution` com o mesmo harness e o mesmo limite:

| Tarefa | Tempo da canônica | Testes |
|---|---|---|
| `Mbpp/267` | 0,0 s | 122/122 |
| `Mbpp/765` | 0,0 s | 111/111 |
| `Mbpp/126` | 0,0 s | 110/110 |
| `HumanEval/163` | 0,0 s | 986/986 |
| `HumanEval/76` | 0,0 s | 907/907 |
| `Mbpp/803` | 0,0 s | 112/112 |
| `Mbpp/300` | 0,9 s | 116/116 |

Conclusão: o benchmark não é intrinsecamente lento. São as implementações
geradas que são inviáveis nessa escala.

## 4. Códigos que estouraram e a razão

### 4.1 Laço linear sobre 10⁹ — `Mbpp/267` (gemma3:4b)

```python
for k in range(1, n + 1):
    odd = 2 * k - 1
    total += odd * odd
```

`plus_input` pede `n = 1.234.567.893`. O laço executa 1,2 bilhão de iterações.
A canônica usa forma fechada `n(2n−1)(2n+1)/3` e roda em 0,0 s.

### 4.2 Enumeração por força bruta de 10⁹ inteiros — `HumanEval/163` (gemma3:4b)

```python
for i in range(a, b + 1):
    s = str(i)
    if all(int(digit) % 2 == 0 for digit in s):
        result.append(i)
```

Com `b = 987.654.326` são ~10⁹ iterações, cada uma com conversão para string. A
canônica resolve por manipulação de dígitos.

### 4.3 Divisão por tentativa até `min(a,b)` — `Mbpp/126` (gemma3:4b)

```python
for i in range(1, min(a, b) + 1):
    if a % i == 0 and b % i == 0:
        divisors.append(i)
```

Com 987.654.324 o laço é O(n). A canônica usa `math.gcd`.

### 4.4 Laço em Python puro sobre inteiros gigantes — `Mbpp/300` (gemma3:4b)

```python
for i in range(k):
    result = result * (n - i) // (i + 1)
return float(combinations(2 * n, n))
```

Com `n = 1.000.006`, `2n = 2.000.012` e o binômio tem centenas de milhares de
dígitos. São 500 mil iterações de multiplicação de inteiros grandes **em
Python**. A canônica usa `math.comb`, implementado em C, e roda em 0,9 s.

Este é também o caso que antes **quebrava o harness**: `float()` do binômio
gigante levantava `OverflowError`, e a formatação da evidência levantava
`ValueError: Exceeds the limit (4300 digits)`. Depois da correção, ele passou a
estourar o tempo honestamente em vez de virar `runtime` falso.

### 4.5 Explosão combinatória — `Mbpp/620` (gemma3:4b)

```python
for i in range(1 << len(a)):        # 2^len(a) subconjuntos
```

Com listas maiores em `plus_input`, o número de subconjuntos explode. Não é
lentidão de constante: é complexidade exponencial.

### 4.6 Enumeração de caminhos — `HumanEval/129` e `HumanEval/32`

`minPath` com `k = 5` e `poly` com 897 testes de polinômios de grau alto
explodem por busca exaustiva / reavaliação repetida.

## 5. Magnitude: quanto acima do limite?

Não é "estourou por pouco". Duas medidas independentes:

**Reexecução com limite de 60 s:** `Mbpp/267`, `HumanEval/163`, `Mbpp/620`,
`Mbpp/765`, `Mbpp/286` e `Mbpp/739` continuam estourando.
**Reexecução com limite de 300 s:** `Mbpp/267` estoura os 300 s — 10× o limite
original.

**Soma das entradas de `plus_input`** (para laços que percorrem o argumento):

| Tarefa | Testes | Soma dos inputs | Maior input | Custo estimado |
|---|---|---|---|---|
| `HumanEval/163` | 986 | **111.499.283.141** | 987.654.326 | ~1 h |
| `Mbpp/126` | 110 | 20.864.226.589 | 987.654.324 | ~12 min |
| `Mbpp/267` | 122 | 21.860.455.361 | 1.234.567.893 | ~13 min |
| `Mbpp/765` | 111 | 14.531.853.547 | 1.000.000.004 | ~8 min |
| `Mbpp/781` | 116 | 8.899.893.297 | 987.654.328 | ~5 min |
| `Mbpp/300` | 116 | 12.019.397 | 1.000.006 | dominado por big-int |

Medição direta do custo por iteração do `Mbpp/267`: 200 mil iterações em
0,007 s → 3,5 × 10⁻⁸ s por iteração; sobre 21,8 bilhões de iterações dá ~13
minutos, coerente com o estouro dos 300 s.

Ou seja: o candidato precisa de **10 a 100 vezes** o orçamento de 30 s. Não é
fronteira de medição — é inviabilidade.

## 6. Veredito

**Nenhum dos 67 timeouts é falha do nosso verificador.** São falhas de
**desempenho** do código gerado: complexidade assintótica incompatível com a
escala dos `plus_input` do EvalPlus. A canônica, no mesmo harness e no mesmo
limite, passa em ~0 s em todas as tarefas afetadas.

O EvalPlus gera `plus_input` adversarial de propósito — `n = 10⁹`,
`x = 4,7 × 10²¹`. Um modelo que acerta a lógica mas erra a complexidade falha no
benchmark. Isso é um resultado legítimo, mas **não é uma exceção de runtime**:
colapsar os dois em `runtime` mistura "o código quebrou" com "o código não
termina a tempo".

## 7. Recomendação

1. **`TIMEOUT` como classe própria**, nunca dobrado em `runtime`. O protocolo já
   recomendava isso; a evidência agora é direta.
2. **Limite derivado da canônica**: `max(5 s, 30 × tempo_canônica)`. Para
   `Mbpp/300` isso dá ~27 s; para as demais, 5 s, o que elimina a ambiguidade de
   fronteira que fez `Mbpp/123` alternar entre `correct` e `runtime`.
3. **Registrar o tempo de execução por amostra**, não só o desfecho. Sem isso
   não se distingue "estourou por 1 s" de "estourou por 3 ordens de grandeza".
4. Na discussão, tratar desempenho como tipo de alucinação de primeira classe:
   o código é sintaticamente válido, compila, não lança exceção — e ainda assim
   está errado para o contrato do problema.
