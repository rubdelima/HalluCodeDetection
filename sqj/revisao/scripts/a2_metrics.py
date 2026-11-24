#!/usr/bin/env python
"""A2 - Métricas: ferramentas candidatas vs. labels de execução do EvalPlus.

Entrada:
    out/corpus.jsonl              labels de execução (runtime/syntax) + is_test
    out/tools/<tool>.jsonl        diagnósticos por amostra (todos os runners)
    data/results/evalplus/phase5/static_analysis_results.jsonl   linha de base

Saída:
    out/metrics.csv               tabela longa (tool x população x label)
    out/metrics.json              resumo estruturado (para o relatório)
    out/examples.json             exemplos de FP/FN por ferramenta
    out/metrics.md                tabelas markdown prontas para o A2

A regra de decisão de CADA ferramenta fica em `CLASSIFIERS`. É o único lugar
onde um diagnóstico vira alerta de runtime/sintaxe, para que a comparação
seja auditável: o mesmo código de diagnóstico sempre mapeia para a mesma
classe. Ferramentas cujo "lente" não é erro de execução (bandit, vulture,
refurb, pyupgrade) não têm subconjunto plausível e são marcadas com
`filter_applied = False`; nesse caso o alerta é "qualquer diagnóstico".
"""

from __future__ import annotations

import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
TOOLS_DIR = OUT / "tools"
REPO_ROOT = HERE.parents[2]
BASELINE = REPO_ROOT / "data" / "results" / "evalplus" / "phase5" / "static_analysis_results.jsonl"

# ---------------------------------------------------------------------------
# 1. mapeamento diagnóstico -> (runtime, syntax)
# ---------------------------------------------------------------------------
PYFLAKES_RUNTIME = {
    "undefined-name",
    "undefined-all",
    "unbound-local",
    "percent-format",
    "format-string",
    "item-assignment",
}
F_RUNTIME = {
    "F821", "F822", "F823",
    "F501", "F502", "F503", "F504", "F505", "F506", "F507", "F508", "F509",
    "F521", "F522", "F523", "F524", "F525",
    "F601", "F602", "F621", "F622", "F631", "F632", "F633",
}
E_SYNTAX = {"E901", "E902", "E999"}

MYPY_RUNTIME = {
    "name-defined", "attr-defined", "union-attr", "call-arg", "call-overload",
    "arg-type", "return-value", "assignment", "index", "operator", "list-item",
    "dict-item", "tuple-item", "has-type", "misc", "valid-type", "format",
    "str-format", "str-bytes-safe", "typeddict-item", "abstract", "override",
    "used-before-def", "possibly-undefined", "comparison-overlap",
}
MYPY_ANNOTATION_NOISE = {
    "no-untyped-def", "no-untyped-call", "type-arg", "type-var", "var-annotated",
    "unused-ignore", "no-any-return", "no-any-unimported", "redundant-expr",
    "truthy-bool", "truthy-function", "unreachable", "import-untyped",
    "import-not-found", "import", "deprecated", "empty-body", "func-returns-value",
    "unused-awaitable", "disallow-any-generics", "disallow-untyped-defs",
    "no-untyped-def", "explicit-any", "prop-decorator",
}
PYRIGHT_RUNTIME = {
    "reportUndefinedVariable", "reportUnboundVariable", "reportAttributeAccessIssue",
    "reportCallIssue", "reportArgumentType", "reportReturnType", "reportIndexIssue",
    "reportOperatorIssue", "reportAssignmentType", "reportGeneralTypeIssues",
    "reportOptionalMemberAccess", "reportOptionalCall", "reportOptionalSubscript",
    "reportOptionalIterable", "reportOptionalOperand", "reportPossiblyUnbound",
    "reportInvalidTypeForm", "reportRedeclaration", "reportSelfClsParameterName",
    "reportAbstractUsage", "reportImplicitAbstractClass", "reportNoOverloadImplementation",
}
PYRIGHT_NOISE = {
    "reportMissingTypeStubs", "reportUnknownParameterType", "reportUnknownMemberType",
    "reportUnknownVariableType", "reportUnknownArgumentType", "reportMissingParameterType",
    "reportMissingTypeArgument", "reportUntypedFunctionDecorator", "reportUntypedClassDecorator",
    "reportUnusedImport", "reportUnusedVariable", "reportPrivateUsage",
    "reportUnnecessaryIsInstance", "reportImplicitStringConcatenation",
    "reportIncompatibleMethodOverride", "reportIncompatibleVariableOverride",
    "reportExplicitAny", "reportAny", "reportUnusedCallResult",
    "reportUnusedClass", "reportUnusedFunction", "reportConstantRedefinition",
    "reportMissingImports", "reportMissingModuleSource",
}
PYLINT_EXCLUDE = {"E0001", "E0011", "E0012", "E0013", "E0014", "E0015"}


def classify_compile(kinds, codes):
    syntax = bool(kinds)
    return False, syntax


def classify_pyflakes(kinds, codes):
    syntax = "syntax-error" in kinds
    runtime = any(k in PYFLAKES_RUNTIME for k in kinds)
    return runtime, syntax


def classify_flake8(kinds, codes):
    syntax = any(c in E_SYNTAX for c in codes) or "syntax-error" in kinds
    runtime = any(c in F_RUNTIME for c in codes)
    return runtime, syntax


def classify_ruff(kinds, codes):
    return classify_flake8(kinds, codes)


def classify_pylint(kinds, codes):
    syntax = any(c in {"E0001", "E0010"} for c in codes) or "syntax-error" in kinds
    runtime = any(
        re.match(r"E\d{4}", c) and c not in PYLINT_EXCLUDE for c in codes
    )
    return runtime, syntax


def classify_mypy(kinds, codes):
    syntax = "syntax-error" in kinds or "syntax" in codes
    runtime = any(c in MYPY_RUNTIME for c in codes)
    return runtime, syntax


def classify_pyright(kinds, codes):
    syntax = "syntax-error" in kinds or "reportSyntaxError" in codes
    runtime = any(c in PYRIGHT_RUNTIME for c in codes)
    return runtime, syntax


def classify_pytype(kinds, codes):
    syntax = "syntax-error" in kinds
    runtime = bool({c for c in codes} - {"invalid-annotation", "python-compiler-error",
                                         "annotation-type-mismatch", "bad-return-type"} & set())
    return runtime, syntax


def classify_any(kinds, codes):
    """Ferramentas sem subconjunto plausível: qualquer diagnóstico é alerta."""
    syntax = "syntax-error" in kinds
    return bool(kinds), syntax


CLASSIFIERS = {
    "compile": (classify_compile, True, "Compilação Python (`compile`)"),
    "ruff_default": (classify_ruff, True, "Ruff E4/E7/E9/F (default do Ruff)"),
    "ruff_efb": (classify_ruff, True, "Ruff E4/E7/E9/F + bugbear (B)"),
    "pyflakes": (classify_pyflakes, True, "Pyflakes"),
    "flake8_bugbear": (classify_flake8, True, "flake8 + flake8-bugbear (F,E9,B)"),
    "pylint_all_errors": (classify_pylint, True, "Pylint, todos os E-codes"),
    "mypy": (classify_mypy, True, "mypy (default)"),
    "mypy_strict": (classify_mypy, True, "mypy --strict"),
    "pyright_error": (classify_pyright, True, "Pyright, mode=standard"),
    "pyright_strict": (classify_pyright, True, "Pyright, mode=strict"),
    "basedpyright": (classify_pyright, True, "basedpyright (mode strict)"),
    "pytype": (classify_any, False, "pytype"),
    "pyanalyze": (classify_any, False, "pyanalyze"),
    "bandit": (classify_any, False, "Bandit"),
    "vulture": (classify_any, False, "Vulture (min-confidence 80)"),
    "refurb": (classify_any, False, "Refurb"),
    "pyupgrade": (classify_any, False, "pyupgrade (--py312-plus)"),
    "ast_names": (classify_any, True, "AST: nomes não definidos"),
    "ast_imports": (classify_any, True, "AST: módulo/atributo inexistente"),
    "ast_arity": (classify_any, True, "AST: aridade incompatível"),
    "ast_literals": (classify_any, True, "AST: divisão por zero literal"),
    "ast_all": (classify_any, True, "AST combinado (protótipo A2)"),
}

# Linha de base do Phase 5 (já mapeada pelo código do repositório).
BASELINE_LABELS = {
    "compile": "Phase 5: compilação",
    "ruff": "Phase 5: Ruff (F405/F406/F821/F822/F823)",
    "pyright": "Phase 5: Pyright (--level error)",
    "pylint": "Phase 5: Pylint (23 E-codes)",
    "semgrep": "Phase 5: Semgrep",
    "crosshair": "Phase 5: CrossHair",
}


# ---------------------------------------------------------------------------
# 2. carga de dados
# ---------------------------------------------------------------------------
def load_corpus() -> dict[str, dict]:
    with (OUT / "corpus.jsonl").open(encoding="utf-8") as handle:
        return {row["sample_id"]: row for row in map(json.loads, filter(str.strip, handle))}


def load_tool(path: Path) -> dict[str, dict]:
    rows = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            rows[row["sample_id"]] = row
    return rows


def load_meta(path: Path) -> dict:
    meta_path = path.with_suffix(".meta.json")
    return json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}


def load_baseline() -> dict[str, dict[str, dict]]:
    by_tool: dict[str, dict[str, dict]] = defaultdict(dict)
    if not BASELINE.is_file():
        return by_tool
    with BASELINE.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("status") == "ok":
                by_tool[row["tool"]][row["sample_id"]] = row
    return by_tool


# ---------------------------------------------------------------------------
# 3. métricas
# ---------------------------------------------------------------------------
def confusion(pairs: list[tuple[bool, bool]]) -> dict:
    tp = sum(1 for exp, pred in pairs if exp and pred)
    fp = sum(1 for exp, pred in pairs if not exp and pred)
    fn = sum(1 for exp, pred in pairs if exp and not pred)
    tn = sum(1 for exp, pred in pairs if not exp and not pred)
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall)) if precision and recall else None
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": precision, "recall": recall, "f1": f1,
        "n": len(pairs),
    }


def prevalence_fix(metrics: dict, *, positives_pop: int, negatives_pop: int) -> dict:
    """Reponderação para subamostra estratificada (prevalência natural)."""
    if metrics["recall"] is None:
        return metrics
    tn, fp = metrics["tn"], metrics["fp"]
    neg_sampled = tn + fp
    specificity = tn / neg_sampled if neg_sampled else None
    if specificity is None:
        return metrics
    tp_est = metrics["recall"] * positives_pop
    fp_est = (1 - specificity) * negatives_pop
    precision = tp_est / (tp_est + fp_est) if tp_est + fp_est else None
    recall = metrics["recall"]
    f1 = (2 * precision * recall / (precision + recall)) if precision and recall else None
    return {**metrics, "precision": precision, "f1": f1, "reweighted": True}


def main() -> int:
    corpus = load_corpus()
    n_pop_runtime = sum(1 for r in corpus.values() if r["expected_runtime"])
    n_pop_nonruntime = len(corpus) - n_pop_runtime

    rows: list[dict] = []
    examples: dict[str, dict] = {}
    meta_all: dict[str, dict] = {}

    tool_files = sorted(TOOLS_DIR.glob("*.jsonl"))
    for path in tool_files:
        tool = path.stem
        if tool not in CLASSIFIERS:
            continue
        classifier, filtered, label = CLASSIFIERS[tool]
        data = load_tool(path)
        meta = load_meta(path)
        meta_all[tool] = meta
        stratified = bool(meta.get("stratified")) or len(data) < len(corpus) * 0.9

        for population, selector in (
            ("G (todas)", lambda rec: True),
            ("T (teste)", lambda rec: rec["is_test"]),
        ):
            runtime_pairs, syntax_pairs = [], []
            for sample_id, rec in corpus.items():
                if not selector(rec):
                    continue
                row = data.get(sample_id)
                if row is None or row.get("status") in {"error"}:
                    # ausência de resultado = nenhum alerta (conservador)
                    kinds, codes = [], []
                else:
                    kinds, codes = row.get("kinds", []), row.get("codes", [])
                pred_runtime, pred_syntax = classifier(kinds, codes)
                runtime_pairs.append((rec["expected_runtime"], pred_runtime))
                syntax_pairs.append((rec["expected_syntax"], pred_syntax))
            metrics = confusion(runtime_pairs)
            if stratified:
                metrics = prevalence_fix(metrics, positives_pop=n_pop_runtime, negatives_pop=n_pop_nonruntime)
            syntax_metrics = confusion(syntax_pairs)
            rows.append({
                "tool": tool,
                "label": label,
                "filter_applied": filtered,
                "population": population,
                "n_samples": metrics["n"],
                "runtime_tp": metrics["tp"], "runtime_fp": metrics["fp"],
                "runtime_fn": metrics["fn"], "runtime_tn": metrics["tn"],
                "runtime_precision": metrics["precision"], "runtime_recall": metrics["recall"],
                "runtime_f1": metrics["f1"],
                "syntax_tp": syntax_metrics["tp"], "syntax_fp": syntax_metrics["fp"],
                "syntax_fn": syntax_metrics["fn"], "syntax_tn": syntax_metrics["tn"],
                "syntax_precision": syntax_metrics["precision"],
                "syntax_recall": syntax_metrics["recall"], "syntax_f1": syntax_metrics["f1"],
                "ms_per_sample": (meta.get("elapsed_per_sample") or 0) * 1000,
                "ms_single_file": (meta.get("single_file_median_s") or 0) * 1000,
                "stratified": stratified,
                "version": meta.get("version", ""),
            })

        # exemplos de FP/FN para a discussão qualitativa
        fps, fns = [], []
        for sample_id, rec in corpus.items():
            row = data.get(sample_id)
            if not row:
                continue
            pred_runtime, _ = classifier(row.get("kinds", []), row.get("codes", []))
            if pred_runtime and not rec["expected_runtime"] and len(fps) < 4:
                fps.append({"sample_id": sample_id, "codes": row.get("codes", [])[:4],
                            "levels": rec["levels"], "exception": rec["exception_type"]})
            if rec["expected_runtime"] and not pred_runtime and len(fns) < 4:
                fns.append({"sample_id": sample_id, "levels": rec["levels"],
                            "exception": rec["exception_type"]})
        examples[tool] = {"false_positives": fps, "false_negatives": fns}

    # ---- linha de base do Phase 5, recalculada nos mesmos moldes ----
    baseline = load_baseline()
    for tool, by_sample in baseline.items():
        label = BASELINE_LABELS.get(tool, f"Phase 5: {tool}")
        for population, selector in (
            ("G (todas)", lambda rec: True),
            ("T (teste)", lambda rec: rec["is_test"]),
        ):
            runtime_pairs, syntax_pairs = [], []
            elapsed = []
            for sample_id, rec in corpus.items():
                if not selector(rec):
                    continue
                row = by_sample.get(sample_id)
                pred_runtime = bool(row and row.get("predicted_runtime"))
                pred_syntax = bool(row and row.get("predicted_syntax"))
                if row:
                    elapsed.append(float(row.get("elapsed_seconds") or 0.0))
                runtime_pairs.append((rec["expected_runtime"], pred_runtime))
                syntax_pairs.append((rec["expected_syntax"], pred_syntax))
            metrics = confusion(runtime_pairs)
            syntax_metrics = confusion(syntax_pairs)
            rows.append({
                "tool": f"phase5:{tool}",
                "label": label,
                "filter_applied": True,
                "population": population,
                "n_samples": metrics["n"],
                "runtime_tp": metrics["tp"], "runtime_fp": metrics["fp"],
                "runtime_fn": metrics["fn"], "runtime_tn": metrics["tn"],
                "runtime_precision": metrics["precision"], "runtime_recall": metrics["recall"],
                "runtime_f1": metrics["f1"],
                "syntax_tp": syntax_metrics["tp"], "syntax_fp": syntax_metrics["fp"],
                "syntax_fn": syntax_metrics["fn"], "syntax_tn": syntax_metrics["tn"],
                "syntax_precision": syntax_metrics["precision"],
                "syntax_recall": syntax_metrics["recall"], "syntax_f1": syntax_metrics["f1"],
                "ms_per_sample": statistics.fmean(elapsed) * 1000 if elapsed else 0.0,
                "ms_single_file": 0.0,
                "stratified": False,
                "version": "recalculado a partir de static_analysis_results.jsonl",
            })

    # ---- combinações (OR) de detectores ----
    def combine(members: list[str], name: str, label: str) -> None:
        preds: dict[str, list[dict]] = {}
        for member in members:
            path = TOOLS_DIR / f"{member}.jsonl"
            if path.is_file():
                preds[member] = load_tool(path)
        if not preds:
            return
        for population, selector in (
            ("G (todas)", lambda rec: True),
            ("T (teste)", lambda rec: rec["is_test"]),
        ):
            runtime_pairs, syntax_pairs = [], []
            for sample_id, rec in corpus.items():
                if not selector(rec):
                    continue
                pr = ps = False
                for member, data in preds.items():
                    row = data.get(sample_id)
                    if not row:
                        continue
                    classifier = CLASSIFIERS[member][0]
                    r, s = classifier(row.get("kinds", []), row.get("codes", []))
                    pr, ps = pr or r, ps or s
                runtime_pairs.append((rec["expected_runtime"], pr))
                syntax_pairs.append((rec["expected_syntax"], ps))
            metrics = confusion(runtime_pairs)
            syntax_metrics = confusion(syntax_pairs)
            rows.append({
                "tool": name, "label": label, "filter_applied": True,
                "population": population, "n_samples": metrics["n"],
                "runtime_tp": metrics["tp"], "runtime_fp": metrics["fp"],
                "runtime_fn": metrics["fn"], "runtime_tn": metrics["tn"],
                "runtime_precision": metrics["precision"], "runtime_recall": metrics["recall"],
                "runtime_f1": metrics["f1"],
                "syntax_tp": syntax_metrics["tp"], "syntax_fp": syntax_metrics["fp"],
                "syntax_fn": syntax_metrics["fn"], "syntax_tn": syntax_metrics["tn"],
                "syntax_precision": syntax_metrics["precision"],
                "syntax_recall": syntax_metrics["recall"], "syntax_f1": syntax_metrics["f1"],
                "ms_per_sample": sum((meta_all.get(m, {}).get("elapsed_per_sample") or 0) * 1000 for m in preds),
                "ms_single_file": sum((meta_all.get(m, {}).get("single_file_median_s") or 0) * 1000 for m in preds),
                "stratified": False,
                "version": "+".join(sorted(preds)),
            })

    combine(["compile", "pyright_error", "pyflakes"], "combo_phase5_equiv", "Equivalente ao Phase 5 (compile+Pyright+Pyflakes)")
    combine(["compile", "pyright_error", "ast_all"], "combo_minimal", "Conjunto mínimo A2 (compile+Pyright+AST)")
    combine(["compile", "pyright_error", "pylint_all_errors", "ast_all", "mypy"], "combo_extended",
            "Conjunto estendido A2 (compile+Pyright+Pylint+AST+mypy)")
    combine(["compile", "pyright_error", "pylint_all_errors", "ast_all", "mypy", "mypy_strict",
             "basedpyright", "ruff_efb", "flake8_bugbear", "bandit", "vulture", "refurb"],
            "combo_everything", "União de tudo (limite superior de recall)")

    OUT.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with (OUT / "metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    (OUT / "examples.json").write_text(json.dumps(examples, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT / "metrics.json").write_text(json.dumps({
        "population": {"n": len(corpus), "runtime": n_pop_runtime, "non_runtime": n_pop_nonruntime},
        "rows": rows,
        "tool_meta": meta_all,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    write_markdown(rows)
    print(f"[metrics] {len(rows)} linhas em {OUT/'metrics.csv'}")
    return 0


def fmt(value, digits=1):
    if value is None:
        return "—"
    return f"{value * 100:.{digits}f}"


def write_markdown(rows: list[dict]) -> None:
    order = list(CLASSIFIERS) + [f"phase5:{t}" for t in BASELINE_LABELS] + [
        "combo_phase5_equiv", "combo_minimal", "combo_extended", "combo_everything"
    ]
    index = {(r["tool"], r["population"]): r for r in rows}

    lines: list[str] = []
    for population in ("G (todas)", "T (teste)"):
        lines.append(f"### Runtime — população {population}\n")
        lines.append("| Ferramenta | TP | FP | FN | Prec | Rec | F1 | ms/amostra |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for tool in order:
            row = index.get((tool, population))
            if not row:
                continue
            name = row["label"] + ("" if row["filter_applied"] else " †")
            lines.append(
                f"| {name} | {row['runtime_tp']} | {row['runtime_fp']} | {row['runtime_fn']} | "
                f"{fmt(row['runtime_precision'])} | {fmt(row['runtime_recall'])} | {fmt(row['runtime_f1'])} | "
                f"{row['ms_per_sample']:.2f} |"
            )
        lines.append("")

    lines.append("### Sintaxe — população G\n")
    lines.append("| Ferramenta | TP | FP | FN | Prec | Rec | F1 |")
    lines.append("|---|---|---|---|---|---|---|")
    for tool in order:
        row = index.get((tool, "G (todas)"))
        if not row:
            continue
        lines.append(
            f"| {row['label']} | {row['syntax_tp']} | {row['syntax_fp']} | {row['syntax_fn']} | "
            f"{fmt(row['syntax_precision'])} | {fmt(row['syntax_recall'])} | {fmt(row['syntax_f1'])} |"
        )
    (OUT / "metrics.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
