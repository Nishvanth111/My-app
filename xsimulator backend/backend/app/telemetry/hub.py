from datetime import datetime, timezone
from fastapi import WebSocket


class TelemetryHub:
    def __init__(self) -> None:
        self.active_sockets: set[WebSocket] = set()
        self.last_seen: dict[str, datetime] = {}
        self.gap_count: int = 0

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.active_sockets.add(ws)

    def disconnect(self, ws: WebSocket) -> None:
        self.active_sockets.discard(ws)

    def record_source(self, source_id: str, ts: datetime, max_gap_seconds: float = 30.0) -> bool:
        prev = self.last_seen.get(source_id)
        gap_detected = False
        if prev is not None and (ts - prev).total_seconds() > max_gap_seconds:
            gap_detected = True
            self.gap_count += 1
        self.last_seen[source_id] = ts
        return gap_detected

    async def broadcast(self, payload: dict) -> None:
        stale: list[WebSocket] = []
        for ws in self.active_sockets:
            try:
                await ws.send_json(payload)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect(ws)

    def status(self) -> dict:
        return {
            "connected_clients": len(self.active_sockets),
            "tracked_sources": len(self.last_seen),
            "gap_events": self.gap_count,
            "as_of": datetime.now(timezone.utc).isoformat(),
        }


telemetry_hub = TelemetryHub()
