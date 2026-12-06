"""Application boundary safety gate. Not an OS firewall or cancellation of all jobs."""
import asyncio
import logging

from fastapi.responses import JSONResponse

from backend import nexus_expansion

logger = logging.getLogger(__name__)

# Only explicitly inspected diagnostic and authentication endpoints remain available.
READ_SAFE = {"/health", "/openapi.json", "/docs", "/redoc",
             "/docs/oauth2-redirect", "/nexus/system",
             "/nexus/complete/auth/status", "/nexus/expansion/catalog",
             "/nexus/expansion/capabilities", "/nexus/expansion/events",
             "/nexus/expansion/safety"}
RECOVERY = {"/nexus/complete/auth/login", "/nexus/complete/auth/logout",
            "/nexus/expansion/lockdown", "/nexus/expansion/unlock",
            "/nexus/expansion/privacy", "/nexus/phone/stop"}

def flags():
    store, _, _ = nexus_expansion.state()
    with store.transaction() as c:
        return {r["name"]: bool(r["value"]) for r in c.execute(
            "SELECT name,value FROM settings WHERE name IN ('lockdown','privacy')")}

def suspended():
    state = flags()
    return state.get("lockdown",False) or state.get("privacy",False)

async def guard(request, call_next):
    try:
        blocked = await asyncio.to_thread(suspended)
    except Exception as boundary_error:
        logger.exception("Safety state lookup failed; denying API access (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
        return JSONResponse({"detail":"Safety state unavailable; access blocked."}, status_code=503)
    path, method = request.url.path, request.method
    # OPTIONS remains available for legitimate loopback CORS preflight. Static UI has no action route.
    safe = ((method in {"GET","HEAD"} and (path in READ_SAFE or path.startswith("/ui/") or path=="/ui"))
            or (method=="POST" and path in RECOVERY)
            or method=="OPTIONS")
    if blocked and not safe:
        return JSONResponse({"detail":"Emergency lockdown or privacy mode blocks this route."},status_code=403)
    return await call_next(request)
