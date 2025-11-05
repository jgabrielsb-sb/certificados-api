import pytest
from datetime import datetime, timezone
import json
from unittest.mock import MagicMock, patch

from certificados_app.core.observability.sinks import PsycopgEventSink
from certificados_app.core.models import dto_logs
from certificados_app.core.enum import Level, Status

class TestPsycopgEventSink:
    def test_if_raises_value_error_if_dsn_not_a_str(self):
        with pytest.raises(ValueError) as e:
            PsycopgEventSink(
                dsn=123,
                table_name="test"
            )
        
        assert "dsn" in str(e.value)
        assert "must be a str" in str(e.value)

    def test_if_raise_value_error_if_table_name_not_a_str(self):
        with pytest.raises(ValueError) as e:
            PsycopgEventSink(
                dsn="test",
                table_name=123
            )

        assert "table_name" in str(e.value)
        assert "must be a str" in str(e.value)

class _CM:  # generic context manager wrapper for cursor/conn
    def __init__(self, obj): self.obj = obj
    def __enter__(self): return self.obj
    def __exit__(self, *args): return False

def make_fake_connect():
    """
    Returns (connect_mock, cursor_mock) so you can assert on cursor.execute(...)
    """
    cursor_mock = MagicMock()
    conn_mock = MagicMock()
    conn_mock.cursor.return_value = _CM(cursor_mock)
    connect_mock = MagicMock(return_value=_CM(conn_mock))
    return connect_mock, cursor_mock

def test_write_inserts_expected_sql_and_params():
    # Arrange
    connect_mock, cursor_mock = make_fake_connect()
    sink = PsycopgEventSink(
        dsn="postgresql://user:pwd@host:5432/db",
        table_name="events"
    )

    # Build a sample event
    event = dto_logs.BaseLog(
        timestamp=datetime(2025, 11, 5, 12, 0, tzinfo=timezone.utc),
        facility="api.controllers",
        event_name="http_request_received",
        level=Level.INFO,
        message="Request received",
        status=Status.SUCCESS,
        details={"status_code": 200, "route": "/api/v1/foo"},
        result=None,
        request_id="1234567890",
    )

    with patch("certificados_app.core.observability.sinks.psycopg_sink.psycopg.connect", connect_mock):
        # Act
        sink.write(event)

    # Assert: connect called with DSN
    connect_mock.assert_called_once_with("postgresql://user:pwd@host:5432/db")

    # Assert: a single INSERT with expected params
    assert cursor_mock.execute.call_count == 1
    sql_arg, params = cursor_mock.execute.call_args.args

    # SQL text contains table and columns (basic check)
    assert "INSERT INTO events" in sql_arg
    assert "(timestamp, facility, event_name, level, message, status, details, result, request_id)" in sql_arg

    # Params: details/result must be JSON-serialized by the sink
    assert params["timestamp"] == "2025-11-05T12:00:00Z"
    assert params["facility"] == "api.controllers"
    assert params["event_name"] == "http_request_received"
    assert params["level"] == Level.INFO.value  # use_enum_values=True
    assert params["status"] == Status.SUCCESS.value
    # details/result are provided as JSON strings
    assert params["details"] == json.dumps({"status_code": 200, "route": "/api/v1/foo"})
    assert params["result"] == json.dumps(None)
    assert params["request_id"] == "1234567890"
