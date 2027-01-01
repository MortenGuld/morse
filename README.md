# Morse

Write text on the GitHub Universe 2026 badge with a real Morse key.

The key plugs into the badge's I2C connector. The badge shows your dots and
dashes as you send them and turns them into text.

![The app writing HOLLY JOLLY, letter by letter](docs/demo.gif)

*Captured from the badge's own screen, with simulated key presses. The green bar
runs out when a letter is added, and the grey bar when a space is added.*

![The app showing the message HOLLY JOLLY CHRISTMAS](docs/screenshot.png)

## You need

- A GitHub Universe 2026 badge
- A straight Morse key
- A STEMMA QT / Qwiic cable with loose wires at one end

## Wiring

| Cable wire | Signal | Connect to |
| --- | --- | --- |
| Black | Ground | One side of the key |
| Blue | SDA (GPIO4) | The other side of the key |
| Yellow | SCL (GPIO5) | Nothing |
| Red | 3.3 V | Nothing |

> [!WARNING]
> Insulate the red and yellow wires separately. If red touches black, it shorts
> the supply for the screen and sensors, and the badge will not start: the screen
> stays dark and USB disappears. If that happens, unplug the key and the power,
> then separate the wires.

- Use the port marked **I2C**, not **SWD**.
- The key must be a plain switch, not connected to any other equipment or power.

## Install

1. Connect the badge over USB and press **RESET** twice quickly. A drive named
   `BADGER` appears.
2. Copy the `badge/apps/morse` folder into `apps` on that drive.
3. Eject the drive and press **RESET** once.
4. Open **Morse** from the badge menu.

## Use

| On the key | Result |
| --- | --- |
| Short press | Dot |
| Press of 0.15 seconds or more | Dash |
| Pause of 0.8 seconds | Ends the letter |
| Pause of 3 seconds | Adds a space |
| Eight dots | Deletes the last word |

**Up** and **Down** change the pause that makes a space, from 1 to 10 seconds.
Below 2 seconds, the letter pause gets shorter too. **Select** clears the text.

Letters A to Z, Æ, Ø, Å, digits and common punctuation work. Unknown codes show
as `#`. The app makes no sound.

## Tests

The decoder is plain Python and runs on a computer:

```sh
python3 tests/test_decoder.py
```

## License

[MIT](LICENSE)
