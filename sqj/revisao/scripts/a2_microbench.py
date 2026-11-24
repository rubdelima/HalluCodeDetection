#!/usr/bin/env python
"""A2 - Micro-benchmark de capacidades por classe de defeito.

Complementa a medição no corpus: ali o label vem da execução do EvalPlus e a
maioria dos casos é dependente de dados. Aqui cada snippet contém UM defeito
estático inequívoco, para responder "o que cada ferramenta detecta" sem
ambiguidade de label.

Saída:
    out/microbench/<nome>.py
    out/microbench_matrix.csv
    out/microbench_matrix.md

Uso:
    sqj/revisao/venv_tools/bin/python sqj/revisao/scripts/a2_microbench.py
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import a2_metrics as M  # noqa: E402
import a2_run_batch_tools as R  # noqa: E402

OUT = HERE.parent / "out"
MB = OUT / "microbench"

SNIPPETS: dict[str, str] = {
    "01_undefined_name": "def solve(x):\n    return x + undefined_helper(x)\n",
    "02_unbound_local": "def solve(n):\n    if n > 0:\n        total = 1\n    return total + 1\n",
    "03_local_arity": "def add(a, b):\n    return a + b\n\n\ndef solve(x):\n    return add(x)\n",
    "04_stdlib_arity": "import math\n\n\ndef solve(n):\n    return math.comb(n, 2, 3)\n",
    "05_attr_inexistente": "import math\n\n\ndef solve(n):\n    return math.gcdd(n, 2)\n",
    "06_from_import_inexistente": "from math import gdc\n\n\ndef solve(n):\n    return gdc(n, 2)\n",
    "07_modulo_alucinado": "import numpz\n\n\ndef solve(n):\n    return numpz.zeros(n)\n",
    "08_div_zero_literal": "def solve(n):\n    return n / 0\n",
    "09_index_literal": "def solve():\n    data = [1, 2, 3]\n    return data[7]\n",
    "10_key_literal": "def solve():\n    data = {'a': 1}\n    return data['b']\n",
    "11_attr_em_int": "def solve(s):\n    return s.upper().strip_()\n",
    "12_tipo_retorno": "def solve(n: int) -> str:\n    return n + 1\n",
    "13_argumento_errado": "def solve(x):\n    return len(x, 2)\n",
    "14_none_attribute": "def solve():\n    value = None\n    return value.bit_length()\n",
}


def run_batch(argv_builder, files, cwd=None, timeout=600):
    started = None
    import time

    started = time.perf_counter()
    proc = subprocess.run(
        argv_builder(files), capture_output=True, text=True, timeout=timeout,
        cwd=cwd, errors="replace",
    )
    return proc.returncode, proc.stdout or "", proc.stderr or "", time.perf_counter() - started


def run_all() -> dict[str, dict[str, dict]]:
    """{tool: {snippet_path: {...}}}"""
    MB.mkdir(parents=True, exist_ok=True)
    files = []
    for name, code in SNIPPETS.items():
        path = MB / f"{name}.py"
        path.write_text(code, encoding="utf-8")
        files.append(str(path.resolve()))

    # config do pyright apontando para o micro-benchmark (include precisa ser relativo)
    cfg = OUT / "pyrightconfig_microbench.json"
    cfg.write_text(json.dumps({
        "typeCheckingMode": "standard",
        "include": ["microbench"],
        "pythonVersion": "3.12",
        "venvPath": str(R.REPO_ROOT),
        "venv": ".venv",
    }, indent=2), encoding="utf-8")

    workdir = Path(tempfile.mkdtemp(prefix="a2_mb_"))
    registry = R.specs(workdir)
    results: dict[str, dict[str, dict]] = {}

    for tool, spec in registry.items():
        if tool in {"pyupgrade"}:
            continue  # rewriter, não verificador; medido no corpus
        try:
            if "builtin" in spec:
                findings = spec["builtin"](files)
                raw = findings
            elif tool in {"pyright_error", "pyright_strict", "basedpyright"}:
                exe = str(R.VTOOLS / tool)
                code, out, err, _ = run_batch(
                    lambda f: [exe, "-p", str(cfg), "--outputjson", "--level", "error"], files,
                )
                raw = R.parse_pyright(out, err, [])
            elif tool == "pyanalyze":
                out_json = OUT / "pyanalyze_microbench.json"
                code, out, err, _ = run_batch(
                    lambda f: [str(R.VTOOLS / "pyanalyze"), "--disable", "import_failed",
                               "--json-output", str(out_json), *f], files,
                )
                raw = {}
                if out_json.is_file():
                    for item in json.loads(out_json.read_text(encoding="utf-8") or "[]"):
                        path = item.get("filename") or ""
                        entry = raw.setdefault(path, {"kinds": set(), "codes": set(), "syntax": False})
                        entry["kinds"].add(str(item.get("code")))
                        entry["codes"].add(str(item.get("code")))
            elif tool == "pytype":
                code, out, err, _ = run_batch(
                    lambda f: [str(R.VTOOLS / "pytype"), "-k", "-j", "1", "--python-version", "3.12", *f],
                    files, cwd=str(OUT / "pytype_work"),
                )
                raw = R.parse_pytype(out, err, [])
            else:
                code, out, err, _ = run_batch(spec["argv"], files)
                raw = spec["parser"](out, err, [])
        except Exception as exc:  # noqa: BLE001
            raw = {"__error__": {"kinds": {type(exc).__name__}, "codes": set()}}
        normalised = {}
        for key, value in raw.items():
            try:
                normalised[str(Path(key).resolve())] = value
            except OSError:
                continue
        results[tool] = normalised
    return results


def main() -> int:
    print("[microbench] rodando ferramentas...")
    results = run_all()
    tool_names = list(results)
    rows: list[dict] = []

    for name in SNIPPETS:
        path = str((MB / f"{name}.py").resolve())
        row = {"snippet": name}
        for tool in tool_names:
            finding = results[tool].get(path) or {}
            kinds = sorted(finding.get("kinds", ()))
            codes = sorted(finding.get("codes", ()))
            classifier = M.CLASSIFIERS.get(tool, (M.classify_any, True, ""))[0]
            try:
                runtime, syntax = classifier(kinds, codes)
            except Exception:  # noqa: BLE001
                runtime = syntax = bool(kinds)
            row[tool] = "SIM" if (runtime or syntax) else ("sim" if kinds else "")
        rows.append(row)

    columns = ["snippet"] + tool_names
    with (OUT / "microbench_matrix.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    short = {
        "compile": "compile", "ruff_default": "ruff", "ruff_efb": "ruff+B",
        "pyflakes": "pyflakes", "flake8_bugbear": "flake8+B", "pylint_all_errors": "pylintE",
        "mypy": "mypy", "mypy_strict": "mypy-str", "pyright_error": "pyright",
        "pyright_strict": "pyr-str", "basedpyright": "bpright", "pytype": "pytype",
        "pyanalyze": "pyanalyze", "bandit": "bandit", "vulture": "vulture",
        "refurb": "refurb", "ast_names": "astN", "ast_imports": "astI",
        "ast_arity": "astA", "ast_literals": "astL", "ast_all": "AST",
    }
    cols = [c for c in tool_names if c in short]
    lines = ["| Defeito injetado | " + " | ".join(short[c] for c in cols) + " |",
             "|---" * (1 + len(cols)) + "|"]
    for row in rows:
        cells = ["✅" if row[c] == "SIM" else ("△" if row[c] == "sim" else "·") for c in cols]
        lines.append(f"| {row['snippet']} | " + " | ".join(cells) + " |")
    (OUT / "microbench_matrix.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    hits = {tool: sum(1 for row in rows if row[tool] == "SIM") for tool in cols}
    print("[microbench] acertos por ferramenta:", dict(sorted(hits.items(), key=lambda kv: -kv[1])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
