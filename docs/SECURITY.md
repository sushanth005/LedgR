# Security

- Session cookies are HttpOnly and SameSite=Lax. Session tokens are random and stored as digests. Mutating API requests enforce same-origin browser context. Passwords use salted scrypt with one concurrent hash per backend worker and a retryable HTTP 503 when busy.
- Business scoping is derived from the session. Confirmation validates the draft revision, exact amounts and approval while holding a database write lock. Posted ledger rows are append-only and reversals leave an audit trail.
- Native audio does not reach LedgR. Transcripts are untrusted text and can contain customer information. Browser recovery and SQLite contain local business data. Use a dedicated browser profile on shared devices, avoid real bank messages in the simulator, and restrict access to volume backups.
- Default Compose listens on localhost over HTTP. For a TLS terminator, retain the private/local listener, preserve the public Host header, and set `LEDGR_PUBLIC_ORIGIN` to the exact HTTPS browser origin with no path. The API uses that configured origin for write checks and issues Secure cookies. Terminate HTTPS before traffic reaches Nginx.
- The prototype has no external identity, hosted secret management, device attestation, or independently verified bank settlement. Resetting a demo rotates its session into a fresh workspace and preserves old journal records.
