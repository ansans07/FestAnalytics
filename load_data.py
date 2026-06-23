import pandas as pd
import mysql.connector
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "ansika07@",
    "database": "fest_analytics_db"
}

def load_csv_to_mysql():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    tables = {
        "colleges": pd.read_csv(DATA_DIR / "colleges.csv"),
        "coordinators": pd.read_csv(DATA_DIR / "coordinators.csv"),
        "events": pd.read_csv(DATA_DIR / "events.csv"),
        "registrations": pd.read_csv(DATA_DIR / "registrations.csv"),
        "followups": pd.read_csv(DATA_DIR / "followups.csv")
    }

    insert_queries = {
        "colleges": """
            INSERT INTO colleges
            (college_id, college_name, city, type, contact_person, phone, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        "coordinators": """
            INSERT INTO coordinators
            (coord_id, name, phone, calls_done, followups_done)
            VALUES (%s, %s, %s, %s, %s)
        """,
        "events": """
            INSERT INTO events
            (event_id, event_name, category, fee, capacity)
            VALUES (%s, %s, %s, %s, %s)
        """,
        "registrations": """
            INSERT INTO registrations
            (reg_id, student_name, college_id, event_id, registration_date, payment_status, referral_coord)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        "followups": """
            INSERT INTO followups
            (followup_id, college_id, coord_id, date, response, next_followup_date, remarks)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
    }

    # Clear in child-to-parent order
    for table in ["followups", "registrations", "events", "coordinators", "colleges"]:
        cursor.execute(f"DELETE FROM {table}")

    for table, df in tables.items():
        rows = [tuple(row) for row in df.to_numpy()]
        cursor.executemany(insert_queries[table], rows)
        print(f"Inserted {len(rows)} rows into {table}")

    conn.commit()
    cursor.close()
    conn.close()
    print("Data loaded successfully!")

if __name__ == "__main__":
    load_csv_to_mysql()