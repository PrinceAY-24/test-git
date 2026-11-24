import random
import sys
from datetime import datetime, timedelta

LEVELS = ["DEBUG", "INFO", "INFO", "INFO", "INFO", "WARNING", "ERROR", "CRITICAL"]
SERVICES = ["auth", "payments", "search", "api-gateway", "scheduler"]
MESSAGES = [
    "Request handled in {n} ms",
    "Cache hit ratio {n}",
    "Retrying operation, attempt {n}",
    "Connection pool at {n} percent",
    "User {n} signed in",
    "Timeout talking to upstream after {n} s",
]


def good_line(moment):
    level = random.choice(LEVELS)
    service = random.choice(SERVICES)
    message = random.choice(MESSAGES).format(n=random.randint(1, 999))
    return f"{moment:%Y-%m-%d %H:%M:%S} | {level} | {service} | {message}"


def bad_line(moment):
    return random.choice(
        [
            "garbage line without any structure",
            f"{moment:%Y-%m-%d %H:%M:%S} | TRACE | auth | unknown level",
            "not-a-date | INFO | auth | bad timestamp",
            f"{moment:%Y-%m-%d %H:%M:%S} | INFO | auth",
        ]
    )


def main():
    total = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    random.seed(42)
    moment = datetime(2026, 11, 1, 0, 0, 0)
    lines = ["# generated test log"]

    for _ in range(total):
        moment += timedelta(seconds=random.randint(0, 3))
        roll = random.random()
        if roll < 0.01:
            lines.append(bad_line(moment))
        elif roll < 0.03:
            lines.append(lines[-1])
        elif roll < 0.04:
            lines.append("")
        else:
            lines.append(good_line(moment))

    with open("big.log", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Wrote big.log with {len(lines)} lines.")


if __name__ == "__main__":
    main()