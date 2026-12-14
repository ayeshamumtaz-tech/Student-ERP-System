
import sqlite3
from database import connect_db

connection = connect_db()
cursor = connection.cursor()

cursor.execute("PRAGMA table_info(students)")

columns = cursor.fetchall()

for column in columns:
    print(column[1])

connection.close()
