import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from models import db
from routes.auth_routes import auth_bp
from routes.upload_routes import upload_bp
from routes.quiz_routes import quiz_bp
from routes.diagnosis_routes import diagnosis_bp
from routes.study_routes import study_bp
from routes.feedback_routes import feedback_bp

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

    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        if os.getenv("FLASK_ENV", "").lower() == "production":
            raise RuntimeError("SECRET_KEY must be configured in production")
        secret_key = "gapfinder-local-development-secret-change-me"
    app.config["SECRET_KEY"] = secret_key
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = os.getenv("COOKIE_SECURE", "").lower() in {"1", "true", "yes"}
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", f"sqlite:///{db_path}")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "uploads")

    allowed_origins = [
        origin.strip()
        for origin in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    ]
    CORS(app, resources={r"/api/*": {"origins": allowed_origins}}, supports_credentials=True)
    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(diagnosis_bp)
    app.register_blueprint(study_bp)
    app.register_blueprint(feedback_bp)

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify({"error": "Uploaded file or request is too large"}), 413

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "service": "GapFinder AI Backend"})

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "").lower() in {"1", "true", "yes"},
    )
