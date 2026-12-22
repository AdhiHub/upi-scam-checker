<div align="center">

# 🛡️ UPI Scam Checker

**Check a UPI ID or phone number for scam reports — before you pay a stranger.**

[![Tests](https://github.com/AdhiHub/upi-scam-checker/actions/workflows/test.yml/badge.svg)](https://github.com/AdhiHub/upi-scam-checker/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/built%20with-FastAPI-009688)](https://fastapi.tiangolo.com/)

<img src="assets/demo.gif" alt="Demo: typing a phone number shows a clean result, typing a reported UPI ID shows a danger warning with report details" width="640">

</div>

---

## The problem

UPI fraud in India is common and growing — fake OLX/Marketplace sellers who vanish after payment, fake "customer care" numbers, scam QR codes. There's no quick, free way to check *"has this number scammed someone before?"* before you pay. This is that check.

## Try it in 10 seconds

No installation, no login — just a search box.

1. Open the web page
2. Paste a UPI ID (`seller@okaxis`) or a phone number
3. Get an instant ✅ clean / ⚠️ caution / 🚫 danger verdict

Anyone who's been scammed can also submit a report in a few clicks, so the next person is warned.

## Deploy your own copy — one click, free

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/AdhiHub/upi-scam-checker)

Render's free tier spins up a live public URL straight from the `render.yaml` in this repo — no server setup, no command line.

## Run it yourself

<table>
<tr><td>

**With Docker** (simplest)
```bash
docker build -t upi-scam-checker .
docker run -p 8000:8000 upi-scam-checker
```

</td><td>

**Without Docker**
```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

</td></tr>
</table>

Then open `http://localhost:8000` — that's the real web page. Developers can also hit `http://localhost:8000/docs` for interactive API docs.

## How it works

- Anyone can **report** a UPI ID or phone number that scammed them, with a category and short description.
- Anyone can **check** an identifier before paying. One report → caution. Three or more independent reports → danger.
- No accounts, no personal data stored — only a salted hash of the reporter's IP, purely to slow down spam/abuse of the report endpoint.

### API

| Endpoint | Method | What it does |
|---|---|---|
| `/check/{identifier}` | `GET` | Returns a verdict (`clean` / `caution` / `danger`) plus matching reports |
| `/report` | `POST` | Submits a scam report — `{ "identifier": "...", "category": "...", "description": "..." }` |
| `/health` | `GET` | Liveness check |

**Categories:** `fake_seller` · `fake_customer_care` · `qr_code_scam` · `loan_app_fraud` · `job_offer_scam` · `other`

## Tests

```bash
pytest -v
```

16 tests covering identifier validation, the report → check flow, verdict escalation, and rate limiting — all run automatically on every push via GitHub Actions.

## Limitations (honest, on purpose)

- Reports are self-submitted and unverified — this is a signal, not proof. Always use your own judgment too.
- The rate limiter is in-memory and per-process; a production deployment behind multiple workers would need a shared store (Redis) instead.
- This is an MVP: no admin moderation UI yet for removing bad-faith reports.

## License

MIT — see [LICENSE](LICENSE).
