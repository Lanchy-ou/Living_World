"""Replay a committed prefix and a terminal boundary with disconnected transports."""

import json
from dataclasses import replace

import pytest

from living_island.agents.llm import provider as p3
from living_island.agents.v2.calls.contracts import digest, json_bytes
from living_island.agents.v2.calls.fake import FakeClock
from living_island.agents.v2.decision.caller import Caller
from living_island.sim.v2.harness import live_resident as live
from living_island.sim.v2.harness import replay
from living_island.sim.v2.runner import TerminalStop


def test_twice_from_terminal_capture(tmp_path, monkeypatch):
    source = tmp_path / "capture"
    (source / "checkpoints").mkdir(parents=True)
    capture = live.Capture.open(source, live.Case.load())

    class Script(live.OfflineTransport):
        decisions = 0
        rejected = False

        def exchange(self, body, timeout_ms):
            response = super().exchange(body, timeout_ms)
            envelope = json.loads(response.body)
            content = envelope["output"][0]["content"][0]
            act = json.loads(content["text"])
            if act.get("step") == "act":
                if not self.rejected:
                    self.rejected = True
                    content["text"] = "rejected output only"
                    return replace(response, body=json_bytes(envelope))
                self.decisions += 1
                act["intention"] = {
                    "set": "terminal-only intention" if self.decisions == 3 else "Return at dawn."
                }
                act["cite"] = ["private-citation-only"]
                act["utterance"] = dict(
                    addressee_id="unknown",
                    speech_act="statement",
                    text="failed speech only",
                    terms=None,
                    in_reply_to=None,
                )
                content["text"] = json.dumps(act)
            return replace(response, body=json_bytes(envelope))

    recording = capture.start(Caller(Script(), FakeClock(), lambda _: None))
    for tick in range(1, 3):
        assert recording.advance()
        recording.save(source / f"checkpoints/{tick}.json")
    # A real runner stop, after recording the attempted act but before settlement.
    choose = recording.session.resident.decide

    def stop(*args, **kwargs):
        choose(*args, **kwargs)
        return TerminalStop("stopped_unfit", "terminal witness")

    monkeypatch.setattr(recording.session.resident, "decide", stop)
    assert recording.advance() is None
    recording.save(source / "terminal.json")

    def disconnected(*args):
        pytest.fail("verification or publication attempted a transport")

    monkeypatch.setattr(p3, "HTTPSByteTransport", disconnected)
    monkeypatch.setattr(replay._Disconnected, "exchange", disconnected)
    monkeypatch.setattr(Script, "exchange", disconnected)

    def source_hashes():
        return [
            (
                b.world_hash,
                b.store_hash,
                b.events,
                digest(capture.audit.read(b.events)),
                live.fingerprint(capture.packets.directory / f"{b.tick}.json"),
            )
            for b in capture.boundaries()
        ]

    original = source_hashes()
    artifacts = []
    for name in ("first", "second"):
        verified = live.verify(capture)
        assert verified.world_hash == original[-1][0]
        assert verified.store_hash == original[-1][1]
        dest = tmp_path / name
        index = live.export_verified(verified, dest)
        body = (tmp_path / (name + "-source") / "replay.json").read_bytes()
        assert digest(body) == index.replay_sha256
        assert source_hashes() == original
        data = json.loads(body)
        assert [f["tick"] for f in data["frames"]] == [0, 1, 2]
        assert [r["tick"] for r in data["self_reports"]] == [0, 1]
        assert all(e["tick"] <= 2 for e in data["events"])
        assert all(
            s not in body
            for s in (
                b"failed speech only",
                b"private-citation-only",
                b"terminal witness",
                b"terminal-only intention",
                b"rejected output only",
            )
        )
        files = {p.name: p.read_bytes() for p in dest.iterdir()}
        artifacts.append((body, files))
    assert artifacts[0] == artifacts[1]
