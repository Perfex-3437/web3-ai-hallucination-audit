"""24/7 Telegram lead qualifier exposed as a Render-friendly webhook service."""

from __future__ import annotations

import csv
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, Request
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

SERVICE, LOCATION, URGENCY, PHONE = range(4)
LEADS_FILE = Path("leads.csv")
TELEGRAM_APPLICATION: Application | None = None

WELCOME_MESSAGE = (
    "Hello! Thanks for reaching out. I can collect a few details so the business owner "
    "can respond quickly.\n\n"
    "What do you need help with? For example: an estimate, an emergency repair, "
    "or a consultation."
)


def _required_setting(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _owner_chat_id() -> int:
    value = _required_setting("OWNER_CHAT_ID")
    try:
        return int(value)
    except ValueError as exc:
        raise RuntimeError("OWNER_CHAT_ID must be a numeric Telegram chat ID") from exc


def _webhook_url() -> str:
    public_url = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
    if not public_url:
        public_url = os.getenv("PUBLIC_URL", "").strip().rstrip("/")
    if not public_url:
        raise RuntimeError("Set RENDER_EXTERNAL_URL or PUBLIC_URL for webhook deployment")
    return f"{public_url}/webhook"


def _write_lead(lead: dict[str, str]) -> None:
    fieldnames = [
        "timestamp",
        "first_name",
        "username",
        "service_needed",
        "location",
        "urgency",
        "phone",
    ]
    file_exists = LEADS_FILE.exists()
    with LEADS_FILE.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        if not file_exists or LEADS_FILE.stat().st_size == 0:
            writer.writeheader()
        writer.writerow({field: lead.get(field, "") for field in fieldnames})


def _lead_from_update(update: Update, context: ContextTypes.DEFAULT_TYPE) -> dict[str, str]:
    user = update.effective_user
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "first_name": user.first_name if user else "",
        "username": f"@{user.username}" if user and user.username else "",
        "service_needed": context.user_data.get("service_needed", ""),
        "location": context.user_data.get("location", ""),
        "urgency": context.user_data.get("urgency", ""),
        "phone": context.user_data.get("phone", ""),
    }


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.effective_message.reply_text(WELCOME_MESSAGE)
    return SERVICE


async def collect_service(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["service_needed"] = update.effective_message.text.strip()
    await update.effective_message.reply_text("Thanks. What is the service location or ZIP/postal code?")
    return LOCATION


async def collect_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["location"] = update.effective_message.text.strip()
    await update.effective_message.reply_text("When do you need the job done? For example: ASAP, this week, or just researching.")
    return URGENCY


async def collect_urgency(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["urgency"] = update.effective_message.text.strip()
    await update.effective_message.reply_text("What phone number should the business owner use to call you?")
    return PHONE


async def collect_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["phone"] = update.effective_message.text.strip()
    lead = _lead_from_update(update, context)
    _write_lead(lead)
    owner_message = "\n".join([
        "🚨 NEW LEAD CAPTURED",
        f"👤 Name: {lead['first_name']}",
        f"🛠️ Service: {lead['service_needed']}",
        f"📍 Location: {lead['location']}",
        f"⏱️ Urgency: {lead['urgency']}",
        f"📞 Phone: {lead['phone']}",
    ])
    await context.bot.send_message(chat_id=_owner_chat_id(), text=owner_message)
    await update.effective_message.reply_text("Thanks! Your request has been sent to the business owner. They will call you shortly.")
    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.effective_message.reply_text("No problem. Your answers were cleared. Send /start whenever you are ready.")
    return ConversationHandler.END


def build_application() -> Application:
    token = _required_setting("TELEGRAM_BOT_TOKEN")
    conversation = ConversationHandler(
        entry_points=[CommandHandler("start", start), MessageHandler(filters.TEXT & ~filters.COMMAND, start)],
        states={
            SERVICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, collect_service)],
            LOCATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, collect_location)],
            URGENCY: [MessageHandler(filters.TEXT & ~filters.COMMAND, collect_urgency)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, collect_phone)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    application = Application.builder().token(token).build()
    application.add_handler(conversation)
    return application


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    global TELEGRAM_APPLICATION
    TELEGRAM_APPLICATION = build_application()
    await TELEGRAM_APPLICATION.initialize()
    await TELEGRAM_APPLICATION.start()
    await TELEGRAM_APPLICATION.bot.set_webhook(url=_webhook_url())
    try:
        yield
    finally:
        await TELEGRAM_APPLICATION.bot.delete_webhook()
        await TELEGRAM_APPLICATION.stop()
        await TELEGRAM_APPLICATION.shutdown()
        TELEGRAM_APPLICATION = None


app = FastAPI(title="24/7 Local Service Lead Qualifier", lifespan=lifespan)


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": "local-service-lead-qualifier", "status": "ok"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(request: Request) -> dict[str, str]:
    if TELEGRAM_APPLICATION is None:
        return {"status": "starting"}
    update = Update.de_json(await request.json(), TELEGRAM_APPLICATION.bot)
    await TELEGRAM_APPLICATION.update_queue.put(update)
    return {"status": "ok"}


@app.post("/telegram/webhook")
async def telegram_webhook_alias(request: Request) -> dict[str, str]:
    return await telegram_webhook(request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("bot:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
