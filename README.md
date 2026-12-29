# University ERP System

A Python-based University ERP System developed as a group project using Object-Oriented Programming (OOP), SQLite, and Streamlit.

## Project Overview

The system is designed to manage essential university operations through separate modules for students, courses, academic records, fees, and authentication.

## Project Modules

### 1. Student Management — Ayesha
- Register and view student records.
- Search students by ID, name, email, department, and semester.
- Update and delete student records.
- View individual student profiles.
- Validate student information.
- Prevent duplicate student IDs and email addresses.
- Store student records in an SQLite database.
- Generate sample student records for testing.

### 2. Course Management — Sawaira
- Create and manage courses.
- Assign teachers to courses.
- Enroll students in courses.
- Manage course attendance.

### 3. Fee Management & Authentication — Mnahil
- Manage student fee records.
- Record student payments.
- Generate payment receipts.
- Handle user registration and login.

*Course Management, Fee Management, and Authentication modules are being prepared for integration.*

## Technologies Used

- Python
- Object-Oriented Programming (OOP)
- SQLite
- Streamlit
- Git and GitHub

## Project Structure

```text
Student-ERP-System/
│
├── app.py
├── student.py
├── student_management.py
├── database.py
├── sample_data.py
├── requirements.txt
└── README.md
```

## Installation & Setup

1. Clone the repository:

   `git clone https://github.com/ayeshamumtaz-tech/Student-ERP-System.git`

2. Navigate to the project directory:

   `cd Student-ERP-System`

3. Install the required dependencies:

   `pip install -r requirements.txt`

4. Generate sample student records:

   `python sample_data.py`

5. Launch the application:

   `python -m streamlit run app.py`

## Development Status

Student Management backend operations, including registration, validation, searching, updating, deletion, and profile retrieval, have been implemented.

The sample data generator is also available. The application interface and remaining modules are under development and integration.

## Contributors

- Ayesha Mumtaz — Student Management
- Sawaira — Course Management & Academic Management
- Mnahil — Fee Management & Authentication