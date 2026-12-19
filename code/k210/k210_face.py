#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Task 2 K210 face recognition for Project Robot2.

Runs in the Yahboom Tiny:bit Pro course K210 environment (the same
MaixPy/CanMV environment and the same three course models as the
course demonstration /sd/k210/2.8_face_recog.py).  The face detection,
five-point alignment, 64x64 crop and 196-value feature pipeline follow
the course demonstration.  The program structure, BOOT-key enrolment,
three-face limit and result handling were written for this project.

The program is copied to the TF card root as main.py.  It sends the
course protocol to the micro:bit receiver:
    $08Y01,#  face ID 1
    $08N,#    a face is visible but not enrolled
    #         no face / heartbeat (about once a second)
"""

import sensor
import image
import lcd
import time
import gc

from maix import KPU, GPIO
from fpioa_manager import fm
from board import board_info
from modules import ybserial

try:
    import ujson as json
except ImportError:
    import json

DB_FILE = "/sd/faces.json"
MATCH_SCORE = 80.5
MAX_FACES = 3
FACE_PIC_SIZE = 64

MODEL_PATHS = {
    "detector": "/sd/KPU/yolo_face_detect/face_detect_320x240.kmodel",
    "landmark": "/sd/KPU/face_recognization/ld5.kmodel",
    "embedder": "/sd/KPU/face_recognization/feature_extraction.kmodel",
}

# YOLOv2 anchors and the five-point alignment template from the course demo.
ANCHORS = (0.1075, 0.126875, 0.126875, 0.175, 0.1465625, 0.2246875,
           0.1953125, 0.25375, 0.2440625, 0.351875, 0.341875, 0.4721875,
           0.5078125, 0.6696875, 0.8984375, 1.099687, 2.129062, 2.425937)

LANDMARK_DEST = [
    (int(38.2946 * FACE_PIC_SIZE / 112), int(51.6963 * FACE_PIC_SIZE / 112)),
    (int(73.5318 * FACE_PIC_SIZE / 112), int(51.5014 * FACE_PIC_SIZE / 112)),
    (int(56.0252 * FACE_PIC_SIZE / 112), int(71.7366 * FACE_PIC_SIZE / 112)),
    (int(41.5493 * FACE_PIC_SIZE / 112), int(92.3655 * FACE_PIC_SIZE / 112)),
    (int(70.7299 * FACE_PIC_SIZE / 112), int(92.2041 * FACE_PIC_SIZE / 112)),
]

serial = None
detector = None
landmark = None
embedder = None
feature_img = None
record_features = []
enroll_request = False
lcd_ok = False


def clip_box(box):
    """Clip one detected box to the 320x240 frame."""
    x, y, w, h = int(box[0]), int(box[1]), int(box[2]), int(box[3])
    x1 = max(1, x)
    y1 = max(1, y)
    x2 = min(319, x + w)
    y2 = min(239, y + h)
    return x1, y1, x2 - x1 + 1, y2 - y1 + 1


def load_models():
    """Load the three course models into the K210 KPU."""
    global detector, landmark, embedder
    detector = KPU()
    detector.load_kmodel(MODEL_PATHS["detector"])
    detector.init_yolo2(ANCHORS, anchor_num=9,
                        img_w=320, img_h=240, net_w=320, net_h=240,
                        layer_w=10, layer_h=8,
                        threshold=0.7, nms_value=0.2, classes=1)

    landmark = KPU()
    landmark.load_kmodel(MODEL_PATHS["landmark"])

    embedder = KPU()
    embedder.load_kmodel(MODEL_PATHS["embedder"])


def load_database():
    """Load saved 196-value features; a missing file starts empty."""
    global record_features
    record_features = []
    try:
        with open(DB_FILE) as handle:
            data = json.load(handle)
        for item in data.get("faces", [])[:MAX_FACES]:
            record_features.append([float(v) for v in item])
        print("Loaded %d face(s)" % len(record_features))
    except Exception as exc:
        print("No saved faces (%s)" % exc)


def save_database():
    try:
        with open(DB_FILE, "w") as handle:
            json.dump({"faces": record_features}, handle)
        print("Saved %d face(s)" % len(record_features))
    except Exception as exc:
        print("Could not save the database:", exc)


def detect_faces(frame):
    detector.run_with_output(frame)
    return detector.regionlayer_yolo2() or []


def extract_feature(frame, box):
    """Return a 196-value feature for one box, or None if it fails."""
    x, y, w, h = clip_box(box)
    if w < 20 or h < 20:
        return None

    crop = frame.cut(x, y, w, h)
    if crop is None:
        return None

    crop_128 = crop.resize(128, 128)
    crop_128.pix_to_ai()
    out = landmark.run_with_output(crop_128, getlist=True)

    points = []
    for index in range(5):
        px = int(KPU.sigmoid(out[2 * index]) * w + x)
        py = int(KPU.sigmoid(out[2 * index + 1]) * h + y)
        points.append((px, py))

    transform = image.get_affine_transform(points, LANDMARK_DEST)
    image.warp_affine_ai(frame, feature_img, transform)
    feature = embedder.run_with_output(feature_img, get_feature=True)

    del crop_128
    del crop
    return [float(v) for v in feature]


def best_match(feature):
    best_id = 0
    best_score = 0.0
    for index, known in enumerate(record_features):
        score = detector.feature_compare(known, feature)
        if score > best_score:
            best_score = score
            best_id = index + 1
    return best_id, best_score


def on_boot_press(*_):
    global enroll_request
    enroll_request = True
    time.sleep_ms(50)


def setup_boot_key():
    fm.register(board_info.BOOT_KEY, fm.fpioa.GPIOHS0)
    button = GPIO(GPIO.GPIOHS0, GPIO.IN)
    button.irq(on_boot_press, GPIO.IRQ_RISING, GPIO.WAKEUP_NOT_SUPPORT)


def main():
    global enroll_request, lcd_ok, feature_img, serial

    try:
        lcd.init()
        lcd_ok = True
    except Exception as exc:
        print("LCD init failed:", exc)
        lcd_ok = False

    sensor.reset()
    sensor.set_pixformat(sensor.RGB565)
    sensor.set_framesize(sensor.QVGA)
    sensor.skip_frames(time=200)
    clock = time.clock()

    feature_img = image.Image(size=(FACE_PIC_SIZE, FACE_PIC_SIZE),
                              copy_to_fb=False)
    feature_img.pix_to_ai()

    load_models()
    load_database()
    setup_boot_key()
    serial = ybserial()

    last_state = ""
    last_send = 0
    frame_count = 0

    print("Ready. Press BOOT to enrol a face (max %d)." % MAX_FACES)

    while True:
        gc.collect()
        clock.tick()
        frame_count += 1
        frame = sensor.snapshot()
        boxes = detect_faces(frame)
        face_found = False
        state = ""

        if boxes:
            for box in boxes:
                feature = extract_feature(frame, box)
                if feature is None:
                    continue

                face_found = True

                if enroll_request:
                    enroll_request = False
                    if len(record_features) < MAX_FACES:
                        record_features.append(feature)
                        save_database()
                        if lcd_ok:
                            frame.draw_string(
                                0, 200,
                                "Enrolled ID %d" % len(record_features),
                                color=(0, 255, 0), scale=2)
                    else:
                        print("Face database is full (max %d)." % MAX_FACES)

                face_id, score = best_match(feature)
                if face_id and score > MATCH_SCORE:
                    state = "Y%02d" % face_id
                    frame.draw_rectangle(box[0], box[1], box[2], box[3],
                                         color=(0, 255, 0))
                    frame.draw_string(
                        box[0], box[1] - 24 if box[1] > 24 else 0,
                        "ID %d  %.1f" % (face_id, score),
                        color=(0, 255, 0), scale=2)
                else:
                    state = "N"
                    frame.draw_rectangle(box[0], box[1], box[2], box[3],
                                         color=(255, 0, 0))
                    frame.draw_string(
                        box[0], box[1] - 24 if box[1] > 24 else 0,
                        "Unknown %.1f" % score,
                        color=(255, 0, 0), scale=2)
                break

        if face_found:
            if state != last_state or frame_count - last_send > 20:
                serial.send("$08%s,#" % state)
                last_state = state
                last_send = frame_count
        else:
            if frame_count - last_send > 20:
                serial.send("#")
                last_state = ""
                last_send = frame_count

        frame.draw_string(0, 0, "%2.1f fps" % clock.fps(),
                          color=(0, 60, 255), scale=1)
        frame.draw_string(
            0, 222,
            "Press BOOT to enrol" if not record_features else
            "Enrolled: %d" % len(record_features),
            color=(255, 100, 0), scale=1)

        if lcd_ok:
            lcd.display(frame)


if __name__ == "__main__":
    main()
