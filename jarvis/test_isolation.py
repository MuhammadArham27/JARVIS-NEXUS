"""Test-only process guards. Not a substitute for an OS sandbox."""
from __future__ import annotations

import importlib.machinery
import os
import socket
import sys
import types
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit


def _internal_socketpair_connect(sock, address, caller):
    """Windows CPython socketpair uses a private, ephemeral loopback listener."""
    fallback = getattr(socket, "_fallback_socketpair", None)
    if os.name != "nt" or fallback is None or caller.f_code is not fallback.__code__:
        return False
    listener = caller.f_locals.get("lsock")
    if listener is None or sock is not caller.f_locals.get("csock"):
        return False
    try:
        return (
            isinstance(address, tuple) and address[0] == "127.0.0.1"
            and address[1] not in {0, 8000, 8010, 8765}
            and listener.getsockname() == address
            and bool(listener.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN))
        )
    except (OSError, IndexError, TypeError):
        return False

def _database_inside(value, root):
    """Accept local SQLite paths/URIs only; never an alternate VFS or remote authority."""
    try:
        raw = os.fsdecode(value)
        if raw == ":memory:":
            return True
        if raw.startswith("file:"):
            uri = urlsplit(raw)
            if uri.scheme != "file" or uri.netloc or uri.fragment:
                return False
            options = parse_qsl(uri.query, keep_blank_values=True, strict_parsing=True)
            if len({k for k, _ in options}) != len(options):
                return False
            if any((k, v) not in {("mode", "ro"), ("mode", "rw"), ("mode", "rwc"),
                                   ("immutable", "1")} for k, v in options):
                return False
            raw = unquote(uri.path, errors="strict")
            if os.name == "nt" and len(raw) >= 3 and raw[0] == "/" and raw[2] == ":":
                raw = raw[1:]
            if raw.startswith(("//", chr(92) * 2)) or chr(0) in raw or not raw:
                return False
        candidate = Path(raw)
        if os.name == "nt" and ":" in str(candidate)[len(candidate.drive):]:
            return False
        return candidate.resolve().is_relative_to(root)
    except (OSError, ValueError, TypeError):
        return False


def install():
    root=Path(os.environ["JARVIS_TEST_ROOT"]).resolve()
    if not (root/".jarvis-test-sandbox").is_file() or Path.cwd().resolve()!=root:
        raise RuntimeError("Refusing to run diagnostics outside the temporary sandbox.")
    def inside(value):
        if isinstance(value,int): return True
        try: return Path(os.fsdecode(value)).resolve().is_relative_to(root)
        except (ValueError,TypeError,OSError): return False
    def guard(event,args):
        if event=="sqlite3.connect" and not _database_inside(args[0], root):
            raise PermissionError("Test database outside sandbox")
        if event=="open" and args[0] is not None:
            mode=args[1] or ""
            flags=args[2] or 0
            if (any(c in mode for c in "wax+") or flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)) and not inside(args[0]):
                raise PermissionError("Test write outside sandbox")
        if event in {"os.remove","os.rmdir","os.mkdir","os.chmod","os.truncate","os.utime"} and args and not inside(args[0]):
            raise PermissionError("Test mutation outside sandbox")
        if event in {"os.rename","os.link","os.symlink"} and not all(inside(x) for x in args[:2]):
            raise PermissionError("Test move/link outside sandbox")
        if event in {"subprocess.Popen","os.system","os.startfile","os.exec","os.posix_spawn"}:
            raise PermissionError("External execution forbidden during backend diagnostics")
        if event in {"socket.connect","socket.bind"}:
            address=args[1]
            if isinstance(address,tuple):
                host,port=address[:2]
                allowed={int(os.environ.get("JARVIS_TEST_PORT","0")),int(os.environ.get("JARVIS_FAKE_OLLAMA_PORT","0"))}
                if event == "socket.connect" and _internal_socketpair_connect(args[0], address, sys._getframe(1)):
                    return
                if host!="127.0.0.1" or port not in allowed or port==8000 or port==8010 or port==8765:
                    raise PermissionError("Network outside test loopback ports forbidden")
            elif isinstance(address,(str,bytes)):
                raise PermissionError("Non-IP socket forbidden")
    sys.addaudithook(guard)
    # Hardware is mocked explicitly; using the mock is distinguishable from hardware success.
    def module(name,attrs):
        m=types.ModuleType(name);m.__spec__=importlib.machinery.ModuleSpec(name,loader=None)
        for k,v in attrs.items():setattr(m,k,v)
        sys.modules[name]=m
    def deny(*args,**kwargs):raise RuntimeError("Real hardware/desktop operation blocked in diagnostic sandbox")
    class FakeModel:
        def __init__(self,*args,**kwargs):pass
    class FakeRecognizer:
        def __init__(self,*args,**kwargs):pass
        def AcceptWaveform(self,*args):return False
        def PartialResult(self):return '{"partial":""}'
        def Result(self):return '{"text":""}'
        def FinalResult(self):return '{"text":""}'
    module("vosk",{"Model":FakeModel,"KaldiRecognizer":FakeRecognizer,"SetLogLevel":lambda *a:None})
    module("sounddevice",{"RawInputStream":deny,"InputStream":deny,"query_devices":lambda *a:[],"default":types.SimpleNamespace(device=(None,None))})
    module("pyautogui",{k:deny for k in ("hotkey","write","press","screenshot","click","moveTo","scroll","keyDown","keyUp","typewrite","size","position")})
    sys.modules["pyautogui"].FAILSAFE=True
    sys.modules["pyautogui"].PAUSE=0
    module("keyboard",{"press":deny,"send":deny,"write":deny})
    module("cv2",{"VideoCapture":deny,"imdecode":deny})
    module("serial",{"Serial":deny})
    import webbrowser
    webbrowser.open=webbrowser.open_new=webbrowser.open_new_tab=deny
    return root
