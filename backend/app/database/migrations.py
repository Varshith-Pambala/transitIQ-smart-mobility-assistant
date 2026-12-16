from sqlalchemy import text
from sqlalchemy.engine import Engine


MIGRATION_COLUMNS = {
    "metro_stations": [
        ("first_train_note", "VARCHAR(120) DEFAULT '~06:00 AM (Check official HMRL notice)'"),
        ("last_train_note", "VARCHAR(120) DEFAULT '~11:00 PM (Check official HMRL notice)'"),
        ("operating_days", "VARCHAR(100) DEFAULT 'Daily (Mon-Sun; holidays may vary)'"),
    ],
    "bike_models": [
        ("fuel_type", "VARCHAR(40) NOT NULL DEFAULT 'Petrol'"),
        ("max_riders", "INTEGER NOT NULL DEFAULT 2"),
    ],
    "journey_history": [
        ("source_lat", "FLOAT"),
        ("source_lng", "FLOAT"),
        ("dest_lat", "FLOAT"),
        ("dest_lng", "FLOAT"),
        ("rider_count", "INTEGER NOT NULL DEFAULT 1"),
    ],
}


def run_sqlite_migrations(engine: Engine) -> None:
    """Safely add newly introduced columns to existing SQLite tables without losing user data."""
    if not str(engine.url).startswith("sqlite"):
        return

    with engine.begin() as conn:
        for table_name, columns in MIGRATION_COLUMNS.items():
            existing_rows = conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
            existing_cols = {row[1] for row in existing_rows}
            for col_name, col_def in columns:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}"))
