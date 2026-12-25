import pytest

from decoder import Message, Signal, decode_line, load_messages


def test_first_byte_is_the_smallest():
    assert Signal("speed", start=0, length=16).decode(bytes([0x10, 0x02])) == 0x0210


def test_cuts_out_bits_in_the_middle():
    # 0xB4 is 1011 0100 in binary. Bits 2 to 5 are 1101, which is 13.
    assert Signal("middle", start=2, length=4).decode(bytes([0xB4])) == 0b1101


def test_scale_and_offset():
    assert Signal("temperature", 0, 8, scale=0.5, offset=-40).decode(bytes([100])) == 10.0


def test_negative_numbers():
    signal = Signal("angle", 0, 8, signed=True)
    assert signal.decode(bytes([0xFF])) == -1
    assert signal.decode(bytes([0x7F])) == 127


def test_rejects_a_message_that_is_too_short():
    with pytest.raises(ValueError, match="too short"):
        Signal("speed", 0, 16).decode(bytes([1]))


def test_decodes_a_log_line_and_marks_impossible_values():
    messages = {0x123: Message(0x123, "engine", (Signal("temperature", 0, 8, unit="°C", max=120),))}
    reading, = decode_line("(12.500000) can0 123#C8", messages)
    assert (reading.time, reading.value, reading.plausible) == (12.5, 200, False)


def test_unknown_messages_are_skipped_but_broken_lines_are_not():
    assert decode_line("(12.500000) can0 7FF#00", {}) == []
    with pytest.raises(ValueError, match="Not a CAN log line"):
        decode_line("hello", {})


def test_example_description_can_be_loaded():
    messages = load_messages("examples/messages.yaml")
    assert messages[0x200].signals[2].signed
