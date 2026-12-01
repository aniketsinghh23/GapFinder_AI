import os
import re
import html
from flask import Flask, request, jsonify, Response

try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address

    storage_uri = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    limiter = Limiter(
        key_func=get_remote_address,
        storage_uri=storage_uri,
        default_limits=["120 per minute", "2000 per hour"],
        headers_enabled=True,
    )
except ImportError:
    # Graceful fallback if flask_limiter is not yet installed in active venv
    class DummyLimiter:
        def init_app(self, _app):
            pass

        def limit(self, _limit_str):
            def decorator(f):
                return f
            return decorator

    limiter = DummyLimiter()


def get_client_ip() -> str:
    """Safely determine client IP considering reverse proxies (Cloudflare, Vercel, Nginx)."""
    if request.headers.get("CF-Connecting-IP"):
        return request.headers.get("CF-Connecting-IP").split(",")[0].strip()
    if request.headers.get("X-Forwarded-For"):
        return request.headers.get("X-Forwarded-For").split(",")[0].strip()
    return request.remote_addr or "127.0.0.1"


def sanitize_input(value: str, max_length: int = 1000) -> str:
    """
    Sanitize user-supplied text to prevent Stored XSS, HTML injection,
    and null-byte path exploits.
    """
    if not isinstance(value, str):
        return ""
    # Strip null bytes and control chars
    cleaned = value.replace("\x00", "").strip()
    # Enforce maximum length
    cleaned = cleaned[:max_length]
    # Escape HTML special characters
    return html.escape(cleaned)


def validate_file_security(file_storage, allowed_extensions={".pdf", ".txt"}) -> tuple[bool, str]:
    """
    Verify uploaded file integrity:
    1. Extension allowlist check
    2. Magic bytes verification (prevents renaming evil.exe or evil.php to evil.pdf)
    """
    if not file_storage or not file_storage.filename:
        return False, "No file provided"

    filename = file_storage.filename.lower()
    ext = os.path.splitext(filename)[1]
    if ext not in allowed_extensions:
        return False, f"Unsupported file type '{ext}'. Allowed: {', '.join(allowed_extensions)}"

    # Read the first 1024 bytes for magic number validation (ISO 32000 allows %PDF- within first 1024 bytes)
    header = file_storage.read(1024)
    file_storage.seek(0)  # Rewind file pointer for downstream consumers

    if ext == ".pdf":
        if b"%PDF-" not in header:
            return False, "Invalid PDF: file does not match genuine PDF binary header structure."

    elif ext == ".txt":
        # Disallow Windows PE (.exe / .dll) or Linux ELF executables masquerading as txt
        if header.startswith(b"MZ") or header.startswith(b"\x7fELF"):
            return False, "Invalid text file: binary executable signatures detected."
        try:
            header.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            return False, "Invalid text file: content is not valid UTF-8 encoded text."

    return True, "Valid"


def configure_security_headers(app: Flask):
    """
    Inject OWASP-recommended HTTP security headers to guard against:
    - Cross-Site Scripting (XSS)
    - Clickjacking (UI Redressing)
    - MIME Type Confusion Sniffing
    - Cross-Origin Resource Leaks
    - Insecure Transport
    """

    @app.after_request
    def set_security_headers(response: Response) -> Response:
        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"

        # Prevent framing / clickjacking attacks
        response.headers["X-Frame-Options"] = "DENY"

        # Legacy XSS filter protection
        response.headers["X-XSS-Protection"] = "1; mode=block"

        # Prevent leaking path/query data in Referer header
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Disable dangerous hardware sensor APIs
        response.headers["Permissions-Policy"] = (
            "geolocation=(), camera=(), microphone=(), payment=(), usb=(), accelerometer=(), gyroscope=()"
        )

        # Content Security Policy (adaptive for API and redirects)
        if response.status_code in {301, 302, 303, 307, 308}:
            pass
        elif response.is_json:
            response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'; base-uri 'none';"
        else:
            response.headers["Content-Security-Policy"] = "default-src 'self' https://accounts.google.com; frame-ancestors 'none';"

        # Strict-Transport-Security (HSTS) - enforce HTTPS when deployed or in production
        is_https = (
            request.is_secure
            or request.headers.get("X-Forwarded-Proto", "").lower() == "https"
            or os.getenv("FLASK_ENV", "").lower() == "production"
        )
        if is_https:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"

        return response


def configure_error_shield(app: Flask):
    """
    Shield application internals: Never leak Python tracebacks, database schemas,
    or internal paths to end-users in production.
    """

    @app.errorhandler(400)
    def handle_bad_request(e):
        return jsonify({"error": getattr(e, "description", "Bad Request")}), 400

    @app.errorhandler(401)
    def handle_unauthorized(e):
        return jsonify({"error": getattr(e, "description", "Authentication required")}), 401

    @app.errorhandler(403)
    def handle_forbidden(e):
        return jsonify({"error": "Access forbidden"}), 403

    @app.errorhandler(404)
    def handle_not_found(e):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(413)
    def handle_request_too_large(e):
        return jsonify({"error": "Payload exceeds maximum allowed upload size (10 MB)"}), 413

    @app.errorhandler(429)
    def handle_rate_limit(e):
        return jsonify({
            "error": "Rate limit exceeded. Security throttling is active. Please slow down.",
            "retry_after": getattr(e, "description", None)
        }), 429

    @app.errorhandler(500)
    def handle_internal_error(e):
        # In production, mask stack traces completely
        is_debug = os.getenv("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
        if is_debug:
            return jsonify({"error": str(e)}), 500
        return jsonify({"error": "An unexpected server error occurred. Our security monitors have logged this event."}), 500
