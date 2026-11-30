"""Collect the workload's single world and its resident-local decisions."""

from living_island.agents.v2.calls.journal import Journal
from living_island.sim.v2.harness.display import Display as PublicDisplay
from living_island.sim.v2.harness.loop import DecisionRecord


class Display:
    def __init__(self, island):
        self.island = island
        self.display = PublicDisplay(island.config, island.fakes)
        self.display.frame(island.world)

    def append(self):
        island = self.island
        sessions = [r.session for r in island.recordings.values()]
        runner = sessions[0].runner if len(sessions) == 1 else island.runner
        commit = runner.manifest.boundaries[-1]
        decisions = []
        for record in island.recordings.values():
            request = record.session.request
            if request:
                key = Journal.cursor(request.turn_id, "decision")
                decisions.append(DecisionRecord.model_validate_json(record.audit.read(key)))
        self.display.settlement(commit.event_lines, commit.submissions, decisions)
        self.display.frame(island.world)

    def save(self, path):
        island = self.island
        replay = self.display.bundle(island.setup, island.compat.map_rows, island.profiles)
        path.write_bytes(replay.model_dump_json(by_alias=True).encode())
