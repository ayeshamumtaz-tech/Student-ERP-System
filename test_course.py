
from course import CourseManagement

DB = "university_erp.db"
course = CourseManagement(DB)

print("===== COURSE MANAGEMENT TEST =====")

# 1. ADD COURSE
print("\n1. ADD COURSE")
print(course.add_course("AI201", "Artificial Intelligence", 3))
print(course.add_course("AI202", "Machine Learning", 3))

# 2. VIEW COURSES
print("\n2. VIEW COURSES")
print(course.view_courses())

# 3. SEARCH COURSE
print("\n3. SEARCH COURSE")
print(course.search_course("AI201"))

# 4. UPDATE COURSE
print("\n4. UPDATE COURSE")
print(course.update_course("AI201", "Advanced Artificial Intelligence",4))

# 5. ASSIGN TEACHER
print("\n5. ASSIGN TEACHER")
print(course.assign_teacher("AI201", "Sir Ahmed"))

# 6. ENROLL STUDENT
print("\n6. ENROLL STUDENT")
student_id = "SU92-BSAIM-F22-001"

print(course.enroll_student("AI201", student_id))

# 7. DUPLICATE ENROLLMENT
print("\n7. DUPLICATE ENROLLMENT")
print(course.enroll_student("AI201", student_id))

# 8. INVALID STUDENT
print("\n8. INVALID STUDENT")
print(course.enroll_student("AI201", "INVALID001"))

# 9. VIEW ENROLLMENTS
print("\n9. VIEW ENROLLMENTS")
print(course.view_enrollments("AI201"))

# 10. MARK ATTENDANCE
print("\n10. MARK ATTENDANCE")
print(course.mark_attendance(
    "AI201", student_id, "Lecture 1", "Present"
))

# 11. DUPLICATE ATTENDANCE
print("\n11. DUPLICATE ATTENDANCE")
print(course.mark_attendance(
    "AI201", student_id, "Lecture 1", "Present"
))

# 12. VIEW ATTENDANCE
print("\n12. VIEW ATTENDANCE")
print(course.view_attendance("AI201"))

# 13. ATTENDANCE PERCENTAGE
print("\n13. ATTENDANCE PERCENTAGE")
print(course.attendance_percentage("AI201", student_id))

# 14. UPDATE ATTENDANCE
print("\n14. UPDATE ATTENDANCE")
print(course.update_attendance(
    "AI201", student_id, "Lecture 1", "Absent"
))

# 15. REMOVE ATTENDANCE
print("\n15. REMOVE ATTENDANCE")
print(course.delete_attendance(
    "AI201", student_id, "Lecture 1"
))

# 16. REMOVE STUDENT
print("\n16. REMOVE STUDENT")
print(course.remove_student("AI201", student_id))

print("\n===== COURSE TEST COMPLETED =====")
