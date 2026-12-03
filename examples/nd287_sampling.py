"""Record ND 287 position readings and host-side timing to a CSV file."""

import argparse
import csv
import time

import numpy as np
import ogameasure


def record(port, baudrate=9600, count=1000, period=0.020, output="nd287.csv"):
    if count < 2 or period <= 0:
        raise ValueError("count must be at least 2 and period must be positive")

    enc = ogameasure.HEIDENHAIN.ND287(port, baudrate=baudrate, timeout=1)
    starts, durations = [], []
    try:
        # Exclusive creation prevents accidentally overwriting a previous measurement.
        with open(output, "x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["start_s", "end_s", "position"])
            origin = time.monotonic()
            deadline = origin
            for _ in range(count):
                time.sleep(max(0, deadline - time.monotonic()))
                start = time.monotonic()
                raw = enc.output_position_display_value()
                end = time.monotonic()
                if not raw.endswith(b"\n"):
                    raise TimeoutError(f"Incomplete ND 287 response: {raw!r}")
                position = float(raw.strip(b"\x02\x00\r\n").decode())
                writer.writerow([start - origin, end - origin, position])
                starts.append(start)
                durations.append(end - start)
                deadline = max(deadline + period, end)
    finally:
        enc._enc.close()

    intervals = np.diff(starts) * 1000
    durations_ms = np.asarray(durations) * 1000
    for name, values in (("Request interval", intervals), ("Response time", durations_ms)):
        print(f"{name} [ms]: mean={np.mean(values):.3f}, median={np.median(values):.3f}, "
              f"p99={np.percentile(values, 99):.3f}, max={np.max(values):.3f}")
    print(f"Response time > {period * 1000:g} ms: {np.count_nonzero(durations_ms > period * 1000)}/{count}")
    print(f"Saved {count} readings to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", help="ND 287 serial port")
    parser.add_argument("--baudrate", type=int, default=9600)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--output", default="nd287.csv")
    args = parser.parse_args()
    record(args.port, baudrate=args.baudrate, count=args.count, output=args.output)
