"""UPI/Phone Scam Checker.

Check a UPI ID or phone number against crowdsourced scam reports before
paying a stranger. Anyone can report a scam identifier; a handful of
independent reports is enough to raise a caution flag.
"""

from __future__ import annotations

import hashlib
import os

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from app.identifiers import InvalidIdentifier, normalize_identifier
from app.models import Base, ScamReport
from app.rate_limit import check_limiter, client_key, report_limiter
from app.schemas import CheckResult, ReportCreate, ReportOut, Verdict

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./scam_reports.db")
CAUTION_THRESHOLD = 1
DANGER_THRESHOLD = 3

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="UPI Scam Checker",
    description=(
        "Check a UPI ID or phone number against crowdsourced scam reports "
        "before you pay a stranger online."
    ),
    version="0.1.0",
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_ip(ip: str) -> str:
    # We never store raw IPs — only a salted hash, purely to slow down
    # the same actor from spamming reports against a rival's number.
    salt = os.environ.get("IP_HASH_SALT", "dev-salt-change-me")
    return hashlib.sha256(f"{salt}:{ip}".encode()).hexdigest()


app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def serve_homepage():
    from fastapi.responses import FileResponse

    return FileResponse("app/static/index.html")


@app.get("/check/{identifier}", response_model=CheckResult)
def check_identifier(identifier: str, request: Request, db: Session = Depends(get_db)):
    check_limiter.check(client_key(request))

    try:
        normalized, id_type = normalize_identifier(identifier)
    except InvalidIdentifier as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    reports = db.scalars(
        select(ScamReport)
        .where(ScamReport.identifier == normalized)
        .order_by(ScamReport.reported_at.desc())
        .limit(20)
    ).all()

    count = len(reports)
    if count >= DANGER_THRESHOLD:
        verdict = Verdict.DANGER
    elif count >= CAUTION_THRESHOLD:
        verdict = Verdict.CAUTION
    else:
        verdict = Verdict.CLEAN

    return CheckResult(
        identifier=normalized,
        identifier_type=id_type,
        verdict=verdict,
        report_count=count,
        reports=[ReportOut.model_validate(r) for r in reports],
    )


@app.post("/report", status_code=status.HTTP_201_CREATED)
def report_identifier(payload: ReportCreate, request: Request, db: Session = Depends(get_db)):
    report_limiter.check(client_key(request))

    try:
        normalized, id_type = normalize_identifier(payload.identifier)
    except InvalidIdentifier as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    report = ScamReport(
        identifier=normalized,
        identifier_type=id_type,
        category=payload.category,
        description=payload.description,
        reporter_ip_hash=hash_ip(client_key(request)),
    )
    db.add(report)
    db.commit()

    return {"status": "recorded", "identifier": normalized, "identifier_type": id_type}
