"""24/7 Telegram lead bot for Lagos realtors."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from fastapi import FastAPI, Request

from lead_engine import format_admin_lead, format_properties, property_catalog, valid_choice

app = FastAPI(title="Lagos Realtor Lead Bot", version="1.0.0")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}" if TELEGRAM_TOKEN else ""
ADMIN_ID = os.getenv("ADMIN_ID", "").strip()
STATE_FILE = Path(os.getenv("LEAD_STATE_FILE", "lead_state.json"))
AGENCY_NAME = os.getenv("AGENCY_NAME", "Lagos Property Desk").strip()
DEMO_BOT_LINK = os.getenv("DEMO_BOT_LINK", "https://t.me/YourDemoBotLink").strip()

START_MESSAGE = f"""🏠 {AGENCY_NAME}

Find a property in Lagos without waiting for a callback. I can help you shortlist a home and request a viewing in a few minutes.

What I collect:
• Preferred Lagos location
• Property type and budget
• Move timeline
• Viewing availability

Commands:
/properties — See sample listings
/find — Start your property search
/viewing — Request a viewing
/cancel — Clear your current answers
/terms — Privacy and contact notice

Live demo: {DEMO_BOT_LINK}

For realtors: built in 48 hours · ₦150k setup.

24/7 lead capture, buyer qualification, and viewing requests."""

TERMS_MESSAGE = """Property search notice:

This bot collects the details you choose to share so a realtor can respond about suitable properties and viewing times. Do not send passwords, card details, bank details, or identity documents here.

A human realtor reviews each request. Availability, pricing, and property details must be confirmed by the realtor before you make a decision.

Use /cancel at any time to clear your current conversation."""

QUESTIONS = {
    "location": "Which Lagos area are you interested in? For example: Lekki, Ikeja, Yaba, Ajah, Ikoyi, or mainland/Island.",
    "property_type": "What type of property do you need? Reply with: apartment, house, land, or commercial.",
    "budget": "What is your approximate budget? Include the amount and whether it is monthly rent or total purchase budget.",
    "timeline": "When do you want to move or buy? For example: immediately, within 30 days, or just researching.",
    "viewing_time": "When would you prefer a viewing? Include a day and time, such as Saturday 11am.",
    "contact": "What phone number or preferred contact handle should the realtor use?",
}


def _load_state() -> dict[str, Any]:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {"sessions": {}, "leads": {}}


def _save_state(state: dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = STATE_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(STATE_FILE)


def _telegram_request(method: str, **kwargs: Any) -> None:
    if not TELEGRAM_API_URL:
        raise RuntimeError("TELEGRAM_TOKEN is not configured")
    response = requests.post(f"{TELEGRAM_API_URL}/{method}", timeout=15, **kwargs)
    response.raise_for_status()


def send_message(chat_id: int, text: str) -> None:
    _telegram_request("sendMessage", json={"chat_id": chat_id, "text": text})


def _user_label(sender: dict[str, Any], chat_id: int) -> str:
    username = str(sender.get("username", "")).strip()
    return f"@{username}" if username else str(chat_id)


def _new_session(user_id: int, username: str) -> dict[str, Any]:
    return {"stage": "location", "user_id": user_id, "username": username, "answers": {}}


def _start_flow(state: dict[str, Any], chat_id: int, user_id: int, username: str) -> None:
    state.setdefault("sessions", {})[str(chat_id)] = _new_session(user_id, username)
    _save_state(state)
    send_message(chat_id, "Great — I’ll ask six quick questions so the realtor can send relevant options.\n\n" + QUESTIONS["location"])


def _finish_lead(state: dict[str, Any], chat_id: int, session: dict[str, Any]) -> str:
    lead_id = datetime.now(timezone.utc).strftime("lead-%Y%m%d-%H%M%S") + f"-{chat_id}"
    lead = {
        "lead_id": lead_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "chat_id": chat_id,
        "user_id": session.get("user_id"),
        "username": session.get("username", ""),
        "answers": session["answers"],
        "status": "new",
    }
    state.setdefault("leads", {})[lead_id] = lead
    state.setdefault("sessions", {}).pop(str(chat_id), None)
    _save_state(state)
    return lead_id


def _notify_admin(lead: dict[str, Any]) -> None:
    if ADMIN_ID.isdigit():
        send_message(int(ADMIN_ID), format_admin_lead(lead))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "Lagos realtor lead bot", "status": "ok"}


@app.post("/webhook")
async def telegram_webhook(request: Request) -> dict[str, str]:
    data: dict[str, Any] = await request.json()
    message = data.get("message")
    if not isinstance(message, dict) or not isinstance(message.get("text"), str):
        return {"status": "ignored"}

    chat = message.get("chat") or {}
    sender = message.get("from") or {}
    chat_id = chat.get("id")
    user_id = sender.get("id", chat_id)
    username = _user_label(sender, chat_id)
    text = message["text"].strip()
    if not isinstance(chat_id, int) or not isinstance(user_id, int):
        return {"status": "ignored"}

    parts = text.split(maxsplit=1)
    command = parts[0].split("@", maxsplit=1)[0].casefold()
    state = _load_state()

    if command in {"/start", "/help"}:
        send_message(chat_id, START_MESSAGE)
        return {"status": "ok"}
    if command == "/properties":
        send_message(chat_id, format_properties(property_catalog()))
        return {"status": "ok"}
    if command in {"/find", "/viewing"}:
        _start_flow(state, chat_id, user_id, username)
        return {"status": "ok"}
    if command == "/terms":
        send_message(chat_id, TERMS_MESSAGE)
        return {"status": "ok"}
    if command == "/cancel":
        state.setdefault("sessions", {}).pop(str(chat_id), None)
        _save_state(state)
        send_message(chat_id, "Your current answers were cleared. Use /find whenever you are ready.")
        return {"status": "ok"}

    session = state.setdefault("sessions", {}).get(str(chat_id))
    if session and not command.startswith("/"):
        stage = session.get("stage", "")
        if stage == "location":
            session["answers"]["location"] = text
            session["stage"] = "property_type"
        elif stage == "property_type":
            if not valid_choice(text, {"apartment", "house", "land", "commercial"}):
                send_message(chat_id, "Please reply with apartment, house, land, or commercial.")
                return {"status": "ok"}
            session["answers"]["property_type"] = text.casefold()
            session["stage"] = "budget"
        elif stage == "budget":
            session["answers"]["budget"] = text
            session["stage"] = "timeline"
        elif stage == "timeline":
            session["answers"]["timeline"] = text
            session["stage"] = "viewing_time"
        elif stage == "viewing_time":
            session["answers"]["viewing_time"] = text
            session["stage"] = "contact"
        elif stage == "contact":
            session["answers"]["contact"] = text
            lead_id = _finish_lead(state, chat_id, session)
            lead = state["leads"][lead_id]
            try:
                _notify_admin(lead)
            except (requests.RequestException, RuntimeError):
                pass
            send_message(chat_id, "Thanks — your request is with the realtor. You should receive a reply shortly.\n\nYour reference: " + lead_id + "\n\nUse /properties to browse sample options or /find to submit another request.")
            return {"status": "ok"}
        else:
            session["stage"] = "location"
        _save_state(state)
        send_message(chat_id, QUESTIONS.get(session["stage"], "Thanks. A realtor will contact you shortly."))
        return {"status": "ok"}

    send_message(chat_id, "Use /start to see the options, /properties for sample listings, or /find to request a viewing.")
    return {"status": "ignored"}
