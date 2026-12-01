import os
import sys
import hashlib
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)

# Guarantee Backened root is first in Python search path for Vercel Serverless
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(1, ROOT_DIR)

from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.middleware.proxy_fix import ProxyFix

# Load environment variables from Backened/.env or project root .env
load_dotenv(os.path.join(BASE_DIR, ".env"))
load_dotenv(os.path.join(ROOT_DIR, ".env"))

from models import db
from routes.auth_routes import auth_bp
from routes.upload_routes import upload_bp
from routes.quiz_routes import quiz_bp
from routes.diagnosis_routes import diagnosis_bp
from routes.study_routes import study_bp
from routes.feedback_routes import feedback_bp
from security import limiter, configure_security_headers, configure_error_shield


def create_app() -> Flask:
    app = Flask(__name__)
    is_serverless = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))
    if is_serverless:
        db_path = "/tmp/gapfinder.db"
        upload_folder = "/tmp/uploads"
    else:
        db_path = os.path.join(BASE_DIR, "database", "gapfinder.db")
        upload_folder = os.getenv("UPLOAD_FOLDER", os.path.join(BASE_DIR, "uploads"))

    try:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
    except OSError:
        pass
    try:
        os.makedirs(upload_folder, exist_ok=True)
    except OSError:
        pass

    is_production = os.getenv("FLASK_ENV", "").lower() == "production"
    secret_key = (os.getenv("SECRET_KEY") or "").strip()
    if not secret_key:
        # Derive a deterministic secret across Vercel serverless containers from persistent env config
        seed = "|".join(
            part
            for part in (
                os.getenv("DATABASE_URL", ""),
                os.getenv("GROQ_API_KEY", ""),
                os.getenv("GOOGLE_CLIENT_SECRET", ""),
                os.getenv("VERCEL_PROJECT_ID", ""),
                BASE_DIR,
            )
            if part
        )
        secret_key = hashlib.sha256(seed.encode("utf-8")).hexdigest() if seed else secrets.token_hex(32)

    app.config["SECRET_KEY"] = secret_key
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_PATH"] = "/"
    app.config["SESSION_COOKIE_SECURE"] = bool(
        is_production or is_serverless or os.getenv("COOKIE_SECURE", "").lower() in {"1", "true", "yes"}
    )
    app.config["PERMANENT_SESSION_LIFETIME"] = 86400 * 7
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024
    raw_db_url = os.getenv("DATABASE_URL", f"sqlite:///{db_path}")
    if raw_db_url.startswith("postgres://"):
        raw_db_url = raw_db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = raw_db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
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
    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "service": "GapFinder AI Backend",
            "security": "hardened",
            "environment": "production" if is_production else "development",
            "db_backend": "postgresql" if raw_db_url.startswith("postgresql") else "sqlite",
        })

    with app.app_context():
        try:
            db.create_all()
            from sqlalchemy import inspect, text
            cols = [c["name"] for c in inspect(db.engine).get_columns("users")]
            if "auth_provider" not in cols:
                db.session.execute(text("ALTER TABLE users ADD COLUMN auth_provider VARCHAR(32) DEFAULT 'local'"))
            if "avatar_url" not in cols:
                db.session.execute(text("ALTER TABLE users ADD COLUMN avatar_url VARCHAR(512)"))
            db.session.commit()
        except Exception as e:
            try:
                db.session.rollback()
            except Exception:
                pass
            print(f"[GapFinder DB Warning]: {e}")

    # Ensure both /api/* and stripped /* paths route properly in serverless environments
    class ApiFallbackMiddleware:
        def __init__(self, wsgi):
            self.wsgi = wsgi

        def __call__(self, environ, start_response):
            path = environ.get("PATH_INFO", "")
            if not path.startswith("/api") and path not in {"/", "/health"}:
                environ["PATH_INFO"] = f"/api{path}" if path.startswith("/") else f"/api/{path}"
            return self.wsgi(environ, start_response)

    app.wsgi_app = ApiFallbackMiddleware(app.wsgi_app)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    return app


app = create_app()
handler = app

if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "").lower() in {"1", "true", "yes"},
    )
