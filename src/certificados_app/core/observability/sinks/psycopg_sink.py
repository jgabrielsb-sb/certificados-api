import json
import psycopg
from datetime import datetime, timezone

from certificados_app.api.v1.models import dto_logs
from ..contracts import LogSink

class PsycopgEventSink(LogSink):
    def __init__(self, dsn: str, table_name: str):
        if not isinstance(dsn, str):
            raise ValueError("dsn must be a str")

        if not isinstance(table_name, str):
            raise ValueError("table_name must be a str")

        self.dsn = dsn
        self.table_name = table_name

    def write(self, event: dto_logs.BaseLog) -> None:
        payload = event.model_dump(mode="json")
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                f"""
                INSERT INTO {self.table_name}
                (timestamp, facility, event_name, level, message, status, details, result, request_id, created_at, updated_at)
                VALUES (%(timestamp)s, %(facility)s, %(event_name)s, %(level)s, %(message)s, %(status)s,
                        %(details)s::jsonb, %(result)s::jsonb, %(request_id)s, %(created_at)s, %(updated_at)s)
                """,
                {
                    **payload,
                    "details": json.dumps(payload.get("details") or {}),
                    "result": json.dumps(payload.get("result") or None),
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc),
                }
            )

