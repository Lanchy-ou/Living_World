"""Run, verify and export the LR-03 offline case: LR-02's world with the LR-03 fixes.

Ella uses the LR-03 prompt and template versions (`LR03_WORDING`). Mia and Ryan follow
LR-02's craft itineraries, and while an itinerary waits and they are hungry they take
the turn from M14's rule-based-v0 policy, which forages and eats (F6 option A, owner,
2026-12-10). The case is offline only: it runs on `PilotFake` and has no paid release.

    uv run --directory backend python -m living_island.sim.v2.harness.resident_fixes \\
        run --out ../runs/lr03-fake
"""

from typing import cast

from living_island.agents.types import OwnProfile, PolicyConfig
from living_island.agents.v2.calls.contracts import LR03_WORDING
from living_island.agents.v2.calls.journal import Journal
from living_island.persistence.v2.audit import AuditReader
from living_island.sim.v2.cli import ROOT
from living_island.sim.v2.compat.policy_host import PolicyCheckpoint, PolicyHost, _Proposal
from living_island.sim.v2.harness import live_resident as m14
from living_island.sim.v2.harness.starter_resident import (
    DAY,
    LOW,
    ScriptedCompanion,
    StarterCase,
)
from living_island.sim.v2.scenarios.craft.script import CraftScript
from living_island.sim.v2.turns import TurnRequest
from living_island.world.v2 import protocol as wap

RUN_ID = "lr03-starter-ella"


class ForagingCompanion(ScriptedCompanion):
    """A craft itinerary that hands hungry waiting turns to the rule policy.

    The itinerary position stays this host's decision ordinal. A need turn runs the
    inherited policy host, whose commit would advance the ordinal, so the position is
    put back afterwards. The policy's own state (its view, queue and issued intents)
    lives in the same checkpoint and is updated from every packet.
    """

    _need: bool

    def ingest(self, packet: wap.BoundaryDelivery) -> None:
        PolicyHost.ingest(self, packet)

    def interruption(self, packet: wap.BoundaryDelivery) -> None:
        # Only an action the policy issued has interrupt rules (PolicyHost).
        return cast(None, PolicyHost.interruption(self, packet))

    def propose(self, request: TurnRequest, run_id: str, *, fallback: bool = False) -> _Proposal:
        actor = request.delivery.actor_id
        position = self._state.ordinal
        script = CraftScript({"positions": {actor: position}})
        script.choose(request)
        bands = {need.need_id: need.band for need in request.delivery.perception.needs}
        self._need = script.positions[actor] == position and bands["satiety"] in LOW
        if self._need:
            self._next = position
            return PolicyHost.propose(self, request, run_id, fallback=fallback)
        return super().propose(request, run_id, fallback=fallback)

    def commit(self, proposal: _Proposal) -> None:
        if not self._need:
            super().commit(proposal)
            return
        PolicyHost.commit(self, proposal)
        self._state = self._state.model_copy(update={"ordinal": self._next})


class ResidentFixCase(StarterCase):
    run_id = RUN_ID
    horizon = 5 * DAY
    live_directory = ROOT / "runs" / RUN_ID
    task = "LR-03"
    wording = LR03_WORDING

    def companion_host(
        self,
        config: PolicyConfig,
        profile: OwnProfile,
        sleep_ticks: int,
        state: PolicyCheckpoint | None,
    ) -> PolicyHost:
        return ForagingCompanion(config, profile, sleep_ticks, restored=state)

    def authority(self, authorization: bytes, ledger: bytes, preflight: bytes) -> m14.Authority:
        raise ValueError("LR-03 runs offline only; it has no paid release")

    def budget(self, authority: m14.Authority, audit: AuditReader, journal: Journal) -> m14.Budget:
        raise ValueError("LR-03 runs offline only; it has no paid release")


def main() -> int:
    return m14.main(ResidentFixCase.load, __doc__)


if __name__ == "__main__":
    raise SystemExit(main())
