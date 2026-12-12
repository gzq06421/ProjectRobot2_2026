# microbit_display.py
# MicroPython for the micro:bit in Project Robot2.
#
# Task 1: display the numbers 1, 2 and 3 on the 5x5 LED matrix.
# Task 2: receive a face number from the K210 / PC over UART and show it.
#
# Wiring used by the course kit:
#   micro:bit P1 (TX) -> optional USB-TTL RXD for monitoring
#   micro:bit P2 (RX) <- K210 TXD
#   GND               -> GND
# The PC demo and the K210 program send one ASCII digit followed by '\n'.
# Press A to cycle 1 -> 2 -> 3; press B to clear the display.

from microbit import *

uart.init(baudrate=115200, bits=8, parity=None, stop=1, tx=pin1, rx=pin2)
display.show(Image.HEART)
number = 0


def show_number(value):
    global number
    number = value
    if 1 <= value <= 3:
        display.show(value)
    else:
        display.show("?")


while True:
    if button_a.was_pressed():
        show_number(number + 1 if number < 3 else 1)
    if button_b.was_pressed():
        number = 0
        display.clear()

    data = uart.read()
    if data:
        # Accept simple messages such as b"1\n", or a longer line containing
        # one of the accepted face numbers.  Ignore unknown bytes.
        for byte in data:
            if byte in (ord("1"), ord("2"), ord("3")):
                show_number(byte - ord("0"))
                break
    sleep(30)
