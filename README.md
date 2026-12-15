# Telegram Lead Qualifier (Legacy Prototype)

A Render-friendly Telegram bot prototype for collecting local-service leads and alerting a business owner. This repository is retained as an automation prototype and is **not part of the AI-agent-security showcase**.

## What it does

The bot asks for a requested service, location, urgency, and phone number. It appends completed leads to `leads.csv` and sends the owner a formatted Telegram alert.

## Local setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN='your_botfather_token'
export OWNER_CHAT_ID='123456789'
uvicorn bot:app --host 0.0.0.0 --port 8000
```

The health endpoint is `/health`. Never commit bot tokens, chat IDs, lead exports, or other personal data.

## Render Web Service

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn bot:app --host 0.0.0.0 --port $PORT`
- Set `TELEGRAM_BOT_TOKEN` and `OWNER_CHAT_ID` as Render environment variables.

Run one instance per bot token unless webhook coordination and shared persistence are added.

## Scope and status

This is a small prototype for Telegram polling and CSV-backed lead capture. It does not perform security testing, AI-agent evaluation, or vulnerability discovery. For the current AI-agent-security work, start with [AgentHardener](https://github.com/Perfex-3437/AgentHardener), [Pickle Bomb Detector](https://github.com/Perfex-3437/Pickle-bomb-detector), and [Auth Boundaries Inconsistency Detector](https://github.com/Perfex-3437/Auth-Boundaries-Inconsistency-Detector).
