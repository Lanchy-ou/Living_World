"""Rebuild the bundled Watch example and the separate browser inspection witness."""

import gzip
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest
from pydantic import ValidationError

from living_island.analysis.v2.export import export
from living_island.analysis.v2.shards import InspectionArchive
from living_island.contract.display_v2 import DisplayReplay
from v2.inspection_export.short_capture import seal_capture, start
from v2.resident_analysis.test_cost import billing
from v2.resident_replay.replay_fixture import verify

EXAMPLE = Path(__file__).resolve().parents[4] / "frontend/tests/fixtures/display-v2/replay.json"
EXAMPLE_V3 = EXAMPLE.parents[1] / "display-v3/compat.json"
# The 0.2 inspection golden stays for Watch's 0.2 import tests. New exports write 0.3.
INSPECTION = EXAMPLE_V3.with_name("short-inspection.json.gz")


def as_display_v2(data: bytes) -> bytes:
    """A compat-v1 0.3 export with its version set back and its empty rows removed.

    Spec display-envelope-v0.3 §1: nothing else differs from the 0.2 export.
    """
    replay = json.loads(data)
    assert replay["replay_schema_version"] == "display/0.3"
    replay["replay_schema_version"] = "display/0.2"
    for frame in replay["frames"]:
        assert frame.pop("entities") == []
    assert {r["control"] for r in replay["residents"]} <= {"model", "rule"}
    return json.dumps(replay, separators=(",", ":"), ensure_ascii=False).encode()


def example_inputs(work, ticks=6):
    source = work / "source"
    recording, kwargs, fake = start(source)
    exchange = fake.exchange

    def scripted(body, timeout_ms):
        response = exchange(body, timeout_ms)
        if json.loads(body)["text"]["format"]["name"] == "decision_after_recall":
            envelope = json.loads(response.body)
            content = envelope["output"][0]["content"][0]
            act = json.loads(content["text"])
            act["cite"] = ["m:ryan:1"]
            act["action"]["intent"]["reason"] = "Rest by the beach."
            act["utterance"] = dict(
                addressee_id=None,
                speech_act="statement",
                text="明天见。",
                terms=None,
                in_reply_to=None,
            )
            content["text"] = json.dumps(act)
            return replace(response, body=json.dumps(envelope).encode())
        return response

    fake.exchange = scripted
    for _ in range(ticks):
        assert recording.advance() is not None

    def disconnected(*args):
        raise AssertionError("replay attempted transport")

    fake.exchange = disconnected
    verify(source, recording, kwargs, boundaries=ticks)
    return seal_capture(work, source, recording, kwargs, "on")


def browser_inspection(work, inputs):
    source = inputs[0]
    plain = work / "plain"
    index = export(*inputs, plain)
    archive = InspectionArchive.open(plain)
    evidence = billing([archive.read(c.shard) for c in index.calls], mode="fake")
    evidence["runs"] = {index.run_id: evidence["runs"]["island"]}
    (source / "sanitized-evidence.json").write_text(json.dumps(evidence), encoding="utf-8")
    out = work / "inspection"
    export(*inputs, out)
    return out


def test_example_reproduces(tmp_path):
    inputs = example_inputs(tmp_path)
    # A compat-v1 run exported now is the 0.2 fixture plus the version and empty rows.
    assert as_display_v2(inputs[2].read_bytes()) == EXAMPLE.read_bytes()
    assert inputs[2].read_bytes() == EXAMPLE_V3.read_bytes()
    short = example_inputs(tmp_path / "short", 1)
    _, manifest, replay = short
    out = browser_inspection(tmp_path, short)
    golden = json.loads(gzip.decompress(INSPECTION.read_bytes()))
    assert replay.read_bytes() == golden["replay"].encode("utf-8")

    # The manifest pins the SQLite file, whose header includes the writer's version.
    manifest_hash = sha256(manifest.read_bytes()).hexdigest()
    assert json.loads((out / "index.json").read_bytes())["manifest_sha256"] == manifest_hash
    files = golden["files"]
    index = files["index.json"]
    old_hash = json.loads(index)["manifest_sha256"]
    files["index.json"] = index.replace(
        f'"manifest_sha256":"{old_hash}"', f'"manifest_sha256":"{manifest_hash}"', 1
    )
    assert {p.name for p in out.iterdir()} == set(files)
    for name, expected in files.items():
        assert (out / name).read_bytes() == expected.encode("utf-8"), name


def test_missing_need_thresholds_are_refused():
    data = json.loads(EXAMPLE.read_bytes())
    del data["need_thresholds"]
    with pytest.raises(ValidationError, match="need_thresholds"):
        DisplayReplay.model_validate(data)


@pytest.mark.parametrize(
    "field", ["urgent_satiety_below", "urgent_hydration_below", "urgent_stamina_below"]
)
@pytest.mark.parametrize("bound,offset", [("min_value", -1), ("max_value", 1)])
def test_out_of_range_threshold_is_refused(field, bound, offset):
    data = json.loads(EXAMPLE.read_bytes())
    data["need_thresholds"][field] = data["condition_bounds"][bound] + offset
    with pytest.raises(ValidationError, match=rf"need_thresholds\.{field}"):
        DisplayReplay.model_validate(data)


@pytest.mark.parametrize("cause", ["foreign:0000000000:000000", "later"])
def test_causal_id_must_name_an_earlier_event_in_the_run(cause):
    data = json.loads(EXAMPLE.read_bytes())
    data["events"][0]["caused_by_event_ids"] = [f"{data['run_id']}:0000000000:000000"]
    DisplayReplay.model_validate(data)
    if cause == "later":
        cause = f"{data['run_id']}:0000000030:000000"
    data["events"][0]["caused_by_event_ids"] = [cause]
    with pytest.raises(ValidationError, match="causal_refs"):
        DisplayReplay.model_validate(data)
