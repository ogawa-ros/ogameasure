import csv
from unittest.mock import Mock

import pytest

from examples import nd287_sampling


def test_record_measures_consecutive_requests(tmp_path, monkeypatch, capsys):
    now = [0.0]
    durations = iter([0.005, 0.025, 0.005])
    device = Mock()

    def read():
        now[0] += next(durations)
        return b"\x0212.5\r\n"

    device.output_position_display_value.side_effect = read
    monkeypatch.setattr(nd287_sampling.ogameasure.HEIDENHAIN, "ND287", lambda *a, **kw: device)
    monkeypatch.setattr(nd287_sampling.time, "monotonic", lambda: now[0])
    output = tmp_path / "measurements.csv"

    nd287_sampling.record("port", count=3, output=output)

    with output.open() as f:
        rows = list(csv.DictReader(f))
    assert [float(row["start_s"]) for row in rows] == pytest.approx([0, 0.005, 0.030])
    assert [float(row["position"]) for row in rows] == [12.5] * 3
    report = capsys.readouterr().out
    assert "Request interval > 20 ms: 1/2" in report
    assert "Response time > 20 ms: 1/3" in report
    assert "Average request rate: 66.67 Hz" in report
    device._enc.close.assert_called_once()


def test_incomplete_response_is_not_recorded(tmp_path, monkeypatch):
    device = Mock()
    device.output_position_display_value.return_value = b"12"
    monkeypatch.setattr(nd287_sampling.ogameasure.HEIDENHAIN, "ND287", lambda *a, **kw: device)
    output = tmp_path / "measurements.csv"

    with pytest.raises(TimeoutError):
        nd287_sampling.record("port", count=2, output=output)
    assert len(output.read_text().splitlines()) == 1
    device._enc.close.assert_called_once()
