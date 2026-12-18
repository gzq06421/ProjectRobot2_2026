#!/usr/bin/env python3
"""
face_recognition_demo.py
A self-contained laptop/PC demonstration of the three Project Robot2 tasks:

  1. Display the number 1, 2 or 3 on the micro:bit LED matrix (via serial /
     the micro:bit receiver) and on the screen.
  2. Recognise three enrolled faces and map each face to a number.
  3. Store and display a salted SHA-256 hash of the recognised face label.

It uses OpenCV's YuNet face detector and SFace face recogniser.  The actual
robot can use the K210 vision module from the course kit; this script is a
reproducible testbed that implements the same logic and is useful when a
camera is connected to a laptop.

Requirements:
    pip install opencv-python numpy pyserial

Models (place in ./models):
    face_detection_yunet_2023mar.onnx
    face_recognition_sface_2021dec.onnx

Usage:
    python face_recognition_demo.py enroll --names "Face 1,Face 2,Face 3"
    python face_recognition_demo.py run --threshold 0.40
    python face_recognition_demo.py run --serial-port COM5
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

import protect_face_data as pfd

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
DETECTOR_MODEL = MODEL_DIR / "face_detection_yunet_2023mar.onnx"
RECOGNIZER_MODEL = MODEL_DIR / "face_recognition_sface_2021dec.onnx"
DB_PATH = BASE_DIR / "face_db.npz"
HASH_PATH = BASE_DIR / "face_hashes.json"
DIGEST_PATH = BASE_DIR / "face_db_hashes.json"

try:  # pyserial is optional
    import serial  # type: ignore
except ImportError:  # pragma: no cover - handled at runtime
    serial = None


def require_models() -> None:
    missing = [str(p) for p in (DETECTOR_MODEL, RECOGNIZER_MODEL) if not p.exists()]
    if missing:
        raise SystemExit(
            "Missing model file(s):\n  " + "\n  ".join(missing) +
            "\nRun download_models.py or copy the ONNX files into ./models/."
        )


def load_models():
    require_models()
    # OpenCV's ONNX reader on Windows needs an ANSI path.  Use a relative
    # path from the script directory so a workspace with Chinese characters
    # in its absolute path still works.
    import os

    old_cwd = os.getcwd()
    os.chdir(BASE_DIR)
    try:
        detector = cv2.FaceDetectorYN.create(
            "models/" + DETECTOR_MODEL.name, "", (320, 320), 0.8, 0.3, 5000
        )
        recognizer = cv2.FaceRecognizerSF.create(
            "models/" + RECOGNIZER_MODEL.name, ""
        )
    finally:
        os.chdir(old_cwd)
    return detector, recognizer


def detect(detector, frame: np.ndarray) -> Optional[np.ndarray]:
    h, w = frame.shape[:2]
    detector.setInputSize((w, h))
    _, faces = detector.detect(frame)
    return faces


def feature_of(recognizer, frame: np.ndarray, face: np.ndarray) -> np.ndarray:
    aligned = recognizer.alignCrop(frame, face)
    feature = recognizer.feature(aligned)
    return np.asarray(feature, dtype=np.float32).reshape(1, -1)


def draw_box(frame: np.ndarray, face: np.ndarray, text: str, color=(0, 255, 0)) -> None:
    x, y, w, h = [int(v) for v in face[:4]]
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
    cv2.putText(
        frame, text, (x, max(20, y - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2,
        cv2.LINE_AA,
    )


def save_database(names: Sequence[str], embeddings: Sequence[np.ndarray]) -> None:
    np.savez(DB_PATH, names=np.array(list(names)), embeddings=np.vstack(embeddings))
    records = pfd.build_protected_records(
        [(i + 1, name) for i, name in enumerate(names)]
    )
    # Store a digest of each biometric template as an integrity check.
    digests = []
    for i, embedding in enumerate(embeddings, start=1):
        digests.append(
            {
                "face_id": i,
                "embedding_sha256": hashlib.sha256(
                    np.asarray(embedding, dtype=np.float32).tobytes()
                ).hexdigest(),
            }
        )
    records["embedding_digests"] = digests

    with open(HASH_PATH, "w", encoding="utf-8") as handle:
        json.dump(records, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    with open(DIGEST_PATH, "w", encoding="utf-8") as handle:
        json.dump({"face_db_embedding_digests": digests}, handle, indent=2)
        handle.write("\n")


def load_database() -> Tuple[List[str], np.ndarray]:
    if not DB_PATH.exists():
        raise SystemExit(
            f"No face database at {DB_PATH}. Run: python face_recognition_demo.py enroll"
        )
    data = np.load(DB_PATH, allow_pickle=False)
    return list(data["names"]), np.asarray(data["embeddings"], dtype=np.float32)


def enroll(args: argparse.Namespace) -> int:
    detector, recognizer = load_models()
    names = [name.strip() for name in args.names.split(",") if name.strip()]
    if not names:
        raise SystemExit("Provide at least one name with --names")
    if len(names) > 9:
        raise SystemExit("This simple demo supports at most 9 faces.")

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit(f"Could not open camera {args.camera}")
    window = "Enroll faces (SPACE = capture, Q = cancel)"
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)

    embeddings: List[np.ndarray] = []
    try:
        for index, name in enumerate(names, start=1):
            samples: List[np.ndarray] = []
            while len(samples) < args.samples:
                ok, frame = cap.read()
                if not ok:
                    raise SystemExit("Camera read failed")
                frame = cv2.flip(frame, 1)
                faces = detect(detector, frame)
                count = 0 if faces is None else len(faces)
                message = f"{name} ({index}/{len(names)}): SPACE = capture {len(samples)}/{args.samples} | faces={count}"
                cv2.putText(
                    frame, message, (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (0, 255, 255), 2, cv2.LINE_AA,
                )
                if count > 0:
                    largest = max(faces, key=lambda f: float(f[2] * f[3]))
                    draw_box(frame, largest, name)
                cv2.imshow(window, frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    return 1
                if key == 32 and count == 1:
                    samples.append(feature_of(recognizer, frame, faces[0]))
                    print(f"{name}: captured {len(samples)}/{args.samples}")
                elif key == 32 and count != 1:
                    print("Show exactly one face before pressing SPACE.")
            mean_feature = np.mean(np.stack(samples, axis=0), axis=0, keepdims=True)
            mean_feature /= np.linalg.norm(mean_feature) + 1e-12
            embeddings.append(mean_feature)
            print(f"Enrolled {name} (face id {index})")
    finally:
        cap.release()
        cv2.destroyAllWindows()

    save_database(names, embeddings)
    print(f"Saved face database: {DB_PATH}")
    print(f"Saved protected label hashes: {HASH_PATH}")
    print("Hashes:")
    for record in json.loads(HASH_PATH.read_text(encoding="utf-8"))["records"]:
        print(f"  face id {record['face_id']}: {record['hash']}")
    return 0


def load_hash_records() -> Dict[int, Dict[str, object]]:
    if not HASH_PATH.exists():
        return {}
    try:
        data = json.loads(HASH_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {int(r["face_id"]): r for r in data.get("records", [])}


def open_serial(port: Optional[str]):
    if not port:
        return None
    if serial is None:
        print("pyserial is not installed; serial output disabled.")
        return None
    try:
        return serial.Serial(port, 115200, timeout=0)
    except Exception as exc:  # noqa: BLE001 - report the device error plainly
        print(f"Could not open serial port {port}: {exc}")
        return None


def run(args: argparse.Namespace) -> int:
    names, embeddings = load_database()
    hashes = load_hash_records()
    detector, recognizer = load_models()
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit(f"Could not open camera {args.camera}")
    link = open_serial(args.serial_port)
    window = "Face recognition demo (Q = quit)"
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)
    last_print = 0.0
    last_number = None

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            faces = detect(detector, frame)
            frame_number = None
            if faces is not None:
                for face in faces:
                    feature = feature_of(recognizer, frame, face)
                    scores = [
                        float(recognizer.match(feature, db, cv2.FaceRecognizerSF_FR_COSINE))
                        for db in embeddings
                    ]
                    best_index = int(np.argmax(scores))
                    best_score = scores[best_index]
                    second = sorted(scores, reverse=True)[1] if len(scores) > 1 else -1.0
                    known = best_score >= args.threshold and (
                        best_score - second >= args.margin or len(scores) == 1
                    )
                    if known:
                        name = names[best_index]
                        number = best_index + 1
                        frame_number = number
                        record = hashes.get(number, {})
                        digest = str(record.get("hash", ""))
                        label = f"{name} -> {number}  ({best_score:.2f})"
                        draw_box(frame, face, label, (0, 255, 0))
                        if digest:
                            cv2.putText(
                                frame, "SHA-256: " + digest[:24] + "...",
                                (int(face[0]), int(face[1] + face[3]) + 22),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1,
                                cv2.LINE_AA,
                            )
                        if time.time() - last_print > 0.5:
                            print(
                                f"Recognised {name} -> number {number} "
                                f"(score {best_score:.3f}) hash={digest[:24]}..."
                            )
                            last_print = time.time()
                        if number != last_number:
                            last_number = number
                            if link is not None:
                                try:
                                    link.write(f"{number}\n".encode("ascii"))
                                except Exception as exc:  # noqa: BLE001
                                    print(f"Serial write failed: {exc}")
                    else:
                        draw_box(frame, face, f"Unknown ({best_score:.2f})", (0, 0, 255))
            if frame_number is not None:
                cv2.putText(
                    frame, f"LED number: {frame_number}", (15, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 0, 0), 3, cv2.LINE_AA,
                )
            cv2.imshow(window, frame)
            if (cv2.waitKey(1) & 0xFF) in (ord("q"), 27):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        if link is not None:
            link.close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_enroll = sub.add_parser("enroll", help="Capture face images and build the database")
    p_enroll.add_argument("--names", default="Face 1,Face 2,Face 3", help="Comma-separated labels")
    p_enroll.add_argument("--samples", type=int, default=5, help="Samples per face")
    p_enroll.add_argument("--camera", type=int, default=0, help="Camera index")
    p_enroll.set_defaults(func=enroll)

    p_run = sub.add_parser("run", help="Recognise faces and show the LED number")
    p_run.add_argument("--camera", type=int, default=0, help="Camera index")
    p_run.add_argument("--threshold", type=float, default=0.40, help="Cosine similarity threshold")
    p_run.add_argument("--margin", type=float, default=0.05, help="Margin over the second-best match")
    p_run.add_argument("--serial-port", default=None, help="Optional serial port for micro:bit output")
    p_run.set_defaults(func=run)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args) or 0)


if __name__ == "__main__":
    raise SystemExit(main())
