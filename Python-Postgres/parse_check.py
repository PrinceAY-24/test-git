from log_parser import iter_lines

for line_number, kind, payload, raw in iter_lines("sample.log"):
    if kind == "ok":
        print(f"{line_number:>3}  OK     {payload['level']:<8} {payload['service']:<12} {payload['message']}")
    elif kind == "bad":
        print(f"{line_number:>3}  BAD    {payload}")
    else:
        print(f"{line_number:>3}  skip")