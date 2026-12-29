
class Student:
    def __init__(self, student_id, name, email, department, semester):
        self.student_id = student_id
        self.name = name
        self.email = email
        self.department = department
        self.semester = semester

    def display_info(self):
        print("Student ID:", self.student_id)
        print("Name:", self.name)
        print("Email:", self.email)
        print("Department:", self.department)
        print("Semester:", self.semester)

