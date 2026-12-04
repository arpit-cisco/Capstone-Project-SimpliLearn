from app.db.database import engine
from app.repositories.sqlite_analytics import alert_counts_query, device_distribution_query, latest_alerts_query


def main() -> None:
    statements = {
        "Device distribution": device_distribution_query(),
        "All device alert counts (LEFT OUTER JOIN)": alert_counts_query(),
        "Repeated alerts (INNER JOIN / HAVING)": alert_counts_query(repeated=True),
        "Latest alert per device": latest_alerts_query(),
    }
    with engine.connect() as connection:
        for label, statement in statements.items():
            # Only the fixed statements above are compiled, without user input.
            sql = statement.compile(dialect=engine.dialect, compile_kwargs={"literal_binds": True})
            print(f"\n{label}")
            for step in connection.exec_driver_sql("EXPLAIN QUERY PLAN " + str(sql)):
                print(step[-1])
        print("\nSQLite integrity:", connection.exec_driver_sql("PRAGMA integrity_check").scalar_one())


if __name__ == "__main__":
    main()
