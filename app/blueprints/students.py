from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Student, Department
from app.forms import StudentForm
from app.utils import roles_required, log_action

students_bp = Blueprint("students", __name__)


@students_bp.route("/")
@login_required
def list_students():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "", type=str)
    dept_id = request.args.get("department_id", type=int)

    query = Student.query.filter_by(is_active=True)
    if search:
        like = f"%{search}%"
        query = query.filter(
            (Student.first_name.ilike(like))
            | (Student.last_name.ilike(like))
            | (Student.roll_no.ilike(like))
        )
    if dept_id:
        query = query.filter_by(department_id=dept_id)

    pagination = query.order_by(Student.roll_no).paginate(
        page=page, per_page=current_app.config["ITEMS_PER_PAGE"], error_out=False
    )
    departments = Department.query.order_by(Department.name).all()
    return render_template(
        "students/list.html", pagination=pagination, students=pagination.items,
        departments=departments, search=search, dept_id=dept_id
    )


@students_bp.route("/<int:student_id>")
@login_required
def view_student(student_id):
    student = Student.query.get_or_404(student_id)
    if current_user.is_student() and current_user.student_profile.id != student.id:
        flash("You may only view your own profile.", "danger")
        return redirect(url_for("dashboard.index"))
    return render_template("students/view.html", student=student)


@students_bp.route("/new", methods=["GET", "POST"])
@login_required
@roles_required("admin", "faculty")
def create_student():
    form = StudentForm()
    form.department_id.choices = [(d.id, d.name) for d in Department.query.order_by(Department.name)]

    if form.validate_on_submit():
        if Student.query.filter_by(roll_no=form.roll_no.data).first():
            flash("A student with this roll number already exists.", "danger")
        else:
            student = Student()
            form.populate_obj(student)
            db.session.add(student)
            db.session.commit()
            log_action(current_user.id, f"Created student {student.roll_no}")
            flash("Student added successfully.", "success")
            return redirect(url_for("students.list_students"))

    return render_template("students/form.html", form=form, title="Add Student")


@students_bp.route("/<int:student_id>/edit", methods=["GET", "POST"])
@login_required
@roles_required("admin", "faculty")
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    form = StudentForm(obj=student)
    form.department_id.choices = [(d.id, d.name) for d in Department.query.order_by(Department.name)]

    if form.validate_on_submit():
        form.populate_obj(student)
        db.session.commit()
        log_action(current_user.id, f"Updated student {student.roll_no}")
        flash("Student updated successfully.", "success")
        return redirect(url_for("students.view_student", student_id=student.id))

    return render_template("students/form.html", form=form, title="Edit Student", student=student)


@students_bp.route("/<int:student_id>/delete", methods=["POST"])
@login_required
@roles_required("admin")
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    student.is_active = False
    db.session.commit()
    log_action(current_user.id, f"Deactivated student {student.roll_no}")
    flash("Student deactivated.", "info")
    return redirect(url_for("students.list_students"))
