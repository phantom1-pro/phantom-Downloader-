# PHANTOM DOWNLOADER 4.0 — International Edition

A Windows desktop download manager with an embedded browser, automatic download capture, account tiers, and a cloud-ready backend.

## Project status
Initial development scaffold. Features in the product specification are planned; payment, advertising, cloud authentication, and subscription services are **not yet integrated**.

## Confirmed product decisions
- Windows desktop application with embedded Chromium browser.
- Automatically detect browser downloads; queue, pause, resume, cancel, schedule, and retain download history.
- Free plan: 4 initial downloads, each up to 4 MB; initial credits do not reset.
- After initial credits are exhausted, one verified rewarded ad unlocks one user-selected download of any size.
- Free users see bottom banner ads on Home Dashboard, Browser, and Download Manager. Premium users see no banner ads.
- Premium plans: $0.58 weekly, $2.50 monthly, $30 yearly; automatic renewal with user cancellation.
- Premium benefits: no ads, unlimited downloads, no size cap, priority speed, full browser and manager access.
- Payment instructions currently displayed in the app: Airtel Money Rwanda `0735941430`; MTN MoMo Rwanda `0790577820`; PayPal receiver is read from the `PHANTOM_PAYPAL_RECEIVER_EMAIL` environment variable (do not commit personal receiver details to the public repository). These details do not provide automatic payment confirmation.
- Guest and registered accounts; email verification, password reset, 2FA, profile, admin dashboard, and secure guest-to-account migration.
- Initial interface languages: English, French, Kinyarwanda.
- Free-first cloud development. No paid service may be enabled without explicit owner approval.

## Development
See [docs/MASTER_SPEC.md](docs/MASTER_SPEC.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

The initial desktop shell uses Python and PySide6. Build and test instructions will be expanded as implementation progresses.
