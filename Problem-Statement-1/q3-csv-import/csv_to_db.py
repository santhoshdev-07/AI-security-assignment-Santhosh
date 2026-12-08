"""Import users from a CSV file into a SQLite database.

Assumptions:
- The CSV has a header row with the columns: name, email.
- Email identifies a user, so duplicate emails are skipped.
- Rows with a missing name or an invalid email are skipped.
"""
import csv
import sqlite3

CSV_FILE = "users.csv"
DB_FILE = "users.db"


def create_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id    INTEGER PRIMARY KEY,
            name  TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)


def import_users(conn, csv_file):
    inserted = skipped = 0

    # utf-8-sig also handles CSV files saved by Excel
    with open(csv_file, newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()

            if not name or "@" not in email:
                skipped += 1
                continue

            # ? placeholders protect against SQL injection
            cursor = conn.execute(
                "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
                (name, email),
            )
            if cursor.rowcount == 1:
                inserted += 1
            else:
                skipped += 1  # duplicate email

    return inserted, skipped


def main():
    conn = sqlite3.connect(DB_FILE)  # creates the file if it doesn't exist
    try:
        with conn:  # commits on success, rolls back on error
            create_table(conn)
            inserted, skipped = import_users(conn, CSV_FILE)

        print(f"Inserted: {inserted}, Skipped: {skipped}")
        for user in conn.execute("SELECT id, name, email FROM users"):
            print(user)
    except FileNotFoundError:
        print(f"File not found: {CSV_FILE}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
