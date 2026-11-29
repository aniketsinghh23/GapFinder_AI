from datetime import datetime, timezone, timedelta
from flask import Blueprint, jsonify
from models.topic import Topic
from models.document import Document
from models.quiz_attempt import StudyLog, QuizAttempt
from routes.auth_routes import get_active_user

diagnosis_bp = Blueprint("diagnosis", __name__, url_prefix="/api/diagnosis")

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


@diagnosis_bp.route("/dashboard", methods=["GET"])
def get_dashboard():
    user = get_active_user()
    topics = Topic.query.filter_by(user_id=user.id).all()

    # 1. Group topics by subject for Knowledge Level card
    subjects_map = {}
    for t in topics:
        entry = subjects_map.setdefault(
            t.subject,
            {
                "subject": t.subject,
                "accuracies": [],
                "modules_completed": 0,
                "gaps_detected": 0,
            },
        )
        entry["accuracies"].append(t.accuracy)
        entry["modules_completed"] += t.modules_completed
        entry["gaps_detected"] += t.gaps_count

    knowledge_levels = []
    for subj, data in subjects_map.items():
        avg_acc = round(sum(data["accuracies"]) / max(len(data["accuracies"]), 1))
        level_label = "Strong" if avg_acc >= 75 else ("Medium" if avg_acc >= 50 else "Weak")
        knowledge_levels.append(
            {
                "subject": subj,
                "mastery": avg_acc,
                "level": level_label,
                "modules_completed": data["modules_completed"],
                "gaps_detected": data["gaps_detected"],
            }
        )

    # 2. Performance topics (sorted by lowest accuracy first)
    ordered_topics = sorted(topics, key=lambda t: t.accuracy)

    # 3. Dynamic Activity Tracking for Current Calendar Week (Mon-Sun)
    today = datetime.now(timezone.utc).date()
    start_of_current_week = today - timedelta(days=today.weekday())  # Monday of current week
    start_of_previous_week = start_of_current_week - timedelta(days=7)

    # Query logs in the last 14 days
    recent_logs = (
        StudyLog.query.filter(
            StudyLog.user_id == user.id,
            StudyLog.logged_date >= start_of_previous_week,
        )
        .all()
    )

    current_week_dict = {i: 0.0 for i in range(7)}
    prev_week_hours = 0.0

    for l in recent_logs:
        if l.logged_date and l.logged_date >= start_of_current_week:
            weekday = l.logged_date.weekday()
            current_week_dict[weekday] = round(current_week_dict[weekday] + l.hours, 1)
        elif l.logged_date and l.logged_date >= start_of_previous_week:
            prev_week_hours += l.hours

    current_week_hours = sum(current_week_dict.values())
    daily_distribution = [
        {"day": DAY_NAMES[i], "hours": current_week_dict[i]}
        for i in range(7)
    ]

    has_activity = current_week_hours > 0 or len(recent_logs) > 0
    avg_daily_hours = round(current_week_hours / 7.0, 1) if has_activity else 0.0

    # Calculate peak day in the current week
    peak_item = max(daily_distribution, key=lambda d: d["hours"])
    peak_day = peak_item["day"] if peak_item["hours"] > 0 else "—"
    peak_hours = peak_item["hours"] if peak_item["hours"] > 0 else 0.0

    # Weekly delta
    if prev_week_hours > 0:
        weekly_delta = round(((current_week_hours - prev_week_hours) / prev_week_hours) * 100.0)
    elif current_week_hours > 0:
        weekly_delta = 100
    else:
        weekly_delta = 0

    # 4. Determine Dynamic Last Scan Timestamp
    latest_quiz = (
        QuizAttempt.query.filter_by(user_id=user.id)
        .order_by(QuizAttempt.created_at.desc())
        .first()
    )
    latest_doc = (
        Document.query.filter_by(user_id=user.id)
        .order_by(Document.uploaded_at.desc())
        .first()
    )

    last_scan_dt = None
    if latest_quiz and latest_doc:
        last_scan_dt = max(latest_quiz.created_at, latest_doc.uploaded_at)
    elif latest_quiz:
        last_scan_dt = latest_quiz.created_at
    elif latest_doc:
        last_scan_dt = latest_doc.uploaded_at

    last_scan_formatted = None
    if last_scan_dt:
        # Determine relative or friendly string
        now = datetime.now(timezone.utc)
        diff = now - last_scan_dt.replace(tzinfo=timezone.utc if last_scan_dt.tzinfo is None else last_scan_dt.tzinfo)
        if diff.days == 0:
            last_scan_formatted = f"Today, {last_scan_dt.strftime('%I:%M %p')}"
        elif diff.days == 1:
            last_scan_formatted = f"Yesterday, {last_scan_dt.strftime('%I:%M %p')}"
        else:
            last_scan_formatted = last_scan_dt.strftime("%b %d, %I:%M %p")

    return jsonify(
        {
            "user": user.to_dict(),
            "knowledge_levels": knowledge_levels,
            "performance_topics": [t.to_dict() for t in ordered_topics],
            "study_activity": {
                "weekly_delta_percent": weekly_delta,
                "avg_daily_hours": avg_daily_hours,
                "peak_day": peak_day,
                "peak_hours": peak_hours,
                "daily": daily_distribution,
                "has_activity": has_activity,
            },
            "last_scan": last_scan_formatted,
            "has_materials": Document.query.filter_by(user_id=user.id).count() > 0,
            "has_scans": latest_quiz is not None,
        }
    )


@diagnosis_bp.route("/report", methods=["GET"])
def get_full_report():
    user = get_active_user()
    topics = Topic.query.filter_by(user_id=user.id).order_by(Topic.accuracy).all()
    attempts = (
        QuizAttempt.query.filter_by(user_id=user.id)
        .order_by(QuizAttempt.created_at.desc())
        .limit(10)
        .all()
    )
    weak_count = sum(1 for t in topics if t.status == "Weak")
    medium_count = sum(1 for t in topics if t.status == "Medium")
    strong_count = sum(1 for t in topics if t.status == "Strong")
    overall_accuracy = (
        round(sum(t.accuracy for t in topics) / len(topics), 1)
        if topics
        else 0.0
    )

    return jsonify(
        {
            "summary": {
                "overall_accuracy": overall_accuracy,
                "weak_count": weak_count,
                "medium_count": medium_count,
                "strong_count": strong_count,
                "total_topics": len(topics),
            },
            "topics": [t.to_dict() for t in topics],
            "recent_attempts": [a.to_dict() for a in attempts],
        }
    )
