from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func

from app.extensions import db
from app.models import Student, Faculty, Department, FeePayment, Attendance

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    if current_user.is_admin():
        return admin_dashboard()
    elif current_user.is_faculty():
        return faculty_dashboard()
    else:
        return student_dashboard()


def admin_dashboard():
    total_students = Student.query.filter_by(is_active=True).count()
    total_faculty = Faculty.query.filter_by(is_active=True).count()
    total_departments = Department.query.count()
    total_collected = db.session.query(func.coalesce(func.sum(FeePayment.amount_paid), 0)).scalar()

    dept_counts = (
        db.session.query(Department.name, func.count(Student.id))
        .join(Student, Student.department_id == Department.id)
        .group_by(Department.name)
        .all()
    )

    return render_template(
        "dashboard/admin.html",
        total_students=total_students,
        total_faculty=total_faculty,
        total_departments=total_departments,
        total_collected=total_collected,
        dept_counts=dept_counts,
    )


def faculty_dashboard():
    faculty = current_user.faculty_profile
    dept_students = 0
    if faculty and faculty.department_id:
        dept_students = Student.query.filter_by(department_id=faculty.department_id, is_active=True).count()
    return render_template("dashboard/faculty.html", faculty=faculty, dept_students=dept_students)


def student_dashboard():
    student = current_user.student_profile
    attendance_pct = student.attendance_percentage() if student else 0
    fees_due = student.total_fees_due() if student else 0
    recent_marks = student.marks[-5:] if student else []
    return render_template(
        "dashboard/student.html",
        student=student,
        attendance_pct=attendance_pct,
        fees_due=fees_due,
        recent_marks=recent_marks,
    )
