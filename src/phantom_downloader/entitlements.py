"""Server-side entitlement ledger primitives.

This module is intended for the backend only. Never trust a desktop-client
claim that an ad was watched or a payment succeeded. Call grant_verified_reward
only after validating the ad network's server-to-server reward callback, and
activate Premium only after validating the payment provider webhook.
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


INITIAL_FREE_CREDITS = 4
INITIAL_MAX_BYTES = 4 * 1024 * 1024


class EntitlementError(Exception):
    """A download is not covered by the account's current entitlement."""


class EntitlementLedger:
    def __init__(self, database: str | Path) -> None:
        self.database = str(database)
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS accounts (
                    user_id TEXT PRIMARY KEY,
                    free_credits INTEGER NOT NULL,
                    premium_until TEXT
                );
                CREATE TABLE IF NOT EXISTS reward_unlocks (
                    event_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    consumed INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS ledger_events (
                    event_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=15, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def create_free_account(self, user_id: str) -> None:
        if not user_id:
            raise ValueError("user_id is required")
        with self._transaction() as db:
            db.execute(
                "INSERT OR IGNORE INTO accounts(user_id, free_credits) VALUES(?, ?)",
                (user_id, INITIAL_FREE_CREDITS),
            )

    def grant_verified_reward(self, user_id: str, provider_event_id: str) -> bool:
        """Grant one download only for a unique, already-verified provider event."""
        if not provider_event_id:
            raise ValueError("provider_event_id is required")
        with self._transaction() as db:
            if not db.execute("SELECT 1 FROM accounts WHERE user_id=?", (user_id,)).fetchone():
                raise KeyError("unknown account")
            try:
                db.execute(
                    "INSERT INTO reward_unlocks(event_id, user_id) VALUES(?, ?)",
                    (provider_event_id, user_id),
                )
            except sqlite3.IntegrityError:
                return False
            return True

    def activate_premium(self, user_id: str, provider_event_id: str,
                         premium_until: datetime) -> bool:
        """Activate/extend Premium after the payment webhook is verified."""
        if premium_until.tzinfo is None:
            raise ValueError("premium_until must be timezone-aware")
        with self._transaction() as db:
            if not db.execute("SELECT 1 FROM accounts WHERE user_id=?", (user_id,)).fetchone():
                raise KeyError("unknown account")
            try:
                db.execute(
                    "INSERT INTO ledger_events(event_id,user_id,event_type,created_at) VALUES(?,?,?,?)",
                    (provider_event_id, user_id, "premium_payment", datetime.now(timezone.utc).isoformat()),
                )
            except sqlite3.IntegrityError:
                return False
            db.execute(
                "UPDATE accounts SET premium_until=? WHERE user_id=?",
                (premium_until.astimezone(timezone.utc).isoformat(), user_id),
            )
            return True

    def authorize_download(self, user_id: str, size_bytes: int) -> str:
        """Atomically consume one valid entitlement and return its source."""
        if size_bytes < 0:
            raise ValueError("size_bytes cannot be negative")
        with self._transaction() as db:
            account = db.execute(
                "SELECT free_credits, premium_until FROM accounts WHERE user_id=?",
                (user_id,),
            ).fetchone()
            if account is None:
                raise KeyError("unknown account")

            expiry = account["premium_until"]
            if expiry:
                until = datetime.fromisoformat(expiry)
                if until > datetime.now(timezone.utc):
                    return "premium"

            if account["free_credits"] > 0:
                if size_bytes > INITIAL_MAX_BYTES:
                    raise EntitlementError("initial free credits are limited to 4 MB per download")
                db.execute(
                    "UPDATE accounts SET free_credits=free_credits-1 WHERE user_id=? AND free_credits>0",
                    (user_id,),
                )
                return "free_credit"

            reward = db.execute(
                "SELECT event_id FROM reward_unlocks WHERE user_id=? AND consumed=0 ORDER BY rowid LIMIT 1",
                (user_id,),
            ).fetchone()
            if reward:
                db.execute(
                    "UPDATE reward_unlocks SET consumed=1 WHERE event_id=? AND consumed=0",
                    (reward["event_id"],),
                )
                return "verified_reward"
            raise EntitlementError("no download credit available")

    def account_state(self, user_id: str) -> dict:
        with self._connect() as db:
            row = db.execute(
                "SELECT free_credits, premium_until FROM accounts WHERE user_id=?",
                (user_id,),
            ).fetchone()
        if row is None:
            raise KeyError("unknown account")
        return {"free_credits": row["free_credits"], "premium_until": row["premium_until"]}
