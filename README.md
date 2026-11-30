# LedgR

**Your Shop. Your Voice. Your Ledger.**

LedgR is a voice-first ledger for Indian kirana stores and small merchants. Speak or type a sale, expense or repayment, review the proposed allocation, and approve it before it reaches the ledger. The prototype handles English, Telugu, Hindi and supported mixed-language phrases.

## Quick start

Install Git and Docker with the Compose plugin. Start the Docker engine. The first build downloads public container images and packages.

```sh
git clone https://github.com/sushanth005/LedgR.git
cd LedgR
docker compose up
```

Open [LedgR on port 3000](http://localhost:3000). To rebuild after changes, run `docker compose up --build`. The local prototype requires no paid service, AI API key, external database or .env file. Public checkout availability is tracked in the release report.

## What works

- Reviewed sales with cash, UPI and customer credit, plus expenses, repayments and auditable reversals.
- Customer records, confirmed aliases, inventory, low-stock alerts, reporting and business queries from stored data.
- Core English, Telugu and Hindi interface controls, localized responses, and browser recovery for unfinished drafts and interrupted approvals.
- Editable WhatsApp reminders. WhatsApp handles contact selection and sending.
- A **simulated** bank SMS inbox for evidence matching. Recorded UPI remains pending independent verification.

Native Android overlays, actual bank SMS access, fully offline speech recognition, cloud sync and advance accounting are deferred. Secondary interface strings remain partly untranslated. Live Wispr dictation and audible regional speech have separate device gates.

## Demo and dictation

**Try Demo** starts an isolated ledger with demo customers and products. **Load Sample Shop Data** starts a different workspace containing synthetic transactions, stock and sample reconciliation evidence. Use **Try Demo** for the reproducible financial sequence.

Install and sign in to Wispr Flow on a supported device for live dictation. Open the floating Voice Copilot, select **Focus & Dictate**, then activate dictation using the shortcut configured in Wispr Flow. Review the completed text and select **Send transcript**. LedgR receives ordinary text in the focused field. You can type or paste there without Wispr. Regional playback depends on the browser and installed voices, and the response remains visible. Follow the [exact demo sequence](docs/DEMO_SCRIPT.md).

## Stack and configuration

React and Vite build the frontend. Nginx serves it and proxies same-origin API requests to FastAPI. SQLAlchemy and Alembic manage SQLite. The local intelligence engine deterministically normalizes transcript numbers, classifies intents and prepares reviewable transactions. The backend stores INR in integer paise.

| Optional setting | Default | Purpose |
| --- | --- | --- |
| `LEDGR_DB_PATH` | `/data/ledgr.sqlite3` in Compose | SQLite file path in the backend container. Keep it under `/data` to use the named volume. |
| `LEDGR_PUBLIC_ORIGIN` | Blank | Set an exact HTTPS origin such as `https://ledger.example` only behind a configured TLS terminator. |

See [.env.example](.env.example) and the [security notes](docs/SECURITY.md). The default listener binds to localhost. SQLite migrations run automatically. `docker compose down` followed by `docker compose up` retains the named `ledgr_data` volume. Avoid the `-v` flag when retaining records.

## Tests

```sh
docker compose config --quiet
docker compose ps
curl http://localhost:3000/api/health
```

Additional developer suites use Python and Node locally. They are optional for running the app.

```sh
cd backend
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests
cd ../frontend
npm ci
npx tsc --noEmit
npm run build
```

The [test report](docs/TEST_REPORT.md) gives the isolated Edge commands. The [release report](docs/RELEASE_REPORT.md) records clean-build, persistence and submission evidence.

## Troubleshooting

- **Port 3000 is busy.** Check `docker compose ps` and your local listeners. Free port 3000 or use a documented local Compose port override.
- **Docker startup or pull fails.** Check that the Docker engine is running, the Compose plugin is installed, and registry access works. Run `docker compose logs frontend backend`.
- **API or database unavailable.** Check `/api/health` and backend logs. Keep the SQLite path writable and under the mounted data directory. Preserve the volume and backups while investigating migration failures.
- **Dictation inserts no text.** Verify Wispr installation, sign-in, configured shortcut and OS microphone permission. Focus the transcript field before activation or paste the transcript.
- **Regional speech is silent.** Select an installed Telugu or Hindi voice where available. Use the visible response when the device cannot play it.

## Documentation

[Implementation plan](IMPLEMENTATION_PLAN.md) · [Project state](PROJECT_STATE.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API_REFERENCE.md) · [Accounting](docs/ACCOUNTING.md) · [Product audit](docs/PRODUCT_AUDIT.md) · [Financial regression](docs/REGRESSION_REPORT.md)

For optional Render, Vercel and Neon setup, see [Deployment](docs/DEPLOYMENT.md). Local startup continues to use SQLite and needs no cloud settings.
