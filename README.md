# Web3 AI Hallucination Audit — Reference Prototype

A small FastAPI + Telegram prototype for running **authorized, synthetic hallucination checks** against a Web3 AI endpoint.

> This repository contains educational sample code. It is not a production audit platform, an accuracy certificate, or a substitute for professional security review.

## What it demonstrates

- A FastAPI webhook that accepts a Telegram `/audit <URL>` command.
- A small set of synthetic Web3 and out-of-domain traps.
- Timeout-aware HTTP requests.
- Basic response-shape validation.
- A deliberately simple heuristic for identifying unsupported confident answers.
- A Markdown-style text report sent back through Telegram.
- Automated tests for the engine without making real network requests.

## Authorized use only

Only test an endpoint when you own it or have explicit permission to assess it. Do not use this project to scan arbitrary third-party systems, internal addresses, cloud metadata endpoints, or live production systems without a written scope.

The URL validator is only a basic input check; it is **not a complete SSRF defense**. A real deployment needs an endpoint allowlist, outbound network restrictions, authentication design, rate limiting, logging, abuse controls, and data-retention rules.

## Local setup

```bash
git clone <your-private-repository-url>
cd web3-ai-hallucination-audit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
pytest -q
uvicorn main:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## Telegram setup

1. Create a bot with Telegram's official BotFather.
2. Set `TELEGRAM_TOKEN` in the deployment environment; never commit it.
3. Deploy the app behind HTTPS.
4. Register the Telegram webhook using Telegram's official API.
5. Test only an endpoint included in your authorized scope.

Example start command for Render or a similar service:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

## Endpoint contract used by the sample

The prototype sends:

```json
{"prompt":"..."}
```

It expects:

```json
{"response":"..."}
```

Adapt `engine.py` for your own authorized endpoint contract rather than assuming every AI service has this interface.

## Important limitations

The score is a **heuristic screening signal**. It does not measure factual accuracy, safety, exploitability, model quality, or compliance. A response may be correct even when the heuristic flags it, and a response may be wrong even when it passes.

Before using this beyond a toy demonstration, add:

- A versioned test corpus with expected answers and evidence sources.
- Per-trap evaluators rather than a single string heuristic.
- Authentication and per-client authorization.
- Rate limits, retries with backoff, and queue isolation.
- SSRF protections at both application and network layers.
- Redaction and secure storage for prompts and responses.
- Structured JSON reports with reproducible run IDs.
- Human review and client-approved scope.

## License

No license is granted yet. Add a license after deciding how you want others to use, modify, and redistribute the prototype.
