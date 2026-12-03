# log-generator-covid-vaccines-aws-kinesis

Python utility that turns rows from a COVID-19 vaccination CSV into timestamped log files. The original use case is to feed an AWS Kinesis Data Firehose (delivery stream) with incremental batches of records.

The script remembers how far it has read in `LastLine.txt`, so each later run continues after the previous batch. If it reaches the end of the file before fulfilling the requested number of lines, it wraps around to the first data row.

## Dataset

The source CSVs live in `covid-vaccines-dataset/`:

- `country_vaccinations.csv` — default input used by the generator
- `country_vaccinations_by_manufacturer.csv` — additional reference file, not used by the script

The generator first looks for `country_vaccinations.csv` in the current working directory and then in `covid-vaccines-dataset/`. You can also set `COVID_LOG_SOURCE` to an explicit path.

## How to run

```bash
python LogGenerator.py
python LogGenerator.py 250
```

The optional argument is the number of data rows to write (default: 100).

By default, log files are created under `logs/` in the current working directory (this is configurable with `COVID_LOG_DIR`). The previous hard-coded path `/var/log/covidlog/` required elevated permissions on many machines and is no longer the default.

```bash
export COVID_LOG_DIR=/tmp/covid-logs
export COVID_LOG_SOURCE=covid-vaccines-dataset/country_vaccinations.csv
python LogGenerator.py 50
```

## Tests

```bash
python -m unittest tests/test_log_generator.py
```

The tests use temporary files only; they do not require AWS credentials or the full dataset.

## Notes

- The first row of the CSV is treated as a header and is not written to the log.
- The script does not call Kinesis itself; it only produces the log files that a delivery agent can pick up.
- IDE metadata under `.idea/` is kept as-is and is not required to run the generator.
