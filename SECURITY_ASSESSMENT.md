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
