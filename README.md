# ogameasure

Driver for SCPI device

## ND 287: measuring sampling intervals

Stop any other process using the encoder first. Match the baud rate to the ND 287
interface setting, then run the example from an environment with ogameasure installed:

```sh
python examples/nd287_sampling.py /dev/ttyUSB0 --baudrate 9600 --output nd287-9600.csv
python examples/nd287_sampling.py /dev/ttyUSB0 --baudrate 115200 --output nd287-115200.csv
```

Change the ND 287's baud rate to 115200 before the second run. The default is
1,000 readings, requested at 20 ms intervals; use `--count` to change the count.
In IPython, the same command works with `%run examples/nd287_sampling.py ...`.
The script reports request intervals and response times (mean, median, P99,
maximum) and counts responses taking more than 20 ms. It saves the host's
monotonic request-start and response-end times (seconds from the beginning) and
the position values to a new CSV file. It never overwrites an existing file.

If a read takes too long, the next request starts without waiting; the recorded
intervals show the delay. A timeout or incomplete response stops the run and
leaves any completed readings in the CSV. Host timestamps do not establish when
the ND 287 measured the position internally. Test the actual device and both axes
before drawing conclusions about a 50 Hz control loop.
