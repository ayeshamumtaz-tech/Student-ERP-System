
import sqlite3
import re

from student import Student
from database import connect_db


def validate_student_data(student_id, name, email, department, semester):

    student_id = str(student_id).strip().upper()
    name = str(name).strip()
    email = str(email).strip().lower()
    department = str(department).strip().upper()

    if not student_id:
        return False, "Student ID is required."

    if not name:
        return False, "Student name is required."

    if not email:
        return False, "Email is required."

    if not department:
        return False, "Department is required."

    if str(semester).strip() == "":
        return False, "Semester is required."

    id_pattern = r"^SU92-BS(CBS|IOT|AI|CS|SE|IT)M-[FS]\d{2}-\d{3}$"

    match = re.fullmatch(id_pattern, student_id)

    if not match:
        return False, "Invalid Student ID format."

    if match.group(1) != department:
        return False, "Student ID program does not match department."

    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    if not re.fullmatch(email_pattern, email):
        return False, "Please enter a valid email address."

    try:
        semester = int(semester)

        if semester < 1 or semester > 8:
            return False, "Semester must be between 1 and 8."

    except (ValueError, TypeError):
        return False, "Semester must be a whole number."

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
        return False, "Student ID or email already exists."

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

    search_term = str(search_term).strip()

    if not search_term:
        return []

    search_columns = {
        "Student ID": "student_id = ?",
        "Name": "name LIKE ?",
        "Email": "email LIKE ?",
        "Department": "department LIKE ?",
        "Semester": "CAST(semester AS TEXT) = ?"
    }

    if search_by == "all":

        conditions = """
            student_id = ?
            OR name LIKE ?
            OR email LIKE ?
            OR department LIKE ?
            OR CAST(semester AS TEXT) = ?
        """

        values = (
            search_term.upper(),
            "%" + search_term + "%",
            "%" + search_term + "%",
            "%" + search_term.upper() + "%",
            search_term
        )

    elif search_by in search_columns:

        conditions = search_columns[search_by]

        if search_by == "Student ID":
            values = (search_term.upper(),)
        elif search_by == "Semester":
            values = (search_term,)
        elif search_by == "Department":
            values = ("%" + search_term.upper() + "%",)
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

    except sqlite3.IntegrityError:
        return False, "Email already belongs to another student."

    except sqlite3.Error as error:
        return False, "Database error: " + str(error)

    finally:
        connection.close()


def delete_student(student_id):

    student_id = str(student_id).strip().upper()

    if not student_id:
        return False, "Student ID is required."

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

    student_id = str(student_id).strip().upper()

    if not student_id:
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

