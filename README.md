# NetPulse Django

Hands-on 8 implements the NetPulse device inventory scenario in a standalone Django project. The `netpulse_django` project owns shared settings and top-level URLs. The `devices` app owns the inventory model, admin registration and related tests. Its default local SQLite file is `db.sqlite3`.

## Set up and run

Use Python 3.10 or newer.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8085
```

On Windows PowerShell, create the environment with `py -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`. The `createsuperuser` command prompts for your username, optional email and password. Sign in at [Django Admin](http://127.0.0.1:8085/admin/) and open **Devices** to add, change or delete a record. Device IDs must be unique.

## Model and migration checks

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test devices
```

The Django ORM maps each `Device` object to a row. `makemigrations` records schema changes in Python files, and `migrate` applies them to the configured SQLite database. [Django ORM queries](https://docs.djangoproject.com/en/5.2/topics/db/queries/)

## Dashboard and inventory

Open [Overview](http://127.0.0.1:8085/) for total, online, offline and distinct location counts. The [inventory](http://127.0.0.1:8085/devices/) uses GET parameters to search by name, ID, IP or location and filter by type and status. **Add device** opens the corresponding Django Admin form.

In Django’s Model–Template–View flow, the browser requests a URL. The URL configuration selects a view, which queries the Device model through the ORM. SQLite returns the records and the view passes them to a Django template. The rendered HTML becomes the browser response.
