# K210 face recognition (Task 2)

`k210_face.py` is the K210 face-enrolment and recognition program used on the
robot. It was written for this project based on the Yahboom Tiny:bit Pro course
K210 demonstration environment (`/sd/k210/2.8_face_recog.py`): the same MaixPy/
CanMV APIs, the same three course models, and the same `$08...` protocol used by
the course demonstration.

The K210 loads three course models from the TF card:

```
/sd/KPU/yolo_face_detect/face_detect_320x240.kmodel
/sd/KPU/face_recognization/ld5.kmodel
/sd/KPU/face_recognization/feature_extraction.kmodel
```

The `.kmodel` files are supplied with the Yahboom K210 AI camera module and are
not redistributed in this repository because they remain under the vendor's
licence. If they are missing, copy the `/sd/KPU/` folder from the course TF card.

## Run

1. Copy `k210_face.py` to the TF card root as `main.py` (the card then starts the
   program at power-on), or open it in the Yahboom IDE and run it.
2. Connect K210 IO8 (TX) to micro:bit P2 (RX), K210 IO6 (RX) to micro:bit P1
   (TX), and GND to GND. UART is 115200 baud, 8N1.
3. Power on. The K210 LCD shows the camera. Look at the camera and press the
   K210 BOOT key once per person. The first person becomes ID 1, the next ID 2,
   and the next ID 3. The program accepts up to three faces.
4. Use `../microbit/microbit_face.py` as the micro:bit Task 2 receiver. It
   parses the serial protocol below and shows the number, `X` for an unknown
   face, and clears the display after four seconds without a face.
5. To erase the enrolled faces, delete `/sd/faces.json` from the TF card and
   restart the K210.

## Serial protocol

| Message | Meaning |
|---|---|
| `$08Y01,#` | known face, ID 1 (`Y` = recognised, two digits = ID) |
| `$08N,#` | face visible but not enrolled |
| `#` | no face in view (heartbeat about once a second) |

The K210 stores only 196-value feature vectors in `/sd/faces.json`; it does not
write face photographs or names. The file is biometric data: keep it off the
public repository and delete it after the assessment.

## Task 1 and Task 3

Task 1 (LED numbers and button A/B) is in `../microbit/microbit_display.py`.
Task 3 (salted SHA-256) is in `../pc/protect_face_data.py`. The optional PC
face-recognition testbed is in `../pc/face_recognition_demo.py`.

## Reference

- Yahboom Tiny:bit Pro face-recognition tutorial:
  <https://www.yahboom.net/study/Tinybit-Pro/7724>
- Course face models and `2.8_face_recog.py` are supplied on the course TF card.
  See `../../THIRD_PARTY_NOTICES.md` for the attribution note.

The tutorial, the K210 models and the course demonstration remain under their
respective authors' licences. They are used here only for the university
coursework demonstration, with attribution.
