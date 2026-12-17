"""Public payment instructions for PHANTOM DOWNLOADER.

These details are display-only. Do not grant Premium based on client input or
a screenshot/receipt. A trusted server must verify provider events first.
"""
import os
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
        os.environ.get(
            "PHANTOM_PAYPAL_RECEIVER_EMAIL",
            "PayPal receiver will appear after secure configuration",
        ),
    ),
)


def get_payment_methods() -> tuple[PaymentMethod, ...]:
    """Return configured payment instructions; not proof of payment."""
    receiver = os.environ.get(
        "PHANTOM_PAYPAL_RECEIVER_EMAIL",
        "PayPal receiver will appear after secure configuration",
    ).strip()
    return tuple(
        PaymentMethod(
            method.key,
            method.display_name,
            method.country,
            receiver if method.key == "paypal" else method.receiver,
            method.automatic_verification,
        )
        for method in PAYMENT_METHODS
    )
