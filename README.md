# LedgR

LedgR is a voice-first ledger for small Indian shops. Dictate or type an English, Telugu, Hindi, or mixed-language sale, expense, or repayment. Review the proposed amounts and customer before saving.

## Run locally

With Docker and Compose running, use:

```sh
docker compose up --build
```

Open [LedgR](http://localhost:3000). **Try Demo** opens a fresh ledger with a sample catalogue. **Load Sample Shop Data** opens a separate demo with synthetic sales, repayments, inventory and simulated SMS evidence. The first build downloads public dependencies. Startup requires no API keys or .env file.

To try a split sale, open the Voice Copilot and type or dictate “Ramesh bill five hundred, two hundred cash, two hundred UPI, remaining credit.” Check the ₹500 preview and choose **Confirm & Save**. Wispr Flow enters text into the focused field through its desktop dictation workflow. Typing or pasting works independently. See [the demo script](docs/DEMO_SCRIPT.md).

SQLite migrations run at startup. Normal `docker compose down` retains the ledger volume. The HTTP listener binds to localhost. See [Security](docs/SECURITY.md) for an optional HTTPS deployment setting.

## Verify

```sh
cd backend
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests
```

- [API reference](docs/API_REFERENCE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Accounting](docs/ACCOUNTING.md)
- [Dependencies](docs/DEPENDENCIES.md)
- [Test report](docs/TEST_REPORT.md)
- [Release status](PROJECT_STATE.md)

## Interface and voice language

Choose English, Telugu or Hindi under Settings. The selected interface language follows the workspace across browser refreshes. The copilot's separate speech-language selector controls interpretation and spoken response. Some secondary interface copy remains English. [Product audit and readiness](docs/FINAL_READINESS.md)

## Feature completion follow-up

Customer profiles support editing the display name. The existing customer identity, balance, confirmed aliases and recorded transactions are preserved. Inventory can be searched by product name or a regional alias. Dashboard shows recent transactions for the selected dates and current low-stock products. See the existing feature matrix for capabilities still limited or deferred.
