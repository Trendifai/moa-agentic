from agentstate import State


class MoaState(State):
    """MOA-specific state with hypothesis support."""

    @property
    def hypotheses(self) -> list[dict]:
        return self.meta.get("hypotheses", [])

    @property
    def contradictions(self) -> list[str]:
        return self.meta.get("contradictions", [])

    @property
    def selected_hypothesis(self) -> dict | None:
        hyps = self.hypotheses
        if not hyps:
            return None
        return hyps[0]

    def with_hypotheses(self, hyps: list[dict]) -> "MoaState":
        meta = dict(self.meta)
        meta["hypotheses"] = hyps
        return MoaState(
            facts=list(self.facts),
            decisions=list(self.decisions),
            pending=list(self.pending),
            is_complete=self.is_complete,
            meta=meta,
        )

    def with_contradictions(self, issues: list[str]) -> "MoaState":
        meta = dict(self.meta)
        meta["contradictions"] = issues
        return MoaState(
            facts=list(self.facts),
            decisions=list(self.decisions),
            pending=list(self.pending),
            is_complete=self.is_complete,
            meta=meta,
        )
