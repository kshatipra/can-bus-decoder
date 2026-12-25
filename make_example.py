"""Writes examples/drive.log: 20 seconds of an invented drive, with one sensor error."""

import math

with open("examples/drive.log", "w") as file:
    for step in range(200):
        time = step * 0.1
        speed = 50 * min(time / 8, 1) if time < 14 else max(50 - (time - 14) * 12, 0)
        engine_speed = 800 + speed * 40
        temperature = 60 + time if step != 120 else 200   # one impossible value
        steering = 30 * math.sin(time / 2)
        brake = 14 <= time and speed > 0

        engine = round(engine_speed / 0.25).to_bytes(2, "little") + bytes([round(temperature) + 40])
        driving = ((round(speed * 10) | brake << 12).to_bytes(2, "little")
                   + round(steering * 10).to_bytes(2, "little", signed=True))
        stamp = f"({1700000000 + time:.6f}) can0"
        file.write(f"{stamp} 100#{engine.hex().upper()}\n{stamp} 200#{driving.hex().upper()}\n")
        if step % 10 == 0:
            file.write(f"{stamp} 7FF#00\n")  # a message that we have no description for
print("Saved examples/drive.log")
