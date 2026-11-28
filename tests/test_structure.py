"""Physical line budget and cheap-import guarantees."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE_DIRS = [ROOT / "src", ROOT / "tests", ROOT / "analysis"]
LIMIT = 200
ALLOWED = {"conftest.py"}


def code_files():
    for folder in CODE_DIRS:
        for path in sorted(folder.rglob("*.py")):
            if path.name in ALLOWED:
                continue
            yield path


def test_no_code_file_exceeds_the_line_budget():
    oversized = {str(path.relative_to(ROOT)): len(path.read_text().splitlines())
                 for path in code_files() if len(path.read_text().splitlines()) > LIMIT}
    assert oversized == {}


def test_help_import_does_not_load_heavy_libraries():
    code = (
        "import sys, hallucode, hallucode.cli\n"
        "heavy = {'torch','transformers','trl','peft','optuna','evalplus','bitsandbytes','datasets'}\n"
        "print(sorted(heavy & set(sys.modules)))\n"
    )
    env_path = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True, text=True, check=True,
        env={"PYTHONPATH": env_path, "PATH": "/usr/bin:/bin:/usr/local/bin"},
    )
    assert result.stdout.strip() == "[]", result.stdout


def test_cli_help_runs_without_optional_dependencies():
    from hallucode.cli import build_parser

    parser = build_parser()
    assert parser.prog == "hallucode"
