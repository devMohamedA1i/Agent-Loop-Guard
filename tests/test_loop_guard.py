import pytest

from agent_loop_guard import CycleDetectedError, LoopGuard, MaxStepsExceeded, RepeatedCallError
from agent_loop_guard.cli import main


def test_max_steps():
    guard = LoopGuard(max_steps=2)
    guard.record("a")
    guard.record("b")
    with pytest.raises(MaxStepsExceeded):
        guard.record("c")


def test_repeated_calls():
    guard = LoopGuard(repeat_limit=2)
    guard.record("search", {"q": "x"})
    guard.record("search", {"q": "x"})
    with pytest.raises(RepeatedCallError):
        guard.record("search", {"q": "x"})


def test_cycle_detection():
    guard = LoopGuard(cycle_window=4, repeat_limit=99)
    for tool in ["a", "b", "a"]:
        guard.record(tool)
    with pytest.raises(CycleDetectedError):
        guard.record("b")


def test_window_expiry():
    clock = {"now": 0.0}
    guard = LoopGuard(repeat_limit=1, window_seconds=5, clock=lambda: clock["now"])
    guard.record("x", {"a": 1})
    clock["now"] += 6
    guard.record("x", {"a": 1})
    assert guard.step_count == 2


def test_cli_blocked(capsys):
    assert main(["--sequence", "a,b,a,b", "--cycle-window", "4"]) == 2
    assert "blocked" in capsys.readouterr().out
