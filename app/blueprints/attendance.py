from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Attendance, Subject, Student
from app.forms import AttendanceForm
from app.utils import roles_required, log_action

attendance_bp = Blueprint("attendance", __name__)


@attendance_bp.route("/mark", methods=["GET", "POST"])
@login_required
@roles_required("admin", "faculty")
def mark_attendance():
    form = AttendanceForm()
    form.subject_id.choices = [(s.id, f"{s.code} - {s.name}") for s in Subject.query.order_by(Subject.code)]

    students = []
    subject_id = request.values.get("subject_id", type=int)
    att_date = request.values.get("date") or date.today().isoformat()

    if subject_id:
        subject = Subject.query.get_or_404(subject_id)
        students = Student.query.filter_by(
            department_id=subject.department_id, semester=subject.semester, is_active=True
        ).order_by(Student.roll_no).all()

    if request.method == "POST" and "save_attendance" in request.form:
        subject_id = request.form.get("subject_id", type=int)
        att_date = request.form.get("date")
        faculty_id = current_user.faculty_profile.id if current_user.faculty_profile else None

        for key, value in request.form.items():
            if key.startswith("status_"):
                student_id = int(key.replace("status_", ""))
                record = Attendance.query.filter_by(
                    student_id=student_id, subject_id=subject_id, date=att_date
                ).first()
                if record:
                    record.status = value
                    record.marked_by = faculty_id
                else:
                    db.session.add(Attendance(
                        student_id=student_id, subject_id=subject_id,
                        date=att_date, status=value, marked_by=faculty_id
                    ))
        db.session.commit()
        log_action(current_user.id, f"Marked attendance for subject {subject_id} on {att_date}")
        flash("Attendance saved successfully.", "success")
        return redirect(url_for("attendance.mark_attendance", subject_id=subject_id, date=att_date))

    existing = {}
    if subject_id:
        for rec in Attendance.query.filter_by(subject_id=subject_id, date=att_date).all():
            existing[rec.student_id] = rec.status

    return render_template(
        "attendance/mark.html", form=form, students=students,
        subject_id=subject_id, att_date=att_date, existing=existing
    )


@attendance_bp.route("/report/<int:student_id>")
@login_required
def student_report(student_id):
    student = Student.query.get_or_404(student_id)
    if current_user.is_student() and current_user.student_profile.id != student.id:
        flash("You may only view your own attendance.", "danger")
        return redirect(url_for("dashboard.index"))

    records = Attendance.query.filter_by(student_id=student_id).order_by(Attendance.date.desc()).all()
    percentage = student.attendance_percentage()
    return render_template(
        "attendance/report.html", student=student, records=records, percentage=percentage
    )
