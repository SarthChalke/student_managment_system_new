import os
from flask import Flask, render_template
from config import config_by_name
from app.extensions import db, migrate, login_manager


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Register blueprints
    from app.blueprints.auth import auth_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.students import students_bp
    from app.blueprints.faculty import faculty_bp
    from app.blueprints.attendance import attendance_bp
    from app.blueprints.marks import marks_bp
    from app.blueprints.fees import fees_bp
    from app.blueprints.reports import reports_bp
    from app.blueprints.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(students_bp, url_prefix="/students")
    app.register_blueprint(faculty_bp, url_prefix="/faculty")
    app.register_blueprint(attendance_bp, url_prefix="/attendance")
    app.register_blueprint(marks_bp, url_prefix="/marks")
    app.register_blueprint(fees_bp, url_prefix="/fees")
    app.register_blueprint(reports_bp, url_prefix="/reports")
    app.register_blueprint(api_bp, url_prefix="/api/v1")

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    @app.context_processor
    def inject_globals():
        return {
            "college_name": app.config["COLLEGE_NAME"],
            "college_address": app.config["COLLEGE_ADDRESS"],
        }

    return app
