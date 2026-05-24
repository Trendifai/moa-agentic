import json
import pytest
from agentstate import State
from moa.schemas import MoaState


class TestMoaState:
    def test_empty(self):
        s = MoaState()
        assert s.hypotheses == []
        assert s.contradictions == []
        assert s.selected_hypothesis is None

    def test_with_hypotheses(self):
        s = MoaState().with_hypotheses([
            {"name": "A", "confidence": 0.8},
        ])
        assert len(s.hypotheses) == 1
        assert s.selected_hypothesis["name"] == "A"

    def test_with_contradictions(self):
        s = MoaState().with_contradictions(["Data mismatch in margin"])
        assert len(s.contradictions) == 1

    def test_is_state_compatible(self):
        s = MoaState(facts=["fact1"], decisions=["dec1"])
        d = s.to_dict()
        assert d["facts"] == ["fact1"]
        assert d["decisions"] == ["dec1"]

    def test_roundtrip(self):
        s1 = MoaState(facts=["a"], meta={"key": "val"})
        s2 = MoaState.from_dict(s1.to_dict())
        assert s2.facts == ["a"]
        assert s2.meta["key"] == "val"
