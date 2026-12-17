import sqlite3
from pathlib import Path
from mcp.server import MCPServer

mcp = MCPServer("TraceMind")

DATA_DIR = Path(__file__).parent.parent / "data"
LOGS_DIR = DATA_DIR / "logs"
DB_PATH = DATA_DIR / "incidents.db"


@mcp.tool()
def search_service_logs(
    service_name: str,
    severity: str = "ERROR",
    limit: int = 5,
) -> str:
    """Search application logs for a specific service filtered by severity level (INFO, WARN, ERROR)."""
    log_file = LOGS_DIR / f"{service_name}.log"

    if not log_file.exists():
        return f"No log file found for service '{service_name}'."

    lines = log_file.read_text(encoding="utf-8").splitlines()
    matched = [line for line in lines if f" {severity.upper()} " in line]

    if not matched:
        return f"No {severity.upper()} logs found for '{service_name}'."

    return "\n".join(matched[-limit:])


@mcp.tool()
def query_past_incidents(
    service_name: str,
    keyword: str = "",
) -> str:
    """Query historical incident tickets for a service, optionally filtered by an error code or keyword."""
    if not DB_PATH.exists():
        return "Incident database not found."

    # Open in strict read-only mode so the AI can never modify or delete data
    conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
    cursor = conn.cursor()

    search_pattern = f"%{keyword}%"
    cursor.execute(
        """
        SELECT id, error_code, root_cause, resolution, occurred_at
        FROM incidents
        WHERE service_name = ?
          AND (error_code LIKE ? OR root_cause LIKE ? OR resolution LIKE ?)
        ORDER BY occurred_at DESC
        """,
        (service_name, search_pattern, search_pattern, search_pattern),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return f"No past incidents found for '{service_name}' matching '{keyword}'."

    results = []
    for inc_id, error_code, root_cause, resolution, occurred_at in rows:
        results.append(
            f"[{inc_id} | {occurred_at}] {error_code}\n"
            f"  Root Cause: {root_cause}\n"
            f"  Resolution: {resolution}"
        )
    return "\n\n".join(results)

if __name__ == "__main__":
    mcp.run()
