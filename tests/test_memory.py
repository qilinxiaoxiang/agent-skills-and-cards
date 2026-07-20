import pytest

from agent_skills_and_cards import LocalMemory
from agent_skills_and_cards.vector_policy import RemoteVectorPolicy


def test_local_memory_returns_source_metadata(tmp_path):
    with LocalMemory(tmp_path / "memory.sqlite") as memory:
        memory.add(
            item_id="one",
            title="Review boundary",
            body="Agents prepare work and people retain final judgment.",
            source="synthetic-note",
        )
        results = memory.search("agents AND judgment")
    assert results[0]["id"] == "one"
    assert results[0]["source"] == "synthetic-note"


def test_local_memory_requires_positive_limit(tmp_path):
    with LocalMemory(tmp_path / "memory.sqlite") as memory:
        with pytest.raises(ValueError, match="limit"):
            memory.search("agent", limit=0)


def test_remote_vectors_require_explicit_egress_consent():
    RemoteVectorPolicy().validate()
    with pytest.raises(ValueError, match="data-egress consent"):
        RemoteVectorPolicy(enabled=True, endpoint="https://vectors.example").validate()
    RemoteVectorPolicy(
        enabled=True,
        endpoint="https://vectors.example",
        data_egress_consent=True,
    ).validate()
