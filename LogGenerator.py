"""Generate COVID-19 vaccination log chunks for an AWS Kinesis delivery stream.

Each run copies the next batch of rows from the source CSV into a timestamped
log file and stores the last processed line number in a placeholder file so
the following run can resume where the previous one stopped.

Usage:
    python LogGenerator.py [num_lines]

Environment:
    COVID_LOG_SOURCE   Optional path to the source CSV.
    COVID_LOG_DIR      Directory for the generated log files (default: logs).
"""

import csv
import os
import sys
import time

PLACEHOLDER_FILE = "LastLine.txt"
DEFAULT_SOURCE_CANDIDATES = (
    "country_vaccinations.csv",
    os.path.join("covid-vaccines-dataset", "country_vaccinations.csv"),
)
DEFAULT_LOG_DIR = "logs"


def resolve_source_path(source_data=None):
    """Return the first source CSV path that exists, or the first candidate."""
    if source_data:
        return source_data
    env_path = os.environ.get("COVID_LOG_SOURCE")
    if env_path:
        return env_path
    for candidate in DEFAULT_SOURCE_CANDIDATES:
        if os.path.isfile(candidate):
            return candidate
    return DEFAULT_SOURCE_CANDIDATES[0]


def get_line_count(source_data):
    """Return the number of lines in the source file, excluding a trailing count of 0 for an empty file."""
    with open(source_data, encoding="latin-1") as handle:
        line_count = -1
        for line_count, _ in enumerate(handle):
            pass
    return max(line_count, 0)


def make_log(start_line, num_lines, source_data, dest_data, append=False):
    """Write up to num_lines CSV rows after start_line into dest_data.

    The header row is skipped. Returns the number of data rows written.
    """
    parent = os.path.dirname(dest_data)
    if parent:
        os.makedirs(parent, exist_ok=True)

    mode = "a" if append else "w"
    with open(source_data, "r", encoding="latin-1") as csvfile:
        with open(dest_data, mode, encoding="utf-8", newline="") as dstfile:
            reader = csv.reader(csvfile)
            writer = csv.writer(dstfile)
            next(reader, None)  # skip header
            input_row = 0
            lines_written = 0
            for row in reader:
                input_row += 1
                if input_row > start_line:
                    writer.writerow(row)
                    lines_written += 1
                    if lines_written >= num_lines:
                        break
            return lines_written


def read_start_line(placeholder=PLACEHOLDER_FILE):
    """Read the resume position from the placeholder file, or 0 if it is missing."""
    try:
        with open(placeholder, "r", encoding="utf-8") as handle:
            for line in handle:
                return int(line)
    except (OSError, ValueError):
        return 0
    return 0


def write_start_line(start_line, placeholder=PLACEHOLDER_FILE):
    """Persist the resume position for the next run."""
    with open(placeholder, "w", encoding="utf-8") as handle:
        handle.write(str(start_line))


def generate_logs(num_lines, source_data=None, log_dir=None, placeholder=PLACEHOLDER_FILE):
    """Write num_lines rows, wrapping to the start of the file if needed."""
    source_data = resolve_source_path(source_data)
    log_dir = log_dir or os.environ.get("COVID_LOG_DIR", DEFAULT_LOG_DIR)
    dest_data = os.path.join(log_dir, time.strftime("%Y%m%d-%H%M%S.log"))

    start_line = read_start_line(placeholder)
    print("Writing " + str(num_lines) + " lines starting at line " + str(start_line) + "\n")

    total_lines_written = 0
    lines_in_file = get_line_count(source_data)

    while total_lines_written < num_lines and lines_in_file > 0:
        lines_written = make_log(
            start_line,
            num_lines - total_lines_written,
            source_data,
            dest_data,
            append=total_lines_written > 0,
        )
        if lines_written == 0:
            # Either the file has no data rows or start_line is at the end.
            if start_line >= lines_in_file:
                start_line = 0
                continue
            break
        total_lines_written += lines_written
        start_line += lines_written
        if start_line >= lines_in_file:
            start_line = 0

    print("Wrote " + str(total_lines_written) + " lines.\n")
    write_start_line(start_line, placeholder)
    return total_lines_written


def main(argv=None):
    argv = sys.argv if argv is None else argv
    num_lines = 100
    if len(argv) > 1:
        num_lines = int(argv[1])
    generate_logs(num_lines)


if __name__ == "__main__":
    main()
