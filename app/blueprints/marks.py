from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Exam, Mark, Subject, Student
from app.forms import ExamForm
from app.utils import roles_required, log_action

marks_bp = Blueprint("marks", __name__)


@marks_bp.route("/exams")
@login_required
def list_exams():
    exams = Exam.query.order_by(Exam.exam_date.desc()).all()
    return render_template("marks/exams.html", exams=exams)


@marks_bp.route("/exams/new", methods=["GET", "POST"])
@login_required
@roles_required("admin", "faculty")
def create_exam():
    form = ExamForm()
    form.subject_id.choices = [(s.id, f"{s.code} - {s.name}") for s in Subject.query.order_by(Subject.code)]

    if form.validate_on_submit():
        exam = Exam()
        form.populate_obj(exam)
        db.session.add(exam)
        db.session.commit()
        log_action(current_user.id, f"Created exam {exam.name}")
        flash("Exam created successfully.", "success")
        return redirect(url_for("marks.list_exams"))

    return render_template("marks/exam_form.html", form=form)


@marks_bp.route("/exams/<int:exam_id>/entry", methods=["GET", "POST"])
@login_required
@roles_required("admin", "faculty")
def enter_marks(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    students = Student.query.filter_by(
        department_id=exam.subject.department_id, semester=exam.semester, is_active=True
    ).order_by(Student.roll_no).all()

    existing = {m.student_id: m for m in Mark.query.filter_by(exam_id=exam_id).all()}

    if request.method == "POST":
        for key, value in request.form.items():
            if key.startswith("marks_") and value != "":
                student_id = int(key.replace("marks_", ""))
                marks_value = float(value)
                record = existing.get(student_id)
                if record:
                    record.marks_obtained = marks_value
                else:
                    record = Mark(student_id=student_id, exam_id=exam_id, marks_obtained=marks_value)
                    db.session.add(record)
                record.grade = record.compute_grade()
        db.session.commit()
        log_action(current_user.id, f"Entered marks for exam {exam.name}")
        flash("Marks saved successfully.", "success")
        return redirect(url_for("marks.enter_marks", exam_id=exam_id))

    return render_template("marks/entry.html", exam=exam, students=students, existing=existing)


@marks_bp.route("/student/<int:student_id>")
@login_required
def student_marks(student_id):
    student = Student.query.get_or_404(student_id)
    if current_user.is_student() and current_user.student_profile.id != student.id:
        flash("You may only view your own marks.", "danger")
        return redirect(url_for("dashboard.index"))

    marks = Mark.query.filter_by(student_id=student_id).all()
    if marks:
        avg_percentage = sum(
            (m.marks_obtained / m.exam.max_marks) * 100 for m in marks if m.exam and m.exam.max_marks
        ) / len(marks)
    else:
        avg_percentage = 0

    return render_template(
        "marks/student_marks.html", student=student, marks=marks, avg_percentage=round(avg_percentage, 2)
    )
