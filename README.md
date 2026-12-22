# UPI Scam Checker

Check a UPI ID or phone number against crowdsourced scam reports **before** you pay a stranger online — for OLX/Facebook Marketplace sellers, "customer care" numbers, and QR code payments.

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

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` for interactive API docs.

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
