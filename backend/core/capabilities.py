"""Passive dependency discovery: does not start services or touch sensors."""
import sys
from importlib.util import find_spec
from shutil import which


def discover():
    commands = ("ollama","ffmpeg","tesseract","docker","git","code")
    modules = ("sounddevice","vosk","cv2","psutil","mediapipe","ultralytics","faster_whisper")
    return {"python":sys.version.split()[0],
            "commands":{name: "DETECTED" if which(name) else "NOT CONFIGURED" for name in commands},
            "packages":{name: "DETECTED" if find_spec(name) else "NOT CONFIGURED" for name in modules},
            "hardware":{name:"NOT-VERIFIABLE" for name in ("camera","microphone","gpu","serial")},
            "ollama_models":"NOT VERIFIED"}
