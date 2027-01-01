# Morse

Decodes Morse code from a straight key on the Qw/ST connector.

## Wiring

| Qw/ST wire | Signal | Connect to |
| --- | --- | --- |
| Black | GND | One side of the key |
| Blue | SDA, GPIO4 | The other side of the key |
| Yellow | SCL, GPIO5 | Nothing, insulate |
| Red | 3.3 V | Nothing, insulate |

The key must be a bare switch with no voltage of its own.

## Use

- Presses under 150 ms are dots, longer ones are dashes.
- A pause of 0.8 seconds ends the letter (less if the space pause is under 2 seconds).
- A longer pause adds a space. Up and Down set how long, from 1 to 10 seconds.
  The badge remembers it, and it never changes by itself.
- Eight dots delete the last word. Select clears the text.
