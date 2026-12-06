"""In-process circuit breaker and bounded nonpersistent cache."""
import hashlib
import json
from collections import OrderedDict
from threading import Lock
from time import monotonic


class CircuitOpen(RuntimeError):
    pass

class CircuitBreaker:
    def __init__(self, threshold=3, cooldown=30.0, clock=monotonic):
        if threshold < 1 or cooldown <= 0:
            raise ValueError("Invalid breaker limits")
        self.threshold, self.cooldown, self.clock = threshold,cooldown,clock
        self.failures, self.opened_at, self.probe = 0,None,False
        self.lock = Lock()

    def call(self, fn, *args, **kwargs):
        with self.lock:
            if self.opened_at is not None:
                if self.clock()-self.opened_at < self.cooldown or self.probe:
                    raise CircuitOpen("Service unavailable")
                self.probe = True
        try:
            result = fn(*args, **kwargs)
        except BaseException:
            with self.lock:
                self.failures += 1
                if self.failures >= self.threshold or self.probe:
                    self.opened_at = self.clock()
                self.probe = False
            raise
        with self.lock:
            self.failures,self.opened_at,self.probe = 0,None,False
        return result

class RequestCache:
    def __init__(self, max_items=64, ttl=60, clock=monotonic):
        if max_items < 1 or ttl <= 0:
            raise ValueError("Invalid cache limits")
        self.max_items,self.ttl,self.clock = max_items,ttl,clock
        self.entries = OrderedDict()
        self.lock = Lock()

    def key(self, model, prompt, params):
        return hashlib.sha256(json.dumps([model,prompt,params],sort_keys=True,separators=(",",":")).encode()).hexdigest()

    def put(self, key, value, *, privacy_safe=False):
        if privacy_safe is not True:
            return
        if not isinstance(value,str) or len(value.encode()) > 65536:
            raise ValueError("Cache accepts bounded text")
        with self.lock:
            self.entries[key]=(self.clock()+self.ttl,value)
            self.entries.move_to_end(key)
            while len(self.entries)>self.max_items:
                self.entries.popitem(last=False)

    def get(self,key):
        with self.lock:
            entry=self.entries.get(key)
            if not entry:
                return None
            if self.clock()>=entry[0]:
                del self.entries[key]
                return None
            self.entries.move_to_end(key)
            return entry[1]

    def clear(self):
        with self.lock:
            self.entries.clear()
