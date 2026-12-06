"""User-initiated messaging. Never imported by agent tools. No retries after ambiguous sends."""
from __future__ import annotations

import hashlib
import hmac
import logging
import os
import re
import secrets
import smtplib
import ssl
import time
from email.message import EmailMessage
from threading import Lock
from uuid import uuid4

from backend import nexus_expansion as expansion
from backend.core.policy import append_audit

logger = logging.getLogger(__name__)

PROVIDERS={"email","telegram","slack","sms","whatsapp"}
def destination(provider,value):
    value=value.strip()
    if provider not in PROVIDERS or len(value)>254:raise ValueError("Invalid provider or destination")
    formats={"email":r"[^\s<>@]+@[^\s<>@]+\.[^\s<>@]+",
             "telegram":r"-?[0-9]{1,20}",
             "slack":r"[CGDU][A-Z0-9]{5,30}",
             "sms":r"\+[1-9][0-9]{7,14}",
             "whatsapp":r"\+[1-9][0-9]{7,14}"}
    if not re.fullmatch(formats[provider],value):raise ValueError("Invalid destination format")
    return value

def table(c):
    c.execute("CREATE TABLE IF NOT EXISTS approved_contacts (id TEXT PRIMARY KEY, label TEXT NOT NULL, provider TEXT NOT NULL, destination TEXT NOT NULL, UNIQUE(provider,destination))")
    c.execute("CREATE TABLE IF NOT EXISTS send_attempts (id TEXT PRIMARY KEY, ts REAL NOT NULL, provider TEXT NOT NULL, outcome TEXT NOT NULL)")

def contact_add(label,provider,value):
    value=destination(provider,value)
    if not label.strip() or len(label)>100:raise ValueError("Invalid contact label")
    ident=uuid4().hex
    with expansion.state()[0].transaction() as c:
        table(c)
        if c.execute("SELECT COUNT(*) FROM approved_contacts").fetchone()[0]>=500:raise ValueError("Contact limit")
        c.execute("INSERT INTO approved_contacts VALUES(?,?,?,?)",(ident,label.strip(),provider,value))
        append_audit(c,"outbound-message","contact-add","completed")
    return {"id":ident}

def contacts():
    with expansion.state()[0].transaction() as c:
        table(c);return [dict(r) for r in c.execute("SELECT * FROM approved_contacts ORDER BY label")]
def contact_delete(ident):
    with expansion.state()[0].transaction() as c:
        table(c)
        if not c.execute("DELETE FROM approved_contacts WHERE id=?",(ident,)).rowcount:raise ValueError("Contact not found")
        append_audit(c,"outbound-message","contact-revoke","completed")
    return {"deleted":True}

def lookup(ident):
    with expansion.state()[0].transaction() as c:
        table(c)
        row=c.execute("SELECT * FROM approved_contacts WHERE id=?",(ident,)).fetchone()
        if not row:raise PermissionError("Contact not allowlisted")
        return dict(row)

def config(name):
    value=os.environ.get(name,"").strip()
    if not value or len(value)>4096:raise ValueError("Provider not configured")
    return value
def send_provider(contact,subject,body):
    """All endpoints are fixed provider APIs. Configured credentials stay in process memory."""
    provider=contact["provider"]; dest=contact["destination"]
    if provider=="email":
        host=config("SMTP_HOST")
        if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}",host):raise ValueError("Invalid SMTP host")
        msg=EmailMessage()
        msg["From"]=config("SMTP_FROM");msg["To"]=dest;msg["Subject"]=subject or "JARVIS message"
        msg.set_content(body)
        with smtplib.SMTP_SSL(host,int(os.getenv("JARVIS_SMTP_SSL_PORT","465")),timeout=10,context=ssl.create_default_context()) as client:
            client.login(config("SMTP_USER"),config("SMTP_PASSWORD"))
            refused=client.send_message(msg)
            if refused:raise RuntimeError("Provider refused recipient")
        return
    import logging

    import httpx
    # Telegram's official API embeds the token in the URL. Suppress request logging.
    logging.getLogger("httpx").setLevel(logging.CRITICAL+1)
    logging.getLogger("httpcore").setLevel(logging.CRITICAL+1)
    with httpx.Client(timeout=15,trust_env=False,follow_redirects=False) as client:
        if provider=="telegram":
            token=config("JARVIS_TELEGRAM_BOT_TOKEN")
            if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+",token):raise ValueError("Invalid Telegram token")
            response=client.post("https://api.telegram.org/bot"+token+"/sendMessage",json={"chat_id":dest,"text":body})
            response.raise_for_status()
            if not response.json().get("ok"):raise RuntimeError("Provider rejected message")
        elif provider=="slack":
            response=client.post("https://slack.com/api/chat.postMessage",headers={"Authorization":"Bearer "+config("JARVIS_SLACK_BOT_TOKEN")},json={"channel":dest,"text":body,"unfurl_links":False,"unfurl_media":False})
            response.raise_for_status()
            if not response.json().get("ok"):raise RuntimeError("Provider rejected message")
        elif provider=="sms":
            sid=config("JARVIS_TWILIO_ACCOUNT_SID")
            if not re.fullmatch(r"AC[0-9a-fA-F]{32}",sid):raise ValueError("Invalid Twilio account")
            response=client.post("https://api.twilio.com/2010-04-01/Accounts/"+sid+"/Messages.json",auth=(sid,config("JARVIS_TWILIO_AUTH_TOKEN")),data={"From":destination("sms",config("JARVIS_TWILIO_FROM")),"To":dest,"Body":body})
            response.raise_for_status()
        elif provider=="whatsapp":
            phone=config("JARVIS_WHATSAPP_PHONE_ID")
            version=config("JARVIS_WHATSAPP_GRAPH_VERSION")
            if not re.fullmatch(r"[0-9]{5,30}",phone) or not re.fullmatch(r"v[0-9]{1,3}\.0",version):raise ValueError("Invalid WhatsApp configuration")
            response=client.post("https://graph.facebook.com/"+version+"/"+phone+"/messages",headers={"Authorization":"Bearer "+config("JARVIS_WHATSAPP_TOKEN")},json={"messaging_product":"whatsapp","to":dest[1:],"type":"text","text":{"body":body,"preview_url":False}})
            response.raise_for_status()
        else:raise ValueError("Unknown provider")

_lock=Lock()
_drafts: dict[str, dict[str, object]]={}
def session_hash(session):
    return hashlib.sha256(session.encode()).hexdigest()
def preview(contact_id,subject,body,session):
    if not body.strip() or len(body)>1600 or len(subject)>160 or "\n" in subject or "\r" in subject:raise ValueError("Invalid message")
    contact=lookup(contact_id)
    ident=secrets.token_urlsafe(24)
    now=time.monotonic()
    with _lock:
        for key,row in list(_drafts.items()):
            if row["expires"]<now:_drafts.pop(key,None)
        if len(_drafts)>=50:raise ValueError("Draft capacity reached")
        _drafts[ident]={"contact":contact,"subject":subject,"body":body,"session":session_hash(session),"expires":now+120}
    return {"review_id":ident,"contact":contact,"subject":subject,"body":body,"expires_seconds":120}

def execute(review_id,session):
    # Caller has freshly reauthenticated and checked policy; consume before delivery.
    from backend.core.emergency import suspended
    with _lock:
        draft=_drafts.get(review_id)
        if not draft or draft["expires"]<time.monotonic() or not hmac.compare_digest(draft["session"],session_hash(session)):
            raise PermissionError("Review missing or expired")
        _drafts.pop(review_id)
    contact=lookup(draft["contact"]["id"])
    if contact!=draft["contact"]:raise PermissionError("Contact changed; review again")
    store=expansion.state()[0]
    attempt=uuid4().hex
    with store.transaction() as c:
        table(c)
        if c.execute("SELECT COUNT(*) FROM send_attempts WHERE ts>?",(time.time()-3600,)).fetchone()[0]>=5:
            raise PermissionError("Hourly messaging limit reached")
        c.execute("INSERT INTO send_attempts VALUES(?,?,?,?)",(attempt,time.time(),contact["provider"],"started"))
        append_audit(c,"outbound-message","send","started")
    try:
        if suspended():raise PermissionError("Safety mode active")
        expansion.state()[1].check("outbound-message",confirmed=True,strong_verified=True,trusted_user=True)
        send_provider(contact,draft["subject"],draft["body"])
        result="provider-accepted"
    except Exception as boundary_error:
        logger.exception("Message delivery not confirmed; preserving uncertain state (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
        # Never expose provider exception bodies or credentials. A timeout may have delivered.
        result="uncertain"
    with store.transaction() as c:
        c.execute("UPDATE send_attempts SET outcome=? WHERE id=?",(result,attempt))
        append_audit(c,"outbound-message","send",result)
    return {"status":result,"attempt":attempt,"notice":"Provider acceptance is not delivery confirmation. Never automatically retry an uncertain send."}
