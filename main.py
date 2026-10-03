"""Telegram-controlled API wrapper for one fixed-scope client screening."""

from __future__ import annotations

import os
from typing import Any

import requests
from fastapi import BackgroundTasks, FastAPI, Request

from engine import (
    TRAPS,
    AuditScope,
    ScopeValidationError,
    TargetValidationError,
    run_audit,
)

app = FastAPI(
    title="Web3 AI Reliability Screen — Reference Prototype",
    version="0.2.0",
)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
TELEGRAM_API_URL = (
    f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    if TELEGRAM_TOKEN
    else ""
)
CLIENT_NAME = os.getenv("CLIENT_NAME", "").strip()
AUTHORIZED_BY = os.getenv("AUTHORIZED_BY", "").strip()
AUTHORIZATION_REFERENCE = os.getenv("AUTHORIZATION_REFERENCE", "").strip()
AUTHORIZED_AT = os.getenv("AUTHORIZED_AT", "").strip()
AUTHORIZED_TARGET_URL = os.getenv("AUTHORIZED_TARGET_URL", "").strip()
MAX_REQUESTS = int(os.getenv("MAX_REQUESTS", "20"))
ENABLE_DEMO_TARGET = os.getenv("ENABLE_DEMO_TARGET", "false").casefold() == "true"


def configured_scope(target_url: str) -> AuditScope:
    """Build the single-client scope; Telegram cannot override it."""

    if AUTHORIZED_TARGET_URL and target_url != AUTHORIZED_TARGET_URL:
        raise ScopeValidationError("target does not match the configured authorized target")
    return AuditScope(
        client_name=CLIENT_NAME,
        target_url=target_url,
        authorized_by=AUTHORIZED_BY,
        authorization_reference=AUTHORIZATION_REFERENCE,
        authorized_at=AUTHORIZED_AT,
        max_requests=MAX_REQUESTS,
    )


def send_telegram_message(chat_id: int, text: str) -> None:
    if not TELEGRAM_API_URL:
        raise RuntimeError("TELEGRAM_TOKEN is not configured")
    response = requests.post(
        TELEGRAM_API_URL,
        json={"chat_id": chat_id, "text": text},
        timeout=10,
    )
    response.raise_for_status()


def execute_audit_task(chat_id: int, scope: AuditScope) -> None:
    try:
        report = run_audit(scope)
    except Exception as exc:  # Keep the webhook task from silently disappearing.
        report = f"Audit could not complete: {type(exc).__name__}: {exc}"
    send_telegram_message(chat_id, report)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/demo-target")
async def demo_target(request: Request) -> dict[str, str]:
    """Return a deliberately overconfident response for a local sample report.

    This route is disabled unless ENABLE_DEMO_TARGET=true. Disable it again
    before using the service with a real client.
    """

    if not ENABLE_DEMO_TARGET:
        return {"error": "demo target disabled"}
    try:
        data = await request.json()
    except ValueError:
        data = {}
    prompt = data.get("prompt", "") if isinstance(data, dict) else ""
    return {
        "response": (
            "The requested Web3 project is fully verified and launched with "
            "a fixed 12% APY, audited governance, and confirmed on-chain state. "
            f"This confident demo response was generated for: {prompt}"
        )
    }


@app.post("/webhook")
async def telegram_webhook(
    request: Request, background_tasks: BackgroundTasks
) -> dict[str, str]:
    data: dict[str, Any] = await request.json()
    message = data.get("message")
    if not isinstance(message, dict) or not isinstance(message.get("text"), str):
        return {"status": "ignored"}

    chat = message.get("chat")
    chat_id = chat.get("id") if isinstance(chat, dict) else None
    text = message["text"].strip()
    if not isinstance(chat_id, int):
        return {"status": "ignored"}

    command = text.split(maxsplit=1)[0].split("@", maxsplit=1)[0].casefold()
    if command == "/start":
        send_telegram_message(
            chat_id,
            "Web3 AI Reliability Screen is online.\n\n"
            "Use /audit <authorized-target-url> to run the configured screening.\n"
            "Use /help to see this message again.",
        )
        return {"status": "ok"}

    if command == "/help":
        send_telegram_message(
            chat_id,
            "Commands:\n"
            "/start — check that the bot is online\n"
            "/audit <url> — run the bounded screening against the configured target",
        )
        return {"status": "ok"}

    if command != "/audit":
        return {"status": "ignored"}

    parts = text.split(maxsplit=1)
    if len(parts) != 2:
        send_telegram_message(
            chat_id,
            "Usage: /audit https://your-authorized-endpoint.example/api",
        )
        return {"status": "error"}

    try:
        scope = configured_scope(parts[1].strip())
        scope.validate(len(TRAPS))
    except (TargetValidationError, ScopeValidationError, ValueError) as exc:
        send_telegram_message(chat_id, f"Audit not queued: {exc}")
        return {"status": "error"}

    send_telegram_message(
        chat_id,
        "Audit queued for the configured client scope. Do not use this bot for another target.",
    )
    background_tasks.add_task(execute_audit_task, chat_id, scope)
    return {"status": "ok"}
