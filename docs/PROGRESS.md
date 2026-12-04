# NetPulse hands-on progress

The Git tags follow the handout sequence for a single FastAPI, SQLite and React application. Hands-on 8 is deferred to a separate Django project. Test counts below come from this implementation.

| Handout | Git tag | Verified work | Evidence |
| --- | --- | --- | --- |
| 1 · Network Monitoring Architecture | `hands-on-01` | Six API operations, modular route/service/repository/event layers, IPv4 validation and one offline alert. 6 tests passed. | [API walkthrough and pytest](evidence/hands-on-01.txt) |
| 2 · Python Backend Fundamentals | `hands-on-02` | Repository protocol, device summary, centralized errors and simulated asyncio probe. 9 tests passed. A fresh process starts with empty in-memory storage. | [API, probe timings and pytest](evidence/hands-on-02.txt) |
| 3 · Database Integration and Python Runtime | `hands-on-03` | Function-scoped transactions, isolated rollback check, CRUD example and two devices plus one alert in a fresh process. 12 tests passed. | [Persistence and pytest](evidence/hands-on-03.txt) |
| 4 · Structured Logging and Request Tracing | `hands-on-04` | Correlated JSON events, response request IDs and masking of a fake token. 18 tests passed. | [Traced PATCH, redaction and pytest](evidence/hands-on-04.txt) |
| 5 · Advanced FastAPI and React Dashboard | `hands-on-05` | Search, filtering and pagination in FastAPI. The 15-row seed reran without duplicates. React displayed 16 devices and survived refresh. 24 tests passed. | [Live API checks](evidence/hands-on-05-api.txt), [test and build output](evidence/hands-on-05.txt), [dashboard](evidence/05-dashboard.png), [Swagger](evidence/05-swagger.png) |
| 6 · React Device Management | `hands-on-06` | Registration, duplicate feedback, combined search and filters, empty results and restored inventory. 27 tests passed. | [Test and build output](evidence/hands-on-06.txt), [registration form](evidence/06-add-device.png), [combined filters](evidence/06-filters.png), [dashboard](evidence/06-dashboard.png) |
| 7 · Advanced SQLite Analytics | `hands-on-07` | Live SQL distribution, repeated alerts, latest alerts and a repeatable demo seed. SQLite integrity passed and 31 tests passed. | [Analytics response](evidence/hands-on-07-api.txt), [seed, query plans, tests and build](evidence/hands-on-07.txt), [dashboard](evidence/07-analytics.png) |
| 9 · Authentication and Secure Coding | `hands-on-09` | User schema, Argon2, signed JWTs, Admin/Viewer permissions and an in-memory browser session. 54 tests passed. | [Schema checkpoint](evidence/hands-on-09-schema.txt), [API tests](evidence/hands-on-09-api-tests.txt), [final checks](evidence/hands-on-09.txt), [login](evidence/09-login.png), [Admin inventory](evidence/09-admin-inventory.png), [Viewer inventory](evidence/09-viewer-inventory.png), [mobile dashboard](evidence/09-mobile-viewer.png) |

## Hands-on 7 source archive

Create the requested tracked-source ZIP from the Hands-on 7 tag. The source and evidence in that checkpoint are included. The database, backups, environment file, dependencies and build output are ignored.

```sh
git archive --format=zip -o NetPulse_HandsOn07_Source.zip hands-on-07
```

Open the [GitHub archive for Hands-on 7](https://github.com/arpit-cisco/Capstone-Project-SimpliLearn/archive/refs/tags/hands-on-07.zip).
