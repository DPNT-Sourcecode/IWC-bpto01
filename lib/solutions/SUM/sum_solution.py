"""Round 1 sum challenge: add two numeric addends."""

import math


def _as_int_addend(name, value):
    """Return ``value`` as ``int`` if it is an allowed addend, else raise ``TypeError``."""
    if isinstance(value, bool):
        raise TypeError(f"{name} must be numeric; bool is not allowed")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise TypeError(f"{name} must be a finite numeric value")
        if not value.is_integer():
            raise TypeError(f"{name} must be a whole number")
        return int(value)
    raise TypeError(f"{name} must be int or float, got {type(value).__name__}")


class SumSolution:
    """Adds two numeric values supplied by the challenge server."""

    def compute(self, x, y):
        """Return ``x + y`` as ``int`` after validating both operands are numeric."""
        a = _as_int_addend("x", x)
        b = _as_int_addend("y", y)
        return a + b

