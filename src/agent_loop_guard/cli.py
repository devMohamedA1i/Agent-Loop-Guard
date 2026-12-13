"""CLI for agent-loop-guard."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import LoopGuard, LoopGuardError


def build_parser():
    p = argparse.ArgumentParser(
        prog="agent-loop-guard", description="Simulate an agent loop guard against repeated calls."
    )
    p.add_argument(
        "--sequence",
        default="search,read,search,read,search,read",
        help="comma-separated tool sequence",
    )
    p.add_argument("--max-steps", type=int, default=50)
    p.add_argument("--repeat-limit", type=int, default=3)
    p.add_argument("--cycle-window", type=int, default=6)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    guard = LoopGuard(args.max_steps, args.repeat_limit, args.cycle_window)
    try:
        for tool in [x.strip() for x in args.sequence.split(",") if x.strip()]:
            guard.record(tool, {})
    except LoopGuardError as exc:
        if args.json:
            print(json.dumps({"blocked": True, "error": str(exc), "summary": guard.summary()}))
        else:
            print(f"blocked: {exc}")
        return 2
    print(json.dumps(guard.summary()) if args.json else f"completed {guard.step_count} steps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
