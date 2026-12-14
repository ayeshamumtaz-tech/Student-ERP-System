
import sqlite3
import re

from student import Student
from database import connect_db


def validate_student_data(student_id, name, email, department, semester):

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
        return False, "Student ID and semester must be whole numbers."

    name = str(name).strip()
    email = str(email).strip()
    department = str(department).strip()

    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    if not re.fullmatch(email_pattern, email):
        return False, "Please enter a valid email address."

    return True, (student_id, name, email, department, semester)


def add_student(student_id, name, email, department, semester):

    valid, result = validate_student_data(
        student_id, name, email, department, semester
    )

    if not valid:
        return False, result

    student_id, name, email, department, semester = result

    student = Student(
        student_id, name, email, department, semester
    )

    connection = connect_db()

    try:
        cursor = connection.cursor()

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

    except sqlite3.Error as error:
        return False, "Database error: " + str(error)

    finally:
        connection.close()


def view_students():

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM students
            ORDER BY student_id
        """)

        records = cursor.fetchall()

        students = []

        for record in records:
            students.append(Student(*record))

        return students

    finally:
        connection.close()


def search_student(search_term, search_by="all"):

    if not str(search_term).strip():
        return []

    search_term = str(search_term).strip()

    search_columns = {
        "Student ID": "CAST(student_id AS TEXT) = ?",
        "Name": "name LIKE ?",
        "Email": "email LIKE ?",
        "Department": "department LIKE ?",
        "Semester": "CAST(semester AS TEXT) = ?"
    }

    if search_by == "all":
        conditions = """
            CAST(student_id AS TEXT) = ?
            OR name LIKE ?
            OR email LIKE ?
            OR department LIKE ?
            OR CAST(semester AS TEXT) = ?
        """

        values = (
            search_term,
            "%" + search_term + "%",
            "%" + search_term + "%",
            "%" + search_term + "%",
            search_term
        )

    elif search_by in search_columns:

        conditions = search_columns[search_by]

        if search_by in ["Student ID", "Semester"]:
            values = (search_term,)
        else:
            values = ("%" + search_term + "%",)

    else:
        return []

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE "
            + conditions
            + " ORDER BY student_id",
            values
        )

        records = cursor.fetchall()

        return [Student(*record) for record in records]

    finally:
        connection.close()


def update_student(student_id, name, email, department, semester):

    valid, result = validate_student_data(
        student_id, name, email, department, semester
    )

    if not valid:
        return False, result

    student_id, name, email, department, semester = result

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE students
            SET name = ?, email = ?, department = ?, semester = ?
            WHERE student_id = ?
        """, (
            name, email, department, semester, student_id
        ))

        connection.commit()

        if cursor.rowcount == 0:
            return False, "Student not found."

        return True, "Student information updated successfully."

    except sqlite3.Error as error:
        return False, "Database error: " + str(error)

    finally:
        connection.close()


def delete_student(student_id):

    try:
        student_id = int(student_id)

        if student_id <= 0:
            return False, "Student ID must be positive."

    except (ValueError, TypeError):
        return False, "Please enter a valid Student ID."

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM students
            WHERE student_id = ?
        """, (student_id,))

        connection.commit()

        if cursor.rowcount == 0:
            return False, "Student not found."

        return True, "Student deleted successfully."

    except sqlite3.Error as error:
        return False, "Database error: " + str(error)

    finally:
        connection.close()


def get_student_profile(student_id):

    try:
        student_id = int(student_id)

        if student_id <= 0:
            return None

    except (ValueError, TypeError):
        return None

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM students
            WHERE student_id = ?
        """, (student_id,))

        record = cursor.fetchone()

        if record:
            return Student(*record)

        return None

    finally:
        connection.close()
