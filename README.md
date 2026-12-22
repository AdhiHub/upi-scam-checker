# UPI Scam Checker

Check a UPI ID or phone number against crowdsourced scam reports **before** you pay a stranger online — for OLX/Facebook Marketplace sellers, "customer care" numbers, and QR code payments.

**No installation needed to use it** — open the web page, type a UPI ID or phone number, get an instant answer. No login, no app to download.

## Deploy your own copy in one click

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/AdhiHub/upi-scam-checker)

Render's free tier spins up a live public URL automatically from the `render.yaml` in this repo — no server setup, no command line.

## Why

UPI fraud in India is common and growing: fake sellers who vanish after payment, fake customer-care numbers, and scam QR codes. There's no quick, free way to check "has this number scammed someone before?" before you pay. This is that check.

## How it works

- Anyone can **report** a UPI ID or phone number that scammed them, with a category and short description.
- Anyone can **check** an identifier before paying. A single report shows a caution flag; three or more independent reports show a danger flag.
- No accounts, no personal data stored — only a salted hash of the reporter's IP, purely to slow down spam/abuse of the report endpoint.

## API

```
GET  /check/{identifier}   → verdict: clean | caution | danger, plus report details
POST /report                → { "identifier": "...", "category": "...", "description": "..." }
GET  /health                → liveness check
```

Categories: `fake_seller`, `fake_customer_care`, `qr_code_scam`, `loan_app_fraud`, `job_offer_scam`, `other`

## Running locally

**With Docker (simplest — one command, nothing else to install):**

```bash
docker build -t upi-scam-checker .
docker run -p 8000:8000 upi-scam-checker
```

**Without Docker:**

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Then open `http://localhost:8000` in your browser — that's the actual usable web page. Developers can also hit `http://localhost:8000/docs` for interactive API docs.

## Tests

```bash
pytest -v
```

## Limitations (honest, on purpose)

- Reports are self-submitted and unverified — this is a signal, not proof. Always use your own judgment too.
- The rate limiter is in-memory and per-process; a production deployment behind multiple workers would need a shared store (Redis) instead.
- This is an MVP: no admin moderation UI yet for removing bad-faith reports.

## License

MIT — see [LICENSE](LICENSE).
