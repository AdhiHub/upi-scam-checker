"""Normalizing and classifying UPI IDs vs phone numbers."""

from __future__ import annotations

import re

UPI_PATTERN = re.compile(r"^[\w.\-]{2,256}@[a-zA-Z]{2,64}$")
# Accepts optional +91, spaces, or dashes; normalizes to bare 10-digit number.
PHONE_PATTERN = re.compile(r"^(\+?91[\s-]?)?([6-9]\d{9})$")


class InvalidIdentifier(ValueError):
    pass


def normalize_identifier(raw: str) -> tuple[str, str]:
    """Return (normalized_identifier, identifier_type) or raise InvalidIdentifier."""
    cleaned = raw.strip()

    phone_match = PHONE_PATTERN.match(cleaned.replace(" ", "").replace("-", ""))
    if phone_match:
        return phone_match.group(2), "phone"

    if UPI_PATTERN.match(cleaned):
        return cleaned.lower(), "upi"

    raise InvalidIdentifier(
        "Expected a UPI ID (name@bank) or a 10-digit Indian phone number"
    )
