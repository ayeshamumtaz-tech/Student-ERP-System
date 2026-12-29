
import sqlite3


def connect_db():
    connection = sqlite3.connect(
        "university_erp.db",
        timeout=30
    )

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


def create_table():

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


create_table()
