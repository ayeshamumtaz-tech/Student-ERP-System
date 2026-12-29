

from course import CourseManagement
from academic_management import AcademicManagement

DB = "university_erp.db"

course = CourseManagement(DB)
academic = AcademicManagement(DB)

student_id = "SU92-BSAIM-F22-001"

print("===== BACKEND VALIDATION TEST =====")

# 1. Invalid student ID
print("\n1. INVALID STUDENT ENROLLMENT")

result = course.enroll_student("AI101", "INVALID001")
print(result)

# 2. Invalid course ID
print("\n2. INVALID COURSE ENROLLMENT")

result = course.enroll_student("INVALID101", student_id)
print(result)

# 3. Invalid marks
print("\n3. INVALID MARKS")

result = academic.add_marks(
    student_id, "AI101", "Quiz", 120, 100
)
print(result)

# 4. Invalid assessment type
print("\n4. INVALID ASSESSMENT TYPE")

result = academic.add_marks(
    student_id, "AI101", "Test", 10, 10
)
print(result)

# 5. Duplicate marks
print("\n5. DUPLICATE MARKS")

result = academic.add_marks(
    student_id, "AI101", "Quiz", 8, 10
)
print(result)

print("\n===== VALIDATION TEST COMPLETED =====")
