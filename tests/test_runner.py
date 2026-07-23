import json
import threading
import time

import pytest

from agent_skills_and_cards import BoundedRunner, Task


def test_runner_bounds_parallelism_and_serializes_named_resource(tmp_path):
    guard = threading.Lock()
    active = 0
    max_active = 0
    locked_active = 0
    locked_max = 0

    def handler(payload):
        nonlocal active, max_active, locked_active, locked_max
        with guard:
            active += 1
            max_active = max(max_active, active)
            if payload["locked"]:
                locked_active += 1
                locked_max = max(locked_max, locked_active)
        time.sleep(0.02)
        with guard:
            active -= 1
            if payload["locked"]:
                locked_active -= 1
        return payload["value"]

    runner = BoundedRunner(max_workers=2, failure_log=tmp_path / "failures.jsonl")
    results = runner.run(
        [
            Task("a", "work", {"value": "a", "locked": True}, resource="shared"),
            Task("b", "work", {"value": "b", "locked": True}, resource="shared"),
            Task("c", "work", {"value": "c", "locked": False}),
        ],
        {"work": handler},
    )
    assert max_active <= 2
    assert locked_max == 1
    assert [result.status for result in results] == ["completed"] * 3


def test_retry_and_terminal_failure_are_recorded(tmp_path):
    calls = {"flaky": 0}

    def flaky(_payload):
        calls["flaky"] += 1
        if calls["flaky"] == 1:
            raise RuntimeError("try again")
        return "ok"

    def broken(_payload):
        raise ValueError("still broken")

    log = tmp_path / "failures.jsonl"
    runner = BoundedRunner(max_workers=2, failure_log=log, retry_delay_seconds=0)
    results = runner.run(
        [Task("flaky", "flaky", {}, max_attempts=2), Task("broken", "broken", {}, max_attempts=2)],
        {"flaky": flaky, "broken": broken},
    )
    assert results[0].status == "completed" and results[0].attempts == 2
    assert results[1].status == "failed" and results[1].attempts == 2
    events = [json.loads(line) for line in log.read_text().splitlines()]
    assert len(events) == 3
    events_by_task_and_attempt = {(event["task_id"], event["attempt"]): event for event in events}
    assert events_by_task_and_attempt[("flaky", 1)]["terminal"] is False
    assert events_by_task_and_attempt[("broken", 1)]["terminal"] is False
    assert events_by_task_and_attempt[("broken", 2)]["terminal"] is True


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"id": "", "kind": "work", "payload": {}}, "task id"),
        ({"id": "one", "kind": "", "payload": {}}, "task kind"),
        ({"id": "one", "kind": "work", "payload": {}, "resource": ""}, "resource"),
        ({"id": "one", "kind": "work", "payload": {}, "max_attempts": 0}, "max_attempts"),
    ],
)
def test_task_rejects_invalid_execution_contracts(kwargs, message):
    with pytest.raises(ValueError, match=message):
        Task(**kwargs)
