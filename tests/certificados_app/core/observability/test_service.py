import pytest

from certificados_app.core.observability.service import LogService
from certificados_app.core.observability.contracts import LogSink

@pytest.fixture
def mock_sink_implementation():
    class SinkImplementation(LogSink):
        def register(self, event):
            return "test"

    return SinkImplementation

class TestService:
    def test_if_raise_value_error_if_sinks_not_a_list(self):
        with pytest.raises(ValueError) as e:
            LogService(
                sinks="not a list"
            )

        assert "sinks" in str(e.value)
        assert "must be a list" in str(e.value)

    def test_if_raise_value_error_if_sinks_not_a_list_of_log_sink_objects(
        self,
        mock_sink_implementation,
    ):
        with pytest.raises(ValueError) as e:
            LogService(
                sinks=["not a log sink", "not a log sink"]
            )

        assert "sinks" in str(e.value)
        assert "must be a list of LogSink objects" in str(e.value)

    def test_sucess_case(
        self,
        mock_sink_implementation
    ):
        sink_object = mock_sink_implementation()
        log_service = LogService(
            sinks=[sink_object]
        )

