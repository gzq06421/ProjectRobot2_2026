#!/usr/bin/env python3
"""Unit tests for protect_face_data.py (run from the code/pc folder)."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pc"))
import protect_face_data as pfd  # noqa: E402


def main() -> int:
    records = pfd.build_protected_records([(1, "Face 1"), (2, "Face 2")])
    assert len(records["records"]) == 2
    record = records["records"][0]
    assert record["face_id"] == 1
    assert record["salt"]
    assert pfd.verify_label("Face 1", 1, records)
    assert not pfd.verify_label("Face 2", 1, records)
    assert not pfd.verify_label("Face 1", 2, records)
    assert pfd.verify_label("Face 1", 1, records, pepper=None)
    peppered = pfd.build_protected_records([(1, "Face 1")], pepper="secret")
    assert pfd.verify_label("Face 1", 1, peppered, pepper="secret")
    assert not pfd.verify_label("Face 1", 1, peppered, pepper="wrong")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "hashes.json"
        path.write_text(json.dumps(records), encoding="utf-8")
        loaded = json.loads(path.read_text(encoding="utf-8"))
        assert pfd.verify_label("Face 1", 1, loaded)
    print("All hash tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
