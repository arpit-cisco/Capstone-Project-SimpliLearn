# NetPulse

NetPulse is a network device inventory and alert dashboard built with FastAPI, SQLAlchemy, SQLite and React. Admins can register devices and update status. Viewers can browse inventory, run a simulated device check, and review status and alert analytics.

![NetPulse dashboard with device distribution and alert analytics](docs/evidence/09-admin.png)

## Run the final checkpoint

Use Python 3.11+ and Node.js 20.19+ or 22.12+. Run the initial setup from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1` and copy the example with `Copy-Item .env.example .env` if `.env` does not exist. Set distinct passwords of at least 12 characters for `DEMO_ADMIN_PASSWORD` and `DEMO_VIEWER_PASSWORD` in the ignored `.env` file. Leave `JWT_SECRET_KEY` empty for an automatically generated process-local key, or set a random key of at least 32 bytes to keep sessions valid across a server restart.

```sh
python -m scripts.seed_devices
python -m scripts.seed_alerts
python -m scripts.seed_users
python -m uvicorn app.main:app --reload --port 8001 --no-access-log
```

In a second terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open the [dashboard](http://127.0.0.1:5173), then sign in as `admin` or `viewer` with the corresponding password. [Swagger UI](http://127.0.0.1:8001/docs) and [health](http://127.0.0.1:8001/health) are accessible before sign-in. To call protected operations in Swagger, use `POST /auth/login` and paste the returned access token into **Authorize**. The browser keeps the token in memory and returns to sign-in after a page refresh.

The sample devices, four demo alerts and two accounts can be seeded repeatedly. Existing records are preserved. The alert script performs a verified SQLite backup into the ignored `backups/` directory before writing. Run `python -m scripts.seed_alerts --cleanup` to remove the four demo alerts.

## Verify the project

```sh
python -m pytest -q
git diff --check
python -m examples.async_probe_demo
python -m examples.sqlite_crud_demo
python -m examples.sqlite_query_plan
cd frontend
npm run build
```

The tests use isolated SQLite files. The CRUD example demonstrates `Session.delete()` against a disposable database. The query-plan example reads the selected SQLite file and checks its integrity.

## How it works

```mermaid
flowchart LR
    UI["React dashboard"] --> Proxy["Vite /api proxy"]
    Proxy --> API["FastAPI routes"]
    API --> Auth["JWT and role checks"]
    API --> Service["Device service"]
    Service --> Repo["Repository protocol"]
    Service --> Event["Offline alert event"]
    Event --> Repo
    Repo --> DB[("SQLite")]
    API --> Analytics["SQL analytics"]
    Analytics --> DB
    Auth --> DB
```

Uvicorn serves FastAPI through ASGI, which supports asynchronous endpoints. The simulated probe awaits a short delay after a worker-thread database lookup. The older WSGI interface uses synchronous request handling.

The device service detects a stored online-to-offline transition. The SQLite transaction persists the status change and alert together, or rolls both back. Initial offline registration and repeated offline updates leave the alert count unchanged.

`GET /devices` returns a list ordered by device ID. It accepts `status`, `device_type`, `search` (name or IP), `limit` (1–100) and `offset` (0 or higher). With offset alone, the page size is 25. With both paging parameters absent, it returns all matches. Dashboard filters use this endpoint while summary cards reflect the full inventory.

`GET /analytics/devices` groups status counts by device type. A left join includes devices with zero alerts. An inner join with `HAVING COUNT(...) > 1` identifies repeat events. The latest-alert subquery ranks each device’s alerts by timestamp and ID, then selects the newest alert from up to five distinct devices.

Each HTTP response includes an `X-Request-ID`. Send a short value such as `lab-trace-401` to correlate the response with its structured events. The request ID follows one HTTP operation, while the device ID identifies a record. JSON logs include the route template, status, duration and outcome. Matched routes use their declared templates, and requests without a matching route use `[unmatched]`. Request bodies, tokens and query strings stay out of these logs.

## Submission

The [hands-on progress log](docs/PROGRESS.md) links each tagged checkpoint to its real API responses, test results and browser screenshots. The [security assessment](SECURITY_ASSESSMENT.md) includes the permission matrix and the scope of this local lab.
