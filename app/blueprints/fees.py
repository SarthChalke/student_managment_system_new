from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.extensions import db
from app.models import FeeStructure, FeePayment, Student, Department
from app.forms import FeeStructureForm, FeePaymentForm
from app.utils import roles_required, log_action

fees_bp = Blueprint("fees", __name__)


@fees_bp.route("/structures")
@login_required
@roles_required("admin")
def list_structures():
    structures = FeeStructure.query.order_by(FeeStructure.academic_year.desc()).all()
    return render_template("fees/structures.html", structures=structures)


@fees_bp.route("/structures/new", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def create_structure():
    form = FeeStructureForm()
    form.department_id.choices = [(d.id, d.name) for d in Department.query.order_by(Department.name)]

    if form.validate_on_submit():
        structure = FeeStructure()
        form.populate_obj(structure)
        db.session.add(structure)
        db.session.commit()
        log_action(current_user.id, "Created fee structure")
        flash("Fee structure created.", "success")
        return redirect(url_for("fees.list_structures"))

    return render_template("fees/structure_form.html", form=form)


@fees_bp.route("/student/<int:student_id>", methods=["GET", "POST"])
@login_required
def student_fees(student_id):
    student = Student.query.get_or_404(student_id)
    if current_user.is_student() and current_user.student_profile.id != student.id:
        flash("You may only view your own fee records.", "danger")
        return redirect(url_for("dashboard.index"))

    form = FeePaymentForm()
    if current_user.role in ("admin",) and form.validate_on_submit():
        if FeePayment.query.filter_by(receipt_no=form.receipt_no.data).first():
            flash("Receipt number already used.", "danger")
        else:
            payment = FeePayment(student_id=student.id)
            form.populate_obj(payment)
            db.session.add(payment)
            db.session.commit()
            log_action(current_user.id, f"Recorded fee payment for {student.roll_no}")
            flash("Payment recorded successfully.", "success")
            return redirect(url_for("fees.student_fees", student_id=student.id))

    payments = FeePayment.query.filter_by(student_id=student.id).order_by(FeePayment.payment_date.desc()).all()
    due = student.total_fees_due()

    return render_template(
        "fees/student_fees.html", student=student, form=form, payments=payments, due=due
    )
