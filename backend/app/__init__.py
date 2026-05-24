from flask import Flask, jsonify
from flask_jwt_extended import get_jwt

from .config import Config
from .extensions import cors, db, jwt, migrate


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}}, supports_credentials=True)

    from .models import TokenBlacklist

    @jwt.token_in_blocklist_loader
    def is_token_revoked(_jwt_header, jwt_payload):
        jti = jwt_payload["jti"]
        return db.session.query(TokenBlacklist.id).filter_by(jti=jti).scalar() is not None

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify(success=False, message=str(error)), 400

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(success=False, message="Resource not found"), 404

    @app.errorhandler(500)
    def server_error(_error):
        return jsonify(success=False, message="Internal server error"), 500

    from .routes.admin import admin_bp
    from .routes.auth import auth_bp
    from .routes.college import college_bp
    from .routes.hod import hod_bp
    from .routes.reports import reports_bp
    from .routes.staff import staff_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(college_bp, url_prefix="/api/college")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(hod_bp, url_prefix="/api/hod")
    app.register_blueprint(staff_bp, url_prefix="/api/staff")
    app.register_blueprint(reports_bp, url_prefix="/api/hod/reports")

    @app.get("/api/health")
    def health():
        claims = get_jwt() if False else {}
        return jsonify(success=True, data={"status": "ok", "claims": claims})

    return app
