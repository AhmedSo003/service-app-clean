import os
import time

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()


def wait_for_database(app: Flask, retries: int = 20, delay: int = 3) -> None:
    with app.app_context():
        for attempt in range(1, retries + 1):
            try:
                db.session.execute(text("SELECT 1"))
                db.create_all()
                app.logger.info("Database is ready.")
                return
            except Exception as exc:  # pragma: no cover - startup retry path
                db.session.rollback()
                app.logger.warning("Waiting for database (%s/%s): %s", attempt, retries, exc)
                time.sleep(delay)

        raise RuntimeError("Database is not reachable after several retries.")


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", os.getenv("SECRET_KEY", "change-me"))
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["APP_TITLE"] = os.getenv("APP_TITLE", "ZTNA Portal")

    db.init_app(app)

    from . import models  # noqa: F401
    from .auth import get_allowed_groups, get_current_user, has_group
    from .routes import main

    @app.context_processor
    def inject_user_context():
        user = get_current_user()
        view_groups = get_allowed_groups("AUTH_ALLOWED_VIEW_GROUPS")
        edit_groups = get_allowed_groups("AUTH_ALLOWED_EDIT_GROUPS")
        delete_groups = get_allowed_groups("AUTH_ALLOWED_DELETE_GROUPS")
        return {
            "app_title": app.config["APP_TITLE"],
            "current_user": user,
            "can_view": has_group(user, *view_groups) if user["is_authenticated"] else False,
            "can_add": has_group(user, *edit_groups) if user["is_authenticated"] else False,
            "can_delete": has_group(user, *delete_groups) if user["is_authenticated"] else False,
        }

    app.register_blueprint(main)
    wait_for_database(app)
    return app
