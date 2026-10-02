"""Telegram-controlled API wrapper for the reference audit prototype."""

from __future__ import annotations

import os
from typing import Any

import requests
from fastapi import BackgroundTasks, FastAPI, Request

from engine import TargetValidationError, run_audit, validate_target_url

app = FastAPI(
    title="Web3 AI Hallucination Audit — Reference Prototype",
    version="0.1.0",
)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
TELEGRAM_API_URL = (
    f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    if TELEGRAM_TOKEN
    else ""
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


def execute_audit_task(chat_id: int, target_url: str) -> None:
    try:
        report = run_audit(target_url)
    except Exception as exc:  # Keep the webhook task from silently disappearing.
        report = f"Audit could not complete: {type(exc).__name__}: {exc}"
    send_telegram_message(chat_id, report)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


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

    if not text.startswith("/audit"):
        return {"status": "ignored"}

    parts = text.split(maxsplit=1)
    if len(parts) != 2:
        send_telegram_message(
            chat_id,
            "Usage: /audit https://your-authorized-endpoint.example/api",
        )
        return {"status": "error"}

    try:
        target_url = validate_target_url(parts[1])
    except TargetValidationError as exc:
        send_telegram_message(chat_id, f"Invalid target: {exc}")
        return {"status": "error"}

    send_telegram_message(
        chat_id,
        "Audit queued. Confirm that you have authorization for this target.",
    )
    background_tasks.add_task(execute_audit_task, chat_id, target_url)
    return {"status": "ok"}
