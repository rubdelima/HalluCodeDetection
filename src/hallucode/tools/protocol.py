"""Tool names, rule groups and the shared result vocabulary."""

from __future__ import annotations

from pathlib import Path

from hallucode.domain.diagnostics import STATUS_INFRA_ERROR, STATUS_NOT_RUN, STATUS_TOOL_OK

TOOLS = ("compile", "pyright", "ruff", "pylint", "semgrep", "crosshair")
STUDY_TOOLS = ("compile", "pyright")

PYRIGHT_RUNTIME_RULES = frozenset(
    {
        "reportArgumentType", "reportAssignmentType", "reportAttributeAccessIssue",
        "reportCallIssue", "reportGeneralTypeIssues", "reportIndexIssue",
        "reportInvalidTypeArguments", "reportOperatorIssue", "reportOptionalCall",
        "reportOptionalContextManager", "reportOptionalEnter", "reportOptionalIterable",
        "reportOptionalMemberAccess", "reportOptionalOperand", "reportOptionalSubscript",
        "reportPossiblyUnboundVariable", "reportReturnType", "reportUndefinedVariable",
        "reportUnboundVariable",
    }
)
PYRIGHT_SYNTAX_MARKERS = ("expected", "unexpected indentation", "invalid syntax", "unterminated")
RUFF_RUNTIME_CODES = frozenset({"F405", "F406", "F821", "F822", "F823"})
PYLINT_RUNTIME_CODES = frozenset(
    {
        "E0601", "E0602", "E0606", "E1101", "E1111", "E1120", "E1121", "E1123",
        "E1124", "E1125", "E1126", "E1127", "E1128", "E1129", "E1130", "E1131",
        "E1132", "E1133", "E1134", "E1135", "E1136", "E1137", "E1138", "E1139",
        "E1140", "E1200", "E1205", "E1206", "E1300", "E1301", "E1302", "E1303",
        "E1304", "E1305", "E1306", "E1307", "E1310", "E1507",
    }
)
PYLINT_ACCEPTED_CODES = PYLINT_RUNTIME_CODES | {"E0001", "F0010"}
EXIT_OK = frozenset({0, 1})

__all__ = [
    "EXIT_OK",
    "PYLINT_ACCEPTED_CODES",
    "PYLINT_RUNTIME_CODES",
    "PYRIGHT_RUNTIME_RULES",
    "PYRIGHT_SYNTAX_MARKERS",
    "RUFF_RUNTIME_CODES",
    "STATUS_INFRA_ERROR",
    "STATUS_NOT_RUN",
    "STATUS_TOOL_OK",
    "STUDY_TOOLS",
    "TOOLS",
    "Path",
]
