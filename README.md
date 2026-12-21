# Pocketglass -- DriftwoodPay Wallet (IAP Receipt Replay)

![banner](banner.jpeg)

**Difficulty: Legendary tier.** Seventh box of **Pocketglass**. Root/
tamper detection on the wallet's "Restore purchases" flow is entirely
client-side theatre -- the backend never checks any of it -- and the
real bug is that purchase receipts are never marked consumed, so
validating the same receipt token repeatedly keeps granting credits.
Chain that into a staff promo code, an admin preview token, and a
vault export. 10 real flags, no decoys.
