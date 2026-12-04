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
