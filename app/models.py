from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


# ---------------------------------------------------------------------------
# User & Auth
# ---------------------------------------------------------------------------
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # admin, faculty, student
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    student_profile = db.relationship("Student", back_populates="user", uselist=False)
    faculty_profile = db.relationship("Faculty", back_populates="user", uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == "admin"

    def is_faculty(self):
        return self.role == "faculty"

    def is_student(self):
        return self.role == "student"

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


# ---------------------------------------------------------------------------
# Academic structure
# ---------------------------------------------------------------------------
class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    code = db.Column(db.String(20), nullable=False, unique=True)

    students = db.relationship("Student", back_populates="department")
    faculty = db.relationship("Faculty", back_populates="department")
    subjects = db.relationship("Subject", back_populates="department")

    def __repr__(self):
        return f"<Department {self.code}>"


class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), nullable=False, unique=True)
    name = db.Column(db.String(150), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    credits = db.Column(db.Integer, default=3)

    department = db.relationship("Department", back_populates="subjects")
    exams = db.relationship("Exam", back_populates="subject")
    attendance_records = db.relationship("Attendance", back_populates="subject")

    def __repr__(self):
        return f"<Subject {self.code}>"


# ---------------------------------------------------------------------------
# People
# ---------------------------------------------------------------------------
class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    roll_no = db.Column(db.String(30), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    dob = db.Column(db.Date)
    gender = db.Column(db.String(10))
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    semester = db.Column(db.Integer, default=1)
    admission_date = db.Column(db.Date, default=date.today)
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    guardian_name = db.Column(db.String(120))
    guardian_phone = db.Column(db.String(20))
    photo = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=True)
    user = db.relationship("User", back_populates="student_profile")
    department = db.relationship("Department", back_populates="students")

    attendance_records = db.relationship("Attendance", back_populates="student", cascade="all, delete-orphan")
    marks = db.relationship("Mark", back_populates="student", cascade="all, delete-orphan")
    fee_payments = db.relationship("FeePayment", back_populates="student", cascade="all, delete-orphan")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def attendance_percentage(self, subject_id=None):
        query = Attendance.query.filter_by(student_id=self.id)
        if subject_id:
            query = query.filter_by(subject_id=subject_id)
        total = query.count()
        if total == 0:
            return 0.0
        present = query.filter(Attendance.status.in_(["present", "late"])).count()
        return round((present / total) * 100, 2)

    def total_fees_due(self):
        structure = FeeStructure.query.filter_by(
            department_id=self.department_id, semester=self.semester
        ).first()
        total_amount = structure.amount if structure else 0
        paid = sum(p.amount_paid for p in self.fee_payments)
        return max(total_amount - paid, 0)

    def __repr__(self):
        return f"<Student {self.roll_no} {self.full_name}>"


class Faculty(db.Model):
    __tablename__ = "faculty"

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(30), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    designation = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    joining_date = db.Column(db.Date, default=date.today)
    photo = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=True)
    user = db.relationship("User", back_populates="faculty_profile")
    department = db.relationship("Department", back_populates="faculty")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Faculty {self.employee_id} {self.full_name}>"


# ---------------------------------------------------------------------------
# Attendance
# ---------------------------------------------------------------------------
class Attendance(db.Model):
    __tablename__ = "attendance"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(10), nullable=False, default="present")  # present, absent, late
    marked_by = db.Column(db.Integer, db.ForeignKey("faculty.id"))
    remarks = db.Column(db.String(255))

    student = db.relationship("Student", back_populates="attendance_records")
    subject = db.relationship("Subject", back_populates="attendance_records")

    __table_args__ = (
        db.UniqueConstraint("student_id", "subject_id", "date", name="uq_attendance_once_per_day"),
    )

    def __repr__(self):
        return f"<Attendance {self.student_id}-{self.subject_id}-{self.date}:{self.status}>"


# ---------------------------------------------------------------------------
# Exams & Marks
# ---------------------------------------------------------------------------
class Exam(db.Model):
    __tablename__ = "exams"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)  # e.g. "Mid Term", "Final"
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    exam_date = db.Column(db.Date)
    max_marks = db.Column(db.Integer, default=100)

    subject = db.relationship("Subject", back_populates="exams")
    marks = db.relationship("Mark", back_populates="exam", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Exam {self.name} - {self.subject.code if self.subject else ''}>"


class Mark(db.Model):
    __tablename__ = "marks"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey("exams.id"), nullable=False)
    marks_obtained = db.Column(db.Float, nullable=False, default=0)
    grade = db.Column(db.String(4))

    student = db.relationship("Student", back_populates="marks")
    exam = db.relationship("Exam", back_populates="marks")

    __table_args__ = (
        db.UniqueConstraint("student_id", "exam_id", name="uq_one_mark_per_exam"),
    )

    GRADE_SCALE = [
        (90, "A+"), (80, "A"), (70, "B+"), (60, "B"),
        (50, "C"), (40, "D"), (0, "F"),
    ]

    def compute_grade(self):
        if not self.exam or not self.exam.max_marks:
            return "F"
        percentage = (self.marks_obtained / self.exam.max_marks) * 100
        for threshold, letter in self.GRADE_SCALE:
            if percentage >= threshold:
                return letter
        return "F"

    def __repr__(self):
        return f"<Mark student={self.student_id} exam={self.exam_id} marks={self.marks_obtained}>"


# ---------------------------------------------------------------------------
# Fees
# ---------------------------------------------------------------------------
class FeeStructure(db.Model):
    __tablename__ = "fee_structures"

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    academic_year = db.Column(db.String(9), nullable=False)  # e.g. "2025-2026"
    amount = db.Column(db.Numeric(10, 2), nullable=False)

    department = db.relationship("Department")

    __table_args__ = (
        db.UniqueConstraint("department_id", "semester", "academic_year", name="uq_fee_structure"),
    )


class FeePayment(db.Model):
    __tablename__ = "fee_payments"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    amount_paid = db.Column(db.Numeric(10, 2), nullable=False)
    payment_date = db.Column(db.Date, default=date.today)
    payment_mode = db.Column(db.String(30), default="cash")  # cash, online, cheque, upi
    receipt_no = db.Column(db.String(40), unique=True)
    remarks = db.Column(db.String(255))

    student = db.relationship("Student", back_populates="fee_payments")

    def __repr__(self):
        return f"<FeePayment {self.receipt_no} {self.amount_paid}>"


# ---------------------------------------------------------------------------
# Audit log (simple)
# ---------------------------------------------------------------------------
class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    action = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User")
