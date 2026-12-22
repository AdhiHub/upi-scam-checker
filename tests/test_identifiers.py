import pytest

from app.identifiers import InvalidIdentifier, normalize_identifier


@pytest.mark.parametrize(
    "raw,expected_id,expected_type",
    [
        ("9876543210", "9876543210", "phone"),
        ("+91 98765 43210", "9876543210", "phone"),
        ("91-9876543210", "9876543210", "phone"),
        ("scammer@okaxis", "scammer@okaxis", "upi"),
        ("Scammer123@YBL", "scammer123@ybl", "upi"),
    ],
)
def test_normalize_valid_identifiers(raw, expected_id, expected_type):
    normalized, id_type = normalize_identifier(raw)
    assert normalized == expected_id
    assert id_type == expected_type


@pytest.mark.parametrize("raw", ["123", "not-an-identifier", "12345", ""])
def test_rejects_invalid_identifiers(raw):
    with pytest.raises(InvalidIdentifier):
        normalize_identifier(raw)
