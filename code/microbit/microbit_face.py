# microbit_face.py - Task 2 face-result receiver for Project Robot2.
#
# Receives the course demonstration's $08... messages on P2 from the K210:
#   $08Y01,#  -> show 1
#   $08N,#    -> show X (unknown face)
#   #         -> no face (ignored; the display clears after the timeout)
#
# The parser and time-out logic were written for this project.  Task 1 uses
# microbit_display.py; do not flash both programs at once.

from microbit import *

BAUD_RATE = 115200
FACE_TIMEOUT_MS = 4000
MAX_MESSAGE_LENGTH = 24

uart.init(baudrate=BAUD_RATE, bits=8, parity=None, stop=1, tx=pin1, rx=pin2)

message = ""
last_face_at = running_time()
showing = False


def handle_frame(frame):
    """Handle one complete frame such as '$08Y01,' or '$08N,'."""
    global last_face_at, showing

    if len(frame) < 4 or frame[0] != "$" or frame[1:3] != "08":
        return

    kind = frame[3]

    if kind == "Y":
        digits = ""
        for char in frame[4:]:
            if "0" <= char <= "9":
                digits += char
            else:
                break
        if not digits:
            return
        face_id = int(digits)
        display.show(face_id)
        print("face", face_id)
    elif kind == "N":
        display.show(Image.NO)
        print("face unknown")
    else:
        return

    last_face_at = running_time()
    showing = True


display.show(Image.ASLEEP)

while True:
    data = uart.read()
    if data:
        for byte in data:
            char = chr(byte)
            if char == "$":
                message = "$"
            elif char == "#":
                handle_frame(message)
                message = ""
            elif message:
                message += char
                if len(message) > MAX_MESSAGE_LENGTH:
                    message = ""

    if showing and running_time() - last_face_at > FACE_TIMEOUT_MS:
        display.clear()
        showing = False

    sleep(10)
