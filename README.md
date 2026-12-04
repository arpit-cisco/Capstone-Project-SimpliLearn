# NetPulse Django

Hands-on 8 implements the NetPulse device inventory scenario in an independent Django workspace. The `netpulse_django` project owns shared settings and URL routing. The `devices` app owns the inventory model, Admin registration, dashboard views and templates. The local database is `db.sqlite3`.

![NetPulse Django dashboard showing device and location counts](docs/evidence/03-dashboard.png)

## Set up and run

Use Python 3.10 or newer. Run these commands from the directory containing `manage.py`.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_devices
python manage.py runserver 127.0.0.1:8085
```

On Windows PowerShell, create the environment with `py -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`.

| Page | What it shows |
| --- | --- |
| [Overview](http://127.0.0.1:8085/) | Total, online, offline and distinct location counts with an inventory preview |
| [Inventory](http://127.0.0.1:8085/devices/) | All devices with GET search by name, ID, IP or location and filters for type and status |
| [Django Admin](http://127.0.0.1:8085/admin/) | Device creation, change and deletion, plus Admin search and filters |

## Use Django Admin

Activate the project environment and run `python manage.py createsuperuser` in the terminal. Enter your username, optional email and password at the prompts. Sign in to Django Admin or select **Add device** in NetPulse to go directly to the creation form. Device IDs must be unique. [Django Admin documentation](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/)

The server entry point is intended for local development. Set the `NETPULSE_DJANGO_SECRET_KEY` environment variable to a private random value if you need local Admin sessions to persist across server restarts.

## Seed and inspect the database

On a fresh database, `python manage.py seed_devices` creates **15 devices** across **5 locations**, with **11 online** and **4 offline**. A second run reports 0 created and 15 existing. The command matches on device ID and preserves any existing records, including learner records with the same ID.

```python
# In python manage.py shell
from devices.models import Device

Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.OFFLINE)
Device.objects.filter(device_type=Device.Type.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="server")
```

An ORM queryset maps to a SQL query over `devices_device`. `all()` selects records, `count()` asks SQLite for a count and `filter()` adds a WHERE condition. The inventory view combines lookups through Django’s ORM. [Django ORM queries](https://docs.djangoproject.com/en/5.2/topics/db/queries/)

## Follow the Model–Template–View flow

```mermaid
flowchart LR
    Browser --> URL["Django URL route"]
    URL --> View["Dashboard or inventory view"]
    View --> Model["Device model and ORM"]
    Model --> SQLite[("SQLite")]
    SQLite --> View
    View --> Template["HTML template with CSS"]
    Template --> Browser
```

The view chooses the data and passes it to a template context. Both public pages extend `base.html`, and the shared inventory table renders the rows or an empty state. Admin resolves the same Device model with Django’s built-in CRUD views.

## Verify and review the evidence

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test
```

`makemigrations` records schema changes in Python files. `migrate` applies them to the configured SQLite database. The automated tests use temporary databases.

The [progress log](docs/PROGRESS.md) follows the three implementation checkpoints and links the empty and seeded dashboard screenshots, Admin and Add device screenshots, combined filter results, seed output and passing tests.
