"""Persistent job metadata, bounded admission and cooperative cancellation.
Callbacks are registered by application code, not supplied by user/model text.
"""
import logging
from threading import BoundedSemaphore, Event, Lock
from uuid import uuid4

from .policy import identifier
from .store import Store

logger = logging.getLogger(__name__)


class JobManager:
    def __init__(self, store: Store, handlers: dict, max_concurrent=2):
        self.store = store
        self.handlers = dict(handlers)
        for name in self.handlers:
            identifier(name)
        if not 1 <= max_concurrent <= 32:
            raise ValueError("Invalid concurrency cap")
        self.slots = BoundedSemaphore(max_concurrent)
        self.active: dict[str, Event] = {}
        self.lock = Lock()

    def create(self, kind):
        if kind not in self.handlers:
            raise ValueError("Unregistered job")
        job_id = uuid4().hex
        with self.store.transaction() as c:
            c.execute("INSERT INTO jobs(id,kind,state,progress) VALUES(?,?,'queued',0)", (job_id,kind))
        return job_id

    def status(self, job_id):
        with self.store.transaction() as c:
            row = c.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
            return dict(row) if row else None

    def cancel(self, job_id):
        with self.lock:
            signal = self.active.get(job_id)
            if signal:
                signal.set()
            with self.store.transaction() as c:
                c.execute("UPDATE jobs SET state='cancelled' WHERE id=? AND state='queued'", (job_id,))

    def run(self, job_id):
        if not self.slots.acquire(blocking=False):
            raise RuntimeError("Job capacity reached")
        signal = Event()
        claimed = False
        try:
            with self.lock:
                with self.store.transaction() as c:
                    row = c.execute("SELECT kind FROM jobs WHERE id=? AND state='queued'",(job_id,)).fetchone()
                    if not row:
                        raise ValueError("Job is not queued")
                    handler = self.handlers[row["kind"]]
                    c.execute("UPDATE jobs SET state='running',attempts=attempts+1 WHERE id=?", (job_id,))
                self.active[job_id] = signal
                claimed = True
            def progress(value):
                if signal.is_set():
                    raise InterruptedError("Job cancelled")
                if not isinstance(value,int) or not 0 <= value <= 100:
                    raise ValueError("Invalid progress")
                with self.store.transaction() as c:
                    c.execute("UPDATE jobs SET progress=? WHERE id=? AND state='running'", (value,job_id))
            try:
                handler(signal, progress)
                state = "cancelled" if signal.is_set() else "completed"
            except Exception as boundary_error:
                logger.exception("Registered job failed; recording terminal state (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
                state = "cancelled" if signal.is_set() else "failed"
            with self.store.transaction() as c:
                c.execute("UPDATE jobs SET state=?,progress=CASE WHEN ?='completed' THEN 100 ELSE progress END WHERE id=?", (state,state,job_id))
            return state
        finally:
            if claimed:
                with self.lock:
                    self.active.pop(job_id,None)
            self.slots.release()

    def retry(self, job_id):
        with self.store.transaction() as c:
            return c.execute("UPDATE jobs SET state='queued',progress=0 WHERE id=? AND state IN ('failed','cancelled')", (job_id,)).rowcount == 1
