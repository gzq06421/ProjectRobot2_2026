#!/usr/bin/env python3
"""Download the OpenCV Zoo face models used by face_recognition_demo.py.

The models are already included in ./models for this submission.  This helper
is provided so the project can be reproduced on another machine.

Usage:
    python download_models.py
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

MODELS = {
    "face_detection_yunet_2023mar.onnx": (
        "https://github.com/opencv/opencv_zoo/raw/main/models/"
        "face_detection_yunet/face_detection_yunet_2023mar.onnx"
    ),
    "face_recognition_sface_2021dec.onnx": (
        "https://github.com/opencv/opencv_zoo/raw/main/models/"
        "face_recognition_sface/face_recognition_sface_2021dec.onnx"
    ),
}


def main() -> None:
    target = Path(__file__).resolve().parent / "models"
    target.mkdir(exist_ok=True)
    for name, url in MODELS.items():
        path = target / name
        if path.exists() and path.stat().st_size > 1000:
            print(f"Already present: {path}")
            continue
        print(f"Downloading {name} ...")
        urllib.request.urlretrieve(url, path)
        print(f"Saved {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
