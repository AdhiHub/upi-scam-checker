"""Pydantic request/response schemas."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator

VALID_CATEGORIES = {
    "fake_seller",
    "fake_customer_care",
    "qr_code_scam",
    "loan_app_fraud",
    "job_offer_scam",
    "other",
}


class Verdict(str, Enum):
    CLEAN = "clean"
    CAUTION = "caution"
    DANGER = "danger"


class ReportCreate(BaseModel):
    identifier: str = Field(..., min_length=3, max_length=255)
    category: str
    description: str | None = Field(default=None, max_length=500)

    @field_validator("category")
    @classmethod
    def category_must_be_known(cls, v: str) -> str:
        if v not in VALID_CATEGORIES:
            raise ValueError(f"category must be one of {sorted(VALID_CATEGORIES)}")
        return v


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category: str
    description: str | None
    reported_at: datetime


class CheckResult(BaseModel):
    identifier: str
    identifier_type: str
    verdict: Verdict
    report_count: int
    reports: list[ReportOut]
