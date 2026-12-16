from datetime import datetime, timedelta, timezone

import pytest

from phantom_downloader.entitlements import (
    EntitlementError, EntitlementLedger, INITIAL_MAX_BYTES,
)


def test_new_account_has_four_initial_credits(tmp_path):
    ledger = EntitlementLedger(tmp_path / "ledger.db")
    ledger.create_free_account("guest-1")
    assert ledger.account_state("guest-1")["free_credits"] == 4


def test_initial_credits_are_limited_to_four_mb(tmp_path):
    ledger = EntitlementLedger(tmp_path / "ledger.db")
    ledger.create_free_account("guest-1")
    with pytest.raises(EntitlementError):
        ledger.authorize_download("guest-1", INITIAL_MAX_BYTES + 1)
    assert ledger.account_state("guest-1")["free_credits"] == 4


def test_initial_credit_is_consumed_once(tmp_path):
    ledger = EntitlementLedger(tmp_path / "ledger.db")
    ledger.create_free_account("guest-1")
    assert ledger.authorize_download("guest-1", 1024) == "free_credit"
    assert ledger.account_state("guest-1")["free_credits"] == 3


def test_verified_reward_is_one_use_and_idempotent(tmp_path):
    ledger = EntitlementLedger(tmp_path / "ledger.db")
    ledger.create_free_account("guest-1")
    assert ledger.grant_verified_reward("guest-1", "ad-event-123") is True
    assert ledger.grant_verified_reward("guest-1", "ad-event-123") is False
    for _ in range(4):
        ledger.authorize_download("guest-1", 100)
    assert ledger.authorize_download("guest-1", 500 * 1024 * 1024) == "verified_reward"
    with pytest.raises(EntitlementError):
        ledger.authorize_download("guest-1", 1)


def test_premium_payment_event_is_idempotent(tmp_path):
    ledger = EntitlementLedger(tmp_path / "ledger.db")
    ledger.create_free_account("user-1")
    expiry = datetime.now(timezone.utc) + timedelta(days=30)
    assert ledger.activate_premium("user-1", "payment-1", expiry) is True
    assert ledger.activate_premium("user-1", "payment-1", expiry) is False
    assert ledger.authorize_download("user-1", 10**10) == "premium"
