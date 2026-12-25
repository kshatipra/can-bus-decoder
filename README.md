# CAN bus decoder

The control units in a car talk over the CAN bus. A recorded message looks like this:

```
(1700000014.000000) can0 200#F411C500
```

This program turns it into something readable: speed 50 km/h, brake pressed, steering angle 19.7°.

![Decoded signals of a short drive](docs/result.png)

The red dot is a coolant temperature of 200 °C. That can't be right, so the program prints a warning.

## Run it

```
pip install -r requirements.txt
python3 main.py
```

It reads `examples/drive.log`, writes `decoded.csv` and draws the plot. Tests: `pytest`

## How it works

A message has an ID and up to 8 bytes. What the bits mean is described in `examples/messages.yaml`:

```yaml
- {name: vehicle_speed, start: 0, length: 12, scale: 0.1, unit: km/h, min: 0, max: 250}
```

So: take 12 bits starting at bit 0 and multiply by 0.1. Values are packed like this to save space, and 12 bits are enough for speeds up to 409.5 km/h.

`Signal.decode` in `decoder.py` does this in three steps. It reads all bytes as one big number, shifts it to the right until the signal starts at bit 0, and cuts off everything above. Negative numbers (steering to the right) need one more step, because they are stored as two's complement.

## Limits

Real cars use DBC files instead of YAML, and some signals are stored in big-endian order, which isn't supported here. For real work there is the library [cantools](https://github.com/cantools/cantools). The car and the drive are made up.
