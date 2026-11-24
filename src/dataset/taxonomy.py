"""Taxonomia v2 de desfechos para o corpus de geração de código.

Por que existe
--------------
A taxonomia original tem quatro rótulos (`correct`, `functional`, `runtime`,
`syntax`) derivados da execução no EvalPlus. Três fenômenos ficavam invisíveis
porque eram dobrados dentro de outro rótulo:

* **timeout** entrava em `runtime`, embora o código compile, rode e apenas não
  termine a tempo (67 casos no corpus T=0.0, ver ``sqj/revisao/A10_timeouts.md``);
* **resposta vazia** entrava em `syntax`, embora não haja código para analisar
  (31 casos, causados pelo servidor Ollama que ignorava ``think=False``);
* **falha do harness** entrava em `runtime`, embora o erro fosse do verificador
  e não do modelo (6 casos, corrigidos em ``src/evaluations/classify.py``).

Regras de precedência
---------------------
As classes são **mutuamente exclusivas** e avaliadas nesta ordem, porque as
posteriores são inobserváveis quando a anterior ocorre:

1. ``FORMAT_FAILURE`` — não há programa extraível (resposta vazia, ou texto que
   não compila e não contém estrutura de código). Nada mais pode ser medido.
2. ``TIMEOUT`` — a suíte não terminou no orçamento. Não se sabe se o resultado
   estaria certo ou errado.
3. ``SYNTAX_FAILURE`` — o texto não é Python válido. Runtime e funcional são
   inobserváveis: o programa não chega a executar.
4. ``INFRA_FAILURE`` — o nosso verificador falhou. Não é desfecho do modelo.
5. ``RUNTIME_EXCEPTION`` — compila e executa, mas levanta exceção em ao menos
   uma entrada.
6. ``FUNCTIONAL_MISMATCH`` — executa até o fim, mas devolve valor errado em ao
   menos uma entrada.
7. ``CORRECT`` — passa todas as entradas.

``RUNTIME_EXCEPTION`` e ``FUNCTIONAL_MISMATCH`` podem coocorrer na execução
(algumas entradas levantam, outras devolvem errado). Nesse caso a v2 atribui
``RUNTIME_EXCEPTION``, que é a falha mais severa observável, e preserva o fato
da coocorrência no campo ``mixed_runtime_functional``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

V2_LABELS = (
    "CORRECT",
    "FUNCTIONAL_MISMATCH",
    "RUNTIME_EXCEPTION",
    "TIMEOUT",
    "SYNTAX_FAILURE",
    "FORMAT_FAILURE",
    "INFRA_FAILURE",
)

# Falhas que impedem observar qualquer desfecho de execução.
UNOBSERVABLE = frozenset({"FORMAT_FAILURE", "TIMEOUT", "SYNTAX_FAILURE", "INFRA_FAILURE"})


@dataclass(frozen=True)
class Outcome:
    label: str
    mixed_runtime_functional: bool = False
    evidence: list[str] = field(default_factory=list)


def _is_code_like(code: str) -> bool:
    """Heurística conservadora: o texto parece um programa Python?

    Só é usada para separar "o modelo devolveu prosa" de "o modelo devolveu
    código quebrado". Uma resposta vazia já é tratada antes.
    """
    text = code or ""
    if not text.strip():
        return False
    markers = ("def ", "return", "import ", "from ", "class ", "for ", "while ", "if ")
    return any(marker in text for marker in markers)


def classify_outcome(
    *,
    levels: set[str],
    exception_type: str | None,
    failure_stage: str | None,
    code: str,
    compiles: bool | None = None,
) -> Outcome:
    """Mapeia um registro persistido da taxonomia v1 para a taxonomia v2.

    ``compiles`` deve ser calculado pelo chamador sobre o código já reconstruído
    (``build_candidate_code``), porque é esse texto que foi executado. Quando é
    ``None``, a decisão de sintaxe usa apenas os rótulos gravados.
    """
    empty = not (code or "").strip()

    if empty:
        return Outcome("FORMAT_FAILURE", evidence=["resposta vazia"])

    if exception_type == "Timeout":
        return Outcome("TIMEOUT", evidence=["orçamento de execução esgotado"])

    if "syntax" in levels:
        # Se o código não compila, pode ser sintaxe real ou prosa que vazou.
        if compiles is False and not _is_code_like(code):
            return Outcome("FORMAT_FAILURE", evidence=["texto sem estrutura de código"])
        return Outcome("SYNTAX_FAILURE", evidence=["código não compila"])

    if "runtime" in levels:
        if exception_type is None:
            # v1 gravava falha do harness com exception_type nulo e estágio
            # "runtime"; o modelo não produziu esse desfecho.
            return Outcome(
                "INFRA_FAILURE",
                evidence=["verificador falhou sem exceção do candidato"],
            )
        mixed = "functional" in levels
        return Outcome(
            "RUNTIME_EXCEPTION",
            mixed_runtime_functional=mixed,
            evidence=[f"exceção: {exception_type}"],
        )

    if "functional" in levels:
        return Outcome("FUNCTIONAL_MISMATCH", evidence=["saída divergente"])

    if failure_stage in {"base", "plus"}:
        return Outcome("FUNCTIONAL_MISMATCH", evidence=[f"falha no estágio {failure_stage}"])

    return Outcome("CORRECT")


def to_row(outcome: Outcome, **extra: Any) -> dict[str, Any]:
    return {
        "label_v2": outcome.label,
        "mixed_runtime_functional": outcome.mixed_runtime_functional,
        "evidence_v2": outcome.evidence,
        **extra,
    }
