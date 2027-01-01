"""Straight key between the Qw/ST connector's SDA pin (GPIO4) and ground.

A hardware timer samples the pin, so timing does not depend on the frame rate.
"""

from array import array
from time import ticks_ms

from machine import Pin, Timer

SAMPLE_MS = 2
STABLE_SAMPLES = 4  # the contact must settle for 8 ms before a change counts
SIZE = 64


class Key:
    def __init__(self, pin=4):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.down = False
        self._count = 0
        self._times = array("i", [0] * SIZE)
        self._states = bytearray(SIZE)
        self._head = 0
        self._tail = 0
        self._callback = self._sample  # bound once: the interrupt must not allocate
        self._timer = Timer(period=SAMPLE_MS, mode=Timer.PERIODIC, callback=self._callback, hard=True)

    def _sample(self, _timer):
        down = self.pin.value() == 0
        if down == self.down:
            self._count = 0
            return
        self._count += 1
        if self._count >= STABLE_SAMPLES:
            self._count = 0
            self.down = down
            head = self._head
            self._times[head] = ticks_ms()
            self._states[head] = down
            self._head = (head + 1) % SIZE

    def events(self):
        """Yield (is_down, time_ms) for each change since the last call."""
        while self._tail != self._head:
            i = self._tail
            self._tail = (i + 1) % SIZE
            yield bool(self._states[i]), self._times[i]

    def close(self):
        self._timer.deinit()
