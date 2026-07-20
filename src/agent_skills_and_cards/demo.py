from __future__ import annotations

import argparse
import json
from pathlib import Path

from .memory import LocalMemory
from .runner import BoundedRunner, Task


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", required=True)
    args = parser.parse_args()
    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    attempts = {"transient": 0}

    def summarize(payload):
        return {"words": len(payload["text"].split()), "title": payload["title"]}

    def transient(payload):
        attempts["transient"] += 1
        if attempts["transient"] == 1:
            raise RuntimeError("synthetic transient error")
        return payload["value"].upper()

    runner = BoundedRunner(max_workers=2, failure_log=workdir / "failures.jsonl")
    results = runner.run(
        [
            Task("one", "summarize", {"title": "Orbit", "text": "Objects continually fall."}),
            Task(
                "two",
                "summarize",
                {"title": "Index", "text": "Indexes trade writes for reads."},
                resource="demo-output",
            ),
            Task("three", "transient", {"value": "recovered"}, resource="demo-output"),
        ],
        {"summarize": summarize, "transient": transient},
    )
    with LocalMemory(workdir / "memory.sqlite") as memory:
        memory.add(
            item_id="operator-shift",
            title="Operator shift",
            body="People decide, agents execute, code protects state, and interfaces support review.",
            source="synthetic-demo",
        )
        memory_results = memory.search("agents AND review")
    print(
        json.dumps(
            {"results": runner.as_json(results), "memory": memory_results},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
