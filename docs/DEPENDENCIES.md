# Dependencies

| Component | Use and fallback |
| --- | --- |
| FastAPI and Uvicorn | HTTP validation, routes and server. Pins are in backend/requirements.txt. |
| SQLAlchemy, Alembic and SQLite | Scoped queries, transactional writes, migrations and local persistence. Compose mounts the SQLite data directory on a named volume. |
| React, React Router, TypeScript, Vite and Tailwind CSS | Responsive web client and production build. Version constraints and lock file live in frontend. |
| Recharts and Lucide | Dashboard chart and interface icons. |
| Nginx and Docker Compose | Same-origin frontend/API proxy and local service startup. Initial builds need registry access. |
| Wispr Flow | Optional desktop dictation into the browser's ordinary transcript field. Microphone, vendor account and vendor service availability depend on the device. Typed and pasted transcripts are supported. LedgR calls no Wispr API. |
| Browser speech synthesis | Reads returned localized text when the platform exposes a suitable voice. The same response is visible when audio is unavailable. |
| WhatsApp | Opens a merchant-approved share link. Sending and delivery happen outside LedgR. |
| Playwright and HTTPX | Test clients only. Browser acceptance uses installed Edge or Chromium. |

No external AI service, bank API, WhatsApp API key or .env file is required. Frozen lock files and pinned backend dependencies aid reproducible installs. Base image tags can move and a full dependency vulnerability assessment remains release work.
