import csv
from unittest.mock import Mock

import pytest

from examples import nd287_sampling


def test_record_tracks_intervals_and_overruns(tmp_path, monkeypatch, capsys):
    now = [0.0]
    durations = iter([0.005, 0.025, 0.005])
    device = Mock()

    def read():
        now[0] += next(durations)
        return b"\x0212.5\r\n"

    device.output_position_display_value.side_effect = read
    monkeypatch.setattr(nd287_sampling.ogameasure.HEIDENHAIN, "ND287", lambda *a, **kw: device)
    monkeypatch.setattr(nd287_sampling.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(nd287_sampling.time, "sleep", lambda delay: now.__setitem__(0, now[0] + delay))
    output = tmp_path / "measurements.csv"

    nd287_sampling.record("port", count=3, output=output)

    with output.open() as f:
        rows = list(csv.DictReader(f))
    assert [float(row["start_s"]) for row in rows] == pytest.approx([0, 0.020, 0.045])
    assert [float(row["position"]) for row in rows] == [12.5] * 3
    assert "1/3" in capsys.readouterr().out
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
