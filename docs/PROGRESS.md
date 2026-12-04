# Hands-on 8 progress

| Checkpoint | Git tag | Verified work | Evidence |
| --- | --- | --- | --- |
| 1 · Django project, model and Admin | `08-model-admin` | Initial migration, unique device ID, default Online status, IPv4 and IPv6 validation, and Admin configuration. Five tests passed. | [Migration and tests](evidence/01-model-admin.txt) |
| 2 · Django templates and views | `08-django-dashboard` | Dashboard metrics, inventory, server-side GET filters and the Admin Add device link. Twelve tests passed. Chrome confirmed four zero counts and Admin create, change and delete in an isolated SQLite database. | [Checks and walkthrough](evidence/02-dashboard.txt), [empty dashboard](evidence/02-dashboard-empty.png), [Admin Add device](evidence/02-admin-add-device.png) |
| 3 · Demo seed and final checks | `hands-on-08` | The seed created 15 devices and inserted zero duplicates on rerun. The dashboard showed 15 devices, 11 online, 4 offline and 5 locations. Sixteen tests passed. | [Seed, ORM and tests](evidence/03-seed-and-tests.txt), [browser checks](evidence/03-browser.txt), [dashboard](evidence/03-dashboard.png), [combined filters](evidence/03-inventory-filters.png), [Django Admin](evidence/03-django-admin.png), [mobile dashboard](evidence/03-dashboard-mobile.png) |

The browser checks used a temporary superuser created through Django’s interactive prompts. The workspace database contains the demo devices. Run `python manage.py createsuperuser` to set up your personal local Admin account.
