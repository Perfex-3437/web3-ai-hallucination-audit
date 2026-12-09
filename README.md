# 24/7 Telegram lead qualifier

This bot helps high-ticket local service providers capture and qualify leads around the clock. It is suitable for plumbers, roofers, dentists, HVAC companies, electricians, remodelers, and similar businesses.

The bot asks for the requested service, location or ZIP/postal code, urgency, and phone number. It appends each completed lead to `leads.csv` and immediately sends the business owner a formatted Telegram alert.

## Setup

Create a bot with [@BotFather](https://t.me/BotFather), then add these environment variables:

```text
TELEGRAM_BOT_TOKEN=your_botfather_token
OWNER_CHAT_ID=123456789
```

The code reads both values with `os.getenv()`. Never commit real credentials. Install and run locally with:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="your_botfather_token"
export OWNER_CHAT_ID="123456789"
export PUBLIC_URL="https://your-public-https-url.example"
uvicorn bot:app --host 0.0.0.0 --port 8000
```

On Windows PowerShell, use `$env:TELEGRAM_BOT_TOKEN`, `$env:OWNER_CHAT_ID`, and `$env:PUBLIC_URL` instead of `export`.

## Find the owner's chat ID

Open [@userinfobot](https://t.me/userinfobot) in Telegram and send `/start`. It replies with the account's numeric ID. Put that number in `OWNER_CHAT_ID`. The owner should also open the lead bot and send `/start` once because Telegram bots cannot privately message a user who has never started a conversation with them.

## Conversation flow

`/start` or any ordinary message begins the flow. The bot asks what service is needed, the location or ZIP/postal code, job urgency, and a phone number. It saves the lead and alerts the owner. `/cancel` clears temporary answers. The answers are kept in `context.user_data` and cleared after the lead is saved and the owner alert is sent.

## CSV output

The bot creates `leads.csv` in the working directory. It creates headers on the first write and appends:

```text
timestamp,first_name,username,service_needed,location,urgency,phone
```

Protect this file because it contains contact information. It is ignored by Git in this repository.

## Render Web Service deployment

This version uses a FastAPI webhook and works on Render's free Web Service tier.

```text
Runtime: Python
Build command: pip install -r requirements.txt
Start command: uvicorn bot:app --host 0.0.0.0 --port $PORT
```

Set `TELEGRAM_BOT_TOKEN` and `OWNER_CHAT_ID` in Render. Render automatically provides `RENDER_EXTERNAL_URL`; on startup, the app registers Telegram's webhook at `/webhook`. The `/telegram/webhook` path remains available as an alias. Outside Render, set `PUBLIC_URL` to the public HTTPS URL instead.

The health endpoint is `/health`. Use one running instance for a bot token unless you add shared persistence and coordinated webhook handling.
