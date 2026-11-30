# Deploy LedgR with Neon, Render and Vercel

LedgR supports two independent deployment paths. Local Docker Compose starts Nginx and FastAPI on port 3000 and persists SQLite in `ledgr_data`. It does not read or pass a cloud database URL. The public deployment uses Vercel as the browser origin, Render as the API runtime and Neon for persistent PostgreSQL. No provider has been provisioned by this change.

| Setting | Where | Exact value or action |
| --- | --- | --- |
| Git source | GitHub | Publish the reviewed candidate to your LedgR repository and connect the same branch to both services |
| Backend root | Render | `backend` |
| Runtime / Dockerfile / context | Render | Docker / `./Dockerfile` / `.`, relative to backend |
| Docker install / startup | Render | Dockerfile installs `pip install --no-cache-dir -r requirements.txt` and runs `python -m app.server` |
| Native alternative | Render | Build `pip install -r requirements.txt`, start `python -m app.server`, use Python 3.13 |
| `PORT` | Render runtime | Set by Render. Server binds `0.0.0.0` and defaults to 8000 outside Render |
| `RENDER` | Render runtime | Render supplies `true`. Startup requires the two cloud settings below |
| `DATABASE_URL` | Render secret environment | Direct Neon `postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=verify-full` URI |
| `LEDGR_PUBLIC_ORIGIN` | Render environment | Exact Vercel production HTTPS origin such as `https://my-ledgr.vercel.app`, without a path or trailing slash |
| Health path | Render | `/api/health` |
| Frontend root | Vercel | `frontend` |
| Framework | Vercel | Vite |
| Install / build / output | Vercel | `npm ci` / `npm run build` / `dist` |
| Frontend environment | Vercel | No application variables required. API requests use relative `/api/` paths |
| API routing | frontend/vercel.json | Replace `https://replace-with-render-backend.invalid` with your Render service's actual HTTPS origin |
| `LEDGR_DB_PATH` | Optional local backend setting | `/data/ledgr.sqlite3` in Compose. Ignored when using PostgreSQL |

## 1. Create Neon storage

1. Create a Neon project and a database branch dedicated to this deployment. Choose a region near your Render service.
2. In the Neon Connect dialog, select the database and a role allowed to create tables and functions in its schema. Disable connection pooling for the copied URL so migrations and application connections use the direct endpoint. Use a separate branch and URL for staging.
3. Store the URI only in Render's secret environment. Preserve the database name, host and connection options such as `channel_binding`. The app enforces `sslmode=verify-full` and uses the system trust store unless an explicit `sslrootcert` path is supplied. Keep the hostname from Neon, since certificate verification uses it. [Neon connection documentation](https://neon.com/docs/connect/connect-from-any-app)

## 2. Deploy the API on Render

1. In Render, connect your GitHub repository and import the root `render.yaml` Blueprint. Alternatively create a Docker Web Service with the table above. Review the plan and region before creating the service.
2. Enter `DATABASE_URL` and `LEDGR_PUBLIC_ORIGIN` in the dashboard. If you do not yet know the Vercel origin, reserve/create the Vercel project before completing this step. Update Render if you later change frontend domains.
3. Deploy and copy the HTTPS origin Render assigns. Open `https://YOUR-API.onrender.com/api/health`. A healthy response is `{"status":"ok"}`. The health endpoint checks migration revision and storage queries. Startup runs Alembic before serving traffic and fails when a configured PostgreSQL connection or migration fails. PostgreSQL migrations are transactional and serialized. No Neon credentials are consumed during the container build. [Render Blueprints](https://render.com/docs/blueprint-spec) · [Render health checks](https://render.com/docs/health-checks)

Authentication uses database-backed opaque session tokens and salted password hashes. There is no application-wide JWT signing secret to configure. Hosted session cookies are HttpOnly, Secure and SameSite=Lax with path `/api`. API mutations enforce the configured origin, and CORS only lists that exact HTTPS origin. Use the Vercel proxy for browser sessions; direct Render calls are useful for health and server-side diagnostics. Unconfigured Vercel preview origins cannot post into the production workspace.

## 3. Deploy the frontend on Vercel

1. Replace the reserved `.invalid` proxy target in `frontend/vercel.json` with the API origin copied from Render. Keep the `/api/:path*` pattern on both sides. Commit the endpoint change to the deployment branch. The Render origin is public routing information.
2. Import the same GitHub repository in Vercel. Select root `frontend`, preset Vite and the build settings above. Deploy and confirm its production origin matches Render's `LEDGR_PUBLIC_ORIGIN`.
3. Test `https://YOUR-FRONTEND.vercel.app/api/health`. It must return JSON from Render. Visit and refresh `/dashboard`, `/customers` and `/settings`. The SPA rewrites cover the application's routes and leave static assets and API paths separate. [Vercel rewrites](https://vercel.com/docs/project-configuration/vercel-json#rewrites)

Never put `DATABASE_URL`, passwords, session tokens or other secrets in a `VITE_*` variable, Git, build arguments or client bundles. Use separate, isolated demo workspaces for public evaluation. A demo is created only when requested by its user, and automatic database migrations do not add new demo records on restarts.

## 4. Prove the public deployment

- Open the Vercel site in a private browser window. Choose **Try Demo**, submit a typed or dictated synthetic split sale, review and explicitly approve it. Verify receipt, dashboard totals, browser refresh and logout.
- Test a protected API without a session, then verify a second demo cannot access the first demo's records. Inspect browser cookie attributes and confirm the client only calls the Vercel origin. Verify a foreign Origin is refused on writes.
- Restart or redeploy the Render API and verify that a previously posted receipt and customer balance are still available through Vercel. Test in a staging Neon branch first.
- Test installed Wispr Flow and available regional browser voices separately. The application still uses the same focused transcript field and does not require a provider key.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Render never becomes healthy | Inspect startup logs for a missing URL/origin, TLS or role permissions, migration error, or a custom start command that overrides the PORT-aware entry point. |
| TLS verification fails | Use the Neon hostname and a trusted CA. Verify the full URI and any optional certificate path. |
| Vercel API returns 502, 404, or HTML | Check the HTTPS Render health endpoint directly, replace the reserved proxy host, verify the frontend root, and redeploy. |
| Sign-in fails or write returns 403 | Verify Render's exact public origin and use the Vercel production URL. Confirm the proxy carries Set-Cookie. |
| Hard refresh shows 404 | Check that Vercel loads frontend/vercel.json and that the path matches a defined SPA rewrite. |
| PostgreSQL is unavailable | Restore connectivity and redeploy. The app does not silently switch to a local database. |
| Existing local records are missing in cloud | The new database is separate. Startup migrates the schema only. A reviewed data-transfer procedure is a separate task. |

## Mandatory local evaluation

```sh
docker compose up
```

Open http://localhost:3000. Compose still uses SQLite by default with no .env file, cloud credentials or API keys. Use normal `docker compose down` to stop while retaining the local volume.
