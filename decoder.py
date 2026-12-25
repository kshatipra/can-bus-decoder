"""Turns raw CAN bus messages into readable values such as "speed = 50 km/h"."""

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

# A line of a log, as the Linux tool "candump -L" writes it: (time) bus ID#DATA
LOG_LINE = re.compile(r"\((\d+\.\d+)\) (\S+) ([0-9A-Fa-f]+)#((?:[0-9A-Fa-f]{2}){0,8})\s*$")


@dataclass(frozen=True)
class Signal:
    """One value inside a message. The real value is raw * scale + offset."""
    name: str
    start: int            # number of the first bit, counted from 0
    length: int           # number of bits
    scale: float = 1.0
    offset: float = 0.0
    signed: bool = False
    unit: str = ""
    min: float | None = None
    max: float | None = None

    def decode(self, data: bytes) -> float:
        if self.start + self.length > len(data) * 8:
            raise ValueError(f"The message is too short for the signal '{self.name}'")
        # Little endian (also called Intel): the first byte is the smallest part of the number.
        everything = int.from_bytes(data, "little")
        raw = (everything >> self.start) & ((1 << self.length) - 1)  # shift, then cut out
        if self.signed and raw >= 1 << (self.length - 1):
            raw -= 1 << self.length  # two's complement: a leading 1 means negative
        return raw * self.scale + self.offset

    def is_plausible(self, value: float) -> bool:
        return (self.min is None or value >= self.min) and (self.max is None or value <= self.max)


@dataclass(frozen=True)
class Message:
    id: int
    name: str
    signals: tuple[Signal, ...]


@dataclass(frozen=True)
class Reading:
    time: float
    message: str
    signal: str
    value: float
    unit: str
    plausible: bool


def load_messages(path: str | Path) -> dict[int, Message]:
    """Reads the description of all messages from a YAML file."""
    description = yaml.safe_load(Path(path).read_text())
    messages = {}
    for entry in description["messages"]:
        signals = tuple(Signal(**signal) for signal in entry["signals"])
        messages[entry["id"]] = Message(entry["id"], entry["name"], signals)
    return messages


def decode_line(line: str, messages: dict[int, Message]) -> list[Reading]:
    """Decodes one log line. Messages that are not in the description give an empty list."""
    match = LOG_LINE.match(line)
    if match is None:
        raise ValueError(f"Not a CAN log line: {line!r}")
    message = messages.get(int(match[3], 16))
    if message is None:
        return []

    data = bytes.fromhex(match[4])
    readings = []
    for signal in message.signals:
        value = signal.decode(data)
        readings.append(Reading(float(match[1]), message.name, signal.name, value,
                                signal.unit, signal.is_plausible(value)))
    return readings
