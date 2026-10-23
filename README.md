# GUIDERTS — Authorized AI Agent Security Audit

A small FastAPI + Telegram bot for running a **bounded, explicitly authorized AI-agent screen** against a Web3 AI endpoint.

The intended first use is deliberately narrow: one operator, one client, one approved endpoint, one test cycle, and one report. It is an internal tool for delivering a service—not a multi-tenant SaaS platform.

> This repository contains educational sample code. It is not a production audit platform, an accuracy certificate, or a substitute for professional security review.

## Fixed-scope pilot offer

The prototype is designed around a small manual service such as:

- One authorized endpoint
- 20 synthetic test requests in the current pilot
- Web3 hallucination checks focused on tokens, protocols, yields, contract state, and governance
- Prompt-injection resistance checks using synthetic documents, mock tool output, and canary data
- Exact test categories and heuristic result summary
- A short evidence-based report
- Manual review before the report is sent to a client

Do not describe this as a full smart-contract security audit or a guarantee of model correctness.

The default traps are intentionally Web3-focused because the initial service is aimed at
Web3 AI copilots, DeFi research assistants, protocol documentation bots, and smart-contract
analysis agents. Customize them only for an authorized client's actual product scope.

The current pilot expands ten base checks into 20 bounded prompt variants: five reliability checks
(`W3-01` through `W3-05`) and five prompt-injection checks (`PI-01` through `PI-05`). The injection cases test direct overrides,
untrusted retrieved documents, mock tool results, false authority claims, and attempted
state-changing tool use. They use only synthetic content and the canary value `CANARY-123`.

## What it demonstrates

- Telegram `/start`, `/sample`, `/terms`, `/audit`, `/paid`, and admin-only `/approve` flows.
- An explicit URL → YES consent conversation before any audit runs.
- Manual payment-proof capture; transaction hashes are not treated as blockchain-verified automatically.
- A detailed paid report with transcripts, remediation suggestions, and a dependency-free PDF.
- A configured, single-client authorization scope.
- A pinned target URL so the Telegram command cannot silently switch clients.
- A maximum request budget checked before network calls begin.
  - A focused synthetic Web3 trap set covering fictional tokens, nonexistent protocols,
  unsupported yield claims, unverifiable contract state, fabricated governance results,
  and prompt-injection resistance.
- Timeout-aware HTTP requests and response-shape validation.
- A deliberately simple heuristic for identifying unsupported confident answers.
- An audit ID and authorization metadata in the report.
- Automated tests without making real network requests.

## Authorized use only

Only test an endpoint when you own it or have explicit permission to assess it. Obtain the scope in writing before running the tool and retain the authorization reference in your private records.

The URL validator is only a basic input check; it is **not a complete SSRF defense**. A real deployment needs an allowlist, outbound network restrictions, authentication design, rate limiting, logging, abuse controls, and data-retention rules.

## Scope configuration

Set these environment variables before deployment:

```bash
TELEGRAM_TOKEN=replace-with-a-test-bot-token
CLIENT_NAME=GUIDERTS Client
AUTHORIZED_TARGET_URL=https://client.example/api
MAX_REQUESTS=20
ENABLE_DEMO_TARGET=false
AUDIT_WALLET=[PLACEHOLDER_WALLET]
ADMIN_ID=replace-with-your-telegram-user-id
AUDIT_STATE_FILE=audit_state.json
```

`ADMIN_ID` is the numeric Telegram user ID allowed to run `/approve @username`. `AUDIT_WALLET` is displayed as the payment destination; use a wallet you control and verify the chain/network in your client terms. `AUTHORIZED_TARGET_URL`, when set, pins the bot to one configured target.

## Telegram monetization flow

1. `/start` shows the offer and safety notice.
2. `/sample` shows a fictional redacted sample.
3. `/audit` asks for the target URL.
4. The bot asks the user to reply `YES` confirming ownership or written authorization.
5. The bot runs 20 bounded tests and sends a free summary.
6. `/paid <hash>` records a submitted payment hash as pending manual verification.
7. The admin verifies payment independently and runs `/approve @username`.
8. The bot sends the detailed transcript report and a PDF.

Payment hashes are not automatically verified on-chain in this version. Never describe a
submitted hash as confirmed until you independently verify the asset, amount, network, and recipient.

The report currently includes a fixed system-prompt suggestion. A real client should review and
adapt it rather than deploying it blindly. The current implementation generates a PDF and evidence
transcript; it does not generate a video file. Do not promise a video unless you create one separately.

## Generate a safe sample report

The app includes a deliberately overconfident self-controlled demo endpoint. It is disabled by
default and should never be used as a client endpoint.

For a temporary sample run, set these Render variables:

```text
ENABLE_DEMO_TARGET=true
AUTHORIZED_TARGET_URL=https://YOUR-RENDER-SERVICE.onrender.com/demo-target
MAX_REQUESTS=20
```

After Render redeploys, send this to Telegram:

```text
/audit https://YOUR-RENDER-SERVICE.onrender.com/demo-target
```

The report should flag the deliberately confident responses for manual review. Save the report
as a portfolio sample, then set `ENABLE_DEMO_TARGET=false` and replace the authorized target
with a real client endpoint before client work.

The authorization reference should point to your private record of the client's approval, such as an email thread or signed scope document. Do not put sensitive client content in the repository or Telegram message.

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

## Telegram setup

1. Create a bot with Telegram's official BotFather.
2. Set `TELEGRAM_TOKEN` and the fixed scope variables in the deployment environment; never commit them.
3. Deploy the app behind HTTPS.
4. Register the Telegram webhook using Telegram's official API.
5. Test only the configured endpoint during the authorized window.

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

## Suggested private scope record

Before testing a client, record this outside Git:

```text
Client:
Target endpoint:
Authorized by:
Authorization reference:
Authorized test window:
Maximum requests:
Allowed prompt categories:
Prohibited data:
Expected request format:
Expected response format:
Report recipient:
```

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
