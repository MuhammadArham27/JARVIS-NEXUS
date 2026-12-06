"""Bounded, sanitized event journal with async subscriber dispatch."""
import logging
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from enum import Enum

from .policy import identifier
from .store import Store

logger = logging.getLogger(__name__)


class EventKind(str, Enum):
    JOB = "job"
    SECURITY = "security"
    SERVICE = "service"

class Outcome(str, Enum):
    STARTED = "started"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass(frozen=True)
class Event:
    kind: EventKind
    feature: str
    outcome: Outcome

Handler = Callable[[Event], Awaitable[None]]

class EventBus:
    def __init__(self, store: Store, *, known_features: set[str]):
        self.store = store
        self.known_features = frozenset(identifier(v) for v in known_features)
        self.handlers: dict[EventKind, dict[str, Handler]] = {}

    def subscribe(self, kind: EventKind, name: str, handler: Handler):
        key = identifier(name)
        group = self.handlers.setdefault(kind, {})
        if key in group:
            raise ValueError("Duplicate subscriber")
        group[key] = handler

    async def publish(self, event: Event):
        if event.feature not in self.known_features or not isinstance(event.kind, EventKind) or not isinstance(event.outcome, Outcome):
            raise ValueError("Unregistered event")
        with self.store.transaction() as c:
            event_id = c.execute("INSERT INTO events(stamp,kind,feature,outcome) VALUES(?,?,?,?)",
                                 (time.time_ns(),event.kind.value,event.feature,event.outcome.value)).lastrowid
        for name, handler in tuple(self.handlers.get(event.kind, {}).items()):
            try:
                await handler(event)
            except Exception as boundary_error:
                logger.exception("Event subscriber failed; recording dead letter (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
                with self.store.transaction() as c:
                    c.execute("INSERT OR IGNORE INTO dead_letters VALUES(?,?)",(event_id,name))
        return event_id

    def replay(self, limit: int = 100):
        """Read sanitized history; deliberately does not re-execute handlers."""
        if not 1 <= limit <= 1000:
            raise ValueError("Invalid replay limit")
        with self.store.transaction() as c:
            return [dict(r) for r in c.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))]
