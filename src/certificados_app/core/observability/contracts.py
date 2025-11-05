from typing import Protocol, runtime_checkable
from certificados_app.core.models import dto_logs


@runtime_checkable
class LogSink(Protocol):
    async def write(self, event: dto_logs.BaseLog) -> None: ...

    