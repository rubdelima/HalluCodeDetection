"""Extract active LaTeX prose from the SQJ manuscript with source locations.

Adapted from the ScenarioHallucinations helper of the same name so that both
projects audit the same kind of text: active inputs only, with comments,
headings, tables, captions, display equations, footnotes and bibliography
excluded and inline math converted to text.

Usage:
    python extract_manuscript.py sqj/main.tex --output <dir> [--chunk-words 160]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from pylatexenc.latex2text import LatexNodes2Text


def extract(main: Path):
    converter = LatexNodes2Text(math_mode="text")
    main = Path(main).resolve()
    source_root = main.parent
    aux = source_root / "main.aux"
    labels = (
        dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^}]+)\}", aux.read_text(encoding="utf-8", errors="replace")))
        if aux.exists()
        else {}
    )
    blocks, pending = [], []
    section = "Abstract"
    enabled = False
    skipped = None
    sources = {}

    def balanced_argument(raw: str, start: int):
        """Return (argument, end_index) for a braced argument starting at start."""
        depth, end = 0, start
        while end < len(raw):
            depth += (raw[end] == "{") - (raw[end] == "}")
            end += 1
            if depth == 0:
                break
        return raw[start + 1 : end - 1], end

    def flush():
        if not pending:
            return
        raw = "\n".join(x[2] for x in pending)
        raw = re.sub(
            r"\\(?:cite\w*|label|bibliography|bibliographystyle)\*?(?:\[[^]]*\])?\{[^}]*\}",
            "",
            raw,
        )
        raw = re.sub(r"\\(ref|eqref)\{([^}]+)\}", lambda m: "(" + labels.get(m[2], "ref") + ")", raw)
        # Footnotes are provenance/URLs rather than manuscript prose.
        while "\\footnote{" in raw:
            start = raw.index("\\footnote{")
            depth, end = 1, start + len("\\footnote{")
            while end < len(raw) and depth:
                depth += (raw[end] == "{") - (raw[end] == "}")
                end += 1
            raw = raw[:start] + raw[end:]
        raw = re.sub(r"\\(?:begin|end)\{(?:abstract|samepage|itemize|enumerate)\}", "", raw)
        raw = re.sub(r"\\item\s*", "", raw)
        previous = None
        while previous != raw:
            previous = raw
            raw = re.sub(r"\\(?:texttt|textbf|textit|emph|textnormal)\{([^{}]*)\}", r"\1", raw)
        text = re.sub(r"\s+", " ", converter.latex_to_text(raw)).strip()
        text = re.sub(r"\s+([.,;:!?])", r"\1", text)
        if re.search("[A-Za-z]{3}", text):
            blocks.append(
                {
                    "id": f"p{len(blocks) + 1:03}",
                    "source": pending[0][0],
                    "line": pending[0][1],
                    "section": section,
                    "text": text,
                }
            )
        pending.clear()

    def read(path: Path, stack=()):
        nonlocal section, enabled, skipped
        path = path.resolve()
        if path in stack:
            raise ValueError(f"Cyclic LaTeX input: {path}")
        path.relative_to(source_root)
        sources[str(path.relative_to(source_root))] = hashlib.sha256(path.read_bytes()).hexdigest()
        file_text = path.read_text(encoding="utf-8", errors="replace")
        # This template uses \abstract{...} rather than an abstract environment.
        match = re.search(r"\\abstract\{", file_text)
        if match:
            argument, end = balanced_argument(file_text, match.end() - 1)
            file_text = (
                file_text[: match.start()]
                + "\n\\begin{abstract}\n"
                + argument
                + "\n\\end{abstract}\n"
                + file_text[end:]
            )
        for number, line in enumerate(file_text.splitlines(), 1):
            line = re.split(r"(?<!\\)%", line)[0]
            if skipped:
                if "\\end{" + skipped + "}" in line:
                    skipped = None
                continue
            if "\\begin{document}" in line:
                enabled = True
                continue
            if not enabled:
                continue
            if re.match(
                r"\s*\\(?:title|author|affil|affiliation|keywords|maketitle|pubmid|email|orcid|"
                r"documentclass|usepackage|newcommand|renewcommand|DeclareMathOperator|graphicspath|"
                r"setlength|sloppy|linenumbers|bibliographystyle)",
                line,
            ):
                continue
            if "\\begin{abstract}" in line:
                section = "Abstract"
                enabled = True
                continue
            if "\\end{abstract}" in line:
                flush()
                continue
            m = re.search(
                r"\\begin\{(table\*?|figure\*?|equation\*?|align\*?|IEEEkeywords|tabular)\}", line
            )
            if m:
                flush()
                skipped = m[1]
                continue
            m = re.search(r"\\input\{([^}]+)\}", line)
            if m:
                flush()
                target = source_root / (m[1] + ("" if m[1].endswith(".tex") else ".tex"))
                read(target, (*stack, path))
                continue
            m = re.search(r"\\(?:sub)*section\*?\{([^}]+)\}", line)
            if m:
                flush()
                section = m[1]
                continue
            if re.match(
                r"\s*\\(?:appendices|bibliographystyle|bibliography|end\{document\}|label|centering|maketitle)",
                line,
            ):
                flush()
                continue
            if not line.strip():
                flush()
            else:
                pending.append((str(path.relative_to(source_root)), number, line))
        flush()

    read(Path(main))
    offset = 0
    for block in blocks:
        block["char_start"] = offset
        offset += len(block["text"])
        block["char_end"] = offset
        offset += 2
    text = "\n\n".join(b["text"] for b in blocks) + "\n"
    return {
        "text": text,
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
        "sources": sources,
        "blocks": blocks,
        "normalization_version": 2,
        "normalization": (
            "Active inputs only; comments, headings, tables, captions, display equations, "
            "footnotes and bibliography excluded; inline math converted to text; citation keys omitted."
        ),
    }


def chunk_blocks(blocks, max_words=160):
    """Split paragraph blocks into detector-sized chunks without cutting sentences."""
    chunks = []
    for block in blocks:
        sentences = re.split(r"(?<=[.!?])\s+", block["text"])
        current, words = [], 0
        for sentence in sentences:
            n = len(sentence.split())
            if current and words + n > max_words:
                chunks.append({"id": f"c{len(chunks) + 1:03}", **{k: block[k] for k in ("source", "line", "section")}, "text": " ".join(current)})
                current, words = [], 0
            current.append(sentence)
            words += n
        if current:
            chunks.append({"id": f"c{len(chunks) + 1:03}", **{k: block[k] for k in ("source", "line", "section")}, "text": " ".join(current)})
    return chunks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("main", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chunk-words", type=int, default=160)
    args = parser.parse_args()

    result = extract(args.main)
    chunks = chunk_blocks(result["blocks"], args.chunk_words)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "manuscript.txt").write_text(result["text"], encoding="utf-8")
    (args.output / "source-map.json").write_text(
        json.dumps({k: v for k, v in result.items() if k != "text"}, indent=2), encoding="utf-8"
    )
    (args.output / "chunks.json").write_text(json.dumps(chunks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(result['blocks'])} paragraphs; {len(chunks)} chunks; {len(result['text'].split())} words; sha256={result['sha256'][:16]}")
    for section in dict.fromkeys(c["section"] for c in chunks):
        count = sum(1 for c in chunks if c["section"] == section)
        print(f"  {count:3d}  {section}")


if __name__ == "__main__":
    main()
