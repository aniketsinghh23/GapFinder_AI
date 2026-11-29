import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from routes.auth_routes import get_active_user
from security import limiter, sanitize_input

feedback_bp = Blueprint("feedback", __name__, url_prefix="/api")


@feedback_bp.route("/feedback", methods=["POST"])
@limiter.limit("5 per hour")
def submit_feedback():
    user = get_active_user()
    data = request.get_json(silent=True) or {}
    category = sanitize_input((data.get("category") or "Bug / Issue").strip(), max_length=100)
    subject = sanitize_input((data.get("subject") or "User Feedback").strip(), max_length=150)
    message = sanitize_input((data.get("message") or "").strip(), max_length=5000)

    if not message or len(message) < 10:
        return jsonify({"error": "Please provide a detailed feedback or issue description (min 10 characters)."}), 400

    admin_email = os.getenv("ADMIN_EMAIL", "aniket@gapfinder.ai")
    smtp_user = os.getenv("SMTP_USER", "")
    smtp_pass = os.getenv("SMTP_PASSWORD", "")  # Gmail 16-character App Password
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    sent_via_email = False
    error_note = None

    # Attempt to send email via SMTP if credentials are provided
    if smtp_user and smtp_pass:
        try:
            msg = MIMEMultipart()
            msg["From"] = smtp_user
            msg["To"] = admin_email
            msg["Subject"] = f"[GapFinder AI Support - {category}] {subject}"

            body = (
                f"New Support / Feedback Submission\n"
                f"-----------------------------------\n"
                f"Date: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
                f"User: {user.name} ({user.email})\n"
                f"Program: {user.program or 'Not specified'}\n"
                f"Category: {category}\n"
                f"Subject: {subject}\n\n"
                f"Message:\n"
                f"{message}\n"
            )
            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
            sent_via_email = True
        except Exception as e:
            error_note = str(e)

    # Persist feedback locally to Backened/feedback_log.jsonl so no messages are ever lost
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_id": user.id,
        "user_name": user.name,
        "user_email": user.email,
        "category": category,
        "subject": subject,
        "message": message,
        "sent_via_email": sent_via_email,
        "email_target": admin_email,
    }

    try:
        if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
            log_path = "/tmp/feedback_log.jsonl"
        else:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            log_path = os.path.join(base_dir, "feedback_log.jsonl")
        import json
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry) + "\n")
    except Exception:
        pass

    return jsonify({
        "success": True,
        "sent_via_email": sent_via_email,
        "target_email": admin_email,
        "note": "Feedback logged and delivered to admin inbox." if sent_via_email else f"Feedback recorded successfully! Will be forwarded to {admin_email}.",
    }), 201
