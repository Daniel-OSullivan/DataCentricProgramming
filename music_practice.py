import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CSV_PATH = "Music_Practice.csv" 
DB_PATH = "data.db"
TABLE = "sessions"
CHART_DIR = "charts"

TEXT_COLS = ["time_of_day", "day_type", "instrument",
             "new_song_or_original", "practice_or_riffing"]

NUMERIC_COLS = {
    "minutes_played": (1, 600),
    "songs_played":   (0, 50),
    "productivity":   (1, 5),
    "enjoyment":      (1, 5),
}


# Part 1: Cleaning and loading

def read_raw(path):
    df = pd.read_csv(path)
    print(f"Rows read: {len(df)}")
    return df


#Check types, handle missing values, flag out-of-range values.
def clean(df):
    report = {"rows_read": len(df)}

    for col in TEXT_COLS:
        df[col] = df[col].astype("string").str.strip().str.lower()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    before = len(df)
    df = df.drop_duplicates()
    report["duplicates_dropped"] = before - len(df)

    before = len(df)
    df = df.dropna(subset=["date", *TEXT_COLS])
    report["dropped_missing_key"] = before - len(df)

    df["issue"] = ""
    for col, (lo, hi) in NUMERIC_COLS.items():
        df.loc[df[col].isna(), "issue"] += f"{col} missing; "
        df.loc[(df[col] < lo) | (df[col] > hi), "issue"] += f"{col} out of range; "
    df["is_valid"] = (df["issue"] == "").astype(int)
    report["rows_flagged"] = int((df["is_valid"] == 0).sum())

    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    report["rows_loaded"] = len(df)
    return df, report


def create_table(conn):
    conn.execute(f"DROP TABLE IF EXISTS {TABLE}")
    conn.execute(f"""
        CREATE TABLE {TABLE} (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            date                 TEXT NOT NULL,
            time_of_day          TEXT NOT NULL,
            day_type             TEXT NOT NULL,
            instrument           TEXT NOT NULL,
            minutes_played       REAL,
            new_song_or_original TEXT NOT NULL,
            songs_played         REAL,
            practice_or_riffing  TEXT NOT NULL,
            productivity         REAL,
            enjoyment            REAL,
            is_valid             INTEGER NOT NULL,
            issue                TEXT
        )
    """)


def insert_rows(conn, df):
    cols = ["date", "time_of_day", "day_type", "instrument", "minutes_played",
            "new_song_or_original", "songs_played", "practice_or_riffing",
            "productivity", "enjoyment", "is_valid", "issue"]
    records = df[cols].astype(object).where(df[cols].notna(), None).values.tolist()
    conn.executemany(
        f"INSERT INTO {TABLE} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
        records,
    )
    conn.commit()


def load_database():
    df, report = clean(read_raw(CSV_PATH))
    conn = sqlite3.connect(DB_PATH)
    create_table(conn)
    insert_rows(conn, df)
    conn.close()

    print("\n--- Cleaning report ---")
    for key, value in report.items():
        print(f"{key:22} {value}")
    print(f"\nLoaded into {DB_PATH}, table '{TABLE}'")



# Part 2 : SQL
QUERIES = {
    "Q1: How many sessions per instrument? (COUNT, GROUP BY)": f"""
        SELECT instrument, COUNT(*) AS sessions
        FROM {TABLE}
        GROUP BY instrument""",

    "Q2: Average enjoyment by day type, highest first (AVG, GROUP BY, ORDER BY)": f"""
        SELECT day_type, ROUND(AVG(enjoyment), 2) AS avg_enjoyment,
               COUNT(*) AS sessions
        FROM {TABLE}
        WHERE is_valid = 1
        GROUP BY day_type
        ORDER BY avg_enjoyment DESC""",

    "Q3: Practice vs riffing: average minutes, productivity, enjoyment (AVG, GROUP BY)": f"""
        SELECT practice_or_riffing,
               ROUND(AVG(minutes_played), 1) AS avg_minutes,
               ROUND(AVG(productivity), 2)   AS avg_productivity,
               ROUND(AVG(enjoyment), 2)      AS avg_enjoyment
        FROM {TABLE}
        WHERE is_valid = 1
        GROUP BY practice_or_riffing""",

    "Q4: Five longest sessions (WHERE, ORDER BY, LIMIT)": f"""
        SELECT date, instrument, minutes_played, songs_played, enjoyment
        FROM {TABLE}
        WHERE is_valid = 1
        ORDER BY minutes_played DESC
        LIMIT 5""",

    "Q5: Total minutes and songs per instrument (SUM, GROUP BY, ORDER BY)": f"""
        SELECT instrument,
               SUM(minutes_played) AS total_minutes,
               SUM(songs_played)   AS total_songs
        FROM {TABLE}
        WHERE is_valid = 1
        GROUP BY instrument
        ORDER BY total_minutes DESC""",

    "Q6: Average enjoyment by time of day (AVG, GROUP BY, ORDER BY)": f"""
        SELECT time_of_day, ROUND(AVG(enjoyment), 2) AS avg_enjoyment,
               COUNT(*) AS sessions
        FROM {TABLE}
        WHERE is_valid = 1
        GROUP BY time_of_day
        ORDER BY avg_enjoyment DESC""",

    "Q7: Sessions where enjoyment was 5 (WHERE, ORDER BY)": f"""
        SELECT date, instrument, day_type, new_song_or_original, minutes_played
        FROM {TABLE}
        WHERE enjoyment = 5 AND is_valid = 1
        ORDER BY date""",

    "Q8: Which song types average more than 3 songs per session? (HAVING)": f"""
        SELECT new_song_or_original, ROUND(AVG(songs_played), 2) AS avg_songs
        FROM {TABLE}
        WHERE is_valid = 1
        GROUP BY new_song_or_original
        HAVING AVG(songs_played) > 3""",

    "Q9: Which rows were flagged as bad data, and why? (COUNT, GROUP BY)": f"""
        SELECT issue, COUNT(*) AS num_rows
        FROM {TABLE}
        WHERE is_valid = 0
        GROUP BY issue""",
}


def run_queries():
    conn = sqlite3.connect(DB_PATH)
    for title, sql in QUERIES.items():
        print(f"\n{title}")
        result = pd.read_sql(sql, conn)
        print(result.to_string(index=False) if len(result) else "(no rows)")
    conn.close()



# End

load_database()
run_queries()