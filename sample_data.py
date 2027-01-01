
from database import connect_db, create_table


first_names = [
    "Ayesha", "Hassan", "Fatima", "Ahmed", "Maham",
    "Usman", "Zainab", "Ali", "Hania", "Hamza"
]

last_names = [
    "Khan", "Malik", "Ahmed", "Shah", "Raza",
    "Siddiqui", "Iqbal", "Sheikh", "Butt", "Javed"
]

programs = ["AI", "CS", "CBS", "SE", "IT", "IOT"]


def generate_sample_data():

    create_table()

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")

    if cursor.fetchone()[0] > 0:
        print("Sample data already exists. No records were changed.")
        connection.close()
        return

    students = []

    for i in range(100):

        first = first_names[i // 10]
        last = last_names[i % 10]

        department = programs[i % len(programs)]
        intake = "F" if i % 2 == 0 else "S"
        year = 22 + (i % 5)
        roll_number = i + 1

        student_id = (
            f"SU92-BS{department}M-{intake}{year}-"
            f"{roll_number:03d}"
        )

        name = first + " " + last
        email = f"student{roll_number:03d}@example.com"
        semester = (i % 8) + 1

        students.append((
            student_id, name, email, department, semester
        ))

    cursor.executemany("""
        INSERT INTO students
        (student_id, name, email, department, semester)
        VALUES (?, ?, ?, ?, ?)
    """, students)

    connection.commit()
    connection.close()

    print("100 sample students added successfully.")


if __name__ == "__main__":
    generate_sample_data()

