"""
Decode Morse from a straight key on the Qw/ST connector.

Short press = dot, longer press = dash, short pause = next letter,
long pause = space, eight dots = delete the last word.

Controls:
* Up / Down = Longer / shorter pause for a space
* Select = Clear
"""

import sys
from time import ticks_diff, ticks_ms

APP_DIR = "/system/apps/morse"
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

from badgeware import State
from decoder import Decoder
from key import Key

badge.mode(HIRES)

BACKGROUND = color.rgb(16, 20, 17)
PANEL = color.rgb(35, 41, 37)
DIM = color.rgb(144, 150, 146)
BRIGHT = color.rgb(242, 245, 243)
GREEN = color.rgb(95, 237, 131)
RED = color.rgb(255, 110, 100)

MARGIN = 12
LINE_H = 24
LINES = 5
STUCK_MS = 5000

settings = {"space": 3000}
State.load("morse", settings)
decoder = Decoder(settings["space"])
key = Key()
changed_at = ticks_ms()
is_down = False
stuck = False
lit = None


def read_key():
    global changed_at, is_down, stuck
    for down, at in key.events():
        elapsed = ticks_diff(at, changed_at)
        if down:
            decoder.gap(elapsed)
        elif is_down and elapsed < STUCK_MS:
            decoder.press(elapsed)
        is_down = down
        changed_at = at
    elapsed = ticks_diff(ticks_ms(), changed_at)
    stuck = is_down and elapsed >= STUCK_MS
    if not is_down:
        decoder.gap(elapsed)


def change_space(step):
    decoder.change_space(step)
    settings["space"] = decoder.space
    State.save("morse", settings)


def wrap(text, width):
    lines = [""]
    for char in text:
        if screen.measure_text(lines[-1] + char)[0] > width:
            # Move the unfinished word down, unless it fills the line.
            head, space, word = lines[-1].rpartition(" ")
            if space and char != " ":
                lines[-1] = head
                lines.append(word)
            else:
                lines.append("")
        lines[-1] += char
    return lines


def draw():
    screen.pen = BACKGROUND
    screen.clear()

    screen.font = font.nope
    screen.pen = DIM
    screen.text("MORSE", MARGIN, 10)
    speed = f"Up/Down: space after {decoder.space / 1000:.1f} s"
    screen.text(speed, screen.width - MARGIN - screen.measure_text(speed)[0], 10)

    screen.font = font.ziplock
    screen.pen = BRIGHT
    lines = wrap(decoder.text[-200:] + "_", screen.width - 2 * MARGIN)[-LINES:]
    for i, line in enumerate(lines):
        screen.text(line, MARGIN, 36 + i * LINE_H)

    screen.pen = GREEN if is_down and not stuck else PANEL
    screen.rectangle(0, 166, screen.width, 42)
    x = MARGIN
    screen.pen = GREEN
    for symbol in decoder.symbols:
        w = 10 if symbol == "." else 30
        screen.rectangle(x, 182, w, 10)
        x += w + 10
    if decoder.symbols:
        screen.font = font.ziplock
        screen.pen = BRIGHT
        screen.text(decoder.preview, screen.width - 32, 176)
    # Countdown: green until the letter is accepted, then grey until the space.
    if not is_down and (decoder.symbols or decoder.wants_space):
        elapsed = ticks_diff(ticks_ms(), changed_at)
        if decoder.symbols:
            screen.pen = GREEN
            left = 1 - elapsed / decoder.letter
        else:
            screen.pen = DIM
            left = 1 - (elapsed - decoder.letter) / (decoder.space - decoder.letter)
        screen.rectangle(0, 204, int(screen.width * max(0, min(1, left))), 4)

    screen.font = font.nope
    if stuck:
        screen.pen = RED
        screen.text("Key stuck closed: check the wiring", MARGIN, 217)
    else:
        screen.pen = DIM
        screen.text("8 dots = delete word   Select = clear", MARGIN, 217)


def update():
    global lit
    read_key()
    if badge.pressed(BUTTON_UP):
        change_space(1)
    if badge.pressed(BUTTON_DOWN):
        change_space(-1)
    if badge.pressed(BUTTON_SELECT):
        decoder.clear()
    light = 1 if is_down and not stuck else 0
    if light != lit:
        badge.caselights(light)
        lit = light
    draw()


try:
    run(update)
finally:
    key.close()
    badge.caselights(0)
