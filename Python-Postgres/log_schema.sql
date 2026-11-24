-- One row per ingest run: an audit trail.
CREATE TABLE IF NOT EXISTS log_ingest_runs (
    run_id         SERIAL PRIMARY KEY,
    source_file    TEXT NOT NULL,
    started_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at    TIMESTAMP,
    status         VARCHAR(10) NOT NULL DEFAULT 'running'
                   CHECK (status IN ('running', 'finished', 'failed')),
    lines_read     INTEGER NOT NULL DEFAULT 0,
    lines_skipped  INTEGER NOT NULL DEFAULT 0,
    rows_valid     INTEGER NOT NULL DEFAULT 0,
    rows_inserted  INTEGER NOT NULL DEFAULT 0,
    rows_duplicate INTEGER NOT NULL DEFAULT 0,
    rows_rejected  INTEGER NOT NULL DEFAULT 0,
    error_message  TEXT
);

-- The clean data: one row per distinct log line.
CREATE TABLE IF NOT EXISTS log_entries (
    entry_id    BIGSERIAL PRIMARY KEY,
    logged_at   TIMESTAMP NOT NULL,
    level       VARCHAR(10) NOT NULL
                CHECK (level IN ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')),
    service     VARCHAR(50) NOT NULL,
    message     TEXT NOT NULL,
    line_hash   CHAR(64) NOT NULL UNIQUE,
    source_file TEXT NOT NULL,
    line_number INTEGER NOT NULL,
    run_id      INTEGER NOT NULL REFERENCES log_ingest_runs (run_id),
    ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_log_entries_logged_at
    ON log_entries (logged_at);
CREATE INDEX IF NOT EXISTS idx_log_entries_level_service
    ON log_entries (level, service);

-- The "reject pile": bad lines kept for inspection.
CREATE TABLE IF NOT EXISTS log_rejected_lines (
    reject_id   SERIAL PRIMARY KEY,
    run_id      INTEGER NOT NULL REFERENCES log_ingest_runs (run_id),
    line_number INTEGER NOT NULL,
    raw_line    TEXT NOT NULL,
    reason      TEXT NOT NULL
);