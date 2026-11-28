"""HalluCodeDetection reference implementation.

Heavy optional dependencies (torch, transformers, optuna) are imported lazily
inside the modules that need them so that ``import hallucode`` and ``--help``
stay cheap.
"""

__version__ = "0.1.0"
