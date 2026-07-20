from __future__ import annotations

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


@dataclass(frozen=True)
class Task:
    id: str
    kind: str
    payload: dict[str, Any]
    resource: str | None = None
    max_attempts: int = 2

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("task id is required")
        if not self.kind.strip():
            raise ValueError("task kind is required")
        if self.resource is not None and not self.resource.strip():
            raise ValueError("resource must be non-empty when provided")
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be positive")


@dataclass(frozen=True)
class Result:
    task_id: str
    status: str
    attempts: int
    output: Any = None
    error: str | None = None


class BoundedRunner:
    def __init__(
        self,
        *,
        max_workers: int,
        failure_log: str | Path,
        retry_delay_seconds: float = 0.01,
    ):
        if max_workers < 1:
            raise ValueError("max_workers must be positive")
        self.max_workers = max_workers
        self.failure_log = Path(failure_log)
        self.retry_delay_seconds = retry_delay_seconds
        self._locks: dict[str, threading.Lock] = {}
        self._locks_guard = threading.Lock()
        self._log_guard = threading.Lock()

    def _lock(self, name: str | None):
        if name is None:
            return _NoopLock()
        with self._locks_guard:
            return self._locks.setdefault(name, threading.Lock())

    def _record_failure(self, task: Task, attempt: int, error: Exception, terminal: bool) -> None:
        event = {
            "task_id": task.id,
            "kind": task.kind,
            "resource": task.resource,
            "attempt": attempt,
            "terminal": terminal,
            "error_type": type(error).__name__,
            "error": str(error),
            "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        self.failure_log.parent.mkdir(parents=True, exist_ok=True)
        with self._log_guard, self.failure_log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, sort_keys=True) + "\n")

    def _run_one(self, task: Task, handlers: dict[str, Callable[[dict], Any]]) -> Result:
        if task.kind not in handlers:
            return Result(task.id, "failed", 0, error=f"unknown task kind: {task.kind}")
        attempts = 0
        while attempts < task.max_attempts:
            attempts += 1
            try:
                with self._lock(task.resource):
                    output = handlers[task.kind](task.payload)
                return Result(task.id, "completed", attempts, output=output)
            except Exception as error:
                terminal = attempts >= task.max_attempts
                self._record_failure(task, attempts, error, terminal)
                if terminal:
                    return Result(task.id, "failed", attempts, error=str(error))
                time.sleep(self.retry_delay_seconds * (2 ** (attempts - 1)))
        raise AssertionError("attempt loop must return")

    def run(self, tasks: list[Task], handlers: dict[str, Callable[[dict], Any]]) -> list[Result]:
        ids = [task.id for task in tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("task ids must be unique")
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            futures = {pool.submit(self._run_one, task, handlers): task.id for task in tasks}
            completed = [future.result() for future in as_completed(futures)]
            by_id = {result.task_id: result for result in completed}
        return [by_id[task.id] for task in tasks]

    @staticmethod
    def as_json(results: list[Result]) -> list[dict]:
        return [asdict(result) for result in results]


class _NoopLock:
    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False
