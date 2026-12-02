import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime

DB_NAME = "music_data.db"
CSV_PATH = "Music_Practice.csv"

TEXT_COLS = ["time_of_day", "day_type", "instrument", "new_song_or_original", "practice_or_riffing"]
#valid (min, max) for each number column, anything outside is flagged
RANGES = {"minutes_played": (1, 600), "songs_played": (0, 50), "productivity": (1, 5), "enjoyment": (1, 5)}

#the answers allowed when adding a new row
OPTIONS = {
    "time_of_day": ["morning", "afternoon", "evening"],
    "day_type": ["work", "college", "college+work", "rest"],
    "instrument": ["guitar", "bass"],
    "new_song_or_original": ["new song", "original", "neither"],
    "practice_or_riffing": ["practice", "riffing"],
}


def get_input(label, options=None, number_range=None):
    while True:
        if options is not None:
            answer = input(f"{label} ({'/'.join(options)}): ").strip().lower()
            if answer in options:
                return answer
            print("Please choose one of: " + ", ".join(options))
        else:
            low, high = number_range
            answer = input(f"{label} ({low}-{high}): ").strip()
            try:
                value = int(answer)
            except ValueError:
                print("Please enter a whole number")
                continue
            if low <= value <= high:
                return value
            print(f"Please enter a number from {low} to {high}")


def initialize_database():
    #read the csv, clean and validate it, then load it into the database
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()
    report = {"Rows read": len(df)}

    #tidy the text and check the types (bad values become empty to avoid crashing)
    for col in TEXT_COLS:
        df[col] = df[col].astype("string").str.strip().str.lower()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in RANGES:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    #remove duplicates
    before = len(df)
    df = df.drop_duplicates()
    report["Duplicates dropped"] = before - len(df)
    before = len(df)
    df = df.dropna(subset=["date"] + TEXT_COLS)
    report["Dropped (missing date/text)"] = before - len(df)

    #flag missing or out of range numbers
    df["issue"] = ""
    for col, (low, high) in RANGES.items():
        df.loc[df[col].isna(), "issue"] += f"{col} missing; "
        df.loc[(df[col] < low) | (df[col] > high), "issue"] += f"{col} out of range; "
    df["is_valid"] = (df["issue"] == "").astype(int)
    report["Rows flagged"] = int((df["is_valid"] == 0).sum())
    report["Rows loaded"] = len(df)

    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_NAME)
    df.to_sql("sessions", conn, if_exists="replace", index=False)
    conn.close()
    return report


def main():
    if not os.path.exists(CSV_PATH):
        print(f"Can't find {CSV_PATH}. Put it next to this file or change CSV_PATH.")
        return
    report = initialize_database()
    select = 0

    while select != 5:
        print('\nMain menu')
        print('\nSelect an option')
        print('\n1.Data cleanup info')
        print('\n2.SQL questions')
        print('\n3.Graph data')
        print('\n4.Input new data')
        print('\n5.Quit')

        try:
            select = int(input("choose an option: "))
        except ValueError:
            print("Please enter a valid number")
            continue

        if select == 1:
            print("\nData cleaning:")
            for name, value in report.items():
                print(f"{name}: {value}")
            conn = sqlite3.connect(DB_NAME)
            flagged = pd.read_sql("SELECT date, instrument, issue FROM sessions WHERE is_valid = 0", conn)
            conn.close()
            print("\nFlagged rows:")
            print(flagged.to_string(index=False) if len(flagged) else "None, every row was clean")

        elif select == 2:
            print("\nMy Questions:")
            print("1.Which days do I get the most practice in on?")
            print("2.How does learning a new song or creating an original affect productivity and enjoyment?")
            print("3.What time of day is most common/most productive?")

            try:
                question = int(input("Choose a question(1-3): "))
            except ValueError:
                print("Please enter a valid number")
                continue

            if question == 1:
                sql = """SELECT day_type, COUNT(*) AS sessions, SUM(minutes_played) AS total_minutes,
                         ROUND(AVG(minutes_played), 1) AS avg_minutes
                         FROM sessions
                         WHERE is_valid = 1
                         GROUP BY day_type
                         ORDER BY total_minutes DESC"""
                
            elif question == 2:
                sql = """SELECT new_song_or_original, COUNT(*) AS sessions,
                                ROUND(AVG(productivity), 2) AS avg_productivity,
                                ROUND(AVG(enjoyment), 2) AS avg_enjoyment
                        FROM sessions
                        WHERE is_valid = 1
                        GROUP BY new_song_or_original
                        ORDER BY avg_productivity DESC"""
                
            elif question == 3:
                sql = """SELECT time_of_day, COUNT(*) AS sessions,
                            ROUND(AVG(productivity), 2) AS avg_productivity,
                            ROUND(AVG(enjoyment), 2) AS avg_enjoyment
                        FROM sessions
                        WHERE is_valid = 1
                        GROUP BY time_of_day
                        ORDER BY sessions DESC"""
                
            else:
                print("Invalid question. Returning to main menu.")
                continue

            conn = sqlite3.connect(DB_NAME)
            result = pd.read_sql(sql, conn)
            conn.close()
            print("\n" + sql + "\n")
            print(result.to_string(index=False))

        elif select == 3:
            print("\nMy graphs")
            conn = sqlite3.connect(DB_NAME)
            df = pd.read_sql("SELECT * FROM sessions WHERE is_valid = 1", conn)
            conn.close()

            print("Select graph")
            print("1.Which days do I get the most practice in on?")
            print("2.How does learning a new song or creating an original affect productivity and enjoyment?")
            print("3.What time of day is most common /most productive?")

            try:
                graph_choice = int(input("Choose a graph (1-3): "))
            except ValueError:
                print("Please enter a valid option")
                continue

            if graph_choice == 1:
                stats = df.groupby("day_type")["minutes_played"].agg(["sum", "mean", "count"])
                stats = stats.sort_values("sum", ascending=False)
                labels = [f"{day}\n(n={n})" for day, n in zip(stats.index, stats["count"])]
                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
                ax1.bar(labels, stats["sum"], color="blue")
                ax1.set_title("Total Minutes Played")
                ax1.set_ylabel("Minutes")
                ax2.bar(labels, stats["mean"], color="orange")
                ax2.set_title("Average Minutes per Session")
                ax1.bar_label(ax1.containers[0], fmt="%.0f")
                ax2.bar_label(ax2.containers[0], fmt="%.1f")
                fig.suptitle("Which Days Do I Practise the Most?")
                plt.tight_layout()
                plt.show()

            elif graph_choice == 2:
                stats = df.groupby("new_song_or_original")[["productivity", "enjoyment"]].mean()
                counts = df.groupby("new_song_or_original").size()
                stats.index = [f"{name}\n(n={counts[name]})" for name in stats.index]
                ax = stats.plot(kind="bar", figsize=(8, 5), color=["green", "purple"])
                for bars in ax.containers:
                    ax.bar_label(bars, fmt="%.2f")
                plt.title("Effect of a New Song or Original on Productivity and Enjoyment")
                plt.ylabel("Average rating (1-5)")
                plt.ylim(0, 5.8)
                plt.xticks(rotation=0)
                plt.tight_layout()
                plt.show()

            elif graph_choice == 3:
                stats = df.groupby("time_of_day").agg(sessions=("date", "count"), productivity=("productivity", "mean"))
                stats = stats.reindex([t for t in ["morning", "afternoon", "evening"] if t in stats.index])
                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
                ax1.bar(stats.index, stats["sessions"], color="red")
                ax1.set_title("How Often (number of sessions)")
                ax1.set_ylabel("Sessions")
                ax2.bar(stats.index, stats["productivity"], color="blue")
                ax2.set_title("How Productive (average rating)")
                ax2.set_ylabel("Productivity (1-5)")
                ax2.set_ylim(0, 5.5)
                ax1.bar_label(ax1.containers[0], fmt="%.0f")
                ax2.bar_label(ax2.containers[0], fmt="%.2f")
                fig.suptitle("What Time of Day Do I Play, and When Am I Most Productive?")
                plt.tight_layout()
                plt.show()

            else:
                print("Invalid graph option. Returning to main menu.")

        elif select == 4:
            print("\nInput new data")
            while True:
                date = input("Date (YYYY-MM-DD): ").strip()
                try:
                    datetime.strptime(date, "%Y-%m-%d")
                    break
                except ValueError:
                    print("Please use the format YYYY-MM-DD, e.g. 2026-11-18")

            row = {"date": date}
            row["time_of_day"] = get_input("Time of day", OPTIONS["time_of_day"])
            row["day_type"] = get_input("Day type", OPTIONS["day_type"])
            row["instrument"] = get_input("Instrument", OPTIONS["instrument"])
            row["minutes_played"] = get_input("Minutes played", number_range=RANGES["minutes_played"])
            row["new_song_or_original"] = get_input("New song or original", OPTIONS["new_song_or_original"])
            row["songs_played"] = get_input("Songs played", number_range=RANGES["songs_played"])
            row["practice_or_riffing"] = get_input("Practice or riffing", OPTIONS["practice_or_riffing"])
            row["productivity"] = get_input("Productivity", number_range=RANGES["productivity"])
            row["enjoyment"] = get_input("Enjoyment", number_range=RANGES["enjoyment"])

            
            columns = list(pd.read_csv(CSV_PATH, nrows=0).columns.str.strip())
            if not open(CSV_PATH).read().endswith("\n"):
                with open(CSV_PATH, "a") as file:
                    file.write("\n")
            pd.DataFrame([row])[columns].to_csv(CSV_PATH, mode="a", header=False, index=False)

            
            report = initialize_database()
            print(f"\nAdded a new row for {date} to {CSV_PATH}. Rows in database: {report['Rows loaded']}")

        elif select == 5:
            print("\nGoodbye")

        else:
            print("You have selected an invalid option")


if __name__ == "__main__":
    main()