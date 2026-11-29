# LedgR

Your Shop. Your Voice. Your Ledger.

The Round 2 backend supports an isolated demo, customer records, confirmed transaction drafts and ledger reports. Start with [PROJECT_STATE.md](PROJECT_STATE.md) for implementation status and the next task.

## Local scaffold

With a running Docker engine and Compose, run:

```sh
docker compose config --quiet
docker compose up --build
```

Open [the frontend scaffold](http://localhost:3000), check [storage health](http://localhost:3000/api/health), and try the backend through [Swagger UI](http://localhost:3000/api/docs). The site is bound to localhost. First build needs access to public image and package registries. Startup migrates SQLite automatically and requires no API keys or .env file.

Run `docker compose logs frontend backend` for diagnostics and `docker compose down` to stop. The ledger volume is retained by normal shutdown. Follow [the API reference](docs/API_REFERENCE.md) for payloads.

## Backend tests

From the repository root, with Python 3.13 or 3.14 in an activated virtual environment:

```sh
cd backend
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
```
