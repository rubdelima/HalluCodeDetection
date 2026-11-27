# S2_slm_runtime_survives_without_pyright

- model: `devstral-small-2:24b`
- task: `Mbpp/160`
- generator: `qwen2.5-coder:32b`
- candidate: `Mbpp/160:8693a44a7b34a61533964874b2aa968633f6a003:qwen2.5-coder:32b`
- reference: `functional|runtime`
- before: `runtime`
- after: `functional|runtime`
- compile signal: False | pyright signal: False

## Stored evidence

- [base] ZeroDivisionError: division by zero (input=[1, 13, 17])
- [plus] ZeroDivisionError: division by zero (input=[100, 4000, 4000])
- [plus] ZeroDivisionError: division by zero (input=[4000, 4000, 4000])
- [plus] ZeroDivisionError: division by zero (input=[50, 500, 50])

## Code (first 1200 chars)

```python
def find_solution(a, b, n):
    from math import gcd
    g = gcd(a, b)
    if n % g != 0:
        return None
    x0, y0, g = extended_gcd(a, b)
    x0 *= n // g
    y0 *= n // g
    return (x0, y0)

def extended_gcd(a, b):
    if a == 0:
        return b, 0, 1
    gcd, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y
```

## Phase 7 tool feedback

```json
{
 "compile_ok": true,
 "pyright_ok": true,
 "compile_diagnostics": [],
 "pyright_diagnostics": [],
 "compile_seconds": 0.00022565905237570405,
 "pyright_seconds": 0.35681985499104485
}
```

## Raw responses

### Before (Phase 4)

```
NOT_AVAILABLE
```

### After (Phase 7)

```
```json
{
    "levels": [
        {
            "level": "runtime",
            "explanation": "The code calls the function 'extended_gcd' which is not defined in the standard library. This will result in a runtime error if the function is not defined elsewhere in the code."
        },
        {
            "level": "functional",
            "explanation": "The code assumes that the 'extended_gcd' function returns a tuple (gcd, x, y) where x and y are coefficients such that ax + by = gcd. However, the implementation of 'extended_gcd' in the code does not match this assumption, as it returns (gcd, x, y) where x and y are coefficients for the equation (b % a)x + a y = gcd, not a x + b y = gcd. This can lead to incorrect results or no solution being found even when one exists."
        }
    
```