#!/usr/bin/env python
"""A2 - Executa cada ferramenta candidata sobre o corpus reconstruído.

Roda com o interpretador do venv isolado (`sqj/revisao/venv_tools`), porque as
ferramentas novas foram instaladas lá:

    sqj/revisao/venv_tools/bin/python sqj/revisao/scripts/a2_run_batch_tools.py --tool all
    sqj/revisao/venv_tools/bin/python sqj/revisao/scripts/a2_run_batch_tools.py --tool mypy

Entrada:  sqj/revisao/out/corpus.jsonl + out/code/<idx>.py
Saída:    sqj/revisao/out/tools/<tool>.jsonl   (uma linha por amostra)
          sqj/revisao/out/tools/<tool>.meta.json

Contrato do registro por amostra:
    {"sample_id": ..., "idx": ..., "tool": ..., "status": "ok"|"error",
     "pred_syntax": bool,          # há diagnóstico de sintaxe/parse
     "codes": [str, ...],          # códigos/regras brutas observadas
     "kinds": [str, ...],          # categorias normalizadas (para o filtro)
     "n_diags": int,
     "elapsed": float}             # custo amortizado da invocação em lote

O mapeamento código -> {runtime, syntax} NÃO é feito aqui: ele fica em
`a2_metrics.py`, para que a regra de decisão seja auditável num único lugar.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
CODE = OUT / "code"
TOOLS_DIR = OUT / "tools"

# Filho do venv isolado: usamos explicitamente o executável para não depender de PATH.
VTOOLS = HERE.parent / "venv_tools" / "bin"
REPO_ROOT = HERE.parents[2]


# --------------------------------------------------------------------------
# utilidades
# --------------------------------------------------------------------------
def load_corpus() -> list[dict]:
    with (OUT / "corpus.jsonl").open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def paths_for(corpus: list[dict]) -> list[str]:
    return [str((OUT / rec["path"]).resolve()) for rec in corpus]


def syntax_error_ids() -> set[str]:
    """sample_ids que o `compile()` rejeitou (pré-passe determinístico)."""
    path = TOOLS_DIR / "compile.jsonl"
    if not path.is_file():
        return set()
    ids: set[str] = set()
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("pred_syntax"):
                ids.add(row["sample_id"])
    return ids


def run_cmd(argv: list[str], timeout: float, cwd: str | None = None) -> tuple[int, str, str, float]:
    started = time.perf_counter()
    proc = subprocess.run(
        argv, capture_output=True, text=True, timeout=timeout, errors="replace", cwd=cwd
    )
    return proc.returncode, proc.stdout or "", proc.stderr or "", time.perf_counter() - started


def version_of(argv: list[str]) -> str:
    try:
        code, out, err, _ = run_cmd(argv, timeout=60)
        text = (out or err).strip().splitlines()
        return text[0][:200] if text else f"exit {code}"
    except Exception as exc:  # noqa: BLE001 - best effort
        return f"unavailable: {exc}"


def norm_kind(message: str) -> str:
    """Normaliza mensagens de pyflakes/flake8 sem código em categorias estáveis."""
    text = (message or "").lower()
    rules = [
        ("undefined name", "undefined-name"),
        ("undefined name in __all__", "undefined-all"),
        ("referenced before assignment", "unbound-local"),
        ("does not support item assignment", "item-assignment"),
        ("syntax error", "syntax-error"),
        ("invalid syntax", "syntax-error"),
        ("expected an indented block", "syntax-error"),
        ("expected ':'", "syntax-error"),
        ("unexpected indent", "syntax-error"),
        ("unindent does not match", "syntax-error"),
        ("was never closed", "syntax-error"),
        ("cannot assign to", "syntax-error"),
        ("leading zeros in decimal", "syntax-error"),
        ("invalid character", "syntax-error"),
        ("invalid decimal", "syntax-error"),
        ("missing parentheses", "syntax-error"),
        ("expected expression", "syntax-error"),
        ("positional argument follows", "syntax-error"),
        ("cannot mix bytes", "syntax-error"),
        ("invalid decimal literal", "syntax-error"),
        ("unexpected indent", "syntax-error"),
        ("inconsistent use of tabs", "syntax-error"),
        ("imported but unused", "unused-import"),
        ("unable to detect undefined names", "star-import"),
        ("is assigned to but never used", "unused-variable"),
        ("redefinition of unused", "redefinition"),
        ("f-string is missing placeholders", "fstring-none"),
        ("f-string without any placeholders", "fstring-none"),
        ("format string", "format-string"),
        ("'%'", "percent-format"),
        ("local variable", "unbound-local"),
        ("analysed by pyflakes", "internal"),
    ]
    for needle, kind in rules:
        if needle in text:
            return kind
    return text[:40] or "other"


# --------------------------------------------------------------------------
# parsers: cada um devolve {abs_path: {"kinds": set, "codes": set, "syntax": bool}}
# --------------------------------------------------------------------------
def _bucket(store: dict, path: str, *, kind: str, code: str = "", syntax: bool = False) -> None:
    entry = store.setdefault(path, {"kinds": set(), "codes": set(), "syntax": False})
    if kind:
        entry["kinds"].add(kind)
    if code:
        entry["codes"].add(code)
    entry["syntax"] = entry["syntax"] or syntax


def parse_ruff(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    try:
        payload = json.loads(stdout or "[]")
    except json.JSONDecodeError:
        # ruff reporta erro de sintaxe como texto em alguns modos
        for line in (stdout + stderr).splitlines():
            match = re.match(r"^(\S+?\.py):\d+:\d+: (.+)$", line.strip())
            if match:
                _bucket(store, match.group(1), kind="syntax-error", code="E999", syntax=True)
        return store
    for item in payload:
        path = item.get("filename") or ""
        code = str(item.get("code") or "invalid-syntax")
        message = str(item.get("message") or "")
        syntax = code in {"E999", "E902", "invalid-syntax"} or "syntax" in message.lower()
        kind = "syntax-error" if syntax else code
        _bucket(store, path, kind=kind, code=code, syntax=syntax)
    return store


def parse_flake8(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    for line in (stdout or "").splitlines():
        match = re.match(r"^(\S+?\.py):(\d+):(\d+): (\S+) (.+)$", line.strip())
        if not match:
            continue
        path, _line, _col, code, message = match.groups()
        syntax = code.startswith("E9") or "syntax" in message.lower()
        kind = "syntax-error" if syntax else ("pyflakes:" + norm_kind(message) if code.startswith("F") else code)
        _bucket(store, path, kind=kind, code=code, syntax=syntax)
    return store


def parse_pyflakes(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    for line in (stdout + stderr).splitlines():
        match = re.match(r"^(\S+?\.py):(\d+):(?:(\d+):)? (.+)$", line.strip())
        if not match:
            continue
        path, _line, _col, message = match.groups()
        syntax = "syntax" in message.lower()
        kind = "syntax-error" if syntax else norm_kind(message)
        _bucket(store, path, kind=kind, code=kind, syntax=syntax)
    return store


def parse_pylint(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    try:
        payload = json.loads(stdout or "[]")
    except json.JSONDecodeError:
        return store
    for item in payload:
        path = item.get("path") or item.get("absolutePath") or ""
        code = str(item.get("message-id") or item.get("symbol") or "")
        symbol = str(item.get("symbol") or "")
        message = str(item.get("message") or "")
        syntax = code in {"E0001", "E0011"} or "syntax" in symbol or "syntax-error" in symbol
        kind = "syntax-error" if syntax else f"{code}:{symbol}" if symbol else (code or norm_kind(message))
        _bucket(store, path, kind=kind, code=code or symbol, syntax=syntax)
    return store


def parse_bandit(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    try:
        payload = json.loads(stdout or "{}")
    except json.JSONDecodeError:
        return store
    for item in payload.get("results", []):
        path = item.get("filename") or ""
        code = str(item.get("test_id") or "")
        _bucket(store, path, kind=code or "bandit", code=code)
    return store


def parse_vulture(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    for line in (stdout + stderr).splitlines():
        match = re.match(r"^(\S+?\.py):(\d+): (.+?)(?: \((\d+)% confidence\))?$", line.strip())
        if not match:
            continue
        path, _line, message, confidence = match.groups()
        lowered = message.lower()
        if any(marker in lowered for marker in ("syntax", "unexpected indent", "unindent", "indented block")):
            _bucket(store, path, kind="syntax-error", code="syntax-error", syntax=True)
            continue
        kind = message.split("'")[0].strip().replace(" ", "-") or "dead-code"
        _bucket(store, path, kind=kind, code=kind)
    return store


def parse_refurb(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    for line in (stdout + stderr).splitlines():
        match = re.match(r"^(\S+?\.py):(\d+):(\d+)?:?\s*\[([A-Z]+\d+)\]:?\s*(.*)$", line.strip())
        if not match:
            match = re.match(r"^(\S+?\.py):(\d+):(\d+)? \[([A-Z]+\d+)\]: (.*)$", line.strip())
        if not match:
            continue
        path, _line, _col, code, _message = match.groups()
        _bucket(store, path, kind=code, code=code)
    return store


def parse_pyupgrade(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    for line in (stdout + stderr).splitlines():
        text = line.strip()
        if text.startswith("Rewriting "):
            path = text.split(" ", 1)[1].strip()
            _bucket(store, path, kind="rewrite", code="rewrite")
        elif "error: " in text and ".py" in text:
            path = text.split(":", 1)[0]
            _bucket(store, path, kind="syntax-error", code="syntax", syntax=True)
    return store


def parse_mypy(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    for line in (stdout or "").splitlines():
        match = re.match(r"^(\S+?\.py):(\d+:)?\s*(error|warning|note):\s*(.+?)(?:\s+\[([a-z0-9-]+)\])?$", line.strip())
        if not match:
            continue
        path, _line, severity, message, code = match.groups()
        if severity == "note":
            continue
        code = code or "misc"
        syntax = code in {"syntax", "indentation"} or "syntax" in message.lower()
        kind = "syntax-error" if syntax else code
        _bucket(store, path, kind=kind, code=code, syntax=syntax)
    return store


def parse_pyright(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    store: dict = {}
    try:
        payload = json.loads(stdout or "{}")
    except json.JSONDecodeError:
        return store
    for item in payload.get("generalDiagnostics", []):
        path = item.get("file") or ""
        severity = str(item.get("severity") or "")
        if severity not in {"error", "warning"}:
            continue
        rule = str(item.get("rule") or "")
        message = str(item.get("message") or "")
        if not rule:
            # pyright não emite `rule` para erros de parsing; replica o critério
            # usado pelo Phase 5 (src/static_analysis/tools.py::parse_pyright).
            lowered = message.lower()
            syntax = any(
                marker in lowered
                for marker in ("expected", "unexpected indentation", "invalid syntax",
                               "unterminated", "was not closed", "unindent")
            )
            rule = "reportSyntaxError" if syntax else "no-rule:" + lowered[:24]
        else:
            syntax = rule == "reportSyntaxError"
        kind = "syntax-error" if syntax else rule
        _bucket(store, path, kind=kind, code=rule, syntax=syntax)
    return store


def parse_pytype(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    """pytype imprime `path:line:col: error: msg [code]` (também aceita o formato `File "..."`)."""
    store: dict = {}
    text = stdout + "\n" + stderr
    main_re = re.compile(r"^(\S+?\.py):(\d+):(\d+):\s*(error|warning):\s*(.*?)\s*\[([a-z0-9_-]+)\]\s*$")
    file_re = re.compile(r'File "(\S+?\.py)", line (\d+).*?\s*\[([a-z0-9_-]+)\]\s*$')
    for line in text.splitlines():
        stripped = line.strip()
        match = main_re.match(stripped)
        if match:
            path, _line, _col, _sev, _msg, code = match.groups()
        else:
            match = file_re.search(stripped)
            if not match:
                continue
            path, _line, code = match.groups()
        syntax = code in {"python-compiler-error", "invalid-annotation"}
        kind = "syntax-error" if syntax else code
        _bucket(store, path, kind=kind, code=code, syntax=syntax)
    return store


def parse_pyanalyze(stdout: str, stderr: str, corpus: list[dict]) -> dict:
    """pyanalyze roda com --json-output; o arquivo fica em out/pyanalyze_raw.json."""
    store: dict = {}
    raw = OUT / "pyanalyze_raw.json"
    if not raw.is_file():
        return store
    try:
        payload = json.loads(raw.read_text(encoding="utf-8") or "[]")
    except json.JSONDecodeError:
        return store
    for item in payload:
        path = item.get("filename") or item.get("absolute_filename") or ""
        code = str(item.get("code") or "pyanalyze")
        _bucket(store, path, kind=code, code=code)
    return store


# --------------------------------------------------------------------------
# especificações
# --------------------------------------------------------------------------
def _pyright_config(directory: Path, mode: str, name: str) -> str:
    # pyright exige que `include` seja relativo ao diretório do config, por isso
    # o config é gravado dentro de out/ e aponta para "code".
    cfg = directory / name
    cfg.write_text(
        json.dumps(
            {
                "typeCheckingMode": mode,
                "include": ["code"],
                "exclude": ["**/node_modules"],
                "pythonVersion": "3.12",
                "useLibraryCodeForTypes": False,
                # Espelha o Phase 5: mesmo venv do repositório, para não marcar
                # como "missing import" pacotes que o ambiente de execução tem.
                "venvPath": str(REPO_ROOT),
                "venv": ".venv",
                "reportMissingImports": "error" if mode != "off" else "none",
                "executionEnvironments": [{"root": str(CODE), "extraPaths": []}],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return str(cfg)


def builtin_compile(files: list[str]) -> dict:
    """Equivalente ao `compile()` do Phase 5: só erro de sintaxe, custo ~0."""
    store: dict = {}
    for path in files:
        try:
            source = Path(path).read_text(encoding="utf-8")
        except OSError:
            continue
        try:
            compile(source, path, "exec")
        except (SyntaxError, ValueError) as exc:
            kind = type(exc).__name__
            _bucket(store, path, kind=kind, code=kind, syntax=True)
    return store


def specs(workdir: Path) -> dict[str, dict]:
    ruff = str(VTOOLS / "ruff")
    pyflakes = str(VTOOLS / "pyflakes")
    flake8 = str(VTOOLS / "flake8")
    pylint = str(VTOOLS / "pylint")
    bandit = str(VTOOLS / "bandit")
    vulture = str(VTOOLS / "vulture")
    refurb = str(VTOOLS / "refurb")
    pyupgrade = str(VTOOLS / "pyupgrade")
    mypy = str(VTOOLS / "mypy")
    pyright = str(VTOOLS / "pyright")
    basedpyright = str(VTOOLS / "basedpyright")
    pytype = str(VTOOLS / "pytype")
    pyanalyze = str(VTOOLS / "pyanalyze")

    OUT.mkdir(parents=True, exist_ok=True)
    std_cfg = _pyright_config(OUT, "standard", "pyrightconfig_standard.json")
    strict_cfg = _pyright_config(OUT, "strict", "pyrightconfig_strict.json")

    return {
        "compile": {
            "builtin": builtin_compile,
            "version": lambda: f"Python {sys.version.split()[0]}",
        },
        "ruff_default": {
            "argv": lambda files: [ruff, "check", "--isolated", "--no-cache", "--output-format=json",
                                   "--select", "E4,E7,E9,F", *files],
            "parser": parse_ruff,
            "version": lambda: version_of([ruff, "--version"]),
            "timeout": 600,
        },
        "ruff_efb": {
            "argv": lambda files: [ruff, "check", "--isolated", "--no-cache", "--output-format=json",
                                   "--select", "E4,E7,E9,F,B", *files],
            "parser": parse_ruff,
            "version": lambda: version_of([ruff, "--version"]),
            "timeout": 600,
        },
        "pyflakes": {
            "argv": lambda files: [pyflakes, *files],
            "parser": parse_pyflakes,
            "version": lambda: version_of([pyflakes, "--version"]),
            "timeout": 600,
        },
        "flake8_bugbear": {
            "argv": lambda files: [flake8, "--isolated", "--select=F,E9,B", "--format=%(path)s:%(row)d:%(col)d: %(code)s %(text)s", *files],
            "parser": parse_flake8,
            "version": lambda: version_of([flake8, "--version"]),
            "timeout": 900,
        },
        "pylint_all_errors": {
            "argv": lambda files: [pylint, "--rcfile=/dev/null", "--output-format=json", "--reports=no", "--score=no",
                                   "--persistent=no", "--jobs=1", "--disable=all", "--enable=E", *files],
            "parser": parse_pylint,
            "version": lambda: version_of([pylint, "--version"]),
            "timeout": 3600,
        },
        "bandit": {
            "argv": lambda files: [bandit, "-f", "json", "-q", "--exit-zero", *files],
            "parser": parse_bandit,
            "version": lambda: version_of([bandit, "--version"]),
            "timeout": 1800,
        },
        "vulture": {
            "argv": lambda files: [vulture, "--min-confidence", "80", *files],
            "parser": parse_vulture,
            "version": lambda: version_of([vulture, "--version"]),
            "timeout": 900,
        },
        "refurb": {
            "skip_syntax": True,
            "argv": lambda files: [refurb, *files],
            "parser": parse_refurb,
            "version": lambda: version_of([refurb, "--version"]),
            "timeout": 900,
        },
        "pyupgrade": {
            "skip_syntax": True,
            "argv": lambda files: [pyupgrade, "--py312-plus", *files],
            "parser": parse_pyupgrade,
            "version": lambda: version_of([pyupgrade, "--help"]),
            "timeout": 900,
            "destructive": True,
        },
        "mypy": {
            "skip_syntax": True,
            "argv": lambda files: [mypy, "--no-error-summary", "--show-error-codes",
                                   "--no-incremental", "--cache-dir=/dev/null",
                                   "--ignore-missing-imports", "--python-version=3.12", *files],
            "parser": parse_mypy,
            "version": lambda: version_of([mypy, "--version"]),
            "timeout": 3600,
        },
        "mypy_strict": {
            "skip_syntax": True,
            "argv": lambda files: [mypy, "--strict", "--no-error-summary", "--show-error-codes",
                                   "--no-incremental", "--cache-dir=/dev/null",
                                   "--python-version=3.12", *files],
            "parser": parse_mypy,
            "version": lambda: version_of([mypy, "--version"]),
            "timeout": 3600,
        },
        "pyright_error": {
            "argv": lambda files: [pyright, "-p", std_cfg, "--outputjson", "--level", "error"],
            "parser": parse_pyright,
            "version": lambda: version_of([pyright, "--version"]),
            "timeout": 1800,
            "ignore_files": True,
        },
        "pyright_strict": {
            "argv": lambda files: [pyright, "-p", strict_cfg, "--outputjson", "--level", "error"],
            "parser": parse_pyright,
            "version": lambda: version_of([pyright, "--version"]),
            "timeout": 1800,
            "ignore_files": True,
        },
        "basedpyright": {
            "argv": lambda files: [basedpyright, "-p", strict_cfg, "--outputjson", "--level", "error"],
            "parser": parse_pyright,
            "version": lambda: version_of([basedpyright, "--version"]),
            "timeout": 1800,
            "ignore_files": True,
        },
        "pytype": {
            "cwd": str(OUT / "pytype_work"),
            "argv": lambda files: [pytype, "-k", "-j", "8", "--python-version", "3.12", *files],
            "parser": parse_pytype,
            "version": lambda: version_of([pytype, "--version"]),
            "timeout": 3600,
        },
        "pyanalyze": {
            "skip_syntax": True,
            "argv": lambda files: [pyanalyze, "--disable", "import_failed",
                                   "--json-output", str(OUT / "pyanalyze_raw.json"), *files],
            "parser": parse_pyanalyze,
            "version": lambda: version_of([pyanalyze, "--version"]),
            "timeout": 3600,
        },
    }


# --------------------------------------------------------------------------
# execução
# --------------------------------------------------------------------------
def run_tool(name: str, spec: dict, corpus: list[dict], files: list[str], limit: int | None) -> None:
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    if spec.get("cwd"):
        Path(spec["cwd"]).mkdir(parents=True, exist_ok=True)
    target = TOOLS_DIR / f"{name}.jsonl"
    meta_path = TOOLS_DIR / f"{name}.meta.json"

    by_path = {str((OUT / rec["path"]).resolve()): rec for rec in corpus}
    selected = files if limit is None else files[:limit]
    skipped: list[str] = []
    if spec.get("skip_syntax"):
        broken = syntax_error_ids()
        skipped = [f for f in selected if by_path[f]["sample_id"] in broken]
        selected = [f for f in selected if by_path[f]["sample_id"] not in broken]

    workdir = Path(tempfile.mkdtemp(prefix=f"a2_{name}_"))
    destructive = spec.get("destructive", False)
    if destructive:
        copy_dir = workdir / "code"
        shutil.copytree(CODE, copy_dir)
        selected = [str(copy_dir / Path(f).name) for f in selected]
        by_path = {str((copy_dir / Path(real).name).resolve()): by_path[real] for real in by_path}

    argv = spec["argv"](selected) if "argv" in spec else [f"builtin:{name}"]
    print(f"[{name}] {len(selected)} arquivos; argv[0:4]={argv[0:4]}", flush=True)
    try:
        if "builtin" in spec:
            started = time.perf_counter()
            findings = spec["builtin"](selected)
            elapsed = time.perf_counter() - started
            stdout, stderr, status, note = "", "", "ok", "builtin"
        else:
            code, stdout, stderr, elapsed = run_cmd(argv, timeout=spec["timeout"], cwd=spec.get("cwd"))
            status = "ok"
            note = f"exit={code}"
    except subprocess.TimeoutExpired:
        stdout, stderr, elapsed, status, note = "", "", float("nan"), "error", "timeout"
    except Exception as exc:  # noqa: BLE001
        stdout, stderr, elapsed, status, note = "", "", float("nan"), "error", repr(exc)

    if status == "ok" and "builtin" not in spec:
        raw = spec["parser"](stdout, stderr, corpus)
        findings = {}
        for key, value in raw.items():
            try:
                findings[str(Path(key).resolve())] = value
            except OSError:
                continue
    per_sample = elapsed / max(len(selected), 1)

    written = 0
    with target.open("w", encoding="utf-8") as handle:
        for path in skipped:
            rec = by_path[path]
            handle.write(json.dumps({
                "sample_id": rec["sample_id"], "idx": rec["idx"], "tool": name,
                "status": "skipped-syntax", "pred_syntax": True, "kinds": ["syntax-error"],
                "codes": ["syntax-error"], "n_diags": 1, "elapsed": 0.0,
            }, ensure_ascii=False) + "\n")
            written += 1
        for path in selected:
            rec = by_path.get(path)
            if rec is None:
                continue
            finding = findings.get(path) or findings.get(str(Path(path).resolve())) or {}
            kinds = sorted(finding.get("kinds", ()))
            codes = sorted(finding.get("codes", ()))
            handle.write(json.dumps({
                "sample_id": rec["sample_id"],
                "idx": rec["idx"],
                "tool": name,
                "status": status,
                "pred_syntax": bool(finding.get("syntax", False)),
                "kinds": kinds,
                "codes": codes,
                "n_diags": len(codes) or len(kinds),
                "elapsed": per_sample,
            }, ensure_ascii=False) + "\n")
            written += 1

    kind_counts = Counter()
    for finding in findings.values():
        kind_counts.update(finding.get("kinds", ()))
    meta = {
        "tool": name,
        "version": spec["version"](),
        "argv": argv[:10],
        "n_files": len(selected),
        "n_written": written,
        "n_skipped_syntax": len(skipped),
        "status": status,
        "note": note,
        "elapsed_total": elapsed,
        "elapsed_per_sample": per_sample,
        "n_samples_with_diag": len(findings),
        "top_kinds": kind_counts.most_common(20),
        "stdout_tail": stdout[-1500:],
        "stderr_tail": stderr[-1500:],
    }
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[{name}] status={status} {note} total={elapsed:.1f}s amostra={per_sample*1000:.1f}ms "
          f"com_diag={len(findings)}", flush=True)
    if status != "ok":
        print(f"[{name}] stderr={stderr[-600:]}", flush=True)
    shutil.rmtree(workdir, ignore_errors=True)


def single_file_timing(name: str, spec: dict, corpus: list[dict], n: int) -> None:
    """Custo de uma invocação dedicada (1 arquivo), como no loop de feedback."""
    if spec.get("ignore_files"):
        sample = corpus[:n]
    else:
        # amostra sistemática para pegar variedade de tamanhos
        step = max(len(corpus) // n, 1)
        sample = corpus[::step][:n]
    times: list[float] = []
    for rec in sample:
        files = [str((OUT / rec["path"]).resolve())]
        argv = spec["argv"](files)
        try:
            _c, _o, _e, elapsed = run_cmd(argv, timeout=spec["timeout"])
            times.append(elapsed)
        except Exception:  # noqa: BLE001
            continue
    if not times:
        return
    meta_path = TOOLS_DIR / f"{name}.meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {"tool": name}
    meta["single_file_n"] = len(times)
    meta["single_file_median_s"] = statistics.median(times)
    meta["single_file_mean_s"] = statistics.fmean(times)
    meta["single_file_min_s"] = min(times)
    meta["single_file_max_s"] = max(times)
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[{name}] single-file median={statistics.median(times):.3f}s (n={len(times)})", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tool", default="all")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--single-file-timing", type=int, default=0)
    parser.add_argument(
        "--stratified-runtime", type=int, default=0,
        help="Subamostra estratificada: todos os positivos de runtime até N/2 + "
             "negativos aleatórios até N. Métricas precisam de reponderação.",
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    corpus = load_corpus()
    if args.stratified_runtime:
        import random

        n = args.stratified_runtime
        positives = [r for r in corpus if r["expected_runtime"]]
        negatives = [r for r in corpus if not r["expected_runtime"]]
        random.Random(args.seed).shuffle(negatives)
        take_pos = positives[: min(len(positives), max(n // 2, 1))]
        take_neg = negatives[: max(n - len(take_pos), 1)]
        chosen = take_pos + take_neg
        chosen_ids = {r["sample_id"] for r in chosen}
        corpus = [r for r in corpus if r["sample_id"] in chosen_ids]
        print(f"[strat] {len(take_pos)} positivos + {len(take_neg)} negativos = {len(corpus)}")
        (OUT / "stratified_ids.json").write_text(
            json.dumps({"positives": [r["sample_id"] for r in take_pos],
                        "negatives": [r["sample_id"] for r in take_neg]}, indent=2),
            encoding="utf-8",
        )
    files = paths_for(corpus)
    workdir = Path(tempfile.mkdtemp(prefix="a2_specs_"))
    registry = specs(workdir)

    names = list(registry) if args.tool == "all" else args.tool.split(",")
    for name in names:
        if name not in registry:
            print(f"[{name}] desconhecida; opções: {sorted(registry)}")
            continue
        run_tool(name, registry[name], corpus, files, args.limit)
        if args.single_file_timing:
            single_file_timing(name, registry[name], corpus, args.single_file_timing)
    shutil.rmtree(workdir, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
