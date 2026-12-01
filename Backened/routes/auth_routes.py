import os
import json
import secrets
import urllib.parse
import urllib.request
import urllib.error
from flask import Blueprint, request, jsonify, session, abort, redirect, current_app
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from models import db
from models.user import User
from security import limiter, sanitize_input

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def http_post_form(url: str, data: dict, timeout: int = 10) -> tuple[int, dict]:
    """Pure standard-library HTTP POST with form data (no external requests dependency)."""
    try:
        encoded = urllib.parse.urlencode(data).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=encoded,
            headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": "GapFinder-AI/1.0"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {"error": body}
    except Exception as e:
        return 500, {"error": str(e)}


def http_get_json(url: str, headers: dict = None, timeout: int = 10) -> tuple[int, dict]:
    """Pure standard-library HTTP GET returning parsed JSON (no external requests dependency)."""
    try:
        req_headers = {"User-Agent": "GapFinder-AI/1.0"}
        if headers:
            req_headers.update(headers)
        req = urllib.request.Request(url, headers=req_headers, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {"error": body}
    except Exception as e:
        return 500, {"error": str(e)}


def get_frontend_redirect_url() -> str:
    """Determine the frontend base URL for OAuth callbacks."""
    frontend_url = os.getenv("FRONTEND_URL")
    if frontend_url:
        return frontend_url.rstrip("/")
    try:
        if request and request.host_url:
            return request.host_url.rstrip("/")
    except Exception:
        pass
    origins = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173").split(",")
    return origins[0].strip().rstrip("/")


def get_google_redirect_uri() -> str:
    """Determine callback URL for Google OAuth."""
    configured = os.getenv("GOOGLE_REDIRECT_URI")
    if configured:
        return configured.strip()
    return f"{request.host_url.rstrip('/')}/api/auth/google/callback"


def _token_serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="gapfinder-auth-v1")


def create_auth_token(user_id: int) -> str:
    """Create a signed stateless token mirroring the active Flask session."""
    return _token_serializer().dumps({"uid": int(user_id)})


def verify_auth_token(token: str, max_age: int = 86400 * 7) -> int | None:
    """Validate a Bearer auth token and return the embedded user ID if valid."""
    if not token:
        return None
    try:
        payload = _token_serializer().loads(token, max_age=max_age)
        uid = payload.get("uid") if isinstance(payload, dict) else None
        return int(uid) if uid is not None else None
    except (BadSignature, SignatureExpired, TypeError, ValueError):
        return None


def _establish_user_auth(user: User) -> str:
    """Set a permanent Flask session cookie and return a signed Bearer token."""
    session.clear()
    session.permanent = True
    session["user_id"] = user.id
    return create_auth_token(user.id)


def get_active_user() -> User:
    """Resolve the signed-in user from Flask session cookie or Bearer token."""
    user_id = session.get("user_id")
    if not user_id:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.lower().startswith("bearer "):
            user_id = verify_auth_token(auth_header[7:].strip())
    if not user_id:
        abort(401, description="Authentication required")
    user = db.session.get(User, int(user_id))
    if not user:
        session.clear()
        abort(401, description="Authentication required")
    if session.get("user_id") != user.id:
        session.permanent = True
        session["user_id"] = user.id
    return user


@auth_bp.route("/demo", methods=["GET", "POST"])
@limiter.limit("6 per minute")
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
    token = _establish_user_auth(user)
    return jsonify({"user": user.to_dict(), "token": token})


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True) or {}
    email = sanitize_input((data.get("email") or "").strip().lower(), max_length=180)
    password = data.get("password") or ""
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401
    token = _establish_user_auth(user)
    return jsonify({"user": user.to_dict(), "token": token})


@auth_bp.route("/register", methods=["POST"])
@limiter.limit("3 per minute")
def register():
    data = request.get_json(silent=True) or {}
    name = sanitize_input((data.get("name") or "").strip(), max_length=120)
    email = sanitize_input((data.get("email") or "").strip().lower(), max_length=180)
    password = data.get("password") or ""
    program = sanitize_input((data.get("program") or "").strip(), max_length=120)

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
    token = _establish_user_auth(user)
    return jsonify({"user": user.to_dict(), "token": token}), 201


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
    return jsonify({"user": user.to_dict(), "token": create_auth_token(user.id)})


@auth_bp.route("/google/config", methods=["GET"])
def google_config():
    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    return jsonify({
        "client_id": client_id,
        "configured": bool(client_id and client_id != "your_google_client_id_here"),
    })


@auth_bp.route("/google", methods=["GET"])
@limiter.limit("20 per minute")
def google_login():
    """Initiate standard Google OAuth 2.0 authorization redirect."""
    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    if not client_id or client_id == "your_google_client_id_here":
        return jsonify({
            "error": "Google OAuth is not configured yet. Please add GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET to your environment variables.",
            "configured": False,
        }), 400

    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state
    redirect_uri = get_google_redirect_uri()

    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "access_type": "offline",
        "prompt": "select_account",
    }
    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urllib.parse.urlencode(params)}"
    return redirect(auth_url)


@auth_bp.route("/google/callback", methods=["GET"])
@limiter.limit("20 per minute")
def google_callback():
    """Handle Google OAuth 2.0 authorization code callback."""
    error = request.args.get("error")
    frontend_url = get_frontend_redirect_url()
    if error:
        return redirect(f"{frontend_url}/?auth_error={urllib.parse.quote(error)}")

    code = request.args.get("code")
    state = request.args.get("state")
    saved_state = session.pop("oauth_state", None)

    if not state or state != saved_state:
        return redirect(f"{frontend_url}/?auth_error=State+mismatch+CSRF+detected")

    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    redirect_uri = get_google_redirect_uri()

    status, token_data = http_post_form(
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
        },
        timeout=10,
    )

    if status != 200:
        return redirect(f"{frontend_url}/?auth_error=Failed+to+exchange+Google+authorization+code")

    access_token = token_data.get("access_token")

    status_user, profile_data = http_get_json(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )

    if status_user != 200:
        return redirect(f"{frontend_url}/?auth_error=Failed+to+fetch+user+profile+from+Google")

    email = (profile_data.get("email") or "").strip().lower()
    name = (profile_data.get("name") or "Google Learner").strip()
    picture = profile_data.get("picture")

    if not email:
        return redirect(f"{frontend_url}/?auth_error=No+email+provided+by+Google")

    user = User.query.filter_by(email=email).first()
    if not user:
        user = User(
            name=name,
            email=email,
            program="General Studies",
            auth_provider="google",
            avatar_url=picture,
            hours_studied=0.0,
            weekly_hours_delta=0.0,
            study_streak=0,
        )
        user.set_password(secrets.token_urlsafe(32))
        db.session.add(user)
    else:
        user.auth_provider = "google"
        if picture:
            user.avatar_url = picture

    db.session.commit()
    _establish_user_auth(user)

    return redirect(f"{frontend_url}/?auth_success=google")


@auth_bp.route("/google/token", methods=["POST"])
@limiter.limit("20 per minute")
def google_token_verify():
    """Verify Google Identity Services credential token directly from frontend."""
    data = request.get_json(silent=True) or {}
    credential = data.get("credential")
    if not credential:
        return jsonify({"error": "No Google credential token provided"}), 400

    status, payload = http_get_json(
        f"https://oauth2.googleapis.com/tokeninfo?id_token={credential}",
        timeout=10,
    )

    if status != 200:
        return jsonify({"error": "Invalid or expired Google token"}), 401

    email = (payload.get("email") or "").strip().lower()
    name = (payload.get("name") or "Google Learner").strip()
    picture = payload.get("picture")

    if not email:
        return jsonify({"error": "No email associated with Google account"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        user = User(
            name=name,
            email=email,
            program="General Studies",
            auth_provider="google",
            avatar_url=picture,
            hours_studied=0.0,
            weekly_hours_delta=0.0,
            study_streak=0,
        )
        user.set_password(secrets.token_urlsafe(32))
        db.session.add(user)
    else:
        user.auth_provider = "google"
        if picture:
            user.avatar_url = picture

    db.session.commit()
    token = _establish_user_auth(user)

    return jsonify({"user": user.to_dict(), "token": token})
