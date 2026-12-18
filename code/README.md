# Project Robot2 - Using Agile with micro:bit Robot (Face Recognition)

This repository contains the source code, Agile artefacts and reports for
Project Robot2.  The project has three implementation tasks:

1. Display the numbers 1, 2 and 3 on the micro:bit LED matrix.
2. Recognise three enrolled faces and map each face to a number on the LED matrix.
3. Protect recognised face data with a salted SHA-256 hash.

## Folder structure

```
code/
  microbit/microbit_display.py     micro:bit MicroPython display / UART receiver
  pc/face_recognition_demo.py      runnable PC testbed (OpenCV YuNet + SFace)
  pc/protect_face_data.py          Task 3 salted hashing utility
  pc/models/                       ONNX models used by the PC testbed
  pc/requirements.txt              Python dependencies
  k210/README.md                   how to copy / adapt the course K210 program
  tests/test_hash.py               hash unit tests
docs/                              reports, PPT, Agile spreadsheets
```

## Hardware

- micro:bit v2 (or v1) robot car kit (Tiny:bit Pro course kit)
- K210 AI vision module with camera and a TF card containing the course models
- 3 x AA/18650 battery pack (use the course kit's approved power source)
- Laptop with a webcam for the PC testbed
- USB cable / USB-TTL adapter if you want to monitor UART
- Three consenting participants (or three photos of their faces) for the demo

Wiring for the simple UART link:

```
micro:bit P1 (TX) --> optional USB-TTL RXD (monitor)
micro:bit P2 (RX) <-- K210 TXD
GND               --> GND
```

## PC testbed

The PC testbed is a reproducible backup for the robot demonstration.  It uses
OpenCV's YuNet detector and SFace recogniser, shows the recognised number on
screen (the "LED" number), and prints the salted SHA-256 hash of the label.

### Install

```bash
cd code/pc
python -m pip install -r requirements.txt
```

### Enroll three faces

```bash
python face_recognition_demo.py enroll --names "Face 1,Face 2,Face 3"
```

Press SPACE to capture five samples per face.  Keep exactly one face in the
frame.  The face database is stored in `face_db.npz`; the protected label
hashes are stored in `face_hashes.json`.

### Recognise

```bash
python face_recognition_demo.py run --threshold 0.40
```

Press Q to quit.  If you connect a USB-TTL adapter to micro:bit P2, add
`--serial-port COM5` (Windows) or `--serial-port /dev/ttyUSB0` (Linux) and the
script sends the recognised number to `microbit_display.py`.

### Hashing only

```bash
python protect_face_data.py --labels "1=Face 1,2=Face 2,3=Face 3" --out face_hashes.json
python protect_face_data.py --verify "Face 1" --face-id 1 --file face_hashes.json
```

The protected file stores only the face id, a random salt and the hash.  The
plaintext label is not stored there.  The face database still contains the
biometric templates; in a real deployment those must be encrypted and access
controlled.  Hashing is not encryption and is not a substitute for a DPIA.

## micro:bit program

Open `microbit/microbit_display.py` in the micro:bit Python editor, flash it
and press A to cycle through 1 -> 2 -> 3.  Press B to clear.  The program also
listens on P2 for an ASCII digit from the K210 or PC.

## K210 program

See `k210/README.md`.  Copy the course TF-card file `2.8_face_recog.py`, keep
the course MakeCode project, or add the one-line UART write shown in the
README if you use the Python receiver.

## Tests

```bash
cd code/pc
python ../tests/test_hash.py
```

## Licence and attribution

Student project code is released under the MIT licence (see the repository
LICENSE).  OpenCV, the ONNX models, micro:bit MicroPython, MaixPy/K210 and the
Yahboom course kit remain under their own licences.  The face models are from
OpenCV Zoo (Apache-2.0); cite them in the report.
