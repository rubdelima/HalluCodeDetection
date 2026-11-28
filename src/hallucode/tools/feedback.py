"""compile -> Pyright chain producing the single textual block offered to a model."""

from __future__ import annotations

from hallucode.config.experiments import ToolsConfig
from hallucode.domain.candidates import CandidateSource
from hallucode.domain.diagnostics import (
    STATUS_NOT_RUN,
    STATUS_TOOL_OK,
    StaticFeedback,
    ToolResult,
)
from hallucode.tools.compile import compile_source
from hallucode.tools.pyright import not_run, run_pyright


def render_feedback(results: tuple[ToolResult, ...]) -> str:
    blocks: list[str] = []
    for result in results:
        if result.status == STATUS_NOT_RUN:
            blocks.append(f"[{result.tool}] not_run: {result.raw or 'not executed'}")
            continue
        if result.status != STATUS_TOOL_OK:
            blocks.append(f"[{result.tool}] unavailable: {(result.raw or 'infrastructure error')[:400]}")
            continue
        if not result.findings:
            blocks.append(f"[{result.tool}] clean")
            continue
        lines = [f"[{result.tool}] {len(result.findings)} finding(s)"]
        for finding in result.findings[:20]:
            location = f"line {finding.line + 1}" if isinstance(finding.line, int) else "line ?"
            lines.append(f"  {location}: {finding.message}")
        blocks.append("\n".join(lines))
    return "\n".join(blocks)


def build_feedback(
    source: CandidateSource,
    config: ToolsConfig,
    *,
    pyright_executable: str | None = None,
) -> StaticFeedback:
    """Exactly the source the oracle sees; Pyright only runs when compilation passes."""
    results: list[ToolResult] = []
    compiled = True
    if "compile" in config.enabled:
        compile_result = compile_source(source)
        results.append(compile_result)
        compiled = not compile_result.findings
    else:
        compiled = False
    if "pyright" in config.enabled:
        if config.pyright_after_compile and not compiled:
            results.append(not_run())
        else:
            results.append(
                run_pyright(
                    source,
                    python_version=config.pyright_python_version,
                    timeout_seconds=config.timeout_seconds,
                    executable=pyright_executable,
                )
            )
    return StaticFeedback(text=render_feedback(tuple(results)), compiled=compiled, results=tuple(results))
