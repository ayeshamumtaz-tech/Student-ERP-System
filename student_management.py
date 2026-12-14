
import sqlite3
from student import Student
from database import connect_db


def add_student(student_id, name, email, department, semester):

    if not str(student_id).strip():
        return False, "Student ID is required."

    if not str(name).strip():
        return False, "Student name is required."

    if not str(email).strip():
        return False, "Email is required."

    if not str(department).strip():
        return False, "Department is required."

    if not str(semester).strip():
        return False, "Semester is required."

    try:
        student_id = int(student_id)
        semester = int(semester)

        if student_id <= 0:
            return False, "Student ID must be positive."

        if semester <= 0:
            return False, "Semester must be positive."

    except ValueError:
        return False, "Student ID and semester must be numbers."

    name = name.strip()
    email = email.strip()
    department = department.strip()

    if "@" not in email or "." not in email:
        return False, "Please enter a valid email address."

    student = Student(
        student_id, name, email, department, semester
    )

    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO students
            (student_id, name, email, department, semester)
            VALUES (?, ?, ?, ?, ?)
        """, (
            student.student_id,
            student.name,
            student.email,
            student.department,
            student.semester
        ))

        connection.commit()
        return True, "Student registered successfully."

    except sqlite3.IntegrityError:
        return False, "A student with this ID already exists."

    finally:
        connection.close()


def view_students():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students ORDER BY student_id")

    records = cursor.fetchall()
    connection.close()

    students = []

    for record in records:
        student = Student(*record)
        students.append(student)

    return students


def search_student(search_term):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM students
        WHERE CAST(student_id AS TEXT) = ?
        OR name LIKE ?
        ORDER BY student_id
    """, (str(search_term).strip(), "%" + str(search_term).strip() + "%"))

    records = cursor.fetchall()
    connection.close()

    students = []

    for record in records:
        student = Student(*record)
        students.append(student)

    return students


def update_student(student_id, name, email, department, semester):

    if not str(name).strip():
        return False, "Student name is required."

    if not str(email).strip():
        return False, "Email is required."

    if not str(department).strip():
        return False, "Department is required."

    if not str(semester).strip():
        return False, "Semester is required."

    try:
        student_id = int(student_id)
        semester = int(semester)

        if student_id <= 0 or semester <= 0:
            return False, "ID and semester must be positive."

    except ValueError:
        return False, "ID and semester must be numbers."

    name = name.strip()
    email = email.strip()
    department = department.strip()

    if "@" not in email or "." not in email:
        return False, "Please enter a valid email address."

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE students
        SET name = ?, email = ?, department = ?, semester = ?
        WHERE student_id = ?
    """, (name, email, department, semester, student_id))

    connection.commit()

    if cursor.rowcount == 0:
        connection.close()
        return False, "Student not found."

    connection.close()
    return True, "Student information updated successfully."


def delete_student(student_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM students WHERE student_id = ?",
        (student_id,)
    )

    connection.commit()

    if cursor.rowcount == 0:
        connection.close()
        return False, "Student not found."

    connection.close()
    return True, "Student deleted successfully."


def get_student_profile(student_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )

    record = cursor.fetchone()
    connection.close()

    if record:
        return Student(*record)

    return None
