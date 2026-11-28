"""Adapter retention confined to the directory tree created by the current run."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

FORBIDDEN_ROOT_PARTS = frozenset({".cache", "huggingface", "hub"})


class RetentionError(RuntimeError):
    """A retention operation tried to leave the scope created by this run."""


@dataclass(frozen=True)
class Retained:
    label: str
    score: float
    paths: tuple[Path, ...]


class RetentionScope:
    """Only paths resolved inside ``root`` may ever be removed."""

    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise RetentionError(f"retention root is not a directory: {self.root}")
        if self.root == Path(self.root.anchor) or self.root == Path.home().resolve():
            raise RetentionError(f"refusing to use {self.root} as a retention scope")
        if FORBIDDEN_ROOT_PARTS & set(self.root.parts):
            raise RetentionError(f"retention scope {self.root} points into a model cache")

    def resolve(self, path: Path | str) -> Path:
        candidate = Path(path)
        if ".." in candidate.parts:
            raise RetentionError(f"retention path contains '..': {candidate}")
        if candidate.is_symlink():
            raise RetentionError(f"retention path is a symlink: {candidate}")
        resolved = candidate.resolve()
        if resolved != self.root and self.root not in resolved.parents:
            raise RetentionError(f"retention path escapes {self.root}: {candidate}")
        current = self.root
        for part in resolved.relative_to(self.root).parts:
            current = current / part
            if current.is_symlink():
                raise RetentionError(f"retention path crosses a symlink: {current}")
        return resolved

    def remove(self, path: Path | str) -> None:
        target = self.resolve(path)
        if target == self.root:
            raise RetentionError("refusing to remove the retention root")
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()


def retain(
    scope: RetentionScope,
    candidates: list[Retained],
    keep: int,
    *,
    protected: tuple[Path | str, ...] = (),
) -> tuple[str, ...]:
    """Keep the best ``keep`` candidate directories; remove the rest inside ``scope``.

    ``protected`` paths (for example the selected adapter before its reload proof)
    are never removed, even when the budget is exhausted.
    """
    if keep < 0:
        raise ValueError("keep must be >= 0")
    protected_paths = {Path(path).resolve() for path in protected}
    ordered = sorted(candidates, key=lambda item: item.score, reverse=True)
    keep_labels = {candidate.label for candidate in ordered[:keep]}
    kept: list[str] = []
    for candidate in ordered:
        paths = {scope.resolve(path) for path in candidate.paths}
        must_keep = candidate.label in keep_labels or bool(paths & protected_paths)
        if must_keep:
            kept.append(candidate.label)
            continue
        for path in paths:
            scope.remove(path)
    return tuple(kept)
