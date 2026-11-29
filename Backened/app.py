import os
import secrets
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.middleware.proxy_fix import ProxyFix

from models import db
from routes.auth_routes import auth_bp
from routes.upload_routes import upload_bp
from routes.quiz_routes import quiz_bp
from routes.diagnosis_routes import diagnosis_bp
from routes.study_routes import study_bp
from routes.feedback_routes import feedback_bp
from security import limiter, configure_security_headers, configure_error_shield

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)

# Load environment variables from Backened/.env or project root .env
load_dotenv(os.path.join(BASE_DIR, ".env"))
load_dotenv(os.path.join(ROOT_DIR, ".env"))


def create_app() -> Flask:
    app = Flask(__name__)
    db_path = os.path.join(BASE_DIR, "database", "gapfinder.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    os.makedirs(os.path.join(BASE_DIR, "uploads"), exist_ok=True)

    is_production = os.getenv("FLASK_ENV", "").lower() == "production"
    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        if is_production:
            raise RuntimeError("CRITICAL SECURITY ERROR: SECRET_KEY must be configured in production environment!")
        secret_key = secrets.token_hex(32)

    app.config["SECRET_KEY"] = secret_key
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = is_production or os.getenv("COOKIE_SECURE", "").lower() in {"1", "true", "yes"}
    app.config["PERMANENT_SESSION_LIFETIME"] = 86400 * 7
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024
    raw_db_url = os.getenv("DATABASE_URL", f"sqlite:///{db_path}")
    if raw_db_url.startswith("postgres://"):
        raw_db_url = raw_db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = raw_db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    upload_folder = os.getenv("UPLOAD_FOLDER", os.path.join(BASE_DIR, "uploads"))
    os.makedirs(upload_folder, exist_ok=True)
    app.config["UPLOAD_FOLDER"] = upload_folder

    # Strict CORS configuration
    raw_origins = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    allowed_origins = [o.strip().rstrip("/") for o in raw_origins if o.strip()]
    CORS(
        app,
        resources={r"/api/*": {"origins": allowed_origins}},
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Accept"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    )

    # Initialize Security Walls
    limiter.init_app(app)
    configure_security_headers(app)
    configure_error_shield(app)

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(diagnosis_bp)
    app.register_blueprint(study_bp)
    app.register_blueprint(feedback_bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "service": "GapFinder AI Backend",
            "security": "hardened",
            "environment": "production" if is_production else "development"
        })

    with app.app_context():
        db.create_all()
        try:
            from sqlalchemy import inspect, text
            cols = [c["name"] for c in inspect(db.engine).get_columns("users")]
            if "auth_provider" not in cols:
                db.session.execute(text("ALTER TABLE users ADD COLUMN auth_provider VARCHAR(32) DEFAULT 'local'"))
            if "avatar_url" not in cols:
                db.session.execute(text("ALTER TABLE users ADD COLUMN avatar_url VARCHAR(512)"))
            db.session.commit()
        except Exception:
            db.session.rollback()

    # Reverse proxy header resolution for production (Render, Railway, AWS, Cloudflare)
    if is_production or os.getenv("BEHIND_PROXY", "").lower() in {"1", "true", "yes"}:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "").lower() in {"1", "true", "yes"},
    )
