# K210 face-recognition program (course kit)

The course kit's TF card contains the K210 face-recognition program used in the
tutorial (for example `2.8_face_recog.py` under `k210/`).  That program is the
**Task 2** implementation on the robot: it loads the face models, recognises
the enrolled faces and sends the face number to the micro:bit.

## What to copy into the repository

1. Insert the TF card into a card reader.
2. Copy the course file `2.8_face_recog.py` (and any `.kmodel` files it needs)
   into this folder.
3. Rename the copy to `main.py` when you copy it back to the TF card root.
4. Do **not** commit large third-party model files unless the course allows it;
   record the source and licence in the README instead.

## Using the simple micro:bit Python receiver

The repository also contains `../microbit/microbit_display.py`, which expects
one ASCII digit (`1`, `2` or `3`) followed by a newline on UART.  If you use
that receiver instead of the tutorial's MakeCode project, add one line where
the K210 program has the recognised face id:

```python
uart.write(str(face_id) + "\n")
```

The K210 UART is normally connected to micro:bit P2 (RX); micro:bit P1 (TX)
goes to the optional USB-TTL monitor.  The MakeCode K210 extension uses the
same P1/P2 wiring at 115200 baud.

If you use the tutorial's original MakeCode project, keep its existing
protocol and use the corresponding MakeCode blocks for the LED display.

## Reference

- Yahboom Tiny:bit Pro face-recognition tutorial:
  https://www.yahboom.net/study/Tinybit-Pro/7724
- K210 MakeCode extension:
  https://github.com/YahboomTechnology/K210-Module

The tutorial and its models remain the property of their respective authors.
This repository uses them only for the university coursework demonstration.
