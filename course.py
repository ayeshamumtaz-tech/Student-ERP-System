
import sqlite3
from contextlib import contextmanager


class CourseManagement:

    def __init__(self, db_name="university_erp.db"):
        self.db_name = db_name
        self.create_tables()

    # DATABASE CONNECTION
    @contextmanager
    def connect_db(self):

        connection = sqlite3.connect(
            self.db_name,
            timeout=30
        )

        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 30000")

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    # CREATE TABLES
    def create_tables(self):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS courses (
                    course_id TEXT PRIMARY KEY,
                    course_name TEXT NOT NULL,
                    credit_hours INTEGER NOT NULL,
                    teacher_name TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS enrollments (
                    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    course_id TEXT NOT NULL,

                    UNIQUE(student_id, course_id),

                    FOREIGN KEY(student_id)
                    REFERENCES students(student_id),

                    FOREIGN KEY(course_id)
                    REFERENCES courses(course_id)
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS course_attendance (
                    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    course_id TEXT NOT NULL,
                    session_name TEXT NOT NULL,
                    status TEXT NOT NULL,

                    UNIQUE(student_id, course_id, session_name),

                    FOREIGN KEY(student_id, course_id)
                    REFERENCES enrollments(student_id, course_id)
                    ON DELETE CASCADE
                )
            """)

    # CHECK STUDENT
    def student_exists(self, student_id):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT student_id
                FROM students
                WHERE student_id = ?
            """, (student_id,))

            return cursor.fetchone() is not None

    # CHECK COURSE
    def find_course(self, course_id):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT *
                FROM courses
                WHERE course_id = ?
            """, (course_id,))

            return cursor.fetchone()

    # ADD COURSE
    def add_course(self, course_id, course_name,
                   credit_hours, teacher_name="Not Assigned"):

        if not course_id or not course_name:
            return "Course ID and name are required."

        try:
            credit_hours = int(credit_hours)

            if credit_hours <= 0:
                return "Credit hours must be greater than zero."

            with self.connect_db() as connection:
                cursor = connection.cursor()

                cursor.execute("""
                    INSERT INTO courses
                    (course_id, course_name, credit_hours, teacher_name)
                    VALUES (?, ?, ?, ?)
                """, (
                    course_id,
                    course_name,
                    credit_hours,
                    teacher_name
                ))

            return "Course added successfully!"

        except (ValueError, TypeError):
            return "Credit hours must be a number."

        except sqlite3.IntegrityError:
            return "Course ID already exists."

        except sqlite3.Error as e:
            return f"Database error: {e}"

    # VIEW COURSES
    def view_courses(self):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("SELECT * FROM courses")

            return cursor.fetchall()

    # SEARCH COURSE
    def search_course(self, course_id):

        return self.find_course(course_id)

    # UPDATE COURSE
    def update_course(self, course_id, course_name, credit_hours):

        try:
            credit_hours = int(credit_hours)

            if not course_name:
                return "Course name is required."

            if credit_hours <= 0:
                return "Credit hours must be greater than zero."

            with self.connect_db() as connection:
                cursor = connection.cursor()

                cursor.execute("""
                    UPDATE courses
                    SET course_name = ?, credit_hours = ?
                    WHERE course_id = ?
                """, (course_name, credit_hours, course_id))

                updated = cursor.rowcount

            if updated:
                return "Course updated successfully!"

            return "Course not found."

        except (ValueError, TypeError):
            return "Credit hours must be a number."

        except sqlite3.Error as e:
            return f"Database error: {e}"

    # ASSIGN TEACHER
    def assign_teacher(self, course_id, teacher_name):

        if not teacher_name or not teacher_name.strip():
            return "Teacher name is required."

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE courses
                SET teacher_name = ?
                WHERE course_id = ?
            """, (teacher_name.strip(), course_id))

            updated = cursor.rowcount

        if updated:
            return "Teacher assigned successfully!"

        return "Course not found."

    # ENROLL STUDENT
    def enroll_student(self, course_id, student_id):

        if not course_id or not student_id:
            return "Course ID and Student ID are required."

        try:
            with self.connect_db() as connection:
                cursor = connection.cursor()

                # Check course
                cursor.execute("""
                    SELECT course_id
                    FROM courses
                    WHERE course_id = ?
                """, (course_id,))

                if not cursor.fetchone():
                    return "Course not found."

                # Check student
                cursor.execute("""
                    SELECT student_id
                    FROM students
                    WHERE student_id = ?
                """, (student_id,))

                if not cursor.fetchone():
                    return "Invalid Student ID! Student is not registered."

                # Insert enrollment
                cursor.execute("""
                    INSERT INTO enrollments
                    (student_id, course_id)
                    VALUES (?, ?)
                """, (student_id, course_id))

            return "Student enrolled successfully!"

        except sqlite3.IntegrityError:
            return "Duplicate Enrollment! Student is already enrolled."

        except sqlite3.Error as e:
            return f"Database error: {e}"

    # VIEW ENROLLMENTS
    def view_enrollments(self, course_id):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT student_id
                FROM enrollments
                WHERE course_id = ?
            """, (course_id,))

            students = cursor.fetchall()

            return [student[0] for student in students]

    # REMOVE STUDENT
    def remove_student(self, course_id, student_id):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM enrollments
                WHERE course_id = ?
                AND student_id = ?
            """, (course_id, student_id))

            deleted = cursor.rowcount

        if deleted:
            return "Student removed from course successfully!"

        return "Enrollment not found."

    # DELETE COURSE
    def delete_course(self, course_id):

        try:
            with self.connect_db() as connection:
                cursor = connection.cursor()

                cursor.execute("""
                    DELETE FROM courses
                    WHERE course_id = ?
                """, (course_id,))

                deleted = cursor.rowcount

            if deleted:
                return "Course deleted successfully!"

            return "Course not found."

        except sqlite3.IntegrityError:
            return "Cannot delete course because related academic records exist."

        except sqlite3.Error as e:
            return f"Database error: {e}"

    # MARK ATTENDANCE
    def mark_attendance(self, course_id, student_id,
                        session_name, status):

        if not isinstance(status, str):
            return "Invalid status! Use Present or Absent."

        status = status.strip().capitalize()

        if status not in ["Present", "Absent"]:
            return "Invalid status! Use Present or Absent."

        if not session_name or not str(session_name).strip():
            return "Session name is required."

        try:
            with self.connect_db() as connection:
                cursor = connection.cursor()

                cursor.execute("""
                    SELECT course_id
                    FROM courses
                    WHERE course_id = ?
                """, (course_id,))

                if not cursor.fetchone():
                    return "Course not found."

                cursor.execute("""
                    SELECT enrollment_id
                    FROM enrollments
                    WHERE course_id = ?
                    AND student_id = ?
                """, (course_id, student_id))

                if not cursor.fetchone():
                    return "Student is not enrolled in this course."

                cursor.execute("""
                    INSERT INTO course_attendance
                    (student_id, course_id, session_name, status)
                    VALUES (?, ?, ?, ?)
                """, (
                    student_id,
                    course_id,
                    str(session_name).strip(),
                    status
                ))

            return "Attendance marked successfully!"

        except sqlite3.IntegrityError:
            return "Attendance already exists for this session."

        except sqlite3.Error as e:
            return f"Database error: {e}"

    # VIEW ATTENDANCE
    def view_attendance(self, course_id):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT student_id, session_name, status
                FROM course_attendance
                WHERE course_id = ?
            """, (course_id,))

            return cursor.fetchall()

    # UPDATE ATTENDANCE
    def update_attendance(self, course_id, student_id,
                          session_name, new_status):

        if not isinstance(new_status, str):
            return "Invalid status! Use Present or Absent."

        new_status = new_status.strip().capitalize()

        if new_status not in ["Present", "Absent"]:
            return "Invalid status! Use Present or Absent."

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE course_attendance
                SET status = ?
                WHERE course_id = ?
                AND student_id = ?
                AND session_name = ?
            """, (
                new_status,
                course_id,
                student_id,
                session_name
            ))

            updated = cursor.rowcount

        if updated:
            return "Attendance updated successfully!"

        return "Attendance record not found."

    # DELETE ATTENDANCE
    def delete_attendance(self, course_id, student_id,
                          session_name):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM course_attendance
                WHERE course_id = ?
                AND student_id = ?
                AND session_name = ?
            """, (course_id, student_id, session_name))

            deleted = cursor.rowcount

        if deleted:
            return "Attendance deleted successfully!"

        return "Attendance record not found."

    # ATTENDANCE PERCENTAGE
    def attendance_percentage(self, course_id, student_id):

        with self.connect_db() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    COUNT(*),
                    SUM(
                        CASE
                            WHEN status = 'Present' THEN 1
                            ELSE 0
                        END
                    )
                FROM course_attendance
                WHERE course_id = ?
                AND student_id = ?
            """, (course_id, student_id))

            total, present = cursor.fetchone()

        if total == 0:
            return 0

        return round((present / total) * 100, 2)
