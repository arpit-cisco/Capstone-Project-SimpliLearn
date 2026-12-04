# NetPulse security assessment

## Baseline at Hands-on 7

| Area | Review | Result |
| --- | --- | --- |
| Authentication and authorization | Confirmed gap | Inventory, alerts, analytics and writes were accessible without a user identity. |
| Request validation | Already protected | FastAPI and Pydantic validate device type, IPv4, status and pagination. |
| SQL access | Already protected | SQLAlchemy binds request parameters. The query-plan example compiles fixed code-owned statements. |
| Browser rendering | Already protected | React renders names and messages as text. |
| Error handling | Requires review | Default validation responses include input values, which will need removal before introducing passwords. |
| Secrets | Requires review | The baseline has no signing key. Authentication needs local secret configuration. |
| Logging | Already protected | Request bodies and headers are excluded, log context uses safe IDs, and selected fields are redacted. |
| Cross-origin access | Requires review | The dashboard uses the local Vite proxy. Direct browser access should allow only the expected origins. |

The Hands-on 7 baseline passed 31 backend tests and the React build. A SQLite backup was taken before creating the new users table. SQLAlchemy adds the table on startup alongside the existing devices and alerts.

## API controls

| Operation | Unauthenticated | Viewer | Admin |
| --- | --- | --- | --- |
| Health, local Swagger and OpenAPI | Allowed | Allowed | Allowed |
| Login with valid credentials | Allowed | Allowed | Allowed |
| Profile, inventory, summary, probe, alerts and analytics | 401 | Allowed | Allowed |
| Register a device and update status | 401 | 403 | Allowed |

Argon2 stores a salted one-way verifier for each password. NetPulse signs a separate 30-minute JWT with HS256 to authenticate requests. It verifies the signature, issuer and required time claims, then checks the account’s current role and active state in SQLite. Malformed hashes and unknown users return a generic 401.

Input validation removes raw values and context from 422 responses. Sensitive values stay out of request logs. Responses carry nosniff, frame denial and a strict-origin-when-cross-origin referrer policy. Direct CORS requests allow the configured dashboard origins and required methods and headers. The demo probe only reads a device record and simulates a delay.

Implementation references [FastAPI yield dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), [pwdlib hashing](https://frankie567.github.io/pwdlib/guide/) and [PyJWT verification](https://pyjwt.readthedocs.io/en/stable/api.html).
