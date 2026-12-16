# Initial Architecture

## Desktop client
- Python 3.11+
- PySide6 for the Windows desktop UI.
- Qt WebEngine (Chromium) for the embedded browser.
- A dedicated download service layer so UI and browser events do not own entitlement decisions.
- Local SQLite for non-authoritative preferences and download history cache.

## Cloud services (planned)
- HTTPS API for identity, entitlement, credit ledger, ad reward verification, payment events, and subscription state.
- Managed PostgreSQL database.
- Object storage only if a later feature requires it.
- Provider secrets stored only in backend environment variables.

## Trust boundaries
The desktop client is untrusted. It may request a download or submit a provider event reference, but it cannot decide that a reward was earned, a payment succeeded, or Premium is active. The backend validates provider signatures and applies idempotent transactions.

## Development stages
1. Desktop shell and navigation.
2. Embedded browser and download interception.
3. Local download queue and history.
4. Backend API and database schema.
5. Guest/registered identity and migration.
6. Free entitlements and verified rewarded-ad integration.
7. Banner ads and consent.
8. Premium lifecycle and payment providers.
9. Admin dashboard, security review, packaging, and Windows QA.

The cloud provider is intentionally not selected yet. Compare currently available free tiers before deploying; never enable paid resources without explicit approval.
