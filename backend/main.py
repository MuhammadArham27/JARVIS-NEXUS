import asyncio
import json
import logging
from pathlib import Path
from typing import Any, Literal

import sounddevice as sd
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from vosk import KaldiRecognizer, Model

from backend.agent import run_agent
from backend.automation import (
    open_app,
    open_website,
    run_workflow,
    search_files,
)
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS
from backend.memory import forget_memory, list_memories, search_memories, update_memory

logger = logging.getLogger(__name__)

app = FastAPI(title="JARVIS AI")

# Packaged Electron loads the compiled UI from the same loopback origin as the API.
# This avoids granting broad CORS permission to untrusted file:// pages.
_compiled_ui=Path(__file__).resolve().parent.parent / "desktop" / "dist"
if _compiled_ui.is_dir() and (_compiled_ui / "index.html").is_file():
    app.mount("/ui",StaticFiles(directory=str(_compiled_ui),html=True),name="jarvis-compiled-ui")


from backend.nexus_routes import router as nexus_router

app.include_router(nexus_router)

from backend.nexus_omega_routes import router as omega_router

app.include_router(omega_router)

from backend.nexus_infinity_routes import router as infinity_router

app.include_router(infinity_router)

from backend.nexus_singularity_routes import router as singularity_router

app.include_router(singularity_router)

from backend.nexus_quantum_routes import router as quantum_router

app.include_router(quantum_router)

from backend.nexus_cosmos_routes import router as cosmos_router

app.include_router(cosmos_router)

from backend.nexus_prime_routes import router as prime_router

app.include_router(prime_router)

from backend.nexus_titan_routes import router as titan_router

app.include_router(titan_router)

from backend.nexus_apex_routes import router as apex_router

app.include_router(apex_router)

from backend.nexus_eclipse_routes import router as eclipse_router

app.include_router(eclipse_router)

from backend.nexus_horizon_routes import router as horizon_router

app.include_router(horizon_router)

from backend.nexus_nebula_routes import router as nebula_router

app.include_router(nebula_router)

from backend.nexus_infinity_core_routes import router as infinity_core_router

app.include_router(infinity_core_router)

from backend.showcase_routes import router as showcase_router

app.include_router(showcase_router)

from backend.nexus_completion_routes import router as completion_router

app.include_router(completion_router)
from backend.nexus_completion_plus_routes import router as completion_plus_router

app.include_router(completion_plus_router)
from backend.nexus_stable_routes import router as stable_router

app.include_router(stable_router)
from backend.nexus_complete_routes import router as complete_router

app.include_router(complete_router)
from backend.nexus_pro_routes import router as pro_router

app.include_router(pro_router)
from backend.nexus_finish_routes import router as finish_router

app.include_router(finish_router)

from backend.nexus_selftest_routes import router as selftest_router

app.include_router(selftest_router)

from backend.nexus_expansion_routes import router as expansion_router

app.include_router(expansion_router)

from backend.nexus_messaging_routes import router as messaging_router

app.include_router(messaging_router)

# Do not reflect submitted secrets or document contents in validation errors.
from fastapi.exceptions import RequestValidationError


@app.exception_handler(RequestValidationError)
async def safe_validation_error(request, exc):
    return JSONResponse({"detail":[{"loc":list(item["loc"]),"type":item["type"]} for item in exc.errors()]},status_code=422)

from backend.core.emergency import guard as emergency_guard

app.middleware("http")(emergency_guard)



# Electron development frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:8010",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Defense in depth against cross-site browser requests to localhost Quantum tools.
# Native clients without an Origin header are still supported; OS-level trust is separate.
@app.middleware('http')
async def quantum_origin_protection(request:Request,call_next):
    if (request.url.path.startswith(('/nexus/','/automation/','/memory/')) or request.url.path == '/chat') and request.method not in {'GET','HEAD','OPTIONS'}:
        origin=request.headers.get('origin','')
        if origin and origin not in {'http://127.0.0.1:5173','http://localhost:5173','http://127.0.0.1:8010'}:
            return JSONResponse({'detail':'Untrusted browser origin.'},status_code=403)
    return await call_next(request)

# Optional strict mode: ALL legacy modifying routes require an expiring local session.
# Off by default so older desktop tools remain backward compatible.
@app.middleware('http')
async def pro_strict_auth_guard(request:Request,call_next):
    from backend import nexus_complete, nexus_pro
    if nexus_pro.strict_auth_required(request.url.path,request.method):
        try:nexus_complete.need_session(request.headers.get('x-jarvis-session'))
        except PermissionError:
            return JSONResponse({'detail':'PRO strict mode requires local login first.'},status_code=403)
    return await call_next(request)

# PRO v18: deny selected legacy tool POSTs when their user toggles are disabled.
# The toggle defaults to enabled for backward compatibility; it is not a global OS permission system.
@app.middleware('http')
async def pro_privacy_guard(request:Request,call_next):
    from backend import nexus_pro
    started=__import__('time').monotonic()
    tool=await asyncio.to_thread(nexus_pro.check_legacy_permission,request.url.path,request.method)
    if tool:
        return JSONResponse({'detail':f'PRO privacy setting blocks {tool} actions.'},status_code=403)
    response=await call_next(request)
    nexus_pro.measure(request.url.path,request.method,(__import__('time').monotonic()-started)*1000,response.status_code)
    return response

# TITAN safety envelope: read-only status and explicit recovery remain reachable.
# This is application-level isolation, not OS sandboxing or local-client authentication.
@app.middleware('http')
async def titan_guard(request:Request,call_next):
    from backend import nexus_titan as titan
    path=request.url.path
    is_write=request.method in {'POST','PUT','PATCH','DELETE'}
    recovery=path in {'/nexus/titan/security/safe-mode','/nexus/titan/security/airgap'}
    if (titan.setting('safe_mode')=='1' and is_write and not recovery
            and (path.startswith(('/nexus/','/automation/','/memory/')) or path=='/chat')):
        return JSONResponse({'detail':'TITAN safe mode blocks state changes and tool execution.'},status_code=403)
    # Conservative application-level airgap: suspend legacy /nexus, /chat and
    # /automation endpoints while on, except individually gated local-only APIs.
    if (titan.setting('airgap')=='1' and
            ((path.startswith(('/nexus/','/automation/')) and not path.startswith(('/nexus/titan/','/nexus/apex/','/nexus/eclipse/','/nexus/horizon/'))) or path=='/chat')):
        return JSONResponse({'detail':'Airgap: legacy routes are suspended to avoid unintended external calls. This is not an OS firewall.'},status_code=403)
    return await call_next(request)

# Metadata-only local action history. Never records body, path parameters, or user text.
@app.middleware('http')
async def omega_action_journal(request, call_next):
    response=await call_next(request)
    if request.method in {'POST','PUT','DELETE'} and 200 <= response.status_code < 300:
        route=request.url.path
        if not route.startswith('/nexus/omega'):
            mapping={
                '/nexus/screen':'screen_review','/nexus/document':'document_analysis',
                '/nexus/code':'code_assistance','/nexus/search':'online_search',
                '/nexus/agent/plan':'agent_plan','/nexus/agent/execute':'agent_execute',
                '/nexus/schedules':'agent_schedule','/nexus/reminders':'reminder_created',
                '/nexus/email/send':'email_send','/nexus/face/enroll':'camera_face_enroll',
                '/nexus/face/check':'camera_face_check','/nexus/face/delete':'camera_face_delete',
                '/nexus/gesture':'gesture_recognition','/nexus/phone/start':'phone_bridge_start',
                '/nexus/phone/stop':'phone_bridge_stop',
            }
            action=mapping.get(route)
            if not action and route.startswith('/nexus/reminders/'):
                action='reminder_completed'
            if not action and route.startswith('/nexus/schedules/'):
                action='agent_execute'
            if action:
                from backend.nexus_omega import record
                await asyncio.to_thread(record,action)
    return response


# Load the local Vosk speech-recognition model
VOICE_MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "vosk-model-small-en-us-0.15"
)

if not VOICE_MODEL_PATH.is_dir():
    raise RuntimeError(
        f"Vosk model folder not found: {VOICE_MODEL_PATH}"
    )

voice_model = Model(str(VOICE_MODEL_PATH))


# -----------------------------
# Request models
# -----------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    language: str = Field(default="English", max_length=30)


class FileSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=120)
    limit: int = Field(default=10, ge=1, le=20)


class MemoryUpdateRequest(BaseModel):
    content: str = Field(min_length=1, max_length=1000)
    confirmed: bool = False


class MemoryDeleteRequest(BaseModel):
    confirmed: bool = False


class AutomationRequest(BaseModel):
    action: Literal[
        "open_app",
        "open_website",
        "workflow",
    ]

    confirmed: bool = False
    app: str | None = None
    url: str | None = None

    steps: list[dict[str, Any]] = Field(
        default_factory=list,
        max_length=8,
    )


# -----------------------------
# Health check
# -----------------------------

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "agent": "JARVIS AI",
        "features": [
            "chat",
            "local_voice_recognition",
            "continuous_voice_conversation",
            "wake_word_detection",
            "voice_sleep_mode",
            "desktop_automation",
            "file_search",
            "multi_step_workflows",
            "nexus_ultimate_expansion",
        ],
    }


# -----------------------------
# AI chat endpoint
# -----------------------------

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        result = await run_agent(request.message, language=request.language)

        if not isinstance(result, dict):
            return {"ok": True, "response": str(result)}

        if not result.get("ok", False):
            raise HTTPException(
                status_code=400,
                detail=result,
            )

        return result

    except HTTPException:
        raise

    except EXPECTED_OPERATION_ERRORS as exc:
        raise HTTPException(
            status_code=503,
            detail="JARVIS encountered an error.",
        ) from exc


# -----------------------------
# Desktop file search
# -----------------------------

@app.post("/automation/search")
async def automation_search(request: FileSearchRequest):
    try:
        return await asyncio.to_thread(
            search_files,
            request.query,
            request.limit,
        )

    except EXPECTED_OPERATION_ERRORS as exc:
        raise HTTPException(
            status_code=500,
            detail="File search failed.",
        ) from exc


# -----------------------------
# Desktop automation
# -----------------------------

@app.post("/automation/execute")
async def automation_execute(request: AutomationRequest):
    if not request.confirmed:
        raise HTTPException(
            status_code=403,
            detail="Confirmation is required before automation.",
        )

    try:
        if request.action == "open_app":
            result = await asyncio.to_thread(
                open_app,
                request.app or "",
            )

        elif request.action == "open_website":
            result = await asyncio.to_thread(
                open_website,
                request.url or "",
            )

        elif request.action == "workflow":
            result = await asyncio.to_thread(
                run_workflow,
                request.steps,
            )

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported automation action.",
            )

        if not isinstance(result, dict) or not result.get("ok", False):
            raise HTTPException(
                status_code=400,
                detail=result,
            )

        return result

    except HTTPException:
        raise

    except EXPECTED_OPERATION_ERRORS as exc:
        raise HTTPException(
            status_code=500,
            detail="Automation failed.",
        ) from exc


# -----------------------------
# Local memory management API
# -----------------------------

@app.get("/memory")
async def get_memories(limit: int = 100):
    """Return saved long-term memories only; conversation history is separate."""
    try:
        return {"ok": True, "memories": await asyncio.to_thread(list_memories, limit)}
    except EXPECTED_OPERATION_ERRORS as exc:
        raise HTTPException(status_code=500, detail="Could not load memories.") from exc


@app.get("/memory/search")
async def find_memories(q: str, limit: int = 20):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Enter a search term.")
    try:
        return {"ok": True, "memories": await asyncio.to_thread(search_memories, q, limit)}
    except EXPECTED_OPERATION_ERRORS as exc:
        raise HTTPException(status_code=500, detail="Could not search memories.") from exc


@app.put("/memory/{memory_id}")
async def edit_memory(memory_id: int, request: MemoryUpdateRequest):
    if not request.confirmed:
        raise HTTPException(status_code=403, detail="Confirm the memory edit first.")
    try:
        result = await asyncio.to_thread(update_memory, memory_id, request.content)
        if not result.get("ok"):
            raise HTTPException(status_code=400, detail=result.get("message", "Memory update failed."))
        return result
    except HTTPException:
        raise
    except EXPECTED_OPERATION_ERRORS as exc:
        raise HTTPException(status_code=500, detail="Could not update memory.") from exc


@app.delete("/memory/{memory_id}")
async def delete_memory(memory_id: int, request: MemoryDeleteRequest):
    if not request.confirmed:
        raise HTTPException(status_code=403, detail="Confirm the memory deletion first.")
    try:
        result = await asyncio.to_thread(forget_memory, memory_id=memory_id)
        if not result.get("ok") or result.get("deleted", 0) != 1:
            raise HTTPException(status_code=404, detail=result.get("message", "Memory not found."))
        return result
    except HTTPException:
        raise
    except EXPECTED_OPERATION_ERRORS as exc:
        raise HTTPException(status_code=500, detail="Could not delete memory.") from exc


# -----------------------------
# Continuous voice endpoint
# -----------------------------

@app.websocket("/voice")
async def voice_endpoint(websocket: WebSocket):
    origin=websocket.headers.get('origin','')
    if origin and origin not in {'http://127.0.0.1:5173','http://localhost:5173','http://127.0.0.1:8010'}:
        await websocket.close(code=1008,reason='Untrusted browser origin.')
        return
    # PRO privacy toggle applies to this WebSocket separately from HTTP route guards.
    from backend import nexus_pro
    if not nexus_pro.permissions()['tools']['microphone']:
        await websocket.close(code=1008,reason='Microphone disabled in PRO privacy center.')
        return
    from backend.core.emergency import suspended
    try:
        blocked = await asyncio.to_thread(suspended)
    except Exception as boundary_error:
        logger.exception("Voice safety state lookup failed; blocking access (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
        blocked = True
    if blocked:
        await websocket.close(code=1008, reason="Safety mode active")
        return
    await websocket.accept()

    # Models beyond English can be installed in models/ and selected by language.
    requested_model = websocket.query_params.get("model", "").strip()
    if requested_model:
        if not requested_model.replace('-', '').replace('_', '').replace('.', '').isalnum():
            await websocket.send_json({'status':'error','message':'Invalid model name.'})
            await websocket.close()
            return
        local_model_dir = VOICE_MODEL_PATH.parent / requested_model
        if not local_model_dir.is_dir():
            await websocket.send_json({'status':'error','message':f'Model not installed: {requested_model}'})
            await websocket.close()
            return
        selected_model = await asyncio.to_thread(Model, str(local_model_dir))
    else:
        selected_model = voice_model
    recognizer = KaldiRecognizer(selected_model, 16000)
    loop = asyncio.get_running_loop()
    audio_queue: asyncio.Queue[bytes] = asyncio.Queue(maxsize=20)

    # State persists across commands for this WebSocket session.
    awake = False
    level_clock = 0.0
    chosen_language = websocket.query_params.get('language', 'English')

    def normalize_text(text: str) -> str:
        return " ".join(
            "".join(
                ch.lower() if ch.isalnum() or ch.isspace() else " "
                for ch in text
            ).split()
        )

    def audio_callback(indata, frames, time_info, status):
        if status:
            print("Microphone:", status)

        audio = bytes(indata)

        def enqueue():
            if not audio_queue.full():
                audio_queue.put_nowait(audio)

        loop.call_soon_threadsafe(enqueue)

    async def send_event(status: str, **payload):
        await websocket.send_json({
            "status": status,
            **payload,
        })

    def is_sleep_command(text: str) -> bool:
        # Recognize common variations of the sleep command.
        return text in {
            "go to sleep",
            "jarvis go to sleep",
            "hey jarvis go to sleep",
            "hey jarvis sleep",
            "jarvis sleep",
            "sleep now",
        }

    def extract_command(text: str) -> str:
        # Prefer the actual Hey Jarvis wake phrase; retain Hello as legacy.
        for wake_phrase in ("hey jarvis", "hello jarvis", "jarvis", "hello"):
            if text == wake_phrase:
                return ""
            if text.startswith(wake_phrase + " "):
                return text[len(wake_phrase):].strip()
        return text

    async def wait_for_disconnect():
        while True:
            event = await websocket.receive()
            if event["type"] == "websocket.disconnect":
                return

    disconnect_task = asyncio.create_task(wait_for_disconnect())
    try:
        with sd.RawInputStream(
            samplerate=16000,
            blocksize=4000,
            dtype="int16",
            channels=1,
            callback=audio_callback,
        ):
            print("JARVIS voice session started.")
            print("Say 'Hey Jarvis' to wake up.")

            await send_event(
                "listening",
                message="Say Hey Jarvis to wake me.",
                awake=False,
            )

            while not disconnect_task.done():
                try:
                    if await asyncio.to_thread(suspended):
                        await websocket.close(code=1008, reason="Safety mode active")
                        break
                    audio = await asyncio.wait_for(audio_queue.get(), timeout=0.75)
                except TimeoutError:
                    continue
                # Send real microphone amplitude to the HUD four times a second.
                if loop.time() - level_clock >= 0.24:
                    import array
                    samples = array.array('h')
                    samples.frombytes(audio)
                    volume = sum(abs(v) for v in samples[::16]) / max(1, len(samples[::16]))
                    await send_event('audio_level', level=min(1, round(volume / 6500, 3)))
                    level_clock = loop.time()
                if not recognizer.AcceptWaveform(audio):
                    continue

                result = json.loads(recognizer.Result())
                recognized_text = result.get("text", "").strip()

                if not recognized_text:
                    continue

                normalized = normalize_text(recognized_text)
                # Transcription stays in the local session.

                if awake and normalized in {"stop speaking", "jarvis stop speaking", "stop talking", "jarvis stop talking"}:
                    await send_event('speech_interrupt', awake=True, message='Speech cancelled. Still listening.')
                    continue

                # Sleep commands work only while awake, or when
                # the full wake phrase is included in the utterance.
                if is_sleep_command(normalized):
                    if awake or normalized.startswith(("hey jarvis", "hello jarvis", "jarvis", "hello")):
                        awake = False

                        print("JARVIS is sleeping.")

                        await send_event(
                            "sleeping",
                            message=(
                                "Going to sleep. "
                                "Say Hey Jarvis to wake me."
                            ),
                            awake=False,
                        )
                    continue

                # While asleep, ignore all commands that do not
                # contain the wake phrase.
                if not awake:
                    if not normalized.startswith(("hey jarvis", "hello jarvis", "jarvis", "hello")):
                        continue

                    awake = True
                    command = extract_command(normalized)

                    print("Wake word detected.")

                    await send_event(
                        "wake_detected",
                        message="Yes, I'm listening.",
                        awake=True,
                    )

                    # If the user only said the wake phrase,
                    # keep listening for their first command.
                    if not command:
                        continue

                else:
                    # Already awake: no wake phrase required.
                    command = extract_command(normalized)

                if not command:
                    continue

                # Do not log private commands.

                await send_event(
                    "command_received",
                    text=command,
                    awake=True,
                )

                try:
                    agent_result = await run_agent(command, language=chosen_language)

                    # Do not log model output.

                    await send_event(
                        "command_result",
                        text=command,
                        result=agent_result,
                        awake=awake,
                    )

                except Exception as boundary_error:
                    logger.exception("Voice command failed; returning a generic error (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
                    print("JARVIS command error.")

                    await send_event(
                        "error",
                        message="Voice command unavailable.",
                        awake=awake,
                    )

    except WebSocketDisconnect:
        print("JARVIS voice session disconnected.")

    except Exception as boundary_error:
        logger.exception("Voice device or session failed; closing session (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
        print("JARVIS voice error.")

        try:
            await send_event(
                "error",
                message="Voice session unavailable.",
            )
        except (RuntimeError, WebSocketDisconnect, OSError):
            print("JARVIS voice status delivery unavailable.")
    finally:
        disconnect_task.cancel()
        await asyncio.gather(disconnect_task, return_exceptions=True)
