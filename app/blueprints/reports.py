import io
from flask import Blueprint, render_template, send_file, current_app
from flask_login import login_required, current_user
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from app.models import Student
from app.utils import roles_required

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/")
@login_required
@roles_required("admin", "faculty")
def index():
    return render_template("reports/index.html")


@reports_bp.route("/student/<int:student_id>/marksheet")
@login_required
def marksheet_pdf(student_id):
    student = Student.query.get_or_404(student_id)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20 * mm)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(current_app.config["COLLEGE_NAME"], styles["Title"]))
    elements.append(Paragraph(current_app.config["COLLEGE_ADDRESS"], styles["Normal"]))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Student Marksheet", styles["Heading2"]))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(f"Name: {student.full_name}", styles["Normal"]))
    elements.append(Paragraph(f"Roll No: {student.roll_no}", styles["Normal"]))
    elements.append(Paragraph(f"Department: {student.department.name if student.department else '-'}", styles["Normal"]))
    elements.append(Paragraph(f"Semester: {student.semester}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    data = [["Exam", "Subject", "Marks Obtained", "Max Marks", "Grade"]]
    for mark in student.marks:
        data.append([
            mark.exam.name if mark.exam else "-",
            mark.exam.subject.code if mark.exam and mark.exam.subject else "-",
            str(mark.marks_obtained),
            str(mark.exam.max_marks) if mark.exam else "-",
            mark.grade or "-",
        ])

    table = Table(data, colWidths=[100, 90, 90, 80, 60])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f4f6")]),
    ]))
    elements.append(table)

    doc.build(elements)
    buffer.seek(0)
    return send_file(
        buffer, mimetype="application/pdf", as_attachment=True,
        download_name=f"marksheet_{student.roll_no}.pdf"
    )


@reports_bp.route("/student/<int:student_id>/id-card")
@login_required
@roles_required("admin", "faculty")
def id_card_pdf(student_id):
    student = Student.query.get_or_404(student_id)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=(90 * mm, 55 * mm), topMargin=5 * mm, bottomMargin=5 * mm)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(current_app.config["COLLEGE_NAME"], styles["Heading4"]),
        Paragraph(f"{student.full_name}", styles["Normal"]),
        Paragraph(f"Roll No: {student.roll_no}", styles["Normal"]),
        Paragraph(f"Dept: {student.department.name if student.department else '-'}", styles["Normal"]),
        Paragraph(f"Semester: {student.semester}", styles["Normal"]),
    ]
    doc.build(elements)
    buffer.seek(0)
    return send_file(
        buffer, mimetype="application/pdf", as_attachment=True,
        download_name=f"idcard_{student.roll_no}.pdf"
    )
