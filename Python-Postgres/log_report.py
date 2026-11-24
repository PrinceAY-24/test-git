from db import fetch_all


def print_table(title, headers, rows):
    print(f"\n{title}")
    if not rows:
        print("  (no rows)")
        return

    widths = []
    for i, header in enumerate(headers):
        longest = max(len(str(row[i])) for row in rows)
        widths.append(max(len(header), longest))

    print("  " + "  ".join(f"{h:<{w}}" for h, w in zip(headers, widths)))
    print("  " + "  ".join("-" * w for w in widths))
    for row in rows:
        print("  " + "  ".join(f"{str(v):<{w}}" for v, w in zip(row, widths)))


def main():
    print_table(
        "Last 5 ingest runs",
        ["run", "file", "status", "read", "inserted", "dupes", "rejected"],
        fetch_all(
            "SELECT run_id, source_file, status, lines_read, rows_inserted, "
            "rows_duplicate, rows_rejected FROM log_ingest_runs "
            "ORDER BY run_id DESC LIMIT 5;"
        ),
    )

    print_table(
        "Entries per level",
        ["level", "entries"],
        fetch_all(
            "SELECT level, COUNT(*) FROM log_entries "
            "GROUP BY level ORDER BY COUNT(*) DESC, level;"
        ),
    )

    print_table(
        "ERROR and CRITICAL entries per service",
        ["service", "entries"],
        fetch_all(
            "SELECT service, COUNT(*) FROM log_entries "
            "WHERE level IN ('ERROR', 'CRITICAL') "
            "GROUP BY service ORDER BY COUNT(*) DESC, service;"
        ),
    )

    print_table(
        "Entries per hour",
        ["hour", "entries"],
        fetch_all(
            "SELECT date_trunc('hour', logged_at), COUNT(*) FROM log_entries "
            "GROUP BY 1 ORDER BY 1 LIMIT 24;"
        ),
    )

    print_table(
        "Latest 5 errors",
        ["logged_at", "service", "message"],
        fetch_all(
            "SELECT logged_at, service, message FROM log_entries "
            "WHERE level IN ('ERROR', 'CRITICAL') "
            "ORDER BY logged_at DESC, entry_id DESC LIMIT 5;"
        ),
    )


if __name__ == "__main__":
    main()