"""Count open items in a fictional support queue."""
import argparse
import csv
import sys


def count_open(source):
    rows = csv.reader(source, strict=True)
    header = next(rows, [])
    if not header:
        raise ValueError("The CSV file is empty or has no header.")
    if header.count("status") != 1:
        raise ValueError("The CSV header must contain exactly one 'status' column.")
    status_index = header.index("status")
    total = 0
    for row in rows:
        if len(row) != len(header):
            raise ValueError(f"Line {rows.line_num} has the wrong number of fields.")
        total += row[status_index] == "open"
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="path to a UTF-8 CSV file")
    args = parser.parse_args()
    try:
        with open(args.path, encoding="utf-8-sig", newline="") as source:
            total = count_open(source)
    except OSError:
        print("Cannot read the file. Check the path and read permissions.", file=sys.stderr)
        return 1
    except UnicodeError:
        print("The CSV file must use UTF-8 encoding.", file=sys.stderr)
        return 1
    except csv.Error as error:
        print(f"Invalid CSV format: {error}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    print("Open items:", total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
