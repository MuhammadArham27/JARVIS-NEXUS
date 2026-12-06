"""Isolated completion and signed-release regression cases from legacy suites."""
import base64
import hashlib
import json
import wave
import zipfile

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from backend import memory
from backend import nexus_complete as complete
from backend import nexus_completion_plus as plus
from backend import nexus_eclipse as eclipse
from backend import nexus_finish as finish
from backend import nexus_release_v19 as updates
from backend import nexus_titan as titan


@pytest.fixture
def isolated_release(tmp_path, monkeypatch):
    ws = tmp_path / "workspace"
    ws.mkdir()
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setenv("JARVIS_WORKSPACE", str(ws))
    monkeypatch.setattr(memory, "DB_PATH", data / "legacy.db")
    monkeypatch.setattr(memory, "DATA_DIR", data)
    for mod in (eclipse, titan, complete):
        monkeypatch.setattr(mod, "DATA", data)
        monkeypatch.setattr(mod, "DB", data / (mod.__name__.split(".")[-1] + ".db"))
    monkeypatch.setattr(plus, "ROOT", tmp_path)
    monkeypatch.setattr(plus, "EXPORTS", data / "exports")
    monkeypatch.setattr(plus, "_VOICE_CHALLENGES", {})
    monkeypatch.setattr(updates, "STAGES", data / "stages")
    monkeypatch.setattr(updates, "BACKUPS", data / "backups")
    monkeypatch.setattr(finish, "DB", data / "workflow.db")
    return ws, data


def req(client, method, route, body=None, status=200, headers=None):
    kwargs = {} if body is None else {"json": body}
    response = client.request(method, "/nexus/" + route, headers=headers, **kwargs)
    assert response.status_code == status, (route, response.status_code, response.text[:300])
    return response.json()


def wav_file(path):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setframerate(16000)
        f.setsampwidth(2)
        f.writeframes(bytes(32000))


def test_completion_audio(client, isolated_release):
    ws, _ = isolated_release
    wav = ws / "synthetic.wav"
    wav_file(wav)
    assert req(client, "GET", "completion/status")["biometric_authorization"] == "disabled_by_design"
    assert req(client, "GET", "completion/sync/status")["stored_ciphertext_only"]
    body = {"path": str(wav)}
    req(client, "POST", "completion/audio/inspect", body, 403)
    assert req(client, "POST", "completion/audio/inspect", {**body, "confirmed": True})["duration_seconds"] == 1
    outsider = ws.parent / "outside.wav"
    wav_file(outsider)
    req(client, "POST", "completion/audio/inspect", {"path": str(outsider), "confirmed": True}, 403)
    req(client, "POST", "completion/audio/diarize", {**body, "confirmed": True}, 503)
    req(client, "POST", "completion/audio/similarity", {"reference": str(wav), "sample": str(wav)}, 403)
    wav.write_bytes(b"not a wave file")
    req(client, "POST", "completion/audio/inspect", {**body, "confirmed": True}, 400)


def test_preferences(client, isolated_release):
    base = "completion-plus"
    assert req(client, "GET", base + "/status")["version"] == "15.3"
    assert req(client, "GET", base + "/preferences")["items"] == []
    body = {"key": "theme", "value": "cyan"}
    req(client, "POST", base + "/preferences", body, 403)
    req(client, "POST", base + "/preferences", {**body, "confirmed": True})
    assert req(client, "GET", base + "/preferences")["items"][0]["value"] == "cyan"
    for key, value in (("airgap", "0"), ("theme", "invalid"), ("voice_speed", "nan"), ("reduced_motion", "maybe")):
        req(client, "POST", base + "/preferences", {"key": key, "value": value, "confirmed": True}, 400)


def test_encrypted_bundle_roundtrip(client, isolated_release, monkeypatch):
    _ws, data = isolated_release
    password = "synthetic-only-passphrase"
    assert memory.save_memory("QA synthetic note")["ok"]
    assert eclipse.memory_add("coding", "QA compartment note", confirmed=True)["ok"]
    plus.preference_set("theme", "cyan", True)
    base = "completion-plus/sync/"
    req(client, "POST", base + "export", {"passphrase": password}, 403)
    bundle = req(client, "POST", base + "export", {"passphrase": password, "confirmed": True})
    assert bundle["legacy_memories"] == 1 and bundle["compartment_memories"] == 1
    from pathlib import Path
    assert b"QA synthetic note" not in Path(bundle["path"]).read_bytes()
    body = {"path": bundle["path"], "passphrase": password}
    req(client, "POST", base + "preview", {**body, "passphrase": "wrong-synthetic-passphrase"}, 400)
    preview = req(client, "POST", base + "preview", body)
    assert preview["add_legacy"] == preview["add_compartment"] == 0
    req(client, "POST", base + "import", {**body, "sha256": "0"*64, "confirmed": True}, 403)
    req(client, "POST", base + "import", {**body, "sha256": preview["sha256"]}, 403)
    monkeypatch.setattr(memory, "DB_PATH", data / "other_legacy.db")
    monkeypatch.setattr(eclipse, "DB", data / "other_eclipse.db")
    result = req(client, "POST", base + "import", {**body, "sha256": preview["sha256"], "confirmed": True, "apply_preferences": True})
    assert result["legacy_added"] == result["compartment_added"] == result["preferences_updated"] == 1
    assert req(client, "POST", base + "import", {**body, "sha256": preview["sha256"], "confirmed": True})["legacy_added"] == 0
    with eclipse.db() as c:
        c.execute("UPDATE memories SET content=?", ("Locally edited",))
    assert req(client, "POST", base + "preview", body)["conflicts"] == 1
    assert req(client, "POST", base + "import", {**body, "sha256": preview["sha256"], "confirmed": True})["conflicts_skipped"] == 1


@pytest.mark.parametrize("key,value", [("theme","bogus"),("voice_speed","nan"),("reduced_motion","maybe"),("airgap","0")])
def test_encrypted_invalid_preference(client, isolated_release, key, value):
    ws, _ = isolated_release
    password = "synthetic-only-passphrase"
    salt, nonce = bytes(16), bytes(12)
    content = {"format":"jarvis-sync-15.3","legacy_memories":[{"content":"must not be imported"}],
               "compartment_memories":[],"preferences":[{"key":key,"value":value}]}
    path = ws / "invalid.jvpack"
    path.write_bytes(plus.MAGIC + salt + nonce + AESGCM(plus._key(password,salt)).encrypt(nonce,json.dumps(content).encode(),plus.AAD))
    body = {"path":str(path),"passphrase":password}
    req(client, "POST", "completion-plus/sync/preview", body, 400)
    req(client, "POST", "completion-plus/sync/import", {**body,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"confirmed":True,"apply_preferences":True}, 400)
    assert memory.list_memories() == []


def test_static_package(client, isolated_release):
    ws, _ = isolated_release
    folder = ws / "site"
    folder.mkdir()
    body = {"folder": str(folder), "confirmed": True}
    route = "completion-plus/apps/verify-release"
    req(client, "POST", route, {**body, "confirmed": False}, 403)
    assert not req(client, "POST", route, body)["ok"]
    (folder / "index.html").write_text("<!doctype html><title>QA</title>", encoding="utf-8")
    (folder / "style.css").write_text("body { color: black; }", encoding="utf-8")
    result = req(client, "POST", route, body)
    assert result["verified"] and not result["executed"] and result["files_checked"] == 2
    with zipfile.ZipFile(result["zip"]) as z:
        assert set(z.namelist()) == {"index.html","style.css","jarvis-release-manifest.json"}
    (folder / "private.exe").write_bytes(b"synthetic")
    req(client, "POST", route, body, 400)


def test_voice_challenge_consent(client, isolated_release, monkeypatch):
    route = "completion-plus/voice/challenge"
    req(client, "POST", route, {}, 403)
    challenge = req(client, "POST", route, {"confirmed": True})
    assert len(challenge["spoken_phrase"].split()) == 4
    assert challenge["expires_in_seconds"] == 90
    check = {"challenge_id": challenge["challenge_id"], "reference":"missing.wav","sample":"missing.wav","model_dir":"missing"}
    req(client, "POST", "completion-plus/voice/check", check, 403)
    plus._VOICE_CHALLENGES[challenge["challenge_id"]]["deadline"] = 0
    req(client, "POST", "completion-plus/voice/check", {**check,"confirmed":True}, 400)


def signed_files(ws, entries):
    archive = ws / "change.zip"
    with zipfile.ZipFile(archive, "w") as z:
        for name, content in entries:
            z.writestr(name, content)
    key = Ed25519PrivateKey.generate()
    (ws / "publisher.pub").write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
    fields = {"version":"19.1.0","sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),"filename":archive.name}
    signature = key.sign(b"JARVIS-COMPLETE-UPDATE-V17\n"+json.dumps(fields,sort_keys=True,separators=(",",":")).encode())
    (ws / "manifest.json").write_text(json.dumps({**fields,"signature":base64.b64encode(signature).decode()}), encoding="utf-8")
    return ("manifest.json","change.zip","publisher.pub")


def test_signed_release_roundtrip(client, isolated_release, monkeypatch):
    ws, _ = isolated_release
    target = ws.parent / "installation"
    (target / "backend").mkdir(parents=True)
    old = target / "backend/demo.py"
    old.write_text("old", encoding="utf-8")
    args = signed_files(ws, [("backend/demo.py","new"),("desktop/new.js","const n=1;")])
    with pytest.raises(PermissionError):
        updates.stage_signed(*args, False)
    staged = updates.stage_signed(*args, True)
    ident = staged["id"]
    assert updates.stage_status(ident)["state"] == "staged"
    assert updates.apply_stopped(ident, target, True)["rollback_available"]
    assert old.read_text() == "new"
    old.write_text("user edit", encoding="utf-8")
    with pytest.raises(PermissionError):
        updates.rollback_stopped(ident, target, True)
    old.write_text("new", encoding="utf-8")
    assert updates.rollback_stopped(ident,target,True)["ok"]
    assert old.read_text() == "old"
    assert not (target / "desktop/new.js").exists()


@pytest.mark.parametrize("entries", [[("../outside.txt","x")],[("backend/private/token.txt","x")],[("backend/PRIVATE/token.txt","x")],[("backend/CON.txt","x")],[("backend/a.py.","x")],[("backend/A.py","x"),("backend/a.py","y")]])
def test_signed_release_unsafe_paths(isolated_release, entries):
    ws, _ = isolated_release
    args = signed_files(ws, entries)
    with pytest.raises(PermissionError):
        updates.stage_signed(*args, True)


def test_signed_release_invalid_manifest(isolated_release):
    ws, _ = isolated_release
    args = signed_files(ws, [("backend/demo.py","safe")])
    (ws / "manifest.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        updates.stage_signed(*args, True)


def test_signed_release_tamper(isolated_release):
    ws, _ = isolated_release
    args = signed_files(ws, [("backend/demo.py","safe")])
    staged = updates.stage_signed(*args, True)
    (updates.STAGES / staged["id"] / "payload/backend/demo.py").write_text("tampered")
    with pytest.raises(PermissionError):
        updates.stage_status(staged["id"])


def test_workflow_preview_and_auth(client, isolated_release, monkeypatch):
    assert not req(client,"GET","v19/automation/status")["enabled"]
    assert req(client,"GET","v19/hardware/diagnostic-status")["ok"]
    # Synthetic session only; real desktop actions remain disabled throughout.
    import time
    monkeypatch.setattr(complete,"TOKENS",{"qa-release-session":time.monotonic()+120})
    headers={"X-Jarvis-Session":"qa-release-session"}
    route="v19/automation/preview"
    steps={"steps":[{"action":"open_app","app":"notepad"}]}
    req(client,"POST",route,steps,403)
    reviewed=req(client,"POST",route,steps,headers=headers)
    req(client,"POST","v19/automation/run",{"id":reviewed["id"],"sha256":reviewed["sha256"],"confirmed":True},403,headers)
    req(client,"POST","v19/automation/preview",{"steps":[{"action":"shell","command":"unsafe"}]},403,headers)
    assert req(client,"POST","v19/automation/cancel",headers=headers)["ok"]
    req(client,"GET","v19/update/stage/"+"a"*24,status=400,headers=headers)
