from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user

from app.models import Student, Faculty, Department, Attendance, Mark
from app.utils import roles_required

api_bp = Blueprint("api", __name__)


@api_bp.route("/students")
@login_required
def api_students():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    pagination = Student.query.filter_by(is_active=True).paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "total": pagination.total,
        "page": pagination.page,
        "pages": pagination.pages,
        "items": [
            {
                "id": s.id,
                "roll_no": s.roll_no,
                "name": s.full_name,
                "department": s.department.name if s.department else None,
                "semester": s.semester,
                "attendance_percentage": s.attendance_percentage(),
            }
            for s in pagination.items
        ],
    })


@api_bp.route("/students/<int:student_id>")
@login_required
def api_student_detail(student_id):
    s = Student.query.get_or_404(student_id)
    return jsonify({
        "id": s.id,
        "roll_no": s.roll_no,
        "name": s.full_name,
        "department": s.department.name if s.department else None,
        "semester": s.semester,
        "attendance_percentage": s.attendance_percentage(),
        "fees_due": float(s.total_fees_due()),
        "marks": [
            {"exam": m.exam.name, "subject": m.exam.subject.code, "marks": m.marks_obtained, "grade": m.grade}
            for m in s.marks
        ],
    })


@api_bp.route("/departments")
@login_required
def api_departments():
    return jsonify([{"id": d.id, "name": d.name, "code": d.code} for d in Department.query.all()])


@api_bp.route("/faculty")
@login_required
def api_faculty():
    return jsonify([
        {"id": f.id, "employee_id": f.employee_id, "name": f.full_name,
         "department": f.department.name if f.department else None, "designation": f.designation}
        for f in Faculty.query.filter_by(is_active=True).all()
    ])


@api_bp.route("/stats/overview")
@login_required
@roles_required("admin")
def api_stats_overview():
    return jsonify({
        "total_students": Student.query.filter_by(is_active=True).count(),
        "total_faculty": Faculty.query.filter_by(is_active=True).count(),
        "total_departments": Department.query.count(),
    })
