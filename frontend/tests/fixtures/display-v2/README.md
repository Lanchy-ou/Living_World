# Display fixtures

| File | Source and intended use |
| --- | --- |
| `replay.json` | Six committed transitions of the offline mechanics island with Ella, Mia and Ryan. The simulated Ryan response after recall cites a sent memory, reports an intent reason and broadcasts “明天见。” The viewer bundles these exact Watch bytes. |
| `short-inspection.json.gz` | One independently recorded transition of the same fixture. The compressed test container holds its own exact replay string and a filename-to-UTF-8-text mapping for its exported IA index and parts. Its SHA-256 seal belongs to that one-tick replay. |
| `dialogue.json` | Five real world settlements on the compatibility island, with scripted adjacent residents, an extended wait and known controller dispositions. Includes separate broadcast and addressed lines, a reply during continue, later physical transfer and fallback refusal. |
| `retired-v2.json` | Refusal witness. The `0.1` fake-workload display writer at `75edce9:backend/tests/v2/fake_workload/display.py` serialized the opening frame of a fresh offline Ella workload (`ev05-ella`). |

The backend tests rebuild the two current public fixtures and compare their
bytes. The inspection test compares all decompressed filenames and contents.
The source builders are [test_export.py](../../../../backend/tests/v2/display/test_export.py)
and [test_display_dialogue.py](../../../../backend/tests/v2/display/test_display_dialogue.py).
The separate terminal/double-export test generates its own captures in the
pytest temporary directory. All fixture responses are scripted locally.
