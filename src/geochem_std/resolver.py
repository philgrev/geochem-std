"""User-prompt callbacks for resolving ambiguous columns at runtime."""

from __future__ import annotations

import sys
from typing import Protocol


class Resolver(Protocol):
    """Callable invoked when two or more raw columns compete for the same target.

    Implementations should return one of ``candidates`` or ``None`` to abort
    the resolution (which the pipeline treats as a fatal error).
    """

    def __call__(
        self, target: str, candidates: list[str], context: str
    ) -> str | None: ...


def interactive_resolver(
    target: str, candidates: list[str], context: str
) -> str | None:
    """Prompt on stdin for a choice. Returns ``None`` on empty input or EOF."""
    print(f"\nAmbiguous {context} for {target!r}:", file=sys.stderr)
    for i, name in enumerate(candidates, 1):
        print(f"  [{i}] {name}", file=sys.stderr)
    while True:
        try:
            choice = input(f"Pick 1-{len(candidates)} (empty to skip): ").strip()
        except EOFError:
            return None
        if not choice:
            return None
        try:
            idx = int(choice) - 1
        except ValueError:
            print("Please enter a number.", file=sys.stderr)
            continue
        if 0 <= idx < len(candidates):
            return candidates[idx]
        print("Out of range.", file=sys.stderr)


def fail_resolver(target: str, candidates: list[str], context: str) -> None:
    """Resolver that always declines — preserves the legacy fail-loud behaviour."""
    return None
