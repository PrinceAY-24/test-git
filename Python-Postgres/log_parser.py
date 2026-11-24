import hashlib
from datetime import datetime

ALLOWED_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
LEVEL_ALIASES = {"WARN": "WARNING", "ERR": "ERROR", "FATAL": "CRITICAL"}
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"
SEPARATOR = " | "
MAX_RAW_LENGTH = 1000


class LogParseError(Exception):
    """One line could not be turned into a log entry."""


def parse_line(raw_line):
    line = raw_line.strip()

    if "\x00" in line:
        raise LogParseError("contains a NUL (0x00) character")

    parts = line.split(SEPARATOR, 3)
    if len(parts) != 4:
        raise LogParseError(
            f"expected 4 fields separated by '{SEPARATOR}', got {len(parts)}"
        )

    timestamp_text, level_text, service_text, message = [p.strip() for p in parts]

    try:
        logged_at = datetime.strptime(timestamp_text, TIMESTAMP_FORMAT)
    except ValueError:
        raise LogParseError(f"invalid timestamp '{timestamp_text}'")

    level = level_text.upper()
    level = LEVEL_ALIASES.get(level, level)
    if level not in ALLOWED_LEVELS:
        raise LogParseError(f"unknown level '{level_text}'")

    service = service_text.lower()
    if not service:
        raise LogParseError("empty service name")
    if len(service) > 50 or not all(ch.isalnum() or ch in "-_." for ch in service):
        raise LogParseError(f"invalid service name '{service_text}'")

    if not message:
        raise LogParseError("empty message")

    return {
        "logged_at": logged_at,
        "level": level,
        "service": service,
        "message": message,
        "line_hash": hashlib.sha256(line.encode("utf-8")).hexdigest(),
    }


def iter_lines(path):
    """Yield (line_number, kind, payload, raw) for every line in the file.

    kind is 'skip' (blank or comment), 'ok' (payload is an entry dict),
    or 'bad' (payload is the reason, raw is the offending text).
    """
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line_number, raw in enumerate(f, start=1):
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                yield line_number, "skip", None, None
                continue

            try:
                entry = parse_line(raw)
            except LogParseError as error:
                shown = raw.rstrip("\r\n").replace("\x00", "\\x00")[:MAX_RAW_LENGTH]
                yield line_number, "bad", str(error), shown
            else:
                entry["line_number"] = line_number
                yield line_number, "ok", entry, None