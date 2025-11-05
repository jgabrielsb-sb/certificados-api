from typing import List
from certificados_app.core.models import dto_logs

from .contracts import LogSink

class LogService:
    def __init__(self, sinks: List[LogSink]):
        if not isinstance(sinks, List):
            raise ValueError("sinks must be a list")

        if not all(isinstance(sink, LogSink) for sink in sinks):
            raise ValueError("sinks must be a list of LogSink objects")

        self.sinks = sinks

    async def register(self, event: dto_logs.BaseLog):
        for sink in self.sinks:
            try:
                await sink.write(event)
            except Exception as e:
                print("Error registering log: ", e)

