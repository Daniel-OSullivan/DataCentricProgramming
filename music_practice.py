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



# End

load_database()