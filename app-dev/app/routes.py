from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for

from . import db
from .auth import get_allowed_groups, get_current_user, require_groups
from .models import Project

main = Blueprint("main", __name__)

PROJECT_STATUSES = ["Planned", "In progress", "Blocked", "Done"]


@main.route("/health")
def health():
    return {"status": "ok", "app": current_app.config["APP_TITLE"]}, 200


@main.route("/")
@require_groups(*get_allowed_groups("AUTH_ALLOWED_VIEW_GROUPS"))
def home():
    projects = Project.query.order_by(Project.id.desc()).all()
    return render_template(
        "index.html",
        projects=projects,
        user=get_current_user(),
        statuses=PROJECT_STATUSES,
    )


@main.route("/add-project", methods=["POST"])
@require_groups(*get_allowed_groups("AUTH_ALLOWED_EDIT_GROUPS"))
def add_project():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    status = request.form.get("status", "").strip()

    if not title or not description or not status:
        flash("All project fields are required.", "error")
        return redirect(url_for("main.home"))

    if status not in PROJECT_STATUSES:
        flash("Invalid project status.", "error")
        return redirect(url_for("main.home"))

    project = Project(title=title, description=description, status=status)
    db.session.add(project)
    db.session.commit()
    flash("Project added successfully.", "success")
    return redirect(url_for("main.home"))


@main.route("/delete-project/<int:project_id>", methods=["POST"])
@require_groups(*get_allowed_groups("AUTH_ALLOWED_DELETE_GROUPS"))
def delete_project(project_id: int):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    flash("Project deleted successfully.", "success")
    return redirect(url_for("main.home"))


@main.route("/api/projects")
@require_groups(*get_allowed_groups("AUTH_ALLOWED_VIEW_GROUPS"))
def api_projects():
    projects = Project.query.order_by(Project.id.desc()).all()
    return jsonify([project.to_dict() for project in projects])
