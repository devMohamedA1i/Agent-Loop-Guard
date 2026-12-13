"""Circuit breaker for agent tool loops."""

from .core import (
    CycleDetectedError,
    LoopGuard,
    LoopGuardError,
    MaxStepsExceeded,
    RepeatedCallError,
    signature_for,
)

__version__ = "0.1.0"
__all__ = [
    "CycleDetectedError",
    "LoopGuard",
    "LoopGuardError",
    "MaxStepsExceeded",
    "RepeatedCallError",
    "signature_for",
]
