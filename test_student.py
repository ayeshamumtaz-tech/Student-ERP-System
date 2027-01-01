
from student_management import (
    validate_student_data,
    add_student,
    view_students,
    search_student,
    update_student,
    delete_student,
    get_student_profile
)

print("\n===== STUDENT MANAGEMENT TEST =====")

test_id = None
student_created = False

try:

    # 1. VALIDATION TESTING
    print("\n1. STUDENT VALIDATION")

    valid = validate_student_data(
        "SU92-BSAIM-F26-999",
        "Test Student",
        "test999@example.com",
        "AI",
        3
    )

    invalid_id = validate_student_data(
        "INVALID-ID",
        "Test Student",
        "test999@example.com",
        "AI",
        3
    )

    invalid_email = validate_student_data(
        "SU92-BSAIM-F26-999",
        "Test Student",
        "wrong-email",
        "AI",
        3
    )

    invalid_semester = validate_student_data(
        "SU92-BSAIM-F26-999",
        "Test Student",
        "test999@example.com",
        "AI",
        10
    )

    print("Valid Data:", valid[0])
    print("Invalid ID:", invalid_id[0])
    print("Invalid Email:", invalid_email[0])
    print("Invalid Semester:", invalid_semester[0])

    assert valid[0] is True
    assert invalid_id[0] is False
    assert invalid_email[0] is False
    assert invalid_semester[0] is False

    # 2. SELECT A FREE TEST STUDENT ID
    print("\n2. TEST STUDENT ID")

    for number in range(900, 1000):
        candidate = f"SU92-BSAIM-F26-{number:03d}"

        if get_student_profile(candidate) is None:
            test_id = candidate
            break

    if test_id is None:
        raise Exception("No free test student ID available.")

    test_email = f"test{test_id[-3:]}@example.com"

    print("Selected ID:", test_id)

    # 3. ADD STUDENT
    print("\n3. ADD STUDENT")

    result = add_student(
        test_id,
        "Test Student",
        test_email,
        "AI",
        3
    )

    print(result[1])

    assert result[0] is True
    student_created = True

    # 4. DUPLICATE STUDENT TEST
    print("\n4. DUPLICATE STUDENT")

    duplicate = add_student(
        test_id,
        "Test Student",
        test_email,
        "AI",
        3
    )

    print(duplicate[1])
    assert duplicate[0] is False

    # 5. VIEW STUDENTS
    print("\n5. VIEW STUDENTS")

    students = view_students()

    print("Total Students:", len(students))
    print("Student List Retrieved Successfully.")

    # 6. SEARCH STUDENT
    print("\n6. SEARCH STUDENT")

    search_result = search_student(test_id, "Student ID")

    print("Search Results:", len(search_result))
    assert len(search_result) == 1

    # 7. GET STUDENT PROFILE
    print("\n7. STUDENT PROFILE")

    profile = get_student_profile(test_id)

    print("Profile:", profile)
    assert profile is not None

    # 8. UPDATE STUDENT
    print("\n8. UPDATE STUDENT")

    update_result = update_student(
        test_id,
        "Updated Test Student",
        test_email,
        "AI",
        4
    )

    print(update_result[1])
    assert update_result[0] is True

    updated_profile = get_student_profile(test_id)

    print("Updated Name:", updated_profile.name)
    print("Updated Semester:", updated_profile.semester)

    assert updated_profile.name == "Updated Test Student"
    assert updated_profile.semester == 4

    # 9. DELETE STUDENT
    print("\n9. DELETE TEST STUDENT")

    delete_result = delete_student(test_id)

    print(delete_result[1])
    assert delete_result[0] is True
    student_created = False

    # 10. VERIFY DELETION
    print("\n10. VERIFY DELETION")

    deleted_profile = get_student_profile(test_id)

    print("Profile After Deletion:", deleted_profile)
    assert deleted_profile is None

    print("\n===== ALL STUDENT TESTS PASSED =====")

finally:

    # Cleanup only the temporary test student if necessary
    if student_created:
        delete_student(test_id)
        print("\nTemporary test student cleaned up.")
