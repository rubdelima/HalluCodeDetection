"""Testes da taxonomia v2 de desfechos."""

from __future__ import annotations

import pytest

from src.dataset.taxonomy import V2_LABELS, classify_outcome


def _classify(levels, exception_type=None, failure_stage=None, code="def f():\n    return 1", compiles=True):
    return classify_outcome(
        levels=set(levels),
        exception_type=exception_type,
        failure_stage=failure_stage,
        code=code,
        compiles=compiles,
    ).label


def test_ok_nao_e_rotulo() -> None:
    assert "OK" not in V2_LABELS
    assert "CORRECT" in V2_LABELS


def test_correct() -> None:
    assert _classify({"correct"}) == "CORRECT"


def test_resposta_vazia_vira_format_failure() -> None:
    # Antes era gravada como `syntax` por causa do IndentationError produzido
    # ao embrulhar a string vazia na assinatura da tarefa.
    assert _classify({"syntax"}, code="") == "FORMAT_FAILURE"
    assert _classify({"syntax"}, code="   \n\t ") == "FORMAT_FAILURE"


def test_timeout_nao_e_runtime() -> None:
    assert _classify({"runtime"}, exception_type="Timeout") == "TIMEOUT"


def test_sintaxe_real() -> None:
    assert _classify({"syntax"}, compiles=False) == "SYNTAX_FAILURE"


def test_prosa_que_nao_compila_vira_format_failure() -> None:
    prose = "We need to produce a function. Let me think about the edge cases."
    assert _classify({"syntax"}, code=prose, compiles=False) == "FORMAT_FAILURE"


def test_falha_do_harness_vira_infra() -> None:
    # v1 gravava falha do verificador com exception_type nulo.
    assert _classify({"runtime"}, exception_type=None) == "INFRA_FAILURE"


def test_runtime_com_excecao() -> None:
    assert _classify({"runtime"}, exception_type="TypeError") == "RUNTIME_EXCEPTION"


def test_coocorrencia_preservada() -> None:
    outcome = classify_outcome(
        levels={"runtime", "functional"},
        exception_type="IndexError",
        failure_stage="runtime",
        code="def f():\n    return 1",
        compiles=True,
    )
    # A falha mais severa vira o rótulo; a coocorrência não se perde.
    assert outcome.label == "RUNTIME_EXCEPTION"
    assert outcome.mixed_runtime_functional is True


def test_functional() -> None:
    assert _classify({"functional"}) == "FUNCTIONAL_MISMATCH"


def test_failure_stage_sem_rotulo() -> None:
    assert _classify(set(), failure_stage="plus") == "FUNCTIONAL_MISMATCH"


def test_precedencia_timeout_sobre_sintaxe() -> None:
    assert _classify({"syntax"}, exception_type="Timeout", compiles=False) == "TIMEOUT"
