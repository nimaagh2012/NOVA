from threading import RLock

from nova.security.audit.models import SecurityAuditEvent


class SecurityAuditLogger:
    """Thread-safe in-memory security audit event logger."""

    def __init__(self, max_events: int = 10_000) -> None:
        if max_events < 1:
            raise ValueError("max_events must be greater than zero")

        self._max_events = max_events
        self._events: list[SecurityAuditEvent] = []
        self._lock = RLock()

    def log(self, event: SecurityAuditEvent) -> None:
        """Store a security audit event."""

        with self._lock:
            self._events.append(event)

            if len(self._events) > self._max_events:
                del self._events[: len(self._events) - self._max_events]

    def get_events(self) -> list[SecurityAuditEvent]:
        """Return a snapshot of all stored events."""

        with self._lock:
            return self._events.copy()

    def get_events_by_type(
        self,
        event_type: str,
    ) -> list[SecurityAuditEvent]:
        """Return events matching a specific event type."""

        with self._lock:
            return [
                event
                for event in self._events
                if event.event_type == event_type
            ]

    def clear(self) -> int:
        """Remove all stored events and return the number removed."""

        with self._lock:
            count = len(self._events)
            self._events.clear()
            return count
