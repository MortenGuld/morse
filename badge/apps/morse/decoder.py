"""Turns key-down/key-up times into text. Plain Python, so it also runs on a computer."""

CODE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
    ".-.-": "Æ", "---.": "Ø", ".--.-": "Å",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
    ".-.-.-": ".", "--..--": ",", "..--..": "?", "-.-.--": "!", "-..-.": "/",
    "-....-": "-", "-...-": "=", ".--.-.": "@", "---...": ":", ".-.-.": "+",
}

MIN_PRESS = 20  # ms; shorter contacts are bounce, not keying
DASH = 150  # ms; presses at least this long are dashes
LETTER = 800  # ms; longest pause needed to end a letter
SPACES = (1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000, 10000)  # ms
ERROR = "." * 8


class Decoder:
    """Fixed timing: a short pause ends a letter, a pause of `space` ms ends a word."""

    def __init__(self, space=3000):
        self.space = space if space in SPACES else 3000
        self.symbols = ""
        self.text = ""

    @property
    def letter(self):
        """Pause that ends a letter; shrinks with the word pause at high speed."""
        return min(LETTER, self.space * 2 // 5)

    def change_space(self, step):
        i = SPACES.index(self.space) + step
        self.space = SPACES[max(0, min(len(SPACES) - 1, i))]

    @property
    def preview(self):
        """The letter the current dots and dashes would make."""
        return CODE.get(self.symbols, "?") if self.symbols else ""

    @property
    def wants_space(self):
        return bool(self.text) and not self.symbols and self.text[-1] != " "

    def press(self, duration):
        """The key was held for `duration` ms. Returns '.', '-' or None."""
        if duration < MIN_PRESS:
            return None
        symbol = "." if duration < DASH else "-"
        self.symbols += symbol
        return symbol

    def gap(self, duration):
        """The key has been up for `duration` ms. Safe to call repeatedly."""
        if self.symbols and duration >= self.letter:
            if self.symbols.startswith(ERROR) and "-" not in self.symbols:
                self.delete_word()
            else:
                self.text += CODE.get(self.symbols, "#")
            self.symbols = ""
        if self.wants_space and duration >= self.space:
            self.text += " "

    def delete_word(self):
        text = self.text.rstrip()
        self.text = text[:text.rfind(" ") + 1]

    def clear(self):
        self.symbols = ""
        self.text = ""
