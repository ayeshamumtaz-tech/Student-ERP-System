
from student_management import (
    search_student,
    update_student,
    delete_student,
    get_student_profile
)

print("Testing Student Search:")

students = search_student("999999")

for student in students:
    student.display_info()


print("\nTesting Student Update:")

success, message = update_student(
    999999,
    "Updated Test Student",
    "updated@gmail.com",
    "Artificial Intelligence",
    4
)

print(message)


print("\nTesting Individual Student Profile:")

student = get_student_profile(999999)

if student:
    student.display_info()


print("\nTesting Student Deletion:")

success, message = delete_student(999999)
print(message)


print("\nTesting Completed!")
