import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "incidents.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS incidents (
    id TEXT PRIMARY KEY,
    service_name TEXT NOT NULL,
    error_code TEXT NOT NULL,
    root_cause TEXT NOT NULL,
    resolution TEXT NOT NULL,
    occurred_at TEXT NOT NULL
)
""")

sample_incidents = [
    (
        "INC-101",
        "payment-service",
        "ERR_REDIS_TIMEOUT_504",
        "Redis cluster memory reached 98% due to missing TTL on session lock keys.",
        "Flushed stale lock keys and enforced a 60-second TTL on all payment locks.",
        "2026-10-14",
    ),
    (
        "INC-102",
        "payment-service",
        "ERR_DB_POOL_EXHAUSTED",
        "Unclosed PostgreSQL connections during sudden checkout traffic spike.",
        "Increased HikariCP max pool size from 10 to 30 and added a 3-second connection timeout.",
        "2026-11-02",
    ),
    (
        "INC-103",
        "auth-service",
        "ERR_JWT_KEY_ROTATION",
        "Public key cache was not invalidated after scheduled signing key rotation.",
        "Restarted auth-service pods and enabled automatic JWKS cache refresh every 15 minutes.",
        "2026-11-19",
    ),
]

cursor.executemany(
    "INSERT OR REPLACE INTO incidents VALUES (?, ?, ?, ?, ?, ?)",
    sample_incidents,
)

conn.commit()
conn.close()
print(f"Database created at {DB_PATH}")
