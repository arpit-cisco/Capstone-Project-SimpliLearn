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
