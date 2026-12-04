# NetPulse

NetPulse is a modular monolith for registering network devices, tracking status and recording offline transitions. FastAPI routes handle HTTP. The service owns business rules, the repository owns data access, and the event module records an alert when a stored online device goes offline.

## Run locally

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or check [health](http://127.0.0.1:8000/health). FastAPI generates `/openapi.json` from the route declarations and Pydantic request and response models.

```sh
python -m pytest -q
```

The first checkpoint stores data in memory. A restart clears devices and alerts. A repository with the same operations can provide durable storage while preserving the service rules.

Hands-on 2 adds `GET /devices/summary` and a simulated `GET /devices/{device_id}/probe`. Run `python -m examples.async_probe_demo` to compare three sequential waits against concurrent waits. Probes leave device status and alerts untouched.

From Hands-on 3 onward, SQLite stores devices and alerts across restarts in the ignored `netpulse.db`. A request-scoped session commits a status change and its alert together or rolls both back. Run `python -m examples.sqlite_crud_demo` for CRUD against a disposable SQLite file.

Uvicorn serves FastAPI over ASGI, which supports asynchronous endpoints and long-lived connections. WSGI uses a synchronous request/response interface. The async probe delegates its synchronous database lookup to a FastAPI dependency that runs in a worker thread, then awaits the simulated check on the event loop.

## Request tracing

Send `X-Request-ID: lab-trace-401` with a request to find its events in the application logs. The same ID appears in the response header. A request ID follows one HTTP request, while a device ID identifies a saved inventory record. INFO records show normal operations, WARNING records show rejected domain operations, and ERROR records identify unexpected failures. `request_completed` also records the route template, status code and duration. Add `--no-access-log` to Uvicorn to rely on the structured application logs for requests.

Top-level fields named password, token, api_key, authorization or secret are masked. Avoid logging request bodies, credentials, full query strings or nested sensitive data.

## React dashboard and sample inventory

The frontend uses Node.js 20.19+ or 22.12+. With the backend listening on port 8000, run the following from the project root.

```sh
python -m scripts.seed_devices
cd frontend
npm ci
npm run build
npm run dev
```

Open [the dashboard](http://127.0.0.1:5173). The seed inserts missing demo devices and skips IP addresses already present. The dashboard requests the FastAPI inventory through the Vite `/api` proxy. The API accepts `status`, `device_type`, `search` (name or IP), `limit` (1–100) and `offset` (0 or higher). With offset alone, the page size is 25. With neither paging parameter, the API returns all matches in device ID order.

Hands-on 6 adds registration from the **Add device** form and combined search, status and device-type filters. The table requests filtered results from the API. The status cards continue to show the full inventory.

## SQLite analytics

`GET /analytics/devices` returns online and offline counts grouped by type, total and per-device alerts, devices with multiple alerts, and the latest alert from up to five distinct devices.

```sh
python -m scripts.seed_alerts
python -m scripts.seed_alerts
python -m examples.sqlite_query_plan
# Optional cleanup
python -m scripts.seed_alerts --cleanup
```

Each seed or cleanup backs up the SQLite file into the ignored `backups/` directory first. The seed attaches four marked demo alerts to existing demo devices. Repeating it skips those records. Cleanup removes only those marked entries.

SQLite uses `GROUP BY` to count device statuses and `LEFT OUTER JOIN` to include devices with zero alerts. An `INNER JOIN` with `HAVING COUNT(...) > 1` finds repeat events. A window-function subquery ranks each device’s alerts by timestamp and ID, then the endpoint returns the most recent per device. The recorded query plan shows a primary-key lookup for joined devices and temporary sorting for grouped and ranked results. The small lab dataset runs without a new index.

The Hands-on 9 schema checkpoint adds a users table and a [security assessment](SECURITY_ASSESSMENT.md).

The secured API exposes `POST /auth/login` and `GET /auth/me`. Use Swagger’s **Authorize** control with the returned bearer token to explore protected endpoints. The [security assessment](SECURITY_ASSESSMENT.md) lists route permissions. Copy `.env.example` to `.env` for local configuration. An empty signing key generates a random process-local key. Configure a strong stable key if tokens must survive a backend restart.
