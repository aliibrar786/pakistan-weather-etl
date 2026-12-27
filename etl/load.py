import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


def load_to_db(df, db_path="data/weather.db"):
    """Create daily_weather (PK city+date) and upsert every row of df.
    Returns the number of rows loaded."""

    columns = [
        "city", "date", "temp_max", "temp_min",
        "precipitation", "wind", "temp_avg",
        "year", "month", "season"
    ]

    rows = [
        tuple(r)
        for r in df[columns].itertuples(index=False, name=None)
    ]

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(db_path)) as con, con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS daily_weather (
                city TEXT NOT NULL,
                date TEXT NOT NULL,
                temp_max REAL,
                temp_min REAL,
                precipitation REAL,
                wind REAL,
                temp_avg REAL,
                year INTEGER,
                month INTEGER,
                season TEXT,
                PRIMARY KEY (city, date)
            )
        """)

        con.executemany(
            "INSERT OR REPLACE INTO daily_weather VALUES (?,?,?,?,?,?,?,?,?,?)",
            rows
        )

        count = con.execute(
            "SELECT COUNT(*) FROM daily_weather"
        ).fetchone()[0]

    return len(rows), count


def export_cleaned_csv(db_path="data/weather.db", csv_path="data/cleaned_weather.csv"):
    """Export all cleaned rows from daily_weather, matching the SQLite output."""
    db_path = Path(db_path)
    if not db_path.is_file():
        raise FileNotFoundError(db_path)
    with closing(sqlite3.connect(db_path)) as con:
        cleaned = pd.read_sql_query(
            "SELECT * FROM daily_weather ORDER BY city, date", con
        )
    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(csv_path, index=False, lineterminator="\n")
    return len(cleaned)
