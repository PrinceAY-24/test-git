def parse_file(path):
    rows = []
    bad_lines = []

    with open(path, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue

            parts = [p.strip() for p in line.split(",")]
            if len(parts) != 3:
                bad_lines.append((line_number, line, "expected 3 fields"))
                continue

            code, label, amount_text = parts
            if not code or not label:
                bad_lines.append((line_number, line, "missing code or label"))
                continue

            if amount_text == "":
                amount = None
            else:
                try:
                    amount = float(amount_text)
                except ValueError:
                    bad_lines.append((line_number, line, "amount is not a number"))
                    continue

            rows.append((code, label, amount))

    return rows, bad_lines


if __name__ == "__main__":
    rows, bad_lines = parse_file("sample_data.txt")
    print("Good rows:", len(rows))
    for row in rows:
        print("  ", row)
    print("Bad lines:", len(bad_lines))
    for number, text, reason in bad_lines:
        print(f"   line {number}: {reason} -> {text!r}")