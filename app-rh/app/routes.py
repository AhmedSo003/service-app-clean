from datetime import datetime

from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for

from . import db
from .auth import get_allowed_groups, get_current_user, require_groups
from .models import Employee

main = Blueprint("main", __name__)


@main.route("/health")
def health():
    return {"status": "ok", "app": current_app.config["APP_TITLE"]}, 200


@main.route("/")
@require_groups(*get_allowed_groups("AUTH_ALLOWED_VIEW_GROUPS"))
def home():
    employees = Employee.query.order_by(Employee.id.desc()).all()
    return render_template("index.html", employees=employees, user=get_current_user())


@main.route("/add-employee", methods=["POST"])
@require_groups(*get_allowed_groups("AUTH_ALLOWED_EDIT_GROUPS"))
def add_employee():
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    position = request.form.get("position", "").strip()
    hire_date_raw = request.form.get("hire_date", "").strip()

    if not full_name or not email or not position or not hire_date_raw:
        flash("All employee fields are required.", "error")
        return redirect(url_for("main.home"))

    try:
        hire_date = datetime.strptime(hire_date_raw, "%Y-%m-%d").date()
    except ValueError:
        flash("Hire date must use the YYYY-MM-DD format.", "error")
        return redirect(url_for("main.home"))

    if Employee.query.filter_by(email=email).first():
        flash("This employee email already exists.", "error")
        return redirect(url_for("main.home"))

    employee = Employee(
        full_name=full_name,
        email=email,
        position=position,
        hire_date=hire_date,
    )
    db.session.add(employee)
    db.session.commit()
    flash("Employee added successfully.", "success")
    return redirect(url_for("main.home"))


@main.route("/delete-employee/<int:employee_id>", methods=["POST"])
@require_groups(*get_allowed_groups("AUTH_ALLOWED_DELETE_GROUPS"))
def delete_employee(employee_id: int):
    employee = Employee.query.get_or_404(employee_id)
    db.session.delete(employee)
    db.session.commit()
    flash("Employee deleted successfully.", "success")
    return redirect(url_for("main.home"))


@main.route("/api/employees")
@require_groups(*get_allowed_groups("AUTH_ALLOWED_VIEW_GROUPS"))
def api_employees():
    employees = Employee.query.order_by(Employee.id.desc()).all()
    return jsonify([employee.to_dict() for employee in employees])
