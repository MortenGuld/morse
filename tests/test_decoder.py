import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "badge/apps/morse"))
from decoder import CODE, Decoder

ENCODE = {char: code for code, char in CODE.items()}


def send(decoder, text, unit=100, letter=1000, word=3500):
    for w in text.split():
        for n, char in enumerate(w):
            if n:
                decoder.gap(letter)
            for i, symbol in enumerate(ENCODE[char]):
                if i:
                    decoder.gap(3 * unit)
                decoder.press(unit if symbol == "." else 3 * unit)
        decoder.gap(word)
    return decoder.text.strip()


class DecoderTest(unittest.TestCase):
    def test_every_character(self):
        for char in ENCODE:
            self.assertEqual(send(Decoder(), char), char)

    def test_pause_makes_space(self):
        self.assertEqual(send(Decoder(), "HELLO WORLD", letter=2900), "HELLO WORLD")

    def test_space_setting(self):
        decoder = Decoder()
        for _ in range(20):
            decoder.change_space(1)
        self.assertEqual((decoder.space, decoder.letter), (10000, 800))
        self.assertEqual(send(decoder, "HI YOU", letter=9000, word=10000), "HI YOU")
        for _ in range(20):
            decoder.change_space(-1)
        self.assertEqual((decoder.space, decoder.letter), (1000, 400))

    def test_standard_timing(self):
        decoder = Decoder(1000)  # 8 WPM: dot 150 ms is the limit, so use 140
        for char in "HI":
            for symbol in ENCODE[char]:
                decoder.gap(140)
                decoder.press(140)
            decoder.gap(3 * 140)
        decoder.gap(7.2 * 140)
        self.assertEqual(decoder.text, "HI ")

    def test_eight_dots_delete_word(self):
        for dots in (8, 10):
            decoder = Decoder()
            send(decoder, "HI YUO")
            for _ in range(dots):
                decoder.press(80)
            decoder.gap(900)
            self.assertEqual(decoder.text, "HI ")

    def test_long_press_is_a_dash(self):
        self.assertEqual(Decoder().press(2500), "-")

    def test_gap_is_repeatable(self):
        decoder = Decoder()
        decoder.press(80)
        for ms in range(0, 20000, 16):
            decoder.gap(ms)
        self.assertEqual(decoder.text, "E ")

    def test_recorded_keying(self):
        # Down/up times in ms from a real straight key: quick dots, slow pauses.
        times = [
            18086, 18163, 18470, 18548, 18703, 18801, 19793, 20033, 20336, 20558, 20844, 21090,
            22466, 22529, 22825, 22868, 23017, 23082, 24022, 24175, 24529, 24751, 25064, 25355,
        ]
        decoder = Decoder()
        up = None
        for down, released in zip(times[::2], times[1::2]):
            if up is not None:
                decoder.gap(down - up)
            decoder.press(released - down)
            up = released
        decoder.gap(1000)
        self.assertEqual(decoder.text, "SOSO")

    def test_ignores_bounce(self):
        decoder = Decoder()
        self.assertIsNone(decoder.press(8))
        self.assertEqual(decoder.symbols, "")

    def test_unknown(self):
        decoder = Decoder()
        for press in (80, 300, 80, 300, 300, 300):
            decoder.press(press)
        decoder.gap(900)
        self.assertEqual(decoder.text, "#")


if __name__ == "__main__":
    unittest.main()
