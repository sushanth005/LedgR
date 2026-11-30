# LedgR Round 2 release report

**Status: NOT_READY.** The local release candidate passes the technical Docker checks. The public repository is still on an earlier revision, and live dictation, audible regional speech and the submission video remain open.

## Candidate and publication

- Candidate: Round 2 local release candidate, branch `main`, base commit `5e844ea`, plus the working-tree release configuration and documentation described below.
- Anonymous GitHub API returned HTTP 200 with `private: false`. Anonymous Git reported public `main` at `b0c740e43f68c48a79a2c8e27a67edcb70473cd0`. The local candidate is five commits ahead before release changes are committed. No push or deployment was performed.
- The six-page pitch PDF is 10,582 bytes and text extraction succeeded on every page. The video URL, live device evidence and organiser originality review are pending.
- Inventory of tracked backend/frontend application source: 58 files and 7,486 nonblank lines. This is a volume check. Whether lines qualify as meaningful original hackathon work requires organiser-rule and contributor review.

## Clean Docker acceptance

| Check | Evidence | Result |
| --- | --- | --- |
| Source-only candidate | Exported tracked files from local HEAD with `git archive` into a separate directory. Copied the changed frontend Dockerfile as the candidate overlay. Verified absence of .env files, installed dependency folders, local venv and backend data directory. Unset LedgR settings and common provider/database variables in the test process. | PASS |
| Initial setup attempt | Two snapshot attempts failed before build because the PowerShell environment reset exposed an empty Compose env-file path. Removing the variables fixed Compose config. | Resolved |
| Dependency install and build | `docker compose config --quiet`, then isolated `docker compose build --pull --no-cache`. Node installed the committed lockfile using npm ci. Python installed the pinned direct requirements. Vite completed its production build. | PASS |
| Keyless startup | `docker compose up --detach --wait`, followed by `docker compose ps` and API health. A new isolated named volume was created and migrated. The isolated host port was 3040 to leave the normal merchant stack running. | PASS |
| Plain startup auto-build | A second new isolated project on port 3041 had no project images. Plain `docker compose up --detach --wait` built both images and initialized a separate fresh volume. | PASS |
| Standard evaluator port | Edge loaded the LedgR welcome screen and healthy API at http://localhost:3000 at 1280×800 and 390×844. | PASS |
| Persistence | Isolated `docker compose down` followed by `docker compose up --build --detach --wait`. An approved sale, dashboard, customer receivable and exported records matched after restart. | PASS |
| Backend and type check | `python -m unittest discover -s tests` and `node_modules/.bin/tsc --noEmit` from their respective directories. | PASS, 62 tests |
| Edge smoke and voice-first transcript acceptance | `py -3.14 tests/voice_e2e.py --url http://127.0.0.1:3040 --channel msedge`. Main suite at 1280×800 and 390×844, exact multilingual financial sequence and mobile feature smoke. Separate route sweep and synthetic register/logout/browser login also passed. | PASS |
| Device capture and speech | Exact manual procedure in DEMO_SCRIPT.md. | NOT_RUN |

The clean persistence test posted a ₹50 cash sale into a synthetic sample workspace. Receipt ID `428dd63e-d2be-4831-95d5-26fef8ca555c` was available after container removal and re-creation. Four transactions and all compared export collections persisted, including payments, ledger postings, customer and product aliases, inventory movements, simulated reconciliation and audit events. The dashboard remained at ₹250 sales, ₹125 collected cash, ₹50 recorded UPI and ₹75 outstanding. The retained customer balance was ₹75, and the exported seed row counts remained stable. The exact browser flow separately verified ₹500 revenue, ₹270 collected cash, ₹200 recorded UPI and ₹30 outstanding. Both temporary stacks were stopped with their volumes retained. The standard listener was still healthy afterward.

## Security and runtime scope

The local tracked files and reachable Git history had zero matches for high-confidence common private-key/token patterns or the checked private database and environment filenames. The check is pattern-based. It does not certify all categories of secret or an unreviewed remote branch. Existing committed screenshots depict synthetic workspaces and remain available as audit evidence. New local audit captures, private environment files and common SQLite derivatives are ignored.

The application needs only Docker and access to public registries for the initial build. Compose supplies default variables and starts SQLite migrations before Nginx exposes the application. Frontend dependencies are lockfile-installed. Backend direct dependencies are pinned, while transitive resolution and base image tags can change. The build emitted existing Vite bundle and Recharts deprecation warnings.

The [product audit](PRODUCT_AUDIT.md) is the final capability matrix. Locally verified flows include reviewed bookkeeping, reversals, inventory, scoped reports, core multilingual controls and draft recovery. Simulated evidence cannot prove real UPI settlement. WhatsApp requires external customer selection and sending. Physical speech, full interface localization, native SMS, cloud sync, offline speech recognition and customer advance accounting must not be presented as verified functionality.

## Evaluator commands

Run these after the candidate has been published:

```sh
git clone https://github.com/sushanth005/LedgR.git
cd LedgR
docker compose up
```

Open http://localhost:3000 and select **Try Demo**. [Demo commands and expected totals](DEMO_SCRIPT.md)

## Developer publication commands

Review the release diff and confirm these changes belong in the public submission. Use a normal push and resolve any unexpected remote divergence before continuing.

```sh
git status --short --branch
git diff --check
git add -- .env.example .gitignore README.md frontend/Dockerfile PROJECT_STATE.md IMPLEMENTATION_PLAN.md CHANGELOG.md docs/DEMO_SCRIPT.md docs/TEST_REPORT.md docs/FINAL_READINESS.md docs/PRODUCT_AUDIT.md docs/RELEASE_REPORT.md
git diff --cached --stat
git diff --cached --check
git commit -m "Verify LedgR Round 2 Docker release candidate"
git push origin main
git rev-parse HEAD
git ls-remote https://github.com/sushanth005/LedgR.git refs/heads/main
```

Match the two hashes and repeat the clean-source startup from an anonymous clone. Record the verified Wispr/TTS results, publish the at-most-three-minute demo video, validate its public or unlisted link, and review the organiser's originality and AI-assistance criteria before submission. Feature development remains frozen.
