from flask import Blueprint, request, jsonify, session, abort
from models import db
from models.user import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def get_active_user() -> User:
    """Resolve the signed-in user from the secure Flask session."""
    user_id = session.get("user_id")
    if not user_id:
        abort(401, description="Authentication required")
    user = db.session.get(User, int(user_id))
    if not user:
        session.clear()
        abort(401, description="Authentication required")
    return user


@auth_bp.route("/demo", methods=["GET", "POST"])
def demo_login():
    """Quick Guest/Demo access creating a fresh sandboxed guest account."""
    import uuid
    guest_email = f"guest_{uuid.uuid4().hex[:8]}@gapfinder.local"
    user = User(
        name="Guest Learner",
        email=guest_email,
        program="Independent Learner",
        hours_studied=0.0,
        weekly_hours_delta=0.0,
        study_streak=0,
    )
    user.set_password("guest12345")
    db.session.add(user)
    db.session.commit()
    session.clear()
    session["user_id"] = user.id
    return jsonify({"user": user.to_dict()})


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401
    session.clear()
    session["user_id"] = user.id
    return jsonify({"user": user.to_dict()})


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    program = (data.get("program") or "").strip()

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required"}), 400
    if not program:
        return jsonify({"error": "Please enter your academic program (e.g. Mechanical Engineering, Business, Biology)"}), 400
    if len(name) > 120 or len(email) > 180:
        return jsonify({"error": "Name or email is too long"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    if "@" not in email or "." not in email:
        return jsonify({"error": "Please enter a valid email address"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists"}), 409

    user = User(
        name=name,
        email=email,
        program=program,
        hours_studied=0.0,
        weekly_hours_delta=0.0,
        study_streak=0,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    session.clear()
    session["user_id"] = user.id
    return jsonify({"user": user.to_dict()}), 201


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True})


@auth_bp.route("/me", methods=["GET", "PATCH"])
def profile():
    user = get_active_user()
    if not user:
        return jsonify({"error": "No user found"}), 404
    if request.method == "PATCH":
        data = request.get_json(silent=True) or {}
        if data.get("name"):
            user.name = data["name"].strip()
        if data.get("program"):
            user.program = data["program"].strip()
        if data.get("active_course"):
            user.active_course = data["active_course"].strip()
        db.session.commit()
    return jsonify({"user": user.to_dict()})
