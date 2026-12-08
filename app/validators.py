import re
from decimal import Decimal, InvalidOperation

MAX_AMOUNT = Decimal("99999999.99")


def validate_name(name):
    if not re.fullmatch(r"[A-Za-z][A-Za-z .]{2,29}", name):
        raise ValueError("Name must be 3 to 30 characters (English letters, space and dot only)")


def validate_pin(pin):
    if not re.fullmatch(r"\d{4}", pin):
        raise ValueError("PIN must be exactly 4 digits")


def validate_account_no(number):
    if not re.fullmatch(r"\d{6}", number):
        raise ValueError("Account number must be exactly 6 digits")


def parse_amount(text, allow_zero=False):
    cleaned = text.strip().replace(",", "")
    if cleaned == "" and allow_zero:
        return Decimal("0.00")
    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        raise ValueError("Amount must be a valid number")
    if not value.is_finite():
        raise ValueError("Amount must be a valid number")
    exponent = value.as_tuple().exponent
    if not isinstance(exponent, int) or exponent < -2:
        raise ValueError("Amount can have at most 2 decimal places")
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError("Amount must be greater than zero")
    if value > MAX_AMOUNT:
        raise ValueError("Amount is too large")
    return value.quantize(Decimal("0.01"))