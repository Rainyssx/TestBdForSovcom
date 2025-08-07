LogsScheme = """
DROP TABLE IF EXISTS process_logs;
CREATE TABLE process_logs (
    log_id SERIAL PRIMARY KEY,
    process_name VARCHAR(100) NOT NULL,
    event_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    event_type VARCHAR(10) CHECK (event_type IN ('error', 'warning', 'info')),
    log_text TEXT NOT NULL,
    arg1 TEXT,
    arg2 TEXT,
    arg3 TEXT,
    arg4 TEXT,
    arg5 TEXT
);

CREATE INDEX IF NOT EXISTS idx_process_logs_event_time ON process_logs(event_time);

"""

LogSheduler = """
SELECT cron.schedule(
    'clean-old-logs',
    '0 1 * * *', -- Каждый день в 01:00
    $$DELETE FROM process_logs WHERE event_time < NOW() - INTERVAL '10 days'$$
);
"""
