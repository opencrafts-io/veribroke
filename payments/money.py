from decimal import Decimal

CURRENCY_EXPONENT = {"KES": 2, "USD": 2, "JPY": 0, "KWD": 3}


class MoneyError(ValueError):
    """Base class so callers can catch money problems specifically."""


class UnsupportedCurrency(MoneyError):
    pass


class InvalidAmount(MoneyError):
    pass


def exponent(currency: str) -> int:
    try:
        return CURRENCY_EXPONENT[currency]
    except KeyError:
        raise UnsupportedCurrency(f"Unsupported currency: {currency!r}") from None


def minor_to_major(amount_minor: int, currency: str) -> Decimal:
    if isinstance(amount_minor, bool) or not isinstance(amount_minor, int):
        raise InvalidAmount("amount_minor must be an integer")
    return Decimal(amount_minor).scaleb(-exponent(currency))


def major_to_minor(amount: Decimal, currency: str) -> int:
    if not isinstance(amount, Decimal):
        # Rejects float (and str/int) so nobody passes an imprecise value in
        raise InvalidAmount("amount must be a Decimal")
    minor = amount.scaleb(exponent(currency))
    if minor != minor.to_integral_value():
        raise InvalidAmount(f"Too many decimal places for {currency}: {amount}")
    return int(minor)


# Daraja (M-Pesa Kenya) rules: KES only, positive, whole shillings
def to_daraja_amount(amount_minor: int, currency: str) -> int:
    if currency != "KES":
        raise UnsupportedCurrency(f"Daraja only supports KES, got {currency!r}")
    major = minor_to_major(amount_minor, currency)
    if major <= 0:
        raise InvalidAmount("Amount must be positive")
    if major != major.to_integral_value():
        raise InvalidAmount("M-Pesa only supports whole shillings")
    return int(major)
