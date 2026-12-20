# Wiring

One Adafruit QT Py RP2040 reads both fingers of a gripper.
Stock eFlesh 5X boards share I2C addresses, so each finger needs its own I2C bus.

| Finger | Connects to | Arduino bus |
|---|---|---|
| Finger A | QT Py STEMMA QT socket (JST SH) | `Wire1` |
| Finger B | Adafruit 5961 STEMMA QT breakout, wired to the QT Py SDA/SCL pins | `Wire` |

## Breakout wires (4)

| QT Py pin | 5961 pin |
|---|---|
| 3V | VIN |
| GND | GND |
| SDA | SDA |
| SCL | SCL |

- Use **3V**, not 5V.
- Use JST SH 4-pin cables longer than 50 mm to reach from the finger to the tray.
- The boards sit in the tray components-down. Use a right-angle USB-C cable to clear the SO-101 wrist motor.

## Firmware

- One finger: the eFlesh sketch `arduino/5X_eflesh_stream/5X_eflesh_stream.ino` works as is.
- Two fingers on one QT Py: a two-bus version is in progress.
