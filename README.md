# 24/7 Telegram lead qualifier

This bot helps high-ticket local service providers capture and qualify leads around the clock. It is suitable for plumbers, roofers, dentists, HVAC companies, electricians, remodelers, and similar businesses.

The bot asks for the requested service, location or ZIP/postal code, urgency, and phone number. It appends each completed lead to `leads.csv` and immediately sends the business owner a formatted Telegram alert.

## Setup

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy its token.
2. Find the business owner's numeric Telegram chat ID.
3. Copy `.env.example` to `.env` or add the variables to your hosting provider:

```text
TELEGRAM_BOT_TOKEN=your_botfather_token
OWNER_CHAT_ID=123456789
```

The code reads both values with `os.getenv()`. Never commit real credentials.

Install the dependency and run the bot:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="your_botfather_token"
export OWNER_CHAT_ID="123456789"
python bot.py
```

On Windows PowerShell, use `$env:TELEGRAM_BOT_TOKEN` and `$env:OWNER_CHAT_ID` instead of `export`.

## Find the owner's chat ID

The simplest method is to open [@userinfobot](https://t.me/userinfobot) in Telegram and send `/start`. It replies with the account's numeric ID. Put that number in `OWNER_CHAT_ID`.

The owner should also open the lead bot and send `/start` once. Telegram bots cannot send a private message to a user who has never started a conversation with them.

## Conversation flow

- `/start` or any ordinary message begins the flow.
- The bot asks what service is needed.
- It asks for the location or ZIP/postal code.
- It asks how urgent the job is.
- It asks for a phone number.
- It saves the lead and alerts the owner.
- `/cancel` clears the temporary answers.

The answers are kept in `context.user_data` during the conversation. They are cleared after the lead is written and the owner alert is sent.

## CSV output

The bot creates `leads.csv` in the working directory. It creates headers on the first write and appends these columns:

```text
timestamp,first_name,username,service_needed,location,urgency,phone
```

Protect this file because it contains contact information. Add `leads.csv` to your backup and access-control plan before using the bot with real customers.

## Render deployment

This version uses Telegram polling, so deploy it as a Render Background Worker rather than a Web Service:

```text
Build command: pip install -r requirements.txt
Start command: python bot.py
```

Set `TELEGRAM_BOT_TOKEN` and `OWNER_CHAT_ID` as Render environment variables. Do not run multiple polling instances for the same bot token.
