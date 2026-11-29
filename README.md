# LedgR

Your Shop. Your Voice. Your Ledger.

This checkout contains the Round 2 plan and initial runtime scaffold. Start with [PROJECT_STATE.md](PROJECT_STATE.md) for the actual status and next task.

## Local scaffold

With a running Docker engine and Compose, run:

```sh
docker compose config --quiet
docker compose up --build
```

Open [the scaffold](http://localhost:3000) and check [process health](http://localhost:3000/api/health). Expect the LedgR title and a JSON health status of ok. The frontend is bound to localhost. First build needs access to public image and package registries. The application configuration requires no API keys or .env file.

Run `docker compose logs frontend backend` for diagnostics and `docker compose down` to stop. The reserved storage volume is retained by normal shutdown. Storage and the merchant walkthrough are upcoming milestones in [the implementation plan](IMPLEMENTATION_PLAN.md).
