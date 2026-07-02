from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required

from app.extensions import db
from app.models import Faculty, Department
from app.forms import FacultyForm
from app.utils import roles_required, log_action
from flask_login import current_user

faculty_bp = Blueprint("faculty", __name__)


@faculty_bp.route("/")
@login_required
def list_faculty():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "", type=str)

    query = Faculty.query.filter_by(is_active=True)
    if search:
        like = f"%{search}%"
        query = query.filter(
            (Faculty.first_name.ilike(like))
            | (Faculty.last_name.ilike(like))
            | (Faculty.employee_id.ilike(like))
        )

    pagination = query.order_by(Faculty.employee_id).paginate(
        page=page, per_page=current_app.config["ITEMS_PER_PAGE"], error_out=False
    )
    return render_template("faculty/list.html", pagination=pagination, faculty=pagination.items, search=search)


@faculty_bp.route("/<int:faculty_id>")
@login_required
def view_faculty(faculty_id):
    faculty = Faculty.query.get_or_404(faculty_id)
    return render_template("faculty/view.html", faculty=faculty)


@faculty_bp.route("/new", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def create_faculty():
    form = FacultyForm()
    form.department_id.choices = [(d.id, d.name) for d in Department.query.order_by(Department.name)]

    if form.validate_on_submit():
        if Faculty.query.filter_by(employee_id=form.employee_id.data).first():
            flash("A faculty member with this employee ID already exists.", "danger")
        else:
            member = Faculty()
            form.populate_obj(member)
            db.session.add(member)
            db.session.commit()
            log_action(current_user.id, f"Created faculty {member.employee_id}")
            flash("Faculty member added successfully.", "success")
            return redirect(url_for("faculty.list_faculty"))

    return render_template("faculty/form.html", form=form, title="Add Faculty")


@faculty_bp.route("/<int:faculty_id>/edit", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def edit_faculty(faculty_id):
    faculty = Faculty.query.get_or_404(faculty_id)
    form = FacultyForm(obj=faculty)
    form.department_id.choices = [(d.id, d.name) for d in Department.query.order_by(Department.name)]

    if form.validate_on_submit():
        form.populate_obj(faculty)
        db.session.commit()
        log_action(current_user.id, f"Updated faculty {faculty.employee_id}")
        flash("Faculty updated successfully.", "success")
        return redirect(url_for("faculty.view_faculty", faculty_id=faculty.id))

    return render_template("faculty/form.html", form=form, title="Edit Faculty", faculty=faculty)


@faculty_bp.route("/<int:faculty_id>/delete", methods=["POST"])
@login_required
@roles_required("admin")
def delete_faculty(faculty_id):
    faculty = Faculty.query.get_or_404(faculty_id)
    faculty.is_active = False
    db.session.commit()
    log_action(current_user.id, f"Deactivated faculty {faculty.employee_id}")
    flash("Faculty member deactivated.", "info")
    return redirect(url_for("faculty.list_faculty"))
