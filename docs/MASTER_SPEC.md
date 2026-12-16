# PHANTOM DOWNLOADER 4.0 — Master Specification

## 1. Product
- Name: PHANTOM DOWNLOADER 4.0 — International Edition.
- Target: Windows desktop.
- Brand: use the owner's supplied PHANTOM emblem for the application, installer, and executable. Do not substitute an invented logo.
- Visual style: dark interface with neon-green accents.
- Languages: English, French, Kinyarwanda.

## 2. Desktop experience
- Home Dashboard, Browser, Download Manager, Settings, Account, and Premium screens.
- Embedded Chromium browser; users can enter URLs.
- Detect downloads initiated from the embedded browser automatically.
- Download queue and progress; pause/resume/cancel where the protocol/server supports it.
- Scheduling, persistent history, configurable download folder.
- Keep controls accessible and never let ads cover navigation or download controls.

## 3. Free entitlement
- Grant exactly four initial download credits to a new Free identity.
- Each initial credit permits one download with a maximum file size of 4 MB.
- Initial credits do not reset.
- After those credits are exhausted, a rewarded ad may unlock exactly one selected download, regardless of file size.
- Rewarded-ad completion must be verified server-side; client-only callbacks must never mint credits.
- Enforce entitlements on the backend and maintain an auditable, atomic credit ledger.

## 4. Banner advertising
- Free users: bottom banner placement on:
  1. Home Dashboard
  2. Browser
  3. Download Manager
- Premium users: no banner ads.
- Banner ads are distinct from rewarded ads.
- Ads must not obscure browser content, download controls, or accessibility features.
- Ad provider and consent implementation are pending provider/policy review.

## 5. Premium subscriptions
- Weekly: USD 0.58.
- Monthly: USD 2.50.
- Yearly: USD 30.00.
- Auto-renew at the selected interval; provide a clear cancellation path.
- Entitlement remains active only while provider/server subscription state is valid.
- Benefits: ad-free experience, unlimited downloads, no per-file size cap, priority speed, full browser and download manager.
- Implement server-side webhook verification, idempotency, renewal, cancellation, expiry, and audit records.
- Fair-use safeguards and exact priority-speed policy remain to be designed.

## 6. Payments
Configured payment instructions in the desktop UI: Airtel Money Rwanda `0735941430`; MTN MoMo Rwanda `0790577820`; PayPal receiver account must be configured securely on the server. Bank transfer and Western Union remain planned.
- Provider and country availability must be validated before launch.
- Bank transfer and Western Union may require manual reconciliation.
- Never activate Premium from an uploaded receipt alone.
- No Bitcoin or cryptocurrency payment option.
- Do not store payment card data in the desktop client.

## 7. Identity and accounts
- Guest mode before registration.
- Email/password registration with email verification.
- Password reset.
- Two-factor authentication.
- Profile management.
- Admin dashboard for users, subscriptions, payments, ad events, and download statistics.
- Guest-to-account migration preserves remaining free credits, verified reward entitlements, download history, preferences, scheduled downloads, and valid subscription state.
- Migration must be authenticated, atomic, and protected against replay/double-credit.

## 8. Cloud/backend
- Managed-cloud architecture, initially developed and tested on free tiers/local development.
- No paid hosting, provider subscription, or charge without explicit owner approval.
- Free tiers can sleep, impose quotas, or require payment details; production suitability must be checked before deployment.
- Keep secrets in server environment variables, never in the desktop executable.

## 9. Security and privacy
- HTTPS for remote services.
- Password hashing with Argon2id or a vetted equivalent.
- Server-authoritative account, credit, ad, payment, and subscription state.
- Verify provider signatures/webhooks; idempotent event processing.
- Least-privilege admin roles and audit logging.
- Do not log passwords, access tokens, payment secrets, or sensitive browsing data.
- Provide privacy notice, data retention/deletion process, and ad consent where legally required.

## 10. Quality and release gates
- Unit tests for entitlements, credit ledger, migration, and subscription lifecycle.
- Integration tests for download capture and browser interaction.
- Windows build and clean-machine smoke test.
- Verify installer and executable use the supplied logo.
- Security review before connecting real payment or advertising accounts.
- Do not describe a feature as live until it has been integrated and tested with its provider.
