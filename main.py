"""Decodes a CAN log: python3 main.py examples/drive.log examples/messages.yaml"""

import argparse
import csv
from collections import defaultdict

import matplotlib.pyplot as plt

from decoder import decode_line, load_messages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", default="examples/drive.log")
    parser.add_argument("messages", nargs="?", default="examples/messages.yaml")
    arguments = parser.parse_args()

    messages = load_messages(arguments.messages)
    readings, unknown = [], 0
    with open(arguments.log) as file:
        for line in file:
            decoded = decode_line(line, messages)
            readings += decoded
            unknown += not decoded

    with open("decoded.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["time", "message", "signal", "value", "unit", "plausible"])
        writer.writerows([r.time, r.message, r.signal, round(r.value, 3), r.unit, r.plausible]
                         for r in readings)
    print(f"Decoded {len(readings)} values, skipped {unknown} unknown messages. Saved decoded.csv")

    start = readings[0].time if readings else 0
    for r in readings:
        if not r.plausible:
            print(f"Warning at {r.time - start:.1f} s: {r.signal} = {r.value:g} {r.unit} is not possible")

    by_signal = defaultdict(list)
    for reading in readings:
        by_signal[reading.signal].append(reading)
    figure, axes = plt.subplots(len(by_signal), 1, figsize=(9, 9), sharex=True, squeeze=False)
    for axis, (name, group) in zip(axes[:, 0], by_signal.items()):
        axis.plot([r.time - start for r in group], [r.value for r in group], color="#1f77b4")
        wrong = [r for r in group if not r.plausible]
        axis.plot([r.time - start for r in wrong], [r.value for r in wrong], "o", color="#d62728")
        axis.set_title(f"{name} {group[0].unit and f'in {group[0].unit}'}", fontsize=10)
    axes[-1, 0].set_xlabel("time in s")
    figure.tight_layout()
    figure.savefig("docs/result.png", dpi=100)
    print("Saved docs/result.png")


if __name__ == "__main__":
    main()
