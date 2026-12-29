
from academic_management import AcademicManagement

# Create object
academic = AcademicManagement()

# Existing database IDs
student1 = "SU92-BSAIM-F22-001"
course_id = "AI101"

print("\n===== ACADEMIC MANAGEMENT TEST =====")

# ---------------------------------
# 1. STUDENT VALIDATION
# ---------------------------------

print("\n1. STUDENT VALIDATION")

print("Valid Student:",
      academic.student_exists(student1))

print("Invalid Student:",
      academic.student_exists("ST999"))

# ---------------------------------
# 2. COURSE AND ENROLLMENT
# ---------------------------------

print("\n2. COURSE AND ENROLLMENT")

print("Course Exists:",
      academic.course_exists(course_id))

print("Enrollment:",
      academic.verify_enrollment(student1, course_id))

# ---------------------------------
# 3. MARKS VALIDATION
# ---------------------------------

print("\n3. MARKS VALIDATION")

print("Valid Marks:",
      academic.validate_marks(9, 10, "Quiz"))

print("Invalid Marks:",
      academic.validate_marks(15, 10, "Quiz"))

print("Invalid Assessment:",
      academic.validate_marks(9, 10, "Test"))

# ---------------------------------
# 4. ADD MARKS
# ---------------------------------

print("\n4. ADD MARKS")

print(academic.add_marks(
    student1, course_id, "Quiz", 9, 10
))

print(academic.add_marks(
    student1, course_id, "Midterm", 40, 50
))

print("Duplicate Test:")

print(academic.add_marks(
    student1, course_id, "Quiz", 8, 10
))

# ---------------------------------
# 5. GRADE CALCULATION
# ---------------------------------

print("\n5. GRADE CALCULATION")

print("Grade:",
      academic.calculate_grade(90, 100))

print("Grade:",
      academic.calculate_grade(75, 100))

# ---------------------------------
# 6. VIEW ALL RESULTS
# ---------------------------------

print("\n6. VIEW RESULTS")

for result in academic.view_results():
    print(result)

# ---------------------------------
# 7. SEARCH STUDENT RESULTS
# ---------------------------------

print("\n7. STUDENT RESULTS")

for result in academic.student_results(student1):
    print(result)

# ---------------------------------
# 8. ATTENDANCE VALIDATION
# ---------------------------------

print("\n8. ATTENDANCE VALIDATION")

print("Valid Date:",
      academic.validate_date("2026-12-29"))

print("Invalid Date:",
      academic.validate_date("29-12-2026"))

# ---------------------------------
# 9. MARK ATTENDANCE
# ---------------------------------

print("\n9. MARK ATTENDANCE")

print(academic.mark_attendance(
    student1, course_id, "2026-12-29", "Present"
))

# ---------------------------------
# 10. DUPLICATE ATTENDANCE
# ---------------------------------

print("\n10. DUPLICATE ATTENDANCE")

print(academic.mark_attendance(
    student1, course_id, "2026-12-29", "Present"
))

# ---------------------------------
# 11. VIEW ATTENDANCE
# ---------------------------------

print("\n11. VIEW ATTENDANCE")

for record in academic.view_attendance():
    print(record)

# ---------------------------------
# 12. ATTENDANCE PERCENTAGE
# ---------------------------------

print("\n12. ATTENDANCE PERCENTAGE")

print(academic.attendance_percentage(
    student1, course_id
))

# ---------------------------------
# 13. DEPARTMENT MANAGEMENT
# ---------------------------------

print("\n13. DEPARTMENT MANAGEMENT")

print(academic.add_department(
    "DEP99", "Artificial Intelligence"
))

print("Departments:",
      academic.view_departments())

# ---------------------------------
# 14. CLASS MANAGEMENT
# ---------------------------------

print("\n14. CLASS MANAGEMENT")

print(academic.create_class(
    "CLS99",
    "AI Morning Class",
    course_id,
    "09:00 AM"
))

print("Classes:",
      academic.view_classes())

# ---------------------------------
# 15. ENROLL STUDENT IN CLASS
# ---------------------------------

print("\n15. CLASS ENROLLMENT")

print(academic.enroll_student_in_class(
    "CLS99", student1
))

print("Class Students:",
      academic.view_class_students("CLS99"))

print("\n===== ACADEMIC TEST COMPLETED =====")
