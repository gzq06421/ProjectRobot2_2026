#!/usr/bin/env python3
"""
protect_face_data.py
Task 3 - Protect recognised face data with SHA-256.

The project never stores the raw name/label of a recognised face in the
protected file.  Instead it stores a random salt and a SHA-256 hash of
"<salt>|<label>".  The file can be used to verify a label without revealing it.
This is a teaching demonstration; for real biometric data use encryption and a
secret pepper/HMAC, and follow GDPR / local data-protection rules.

Example:
    python protect_face_data.py --labels "1=Face 1,2=Face 2,3=Face 3" \
        --out face_hashes.json

    python protect_face_data.py --verify "Face 1" --face-id 1 \
        --file face_hashes.json
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional, Tuple

DEFAULT_FILE = "face_hashes.json"


def new_salt(nbytes: int = 16) -> str:
    """Return a cryptographically random salt as hex."""
    return secrets.token_hex(nbytes)


def hash_label(label: str, salt: str, pepper: Optional[str] = None) -> str:
    """Return the SHA-256 (or HMAC-SHA-256) hex digest of a face label."""
    payload = f"{salt}|{label}".encode("utf-8")
    if pepper:
        return hmac.new(pepper.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return hashlib.sha256(payload).hexdigest()


def parse_labels(text: str) -> List[Tuple[int, str]]:
    """Parse '1=Face 1,2=Face 2' into [(1, 'Face 1'), (2, 'Face 2')]."""
    records: List[Tuple[int, str]] = []
    for item in text.split(","):
        item = item.strip()
        if not item:
            continue
        if "=" not in item:
            raise ValueError(f"Bad label entry: {item!r}; use id=label")
        face_id_text, label = item.split("=", 1)
        face_id = int(face_id_text.strip())
        label = label.strip()
        if not label:
            raise ValueError(f"Empty label for face id {face_id}")
        records.append((face_id, label))
    if not records:
        raise ValueError("No labels supplied")
    return records


def build_protected_records(
    labels: Iterable[Tuple[int, str]], pepper: Optional[str] = None
) -> Dict[str, object]:
    """Create a JSON-serialisable protected-face record set (labels are not stored)."""
    records = []
    for face_id, label in labels:
        salt = new_salt()
        records.append(
            {
                "face_id": face_id,
                "salt": salt,
                "algorithm": "HMAC-SHA-256" if pepper else "SHA-256",
                "hash": hash_label(label, salt, pepper),
            }
        )
    return {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": "Only salted hashes are stored; plaintext labels are not kept here.",
        "records": records,
    }


def find_record(data: Dict[str, object], face_id: int) -> Optional[Dict[str, object]]:
    for record in data.get("records", []):
        if int(record.get("face_id", -1)) == int(face_id):
            return record
    return None


def verify_label(
    label: str,
    face_id: int,
    data: Dict[str, object],
    pepper: Optional[str] = None,
) -> bool:
    """Verify a candidate label against a stored salted hash."""
    record = find_record(data, face_id)
    if record is None:
        return False
    expected = str(record.get("hash", ""))
    actual = hash_label(label, str(record.get("salt", "")), pepper)
    return hmac.compare_digest(actual, expected)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--labels",
        help="Comma-separated id=label pairs, e.g. '1=Face 1,2=Face 2,3=Face 3'",
    )
    parser.add_argument("--out", default=DEFAULT_FILE, help="Output JSON file")
    parser.add_argument(
        "--pepper",
        default=os.environ.get("FACE_HASH_PEPPER"),
        help="Optional secret pepper (default: FACE_HASH_PEPPER env var)",
    )
    parser.add_argument("--verify", help="Label to verify (requires --face-id)")
    parser.add_argument("--face-id", type=int, help="Face id to verify")
    parser.add_argument("--file", default=DEFAULT_FILE, help="Existing JSON file to verify")
    args = parser.parse_args()

    if args.verify is not None:
        if args.face_id is None:
            parser.error("--verify requires --face-id")
        with open(args.file, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        ok = verify_label(args.verify, args.face_id, data, args.pepper)
        print(f"Verification for face id {args.face_id}: {'MATCH' if ok else 'NO MATCH'}")
        return 0 if ok else 2

    if not args.labels:
        parser.error("Provide --labels or --verify")

    data = build_protected_records(parse_labels(args.labels), args.pepper)
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(f"Wrote {args.out}")
    print(f"{'face_id':<8}{'salt':<34}{'hash'}")
    for record in data["records"]:
        print(f"{record['face_id']:<8}{record['salt']:<34}{record['hash']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
