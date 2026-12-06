"""Best-effort local admission control, not an OS sandbox or hard resource quota."""
from contextlib import contextmanager
from threading import BoundedSemaphore


class ResourceGovernor:
    def __init__(self, max_concurrent=2, max_ram_percent=92, max_cpu_percent=95, sample=None):
        if not 1<=max_concurrent<=16:raise ValueError("Invalid concurrency")
        self.slots=BoundedSemaphore(max_concurrent)
        self.ram=max_ram_percent;self.cpu=max_cpu_percent;self.sample=sample
    @contextmanager
    def admission(self):
        if not self.slots.acquire(blocking=False):raise RuntimeError("Resource capacity reached")
        try:
            if self.sample is None:
                import psutil
                usage=(psutil.cpu_percent(interval=None),psutil.virtual_memory().percent)
            else:usage=self.sample()
            if usage[0]>self.cpu or usage[1]>self.ram:raise RuntimeError("Resource pressure")
            yield
        finally:self.slots.release()
