"""
Seed script for the Student Management System.

Creates:
- Departments
- Subjects
- The default admin user (from .env)
- A sample faculty member + linked user
- A sample student + linked user
- A sample fee structure

Run with:  python seed.py
"""
import os
from datetime import date

from app import create_app
from app.extensions import db
from app.models import (
    User, Department, Subject, Faculty, Student, FeeStructure
)

app = create_app(os.environ.get("FLASK_ENV", "development"))


def run():
    with app.app_context():
        db.create_all()

        # --- Admin user -----------------------------------------------------
        admin_username = app.config["ADMIN_USERNAME"]
        if not User.query.filter_by(username=admin_username).first():
            admin = User(
                username=admin_username,
                email=app.config["ADMIN_EMAIL"],
                role="admin",
            )
            admin.set_password(app.config["ADMIN_PASSWORD"])
            db.session.add(admin)
            print(f"Created admin user '{admin_username}'")

        # --- Departments -----------------------------------------------------
        dept_data = [
            ("Computer Engineering", "CO"),
            ("Information Technology", "IT"),
            ("Mechanical Engineering", "ME"),
            ("Electrical Engineering", "EE"),
            ("Civil Engineering", "CE"),
        ]
        departments = {}
        for name, code in dept_data:
            dept = Department.query.filter_by(code=code).first()
            if not dept:
                dept = Department(name=name, code=code)
                db.session.add(dept)
            departments[code] = dept
        db.session.commit()

        # --- Subjects ----------------------------------------------------------
        subject_data = [
            ("CO101", "Programming Fundamentals", "CO", 1, 4),
            ("CO201", "Data Structures", "CO", 3, 4),
            ("IT101", "Web Technologies", "IT", 1, 3),
            ("ME101", "Engineering Mechanics", "ME", 1, 4),
        ]
        for code, name, dept_code, semester, credits in subject_data:
            if not Subject.query.filter_by(code=code).first():
                db.session.add(Subject(
                    code=code, name=name, department_id=departments[dept_code].id,
                    semester=semester, credits=credits
                ))
        db.session.commit()

        # --- Sample faculty ------------------------------------------------
        if not Faculty.query.filter_by(employee_id="EMP001").first():
            faculty_user = User(username="faculty1", email="faculty1@college.edu", role="faculty")
            faculty_user.set_password("Faculty@123")
            db.session.add(faculty_user)
            db.session.flush()

            faculty = Faculty(
                employee_id="EMP001", first_name="Anita", last_name="Sharma",
                department_id=departments["CO"].id, designation="Assistant Professor",
                phone="9876543210", email="anita.sharma@college.edu",
                joining_date=date(2020, 6, 1), user_id=faculty_user.id,
            )
            db.session.add(faculty)
            print("Created sample faculty user 'faculty1' / password 'Faculty@123'")

        # --- Sample student ------------------------------------------------
        if not Student.query.filter_by(roll_no="CO2024001").first():
            student_user = User(username="student1", email="student1@college.edu", role="student")
            student_user.set_password("Student@123")
            db.session.add(student_user)
            db.session.flush()

            student = Student(
                roll_no="CO2024001", first_name="Ravi", last_name="Patil",
                dob=date(2006, 5, 12), gender="male", department_id=departments["CO"].id,
                semester=1, phone="9998887771", address="Roha, Raigad",
                guardian_name="Suresh Patil", guardian_phone="9998887772",
                user_id=student_user.id,
            )
            db.session.add(student)
            print("Created sample student user 'student1' / password 'Student@123'")

        db.session.commit()

        # --- Sample fee structure -----------------------------------------
        if not FeeStructure.query.filter_by(
            department_id=departments["CO"].id, semester=1, academic_year="2025-2026"
        ).first():
            db.session.add(FeeStructure(
                department_id=departments["CO"].id, semester=1,
                academic_year="2025-2026", amount=45000,
            ))

        db.session.commit()
        print("\nSeeding complete.")
        print(f"Admin login -> username: {admin_username} / password: {app.config['ADMIN_PASSWORD']}")


if __name__ == "__main__":
    run()
