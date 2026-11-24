#!/usr/bin/env python
"""A2 - Verificador leve baseado em AST + resolução de imports/API.

Quatro detectores independentes, todos com custo ~ms/amostra, escritos para o
conjunto de alucinações que o Pyright/Ruff do Phase 5 não cobrem:

  ast_names     nomes globais/locais usados mas nunca definidos (NameError /
                UnboundLocalError), resolvidos com `symtable` para respeitar
                escopo, comprehension, lambda, global/nonlocal.
  ast_imports   módulo importado que não existe (nem stdlib, nem instalado) e
                `from m import x` cujo atributo não existe no módulo real.
  ast_arity     chamada com aridade incompatível: (a) funções/classes definidas
                no próprio arquivo, inferidas por AST; (b) callables de stdlib,
                via `inspect.signature` num worker isolado.
  ast_literals  divisão/módulo por zero literal (ZeroDivisionError estático).

`ast_all` é a união dos quatro — o protótipo recomendado para o novo Phase 5.

Saída no mesmo contrato de `a2_run_batch_tools.py`:
    sqj/revisao/out/tools/<detector>.jsonl

Uso:
    sqj/revisao/venv_tools/bin/python sqj/revisao/scripts/a2_ast_checks.py
    sqj/revisao/venv_tools/bin/python sqj/revisao/scripts/a2_ast_checks.py --workers 4
"""

from __future__ import annotations

import argparse
import ast
import builtins
import json
import symtable
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
CODE = OUT / "code"
TOOLS_DIR = OUT / "tools"

BUILTIN_NAMES = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__builtins__", "__spec__", "__loader__", "__package__"}


# ---------------------------------------------------------------------------
# worker: importa módulos reais e responde consultas de existência/aridade
# ---------------------------------------------------------------------------
WORKER_SRC = r"""
import importlib
import importlib.util
import inspect
import json
import sys
import warnings

warnings.filterwarnings("ignore")
_cache = {}

def _get(modname):
    if modname in _cache:
        return _cache[modname]
    try:
        obj = importlib.import_module(modname)
        _cache[modname] = obj
    except BaseException:
        _cache[modname] = None
        obj = None
    return obj

def _arity(obj, npos, kw):
    try:
        sig = inspect.signature(obj)
    except (ValueError, TypeError):
        return "unknown"
    params = list(sig.parameters.values())
    has_var = any(p.kind is p.VAR_POSITIONAL for p in params)
    has_kw = any(p.kind is p.VAR_KEYWORD for p in params)
    positional = [p for p in params if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
    required = [p for p in positional if p.default is p.empty]
    named = {p.name for p in params}
    if npos > len(positional) and not has_var and not has_kw:
        return "extra-positional"
    if npos < len(required) and not has_var:
        # pode ser suprido por keyword
        supplied = set(kw or ())
        missing = [p.name for p in required[len(positional[:npos]) if npos else 0:] if p.name not in supplied]
        if missing and not has_kw:
            return "missing-positional"
    if kw and not has_kw:
        unknown = [k for k in kw if k not in named]
        if unknown:
            return "unexpected-keyword"
    return "ok"

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        req = json.loads(line)
    except Exception:
        continue
    out = {"id": req.get("id")}
    ops = []
    for op in req.get("ops", []):
        kind = op.get("op")
        if kind == "module":
            name = op["name"]
            obj = _get(name) if "." in name else None
            if obj is None:
                try:
                    found = importlib.util.find_spec(name) is not None
                except BaseException:
                    found = False
            else:
                found = True
            ops.append({"op": kind, "name": name, "exists": bool(found)})
        elif kind == "from":
            mod, attr = op["module"], op["attr"]
            obj = _get(mod)
            if obj is None:
                ops.append({"op": kind, "module": mod, "attr": attr, "module_exists": False, "exists": False})
            else:
                ops.append({"op": kind, "module": mod, "attr": attr, "module_exists": True,
                            "exists": hasattr(obj, attr)})
        elif kind == "attr":
            mod, attr = op["module"], op["attr"]
            obj = _get(mod)
            ops.append({"op": kind, "module": mod, "attr": attr,
                        "exists": None if obj is None else hasattr(obj, attr)})
        elif kind == "call":
            mod, qual = op.get("module"), op.get("qual")
            obj = __import__("builtins") if mod in (None, "builtins") else _get(mod)
            target = obj
            ok = obj is not None
            if ok and qual:
                for part in qual.split("."):
                    target = getattr(target, part, None)
                    if target is None:
                        ok = False
                        break
            if not ok:
                ops.append({"op": kind, "arity": "unknown"})
            else:
                ops.append({"op": kind, "arity": _arity(target, op.get("npos", 0), op.get("kw", []))})
        else:
            ops.append({"op": "noop"})
    out["ops"] = ops
    sys.stdout.write(json.dumps(out) + "\n")
    sys.stdout.flush()
"""


class ApiWorker:
    """Worker persistente: um único processo para todas as consultas de import."""

    def __init__(self) -> None:
        import subprocess

        self.proc = subprocess.Popen(
            [sys.executable, "-c", WORKER_SRC],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self.seq = 0

    def ask(self, ops: list[dict]) -> list[dict]:
        if not ops:
            return []
        self.seq += 1
        self.proc.stdin.write(json.dumps({"id": self.seq, "ops": ops}) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        try:
            return json.loads(line).get("ops", [])
        except json.JSONDecodeError:
            return []

    def close(self) -> None:
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            self.proc.kill()


_WORKER: "ApiWorker | None" = None


def get_worker() -> "ApiWorker":
    global _WORKER
    if _WORKER is None:
        _WORKER = ApiWorker()
    return _WORKER


# ---------------------------------------------------------------------------
# detectores
# ---------------------------------------------------------------------------
def _collect_scopes(table, out: list) -> None:
    out.append(table)
    for child in table.get_children():
        _collect_scopes(child, out)


def check_names(tree: ast.AST, source: str, path: str) -> list[str]:
    """Nomes referenciados que não resolvem em escopo, módulo ou builtins."""
    issues: list[str] = []
    try:
        root = symtable.symtable(source, path, "exec")
    except SyntaxError:
        return ["syntax-error"]

    module_defined = set()
    for sym in root.get_symbols():
        module_defined.add(sym.get_name())
    tables: list = []
    _collect_scopes(root, tables)
    for table in tables:
        local_or_free = set()
        for sym in table.get_symbols():
            if sym.is_local() or sym.is_parameter() or sym.is_free():
                local_or_free.add(sym.get_name())
        for sym in table.get_symbols():
            name = sym.get_name()
            if not sym.is_referenced():
                continue
            if name in local_or_free:
                continue
            if name in module_defined or name in BUILTIN_NAMES:
                continue
            if sym.is_assigned() or sym.is_imported():
                continue
            issues.append(f"undefined-name:{name}")
    return sorted(set(issues))


def _scope_statements(node: ast.AST) -> tuple[dict[str, int], dict[str, int]]:
    """(primeira linha de Store, primeira linha de Load) por nome, sem entrar em escopos aninhados."""
    first_store: dict[str, int] = {}
    first_load: dict[str, int] = {}

    class Visitor(ast.NodeVisitor):
        def visit_FunctionDef(self, inner):  # não descer em funções aninhadas
            if inner is not node:
                return
            self.generic_visit(inner)

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_Lambda(self, inner):
            return

        def visit_ClassDef(self, inner):
            return

        def visit_Name(self, name_node):
            if isinstance(name_node.ctx, ast.Store):
                first_store.setdefault(name_node.id, name_node.lineno)
            elif isinstance(name_node.ctx, ast.Load):
                first_load.setdefault(name_node.id, name_node.lineno)

    Visitor().visit(node)
    return first_store, first_load


def check_unbound_local(tree: ast.AST) -> list[str]:
    """Lê um local do próprio escopo antes da primeira atribuição -> UnboundLocalError."""
    issues: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        params = {a.arg for a in node.args.args + node.args.kwonlyargs + node.args.posonlyargs}
        if node.args.vararg:
            params.add(node.args.vararg.arg)
        if node.args.kwarg:
            params.add(node.args.kwarg.arg)
        declared_global = {n for child in ast.walk(node) if isinstance(child, ast.Global) for n in child.names}
        first_store, first_load = _scope_statements(node)
        for name, load_line in first_load.items():
            if name in params or name in declared_global:
                continue
            store_line = first_store.get(name)
            if store_line is not None and load_line < store_line:
                issues.append(f"unbound-local:{name}")
    return sorted(set(issues))


def _local_signatures(tree: ast.AST) -> dict[str, tuple[int, int, bool]]:
    """nome -> (mínimo de posicionais, máximo de posicionais, aceita **kwargs)."""
    sigs: dict[str, tuple[int, int, bool]] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            positional = list(node.args.posonlyargs) + list(node.args.args)
            min_pos = len(positional) - len(node.args.defaults)
            has_var = node.args.vararg is not None
            max_pos = 10**6 if has_var else len(positional) + len(node.args.kwonlyargs)
            sigs[node.name] = (min_pos, max_pos, node.args.kwarg is not None)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "__init__":
                    positional = list(item.args.posonlyargs) + list(item.args.args)
                    # descarta `self`
                    if positional:
                        positional = positional[1:]
                        defaults = len(item.args.defaults)
                        min_pos = max(len(positional) - defaults, 0)
                    else:
                        min_pos = 0
                    has_var = item.args.vararg is not None
                    sigs[node.name] = (min_pos, 10**6 if has_var else len(positional), item.args.kwarg is not None)
    return sigs


def check_local_arity(tree: ast.AST) -> list[str]:
    sigs = _local_signatures(tree)
    if not sigs:
        return []
    issues: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = func.id if isinstance(func, ast.Name) else None
        if name is None or name not in sigs:
            continue
        min_pos, max_pos, has_kw = sigs[name]
        npos = sum(1 for a in node.args if not isinstance(a, ast.Starred))
        has_star = any(isinstance(a, ast.Starred) for a in node.args)
        if has_star:
            continue
        if npos > max_pos:
            issues.append(f"arity-extra:{name}")
        elif npos < min_pos:
            supplied = {k.arg for k in node.keywords if k.arg}
            if len(supplied) < (min_pos - npos) and not has_kw:
                issues.append(f"arity-missing:{name}")
    return sorted(set(issues))


def check_literals(tree: ast.AST) -> list[str]:
    issues: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            right = node.right
            if isinstance(right, ast.Constant) and right.value in (0, 0.0) and not isinstance(right.value, bool):
                issues.append("div-by-zero-literal")
        if isinstance(node, ast.AugAssign) and isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            if isinstance(node.value, ast.Constant) and node.value.value in (0, 0.0):
                issues.append("div-by-zero-literal")
    return sorted(set(issues))


def _import_aliases(tree: ast.AST) -> tuple[list[tuple[str, str]], dict[str, str]]:
    """(froms: [(module, attr)], aliases: nome local -> módulo)."""
    froms: list[tuple[str, str]] = []
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                local = alias.asname or alias.name.split(".")[0]
                aliases[local] = alias.name if alias.asname else alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                continue
            module = node.module or ""
            for alias in node.names:
                if alias.name == "*":
                    continue
                froms.append((module, alias.name))
                aliases[alias.asname or alias.name] = f"{module}.{alias.name}"
    return froms, aliases


def check_api(tree: ast.AST, worker: ApiWorker) -> list[str]:
    """Módulo inexistente, atributo inexistente e aridade de callables importados."""
    froms, aliases = _import_aliases(tree)
    ops: list[dict] = []
    top_level_imports = sorted({
        alias.name.split(".")[0]
        for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names
    })
    for module in top_level_imports:
        ops.append({"op": "module", "name": module})
    for module, _attr in froms:
        ops.append({"op": "module", "name": module})
    for module, attr in froms:
        ops.append({"op": "from", "module": module, "attr": attr})
    # atributos em módulos importados (alias.attr) e chamadas
    attr_ops: list[tuple[str, str]] = []
    call_ops: list[tuple[str, str, int, list[str]]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            base = node.value.id
            if base in aliases and aliases[base].count(".") == 0:
                attr_ops.append((aliases[base], node.attr))
        if isinstance(node, ast.Call):
            func = node.func
            npos = sum(1 for a in node.args if not isinstance(a, ast.Starred))
            kws = [k.arg for k in node.keywords if k.arg]
            has_star = any(isinstance(a, ast.Starred) for a in node.args)
            if has_star or any(k.arg is None for k in node.keywords):
                continue
            if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id in aliases:
                mod = aliases[func.value.id]
                if mod.count(".") == 0:
                    call_ops.append((mod, func.attr, npos, kws))
            elif isinstance(func, ast.Name):
                target = aliases.get(func.id)
                if target and target.count(".") == 1:
                    mod, qual = target.split(".")
                    call_ops.append((mod, qual, npos, kws))
                elif target and target.count(".") == 0:
                    call_ops.append((target, "", npos, kws))
                elif func.id in BUILTIN_NAMES and hasattr(builtins, func.id):
                    call_ops.append((None, func.id, npos, kws))
    for module, attr in sorted(set(attr_ops)):
        ops.append({"op": "attr", "module": module, "attr": attr})
    for module, qual, npos, kws in sorted({(m, q, n, tuple(k)) for m, q, n, k in call_ops}, key=lambda x: (str(x[0]), str(x[1]), x[2], x[3])):
        ops.append({"op": "call", "module": module, "qual": qual, "npos": npos, "kw": list(kws)})

    answers = worker.ask(ops)
    issues: list[str] = []
    for answer in answers:
        kind = answer.get("op")
        if kind == "module" and not answer.get("exists"):
            issues.append(f"unknown-module:{answer['name']}")
        elif kind == "from":
            if not answer.get("module_exists"):
                issues.append(f"unknown-module:{answer['module']}")
            elif not answer.get("exists"):
                issues.append(f"unknown-attr:{answer['module']}.{answer['attr']}")
        elif kind == "attr" and answer.get("exists") is False:
            issues.append(f"unknown-attr:{answer['module']}.{answer['attr']}")
        elif kind == "call":
            arity = answer.get("arity")
            if arity in {"extra-positional", "missing-positional", "unexpected-keyword"}:
                issues.append(f"bad-arity:{arity}")
    return sorted(set(issues))


# ---------------------------------------------------------------------------
# driver
# ---------------------------------------------------------------------------
def analyse(job: tuple[int, str, str]) -> dict:
    idx, sample_id, path = job
    try:
        source = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return {"idx": idx, "sample_id": sample_id, "status": "error", "kinds": {"ast_all": [repr(exc)]}}

    kinds: dict[str, list[str]] = {"ast_names": [], "ast_imports": [], "ast_arity": [], "ast_literals": []}
    try:
        tree = ast.parse(source, filename=path)
    except SyntaxError:
        kinds["ast_names"] = ["syntax-error"]
        return {"idx": idx, "sample_id": sample_id, "status": "ok", "kinds": kinds, "syntax": True}

    if not isinstance(tree, ast.Module):
        return {"idx": idx, "sample_id": sample_id, "status": "ok", "kinds": kinds}

    names = check_names(tree, source, path) + check_unbound_local(tree)
    kinds["ast_names"] = sorted(set(names))
    kinds["ast_literals"] = check_literals(tree)
    kinds["ast_arity"] = check_local_arity(tree)

    api = check_api(tree, get_worker())
    # separa as três famílias de diagnóstico do check_api
    kinds["ast_imports"] = [i for i in api if i.startswith(("unknown-module", "unknown-attr"))]
    kinds["ast_arity"] += [i for i in api if i.startswith("bad-arity")]
    kinds["ast_arity"] = sorted(set(kinds["ast_arity"]))

    union = sorted({i for values in kinds.values() for i in values if i != "syntax-error"})
    kinds["ast_all"] = union if union else []
    return {"idx": idx, "sample_id": sample_id, "status": "ok", "kinds": kinds, "syntax": False}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    corpus = [json.loads(line) for line in (OUT / "corpus.jsonl").open(encoding="utf-8") if line.strip()]
    if args.limit:
        corpus = corpus[: args.limit]
    jobs = [(rec["idx"], rec["sample_id"], str((OUT / rec["path"]).resolve())) for rec in corpus]
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    results: list[dict] = []
    if args.workers <= 1:
        for job in jobs:
            results.append(analyse(job))
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for res in pool.map(analyse, jobs, chunksize=25):
                results.append(res)
    elapsed = time.perf_counter() - started
    per_sample = elapsed / max(len(results), 1)

    detectors = ["ast_names", "ast_imports", "ast_arity", "ast_literals", "ast_all"]
    for detector in detectors:
        with (TOOLS_DIR / f"{detector}.jsonl").open("w", encoding="utf-8") as handle:
            with_diag = 0
            for res in results:
                issues = res["kinds"].get(detector, []) if res["status"] == "ok" else []
                syntax = bool(res.get("syntax")) and detector in {"ast_names", "ast_all"}
                if issues:
                    with_diag += 1
                handle.write(json.dumps({
                    "sample_id": res["sample_id"],
                    "idx": res["idx"],
                    "tool": detector,
                    "status": res["status"],
                    "pred_syntax": syntax,
                    "kinds": issues,
                    "codes": issues,
                    "n_diags": len(issues),
                    "elapsed": per_sample,
                }, ensure_ascii=False) + "\n")
        meta = {
            "tool": detector,
            "version": "a2_ast_checks.py (stdlib only)",
            "n_files": len(results),
            "status": "ok",
            "elapsed_total": elapsed,
            "elapsed_per_sample": per_sample,
            "n_samples_with_diag": with_diag,
        }
        (TOOLS_DIR / f"{detector}.meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[{detector}] {with_diag}/{len(results)} amostras com diagnóstico; {per_sample*1000:.2f} ms/amostra")
    return 0


if __name__ == "__main__":
    sys.exit(main())
