from unittest.mock import patch

from ogameasure.device.HEIDENHAIN import ND287


def test_nd287_baudrate():
    with patch("serial.Serial") as serial:
        ND287("/dev/ttyUSB0")
        serial.assert_called_with(
            "/dev/ttyUSB0", baudrate=9600, parity="E", stopbits=2, bytesize=7, timeout=None
        )
        ND287("/dev/ttyUSB0", baudrate=115200, timeout=1)
        serial.assert_called_with(
            "/dev/ttyUSB0", baudrate=115200, parity="E", stopbits=2, bytesize=7, timeout=1
        )
