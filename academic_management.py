
import sqlite3
from datetime import datetime


class AcademicManagement:

    def __init__(self, db_name="university_erp.db"):
        self.db_name = db_name
        self.grade_scale = {
            90: "A+",
            85: "A",
            80: "A-",
            75: "B+",
            70: "B",
            65: "B-",
            60: "C",
            50: "D",
            0: "F"
        }
        self.create_tables()

    # ---------------------------------
    # DATABASE CONNECTION
    # ---------------------------------

    def connect_db(self):
        connection = sqlite3.connect(
            self.db_name,
            timeout=30
        )
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 30000")
        return connection

    # ---------------------------------
    # CREATE TABLES
    # ---------------------------------

    def create_tables(self):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                course_id TEXT,
                assessment_type TEXT,
                obtained_marks REAL,
                total_marks REAL,
                FOREIGN KEY (student_id, course_id)
                REFERENCES enrollments(student_id, course_id)
                ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                course_id TEXT,
                attendance_date TEXT,
                status TEXT,
                UNIQUE(student_id, course_id, attendance_date),
                FOREIGN KEY (student_id, course_id)
                REFERENCES enrollments(student_id, course_id)
                ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                department_id TEXT PRIMARY KEY,
                department_name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS classes (
                class_id TEXT PRIMARY KEY,
                class_name TEXT NOT NULL,
                course_id TEXT,
                class_time TEXT,
                FOREIGN KEY (course_id)
                REFERENCES courses(course_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS class_students (
                class_id TEXT,
                student_id TEXT,
                PRIMARY KEY (class_id, student_id),
                FOREIGN KEY (class_id)
                REFERENCES classes(class_id)
                ON DELETE CASCADE,
                FOREIGN KEY (student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE
            )
        """)

        connection.commit()
        connection.close()

    # ---------------------------------
    # STUDENT AND COURSE VALIDATION
    # ---------------------------------

    def student_exists(self, student_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = ?
        """, (student_id,))

        result = cursor.fetchone()
        connection.close()

        return result is not None

    def course_exists(self, course_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT course_id
            FROM courses
            WHERE course_id = ?
        """, (course_id,))

        result = cursor.fetchone()
        connection.close()

        return result is not None

    def verify_enrollment(self, student_id, course_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM enrollments
            WHERE student_id = ?
            AND course_id = ?
        """, (student_id, course_id))

        result = cursor.fetchone()
        connection.close()

        return result is not None

    # ---------------------------------
    # MARKS VALIDATION
    # ---------------------------------

    def validate_marks(self, obtained_marks,
                       total_marks, assessment_type):

        allowed_types = [
            "Quiz",
            "Assignment",
            "Midterm",
            "Final",
            "Project"
        ]

        assessment_type = assessment_type.strip().capitalize()

        if assessment_type not in allowed_types:
            return False, "Invalid assessment type."

        try:
            obtained_marks = float(obtained_marks)
            total_marks = float(total_marks)
        except (ValueError, TypeError):
            return False, "Marks must be numeric."

        if total_marks <= 0:
            return False, "Total marks must be greater than zero."

        if obtained_marks < 0 or obtained_marks > total_marks:
            return False, "Obtained marks must be between 0 and total marks."

        return True, "Valid marks."

    # ---------------------------------
    # ADD MARKS
    # ---------------------------------

    def add_marks(self, student_id, course_id, assessment_type,
                  obtained_marks, total_marks):

        assessment_type = assessment_type.strip().capitalize()

        valid, message = self.validate_marks(
            obtained_marks,
            total_marks,
            assessment_type
        )

        if not valid:
            return message

        if not self.verify_enrollment(student_id, course_id):
            return "Student is not registered or not enrolled in this course."

        connection = self.connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT result_id
                FROM results
                WHERE student_id = ?
                AND course_id = ?
                AND assessment_type = ?
            """, (
                student_id,
                course_id,
                assessment_type
            ))

            if cursor.fetchone():
                return "Marks for this assessment already exist."

            cursor.execute("""
                INSERT INTO results
                (student_id, course_id, assessment_type,
                 obtained_marks, total_marks)
                VALUES (?, ?, ?, ?, ?)
            """, (
                student_id,
                course_id,
                assessment_type,
                float(obtained_marks),
                float(total_marks)
            ))

            connection.commit()
            return "Marks added successfully!"

        except sqlite3.IntegrityError:
            connection.rollback()
            return "Marks already exist or enrollment is invalid."

        finally:
            connection.close()

    # ---------------------------------
    # GRADE CALCULATION
    # ---------------------------------

    def set_grade_scale(self, new_scale):

        if not isinstance(new_scale, dict) or not new_scale:
            return "Invalid grade scale."

        for marks, grade in new_scale.items():
            if not isinstance(marks, (int, float)):
                return "Grade percentage must be numeric."

            if marks < 0 or marks > 100 or not isinstance(grade, str):
                return "Invalid grade scale."

        self.grade_scale = dict(sorted(
            new_scale.items(),
            reverse=True
        ))

        return "Grade scale updated successfully!"

    def calculate_grade(self, obtained_marks, total_marks):

        if total_marks <= 0:
            return "Invalid total marks."

        percentage = (obtained_marks / total_marks) * 100

        for marks, grade in self.grade_scale.items():
            if percentage >= marks:
                return grade

        return "F"

    # ---------------------------------
    # VIEW RESULTS
    # ---------------------------------

    def view_results(self):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM results
            ORDER BY result_id
        """)

        records = cursor.fetchall()
        connection.close()

        return records

    # ---------------------------------
    # SEARCH RESULT
    # ---------------------------------

    def search_result(self, student_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM results
            WHERE student_id = ?
        """, (student_id,))

        records = cursor.fetchall()
        connection.close()

        return records

    # ---------------------------------
    # UPDATE MARKS
    # ---------------------------------

    def update_marks(self, result_id, obtained_marks, total_marks):

        try:
            obtained_marks = float(obtained_marks)
            total_marks = float(total_marks)
        except (ValueError, TypeError):
            return "Marks must be numeric."

        if total_marks <= 0:
            return "Total marks must be greater than zero."

        if obtained_marks < 0 or obtained_marks > total_marks:
            return "Obtained marks must be between 0 and total marks."

        connection = self.connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE results
                SET obtained_marks = ?, total_marks = ?
                WHERE result_id = ?
            """, (obtained_marks, total_marks, result_id))

            connection.commit()

            if cursor.rowcount == 0:
                return "Result not found."

            return "Marks updated successfully!"

        finally:
            connection.close()

    # ---------------------------------
    # DELETE RESULT
    # ---------------------------------

    def delete_result(self, result_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM results
            WHERE result_id = ?
        """, (result_id,))

        connection.commit()

        if cursor.rowcount == 0:
            message = "Result not found."
        else:
            message = "Result deleted successfully!"

        connection.close()
        return message

    # ---------------------------------
    # STUDENT RESULTS WITH GRADES
    # ---------------------------------

    def student_results(self, student_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT result_id, student_id, course_id,
                   assessment_type, obtained_marks, total_marks
            FROM results
            WHERE student_id = ?
        """, (student_id,))

        records = cursor.fetchall()
        connection.close()

        student_records = []

        for record in records:
            result_id, sid, cid, assessment, obtained, total = record

            grade = self.calculate_grade(obtained, total)

            student_records.append((
                result_id, sid, cid, assessment,
                obtained, total, grade
            ))

        return student_records

    # ---------------------------------
    # ATTENDANCE DATE VALIDATION
    # ---------------------------------

    def validate_date(self, attendance_date):

        try:
            datetime.strptime(attendance_date, "%Y-%m-%d")
            return True
        except (ValueError, TypeError):
            return False

    # ---------------------------------
    # MARK ATTENDANCE
    # ---------------------------------

    def mark_attendance(self, student_id, course_id,
                        attendance_date, status):

        if not self.validate_date(attendance_date):
            return "Invalid date! Use YYYY-MM-DD."

        status = status.strip().capitalize()

        if status not in ["Present", "Absent", "Late"]:
            return "Invalid attendance status."

        if not self.verify_enrollment(student_id, course_id):
            return "Student is not enrolled in this course."

        connection = self.connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO attendance
                (student_id, course_id, attendance_date, status)
                VALUES (?, ?, ?, ?)
            """, (
                student_id,
                course_id,
                attendance_date,
                status
            ))

            connection.commit()
            return "Attendance marked successfully!"

        except sqlite3.IntegrityError:
            return "Attendance already exists for this date."

        finally:
            connection.close()

    # ---------------------------------
    # VIEW ATTENDANCE
    # ---------------------------------

    def view_attendance(self):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM attendance
            ORDER BY attendance_date
        """)

        records = cursor.fetchall()
        connection.close()

        return records

    # ---------------------------------
    # UPDATE ATTENDANCE
    # ---------------------------------

    def update_attendance(self, student_id, course_id,
                          attendance_date, new_status):

        new_status = new_status.strip().capitalize()

        if new_status not in ["Present", "Absent", "Late"]:
            return "Invalid attendance status."

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE attendance
            SET status = ?
            WHERE student_id = ?
            AND course_id = ?
            AND attendance_date = ?
        """, (
            new_status,
            student_id,
            course_id,
            attendance_date
        ))

        connection.commit()

        if cursor.rowcount == 0:
            message = "Attendance record not found."
        else:
            message = "Attendance updated successfully!"

        connection.close()
        return message

    # ---------------------------------
    # DELETE ATTENDANCE
    # ---------------------------------

    def delete_attendance(self, student_id, course_id,
                          attendance_date):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM attendance
            WHERE student_id = ?
            AND course_id = ?
            AND attendance_date = ?
        """, (
            student_id,
            course_id,
            attendance_date
        ))

        connection.commit()

        if cursor.rowcount == 0:
            message = "Attendance record not found."
        else:
            message = "Attendance deleted successfully!"

        connection.close()
        return message

    # ---------------------------------
    # ATTENDANCE PERCENTAGE
    # ---------------------------------

    def attendance_percentage(self, student_id, course_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END)
            FROM attendance
            WHERE student_id = ?
            AND course_id = ?
        """, (student_id, course_id))

        total, present = cursor.fetchone()
        connection.close()

        if total == 0:
            return 0.0

        percentage = (present / total) * 100

        return round(percentage, 2)

    # ---------------------------------
    # DEPARTMENT MANAGEMENT
    # ---------------------------------

    def add_department(self, department_id, department_name):

        connection = self.connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO departments
                (department_id, department_name)
                VALUES (?, ?)
            """, (department_id, department_name))

            connection.commit()
            return "Department added successfully!"

        except sqlite3.IntegrityError:
            return "Department ID already exists."

        finally:
            connection.close()

    def view_departments(self):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM departments
        """)

        records = cursor.fetchall()
        connection.close()

        return records

    def search_department(self, department_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM departments
            WHERE department_id = ?
        """, (department_id,))

        record = cursor.fetchone()
        connection.close()

        return record

    # ---------------------------------
    # CLASS MANAGEMENT
    # ---------------------------------

    def create_class(self, class_id, class_name,
                     course_id, class_time):

        if not self.course_exists(course_id):
            return "Course not found."

        connection = self.connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO classes
                (class_id, class_name, course_id, class_time)
                VALUES (?, ?, ?, ?)
            """, (
                class_id,
                class_name,
                course_id,
                class_time
            ))

            connection.commit()
            return "Class created successfully!"

        except sqlite3.IntegrityError:
            return "Class ID already exists or invalid course."

        finally:
            connection.close()

    def view_classes(self):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM classes
        """)

        records = cursor.fetchall()
        connection.close()

        return records

    def search_class(self, class_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM classes
            WHERE class_id = ?
        """, (class_id,))

        record = cursor.fetchone()
        connection.close()

        return record

    def update_class_time(self, class_id, new_class_time):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE classes
            SET class_time = ?
            WHERE class_id = ?
        """, (new_class_time, class_id))

        connection.commit()

        if cursor.rowcount == 0:
            message = "Class not found."
        else:
            message = "Class time updated successfully!"

        connection.close()
        return message

    # ---------------------------------
    # ENROLL STUDENT IN CLASS
    # ---------------------------------

    def enroll_student_in_class(self, class_id, student_id):

        connection = self.connect_db()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO class_students
                (class_id, student_id)
                VALUES (?, ?)
            """, (class_id, student_id))

            connection.commit()
            return "Student added to class successfully!"

        except sqlite3.IntegrityError:
            return "Invalid class/student or student already enrolled."

        finally:
            connection.close()

    def remove_student_from_class(self, class_id, student_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM class_students
            WHERE class_id = ?
            AND student_id = ?
        """, (class_id, student_id))

        connection.commit()

        if cursor.rowcount == 0:
            message = "Student not found in this class."
        else:
            message = "Student removed from class successfully!"

        connection.close()
        return message

    def view_class_students(self, class_id):

        connection = self.connect_db()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id
            FROM class_students
            WHERE class_id = ?
        """, (class_id,))

        records = cursor.fetchall()
        connection.close()

        return records
