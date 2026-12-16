"""Public payment instructions for PHANTOM DOWNLOADER.

These details are display-only. Do not grant Premium based on client input or
a screenshot/receipt. A trusted server must verify provider events first.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PaymentMethod:
    key: str
    display_name: str
    country: str
    receiver: str
    automatic_verification: bool = False


PAYMENT_METHODS = (
    PaymentMethod("airtel_money_rw", "Airtel Money", "RW", "0735941430"),
    PaymentMethod("mtn_momo_rw", "MTN MoMo", "RW", "0790577820"),
    PaymentMethod(
        "paypal",
        "PayPal",
        "International",
        "Configure the merchant receiver on the secure payment server",
    ),
)


def get_payment_methods() -> tuple[PaymentMethod, ...]:
    """Return configured payment instructions; not proof of payment."""
    return PAYMENT_METHODS
