"""Unit tests for the uinput virtual keyboard (phase 3).

These need no /dev/uinput: opener, ioctl and writer are injected, and the
emitted input_event structs are decoded with ``uinput.decode``. A separate
real-device test (``test_uinput_device``) runs only when /dev/uinput can be
opened.
"""

from __future__ import annotations

import os
from typing import Any

import pytest
from linux_computer_use.drivers import uinput
from linux_computer_use.drivers.base import NotSupportedError


def _capture() -> tuple[list[bytes], Any]:
    writes: list[bytes] = []

    def writer(fd: int, data: bytes) -> int:
        writes.append(data)
        return len(data)

    return writes, writer


def _ok_opener(path: str, flags: int) -> int:
    return 1


def _ok_ioctl(fd: int, request: int, arg: Any = 0) -> int:
    return 0


def _failing_create_ioctl(fd: int, request: int, arg: Any = 0) -> int:
    if request == uinput.UI_DEV_CREATE:
        raise OSError("device busy")
    return 0


def test_us_layout_codes() -> None:
    table = uinput.LAYOUTS["us"]
    assert table[ord("a")] == (30, False)   # home row, no shift
    assert table[ord("A")] == (30, True)    # same code, shift
    assert table[ord("q")] == (16, False)   # top letter row
    assert table[ord("Q")] == (16, True)
    assert table[ord("z")] == (44, False)   # bottom letter row
    assert table[ord("Z")] == (44, True)
    assert table[ord(" ")] == (57, False)   # space
    assert table[0xFF0D] == (28, False)     # Return
    assert table[0xFF1B] == (1, False)      # Escape


def test_de_layout_swaps_y_and_z() -> None:
    table = uinput.LAYOUTS["de"]
    assert table[ord("y")] == (44, False)   # physical 'z' key
    assert table[ord("Y")] == (44, True)
    assert table[ord("z")] == (21, False)   # physical 'y' key
    assert table[ord("Z")] == (21, True)
    # Everything else unchanged from US.
    assert table[ord("a")] == (30, False)
    assert table[ord(" ")] == (57, False)


def test_de_layout_is_supported() -> None:
    writes, writer = _capture()
    kb = uinput.UInputKeyboard("de", opener=_ok_opener, ioctl=_ok_ioctl, writer=writer)
    kb.key(ord("y"), pressed=True)
    kb.key(ord("y"), pressed=False)
    kb.close()
    events = uinput.decode(b"".join(writes))
    assert events[:2] == [(1, 44, 1), (0, 0, 0)]
    assert events[2:4] == [(1, 44, 0), (0, 0, 0)]


def test_open_file_not_found_refuses() -> None:
    def raising_open(path: str, flags: int) -> int:
        raise FileNotFoundError()

    with pytest.raises(NotSupportedError, match="doesn't exist"):
        uinput.UInputKeyboard("us", opener=raising_open, ioctl=_ok_ioctl)


def test_open_permission_refuses() -> None:
    def raising_open(path: str, flags: int) -> int:
        raise PermissionError()

    with pytest.raises(NotSupportedError, match="No permission"):
        uinput.UInputKeyboard("us", opener=raising_open, ioctl=_ok_ioctl)


def test_create_ioctl_error_refuses() -> None:
    with pytest.raises(NotSupportedError, match="Could not create"):
        uinput.UInputKeyboard(
            "us", opener=_ok_opener, ioctl=_failing_create_ioctl
        )


def test_press_and_release_emits_events() -> None:
    writes, writer = _capture()
    kb = uinput.UInputKeyboard("us", opener=_ok_opener, ioctl=_ok_ioctl, writer=writer)
    kb.key(ord("a"), pressed=True)
    kb.key(ord("a"), pressed=False)
    kb.close()
    events = uinput.decode(b"".join(writes))
    # key press: EV_KEY code=30 value=1, then SYN; key release: value=0, then SYN.
    assert events[:2] == [(1, 30, 1), (0, 0, 0)]
    assert events[2:4] == [(1, 30, 0), (0, 0, 0)]


def test_uppercase_presses_shift() -> None:
    writes, writer = _capture()
    kb = uinput.UInputKeyboard("us", opener=_ok_opener, ioctl=_ok_ioctl, writer=writer)
    kb.key(ord("A"), pressed=True)
    kb.close()
    events = uinput.decode(b"".join(writes))
    # Shift down (code 42), then 'A' (code 30), then SYN x2.
    assert events[0] == (1, 42, 1)   # shift press
    assert events[1] == (0, 0, 0)    # SYN after shift
    assert events[2] == (1, 30, 1)   # 'A' press
    assert events[3] == (0, 0, 0)    # SYN after 'A'


def test_unknown_character_refuses() -> None:
    writes, writer = _capture()
    kb = uinput.UInputKeyboard("us", opener=_ok_opener, ioctl=_ok_ioctl, writer=writer)
    with pytest.raises(NotSupportedError, match="can't be typed"):
        kb.key(0x00E9, pressed=True)  # é, not in US layout
    kb.close()
    assert not writes, "nothing written before refusal"


def test_closed_keyboard_refuses() -> None:
    writes, writer = _capture()
    kb = uinput.UInputKeyboard("us", opener=_ok_opener, ioctl=_ok_ioctl, writer=writer)
    kb.close()
    with pytest.raises(NotSupportedError, match="was closed"):
        kb.key(ord("a"), pressed=True)
    assert not writes


def test_decode_splits_events() -> None:
    data = uinput._EVENT.pack(1, 2, 1, 30, 1) + uinput._EVENT.pack(3, 4, 0, 0, 0)
    assert uinput.decode(data) == [(1, 30, 1), (0, 0, 0)]


def test_layout_name_off_when_env_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(uinput.ENABLE_ENV, raising=False)
    assert uinput.layout_name() is None


def test_layout_name_returns_value(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(uinput.ENABLE_ENV, "us")
    assert uinput.layout_name() == "us"


def test_layout_name_none_for_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(uinput.ENABLE_ENV, "")
    assert uinput.layout_name() is None


@pytest.mark.skipif(
    not os.access("/dev/uinput", os.R_OK | os.W_OK),
    reason="/dev/uinput can't be opened",
)
def test_uinput_device_can_be_created() -> None:
    """Real-device test: create and close a uinput keyboard."""
    kb = uinput.UInputKeyboard("us")
    kb.key(ord("a"), pressed=True)
    kb.key(ord("a"), pressed=False)
    kb.close()
