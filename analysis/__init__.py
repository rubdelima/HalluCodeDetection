"""Frozen-corpus analyses (RQ1--RQ3, static tools, feedback, revision).

Every module in this package reads the packaged historical files under
``data/processed`` through :mod:`analysis.inputs`, and writes derived outputs
only under the ``--output`` directory.  No module calls a model, an oracle or
the network.
"""

from __future__ import annotations

__all__ = ["bootstrap", "cohorts", "export", "feedback", "inputs", "revision", "rq1", "rq2", "static"]
