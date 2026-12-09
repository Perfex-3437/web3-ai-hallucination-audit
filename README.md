# 24/7 Telegram lead bot for Lagos realtors

This repository turns the original webhook-based Telegram bot into a simple lead funnel for Lagos realtors. A buyer can see sample listings, share their area, property type, budget, timeline, preferred viewing time, and contact handle. The bot stores the completed lead and sends a formatted notification to the realtor's Telegram account.

The offer this bot supports is:

> 24/7 Telegram Lead Bots for Lagos Realtors — qualify buyers and book property viewings while you inspect properties. Built in 48 hrs. ₦150k setup.

## Conversation flow

- `/start` explains the service and shows the demo link.
- `/properties` shows editable sample listings.
- `/find` or `/viewing` starts the six-question qualification flow.
- `/cancel` clears an unfinished conversation.
- A completed lead is saved to `lead_state.json` and sent to `ADMIN_ID`.
- `/terms` explains what information the bot collects.

The listing data in `lead_engine.py` is sample content. Replace it with the realtor's actual inventory before using the bot with customers.

## Environment variables

Set these in Render. Keep the Telegram token and admin ID private.

```text
TELEGRAM_TOKEN=your-bot-token
ADMIN_ID=your-numeric-telegram-user-id
AGENCY_NAME=Lagos Property Desk
DEMO_BOT_LINK=https://t.me/YourDemoBotLink
LEAD_STATE_FILE=lead_state.json
```

`ADMIN_ID` must be the numeric Telegram user ID that should receive new-lead alerts. It is not a username. The JSON state file is suitable for a small pilot. Use a database before running multiple instances or handling a larger volume of leads.

## Deploy on Render

1. Push this repository to GitHub.
2. Create a Render Web Service from the repository.
3. Use the included `render.yaml`, or set the build command to `pip install -r requirements.txt` and the start command to `uvicorn main:app --host 0.0.0.0 --port $PORT`.
4. Add `TELEGRAM_TOKEN` and `ADMIN_ID` in Render's environment settings.
5. After deployment, register the webhook with Telegram:

```bash
curl "https://api.telegram.org/bot$TELEGRAM_TOKEN/setWebhook?url=https://YOUR-SERVICE.onrender.com/webhook"
```

6. Open the bot and test `/start`, `/properties`, and a complete `/find` conversation.

The health endpoint is `GET /health`.

## Local checks

```bash
python -m pip install -r requirements.txt
pytest -q
python -m py_compile main.py lead_engine.py
```

## Safety and operating notes

Do not ask buyers for card details, passwords, bank credentials, identity documents, or private information that the realtor does not need. Confirm pricing, availability, property ownership, and viewing arrangements manually. The bot captures a lead; it does not verify listings or replace the realtor's follow-up.

## License

No license is granted yet. Add one before distributing this code outside your own client work.
