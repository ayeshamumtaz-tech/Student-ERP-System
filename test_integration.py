
from course import CourseManagement
from academic_management import AcademicManagement

DB = "university_erp.db"

course = CourseManagement(DB)
academic = AcademicManagement(DB)

student_id = "SU92-BSAIM-F22-001"
course_id = "AI101"

print("===== ERP INTEGRATION TEST =====")

# 1. Check Course Enrollment
print("\n1. COURSE ENROLLMENT")

enrollments = course.view_enrollments(course_id)
print("Enrolled Students:", enrollments)

if student_id in enrollments:
    print("PASS: Student found in Course module.")
else:
    print("FAIL: Student not found in Course module.")

# 2. Check Academic Results
print("\n2. ACADEMIC RESULTS")

results = academic.student_results(student_id)
print("Student Results:")

for result in results:
    print(result)

if results:
    print("PASS: Academic module accessed student results.")
else:
    print("No academic results found.")

print("\n===== INTEGRATION TEST COMPLETED =====")
