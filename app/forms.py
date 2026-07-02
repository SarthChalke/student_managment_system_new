from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, SubmitField, SelectField, IntegerField,
    DateField, TextAreaField, FloatField, DecimalField
)
from wtforms.validators import DataRequired, Length, Optional, Email, NumberRange


class StudentForm(FlaskForm):
    roll_no = StringField("Roll No", validators=[DataRequired(), Length(max=30)])
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=80)])
    dob = DateField("Date of Birth", validators=[Optional()])
    gender = SelectField("Gender", choices=[("male", "Male"), ("female", "Female"), ("other", "Other")])
    department_id = SelectField("Department", coerce=int, validators=[DataRequired()])
    semester = IntegerField("Semester", validators=[DataRequired(), NumberRange(min=1, max=8)])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    address = TextAreaField("Address", validators=[Optional()])
    guardian_name = StringField("Guardian Name", validators=[Optional(), Length(max=120)])
    guardian_phone = StringField("Guardian Phone", validators=[Optional(), Length(max=20)])
    submit = SubmitField("Save Student")


class FacultyForm(FlaskForm):
    employee_id = StringField("Employee ID", validators=[DataRequired(), Length(max=30)])
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=80)])
    department_id = SelectField("Department", coerce=int, validators=[DataRequired()])
    designation = StringField("Designation", validators=[Optional(), Length(max=100)])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    email = StringField("Email", validators=[Optional(), Email(), Length(max=120)])
    joining_date = DateField("Joining Date", validators=[Optional()])
    submit = SubmitField("Save Faculty")


class AttendanceForm(FlaskForm):
    subject_id = SelectField("Subject", coerce=int, validators=[DataRequired()])
    date = DateField("Date", validators=[DataRequired()])
    submit = SubmitField("Load Students")


class ExamForm(FlaskForm):
    name = StringField("Exam Name", validators=[DataRequired(), Length(max=120)])
    subject_id = SelectField("Subject", coerce=int, validators=[DataRequired()])
    semester = IntegerField("Semester", validators=[DataRequired(), NumberRange(min=1, max=8)])
    exam_date = DateField("Exam Date", validators=[Optional()])
    max_marks = IntegerField("Max Marks", validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField("Save Exam")


class FeeStructureForm(FlaskForm):
    department_id = SelectField("Department", coerce=int, validators=[DataRequired()])
    semester = IntegerField("Semester", validators=[DataRequired(), NumberRange(min=1, max=8)])
    academic_year = StringField("Academic Year (e.g. 2025-2026)", validators=[DataRequired(), Length(max=9)])
    amount = DecimalField("Amount", validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField("Save Fee Structure")


class FeePaymentForm(FlaskForm):
    amount_paid = DecimalField("Amount Paid", validators=[DataRequired(), NumberRange(min=0.01)])
    payment_date = DateField("Payment Date", validators=[DataRequired()])
    payment_mode = SelectField(
        "Payment Mode",
        choices=[("cash", "Cash"), ("online", "Online"), ("cheque", "Cheque"), ("upi", "UPI")],
    )
    receipt_no = StringField("Receipt No", validators=[DataRequired(), Length(max=40)])
    remarks = StringField("Remarks", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Record Payment")


class UserCreateForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    role = SelectField("Role", choices=[("admin", "Admin"), ("faculty", "Faculty"), ("student", "Student")])
    submit = SubmitField("Create User")
