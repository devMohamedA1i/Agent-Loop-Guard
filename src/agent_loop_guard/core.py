"""Repeated-call, cycle, and max-step guard for agent loops."""

from __future__ import annotations

import hashlib
import json
import time
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StepRecord:
    step: int
    tool: str
    signature: str
    timestamp: float


class LoopGuardError(RuntimeError):
    pass


class MaxStepsExceeded(LoopGuardError):
    pass


class RepeatedCallError(LoopGuardError):
    pass


class CycleDetectedError(LoopGuardError):
    pass


def signature_for(tool, arguments=None):
    payload = json.dumps(arguments or {}, sort_keys=True, default=str)
    return hashlib.sha256(f"{tool}:{payload}".encode()).hexdigest()[:16]


class LoopGuard:
    def __init__(
        self, max_steps=50, repeat_limit=3, cycle_window=6, window_seconds=60.0, clock=time.time
    ):
        if max_steps < 1 or repeat_limit < 1 or cycle_window < 2:
            raise ValueError("invalid guard configuration")
        self.max_steps = int(max_steps)
        self.repeat_limit = int(repeat_limit)
        self.cycle_window = int(cycle_window)
        self.window_seconds = float(window_seconds)
        self.clock = clock
        self.steps: list[StepRecord] = []
        self._recent = deque()

    def record(self, tool, arguments=None):
        now = self.clock()
        while self._recent and now - self._recent[0].timestamp > self.window_seconds:
            self._recent.popleft()
        step_number = len(self.steps) + 1
        if step_number > self.max_steps:
            raise MaxStepsExceeded(f"max steps exceeded: {self.max_steps}")
        sig = signature_for(tool, arguments)
        record = StepRecord(step_number, str(tool), sig, now)
        self.steps.append(record)
        self._recent.append(record)
        same = sum(1 for item in self._recent if item.signature == sig)
        if same > self.repeat_limit:
            raise RepeatedCallError(f"tool repeated {same} times in window: {tool}")
        names = [item.tool for item in self._recent]
        if len(names) >= self.cycle_window:
            tail = names[-self.cycle_window :]
            half = self.cycle_window // 2
            if self.cycle_window % 2 == 0 and tail[:half] == tail[half:]:
                raise CycleDetectedError(f"cycle detected: {' -> '.join(tail)}")
        return record

    def check(self, tool, arguments=None):
        return self.record(tool, arguments)

    @property
    def step_count(self):
        return len(self.steps)

    def reset(self):
        self.steps.clear()
        self._recent.clear()

    def summary(self):
        counts = {}
        for step in self.steps:
            counts[step.tool] = counts.get(step.tool, 0) + 1
        return {"steps": len(self.steps), "tools": counts, "max_steps": self.max_steps}
