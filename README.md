# agent-loop-guard

Repeated-tool-call, cycle, and max-step circuit breaker middleware for agent loops.
Written in Python for agentic AI systems and MCP servers, it runs locally and its test suite is fully testable offline.

## Problem

Agents can spin forever repeating one tool or oscillating between two. This guard records signed calls, detects repeats and cycles inside a time window, and trips before runaway loops burn budget.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Simulate a cycle:

```bash
agent-loop-guard --sequence search,read,search,read --cycle-window 4
```

3. Guard a loop:

```python
from agent_loop_guard import LoopGuard

guard = LoopGuard(max_steps=50, repeat_limit=3)
guard.record("search", {"query": "docs"})
```

## Architecture

Each step hashes tool name plus canonical arguments. The guard keeps a sliding window, raises on repeats beyond the limit, detects an exact repeated tail cycle, and enforces a hard step ceiling.

## Usage

CLI flags: `--sequence`, `--max-steps`, `--repeat-limit`, `--cycle-window`, and `--json`. Blocked runs exit `2`.

## License

Apache-2.0. See [LICENSE](LICENSE).
