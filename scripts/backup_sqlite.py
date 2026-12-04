import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path


def backup_sqlite(database: str | None, directory: Path = Path("backups")) -> Path:
    if not database or database == ":memory:":
        raise ValueError("A local SQLite file is required for a backup.")

    source = Path(database).resolve(strict=True)
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    destination = directory / f"{source.stem}-{timestamp}.db"
    destination.touch(exist_ok=False)
    try:
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as origin:
            with closing(sqlite3.connect(destination)) as copy:
                origin.backup(copy)
                result = copy.execute("PRAGMA integrity_check").fetchone()
                if result != ("ok",):
                    raise RuntimeError("SQLite backup integrity check failed.")
    except BaseException:
        destination.unlink()
        raise
    return destination
