import argparse
import sys
import time
from pathlib import Path

import psycopg2

from db import execute_change, execute_returning, insert_many
from log_parser import iter_lines

ENTRY_SQL = (
    "INSERT INTO log_entries "
    "(logged_at, level, service, message, line_hash, source_file, line_number, run_id) "
    "VALUES %s ON CONFLICT (line_hash) DO NOTHING RETURNING entry_id;"
)

REJECT_SQL = (
    "INSERT INTO log_rejected_lines (run_id, line_number, raw_line, reason) "
    "VALUES %s RETURNING reject_id;"
)


def new_counts():
    return {
        "read": 0,
        "skipped": 0,
        "valid": 0,
        "inserted": 0,
        "duplicate": 0,
        "rejected": 0,
        "seconds": 0.0,
    }


def start_run(source_file):
    row = execute_returning(
        "INSERT INTO log_ingest_runs (source_file) VALUES (%s) RETURNING run_id;",
        (source_file,),
    )
    return row[0]


def finish_run(run_id, status, counts, error_message):
    execute_change(
        "UPDATE log_ingest_runs SET finished_at = CURRENT_TIMESTAMP, status = %s, "
        "lines_read = %s, lines_skipped = %s, rows_valid = %s, rows_inserted = %s, "
        "rows_duplicate = %s, rows_rejected = %s, error_message = %s "
        "WHERE run_id = %s;",
        (
            status,
            counts["read"],
            counts["skipped"],
            counts["valid"],
            counts["inserted"],
            counts["duplicate"],
            counts["rejected"],
            error_message,
            run_id,
        ),
    )


def flush_batches(entry_rows, reject_rows, counts, dry_run):
    if dry_run:
        return

    if entry_rows:
        inserted = insert_many(ENTRY_SQL, entry_rows)
        counts["inserted"] += len(inserted)
        counts["duplicate"] += len(entry_rows) - len(inserted)

    if reject_rows:
        insert_many(REJECT_SQL, reject_rows)


def print_summary(source_file, run_id, counts, dry_run):
    title = f"Ingest summary: {source_file}"
    if dry_run:
        title += " (DRY RUN, nothing was written)"
    elif run_id is not None:
        title += f" (run {run_id})"
    print(title)

    rows = [
        ("lines read", counts["read"]),
        ("skipped (blank/comment)", counts["skipped"]),
        ("valid", counts["valid"]),
        ("inserted", counts["inserted"]),
        ("duplicates", counts["duplicate"]),
        ("rejected", counts["rejected"]),
    ]
    for label, value in rows:
        print(f"  {label:<26}{value:>8}")
    print(f"  {'time':<26}{counts['seconds']:>7.2f}s")


def ingest_file(path, batch_size=1000, dry_run=False):
    source_file = path.name
    counts = new_counts()
    run_id = None if dry_run else start_run(source_file)

    entry_rows = []
    reject_rows = []
    status = "failed"
    error_message = None
    started = time.perf_counter()

    try:
        for line_number, kind, payload, raw in iter_lines(path):
            counts["read"] += 1

            if kind == "skip":
                counts["skipped"] += 1

            elif kind == "ok":
                counts["valid"] += 1
                entry_rows.append(
                    (
                        payload["logged_at"],
                        payload["level"],
                        payload["service"],
                        payload["message"],
                        payload["line_hash"],
                        source_file,
                        line_number,
                        run_id,
                    )
                )

            else:
                counts["rejected"] += 1
                reject_rows.append((run_id, line_number, raw, payload))
                if dry_run and counts["rejected"] <= 10:
                    print(f"  rejected line {line_number}: {payload}")

            if len(entry_rows) >= batch_size or len(reject_rows) >= batch_size:
                flush_batches(entry_rows, reject_rows, counts, dry_run)
                entry_rows = []
                reject_rows = []

        flush_batches(entry_rows, reject_rows, counts, dry_run)
        status = "finished"

    except Exception as error:
        error_message = str(error)
        raise

    finally:
        if run_id is not None:
            finish_run(run_id, status, counts, error_message)

    counts["seconds"] = time.perf_counter() - started
    print_summary(source_file, run_id, counts, dry_run)
    return counts


def main():
    parser = argparse.ArgumentParser(
        description="Load a text log file into PostgreSQL."
    )
    parser.add_argument("path", help="path to the log file")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=1000,
        help="rows saved per database batch (default: 1000)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="read and check the file, but write nothing to the database",
    )
    args = parser.parse_args()

    if args.batch_size < 1:
        parser.error("--batch-size must be at least 1")

    path = Path(args.path)
    if not path.is_file():
        print(f"File not found: {path}")
        sys.exit(2)

    try:
        ingest_file(path, args.batch_size, args.dry_run)
    except RuntimeError as error:
        print("Configuration problem:", error)
        sys.exit(2)
    except psycopg2.OperationalError as error:
        print("Cannot reach the database. Check PostgreSQL and your .env file.")
        print("Details:", str(error).strip())
        sys.exit(2)
    except psycopg2.Error as error:
        print("Database error:", str(error).strip())
        sys.exit(1)


if __name__ == "__main__":
    main()