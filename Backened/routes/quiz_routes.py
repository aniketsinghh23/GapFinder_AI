import json
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, session

from models import db
from models.quiz_attempt import QuizAttempt, StudyLog
from models.topic import Topic
from routes.auth_routes import get_active_user
from services.quiz_service import generate_diagnostic_quiz, analyze_diagnostic_results_with_groq
from services.diagnosis_service import update_topic_diagnosis
from security import limiter, sanitize_input

quiz_bp = Blueprint("quiz", __name__, url_prefix="/api/quiz")


@quiz_bp.route("/generate", methods=["POST"])
@limiter.limit("20 per minute")
def generate_quiz():
    user = get_active_user()
    data = request.get_json(silent=True) or {}
    topic_name = sanitize_input((data.get("topic") or "").strip(), max_length=150)
    subject = sanitize_input((data.get("subject") or "").strip(), max_length=100)
    mode = sanitize_input((data.get("mode") or "comprehensive").strip(), max_length=50)
    try:
        num_questions = int(data.get("num_questions", 15))
    except (TypeError, ValueError):
        num_questions = 15
    if not 5 <= num_questions <= 25:
        num_questions = 15

    questions = generate_diagnostic_quiz(
        user_id=user.id,
        topic_name=topic_name,
        subject=subject,
        num_questions=num_questions,
        mode=mode,
    )

    answer_key = {}
    public_questions = []
    for index, q in enumerate(questions, start=1):
        qid = str(q["id"])
        answer_key[qid] = {
            "correct_index": int(q.get("correct_index", 0)),
            "explanation": q.get("explanation", ""),
            "question": q["question"],
            "options": q["options"],
            "topic": q.get("topic", topic_name or "General"),
            "subject": q.get("subject", subject or "General"),
            "source_document": q.get("source_document", "Study Material"),
            "source_section": q.get("source_section", "General"),
            "source_page": q.get("source_page", 1),
        }
        public_q = dict(q)
        public_q.pop("correct_index", None)
        public_q.pop("explanation", None)
        public_questions.append(public_q)

    session["active_quiz"] = {
        "topic": topic_name or "Diagnostic Review",
        "subject": subject or "General",
        "answers": answer_key,
    }
    return jsonify({
        "topic": topic_name or "Comprehensive Diagnostic Exam",
        "subject": subject or "All Course Topics",
        "questions": public_questions,
    })


@quiz_bp.route("/submit", methods=["POST"])
def submit_quiz():
    user = get_active_user()
    data = request.get_json(silent=True) or {}
    questions = data.get("questions") or []
    answers = data.get("answers") or {}

    active_quiz = session.get("active_quiz")
    if not active_quiz:
        return jsonify({"error": "Generate a quiz before submitting answers"}), 400
    if not isinstance(questions, list) or not questions:
        return jsonify({"error": "No questions submitted"}), 400
    if not isinstance(answers, dict):
        return jsonify({"error": "Answers must be an object"}), 400

    answer_key = active_quiz["answers"]
    submitted_ids = {str(q.get("id")) for q in questions if isinstance(q, dict)}
    if submitted_ids != set(answer_key):
        return jsonify({"error": "Submitted questions do not match the generated quiz"}), 400

    correct_count = 0
    details = []

    # Track performance per individual topic tested
    topic_breakdown = {}

    for q in questions:
        qid = str(q.get("id"))
        if qid not in answer_key:
            continue
        selected = answers.get(qid)
        if isinstance(selected, bool):
            selected = None
        try:
            selected_index = int(selected) if selected is not None else None
        except (TypeError, ValueError):
            selected_index = None
        server_q = answer_key[qid]
        correct_idx = server_q["correct_index"]
        is_correct = selected_index is not None and selected_index == correct_idx
        if is_correct:
            correct_count += 1

        t_name = server_q.get("topic") or "General"
        t_subj = server_q.get("subject") or "General"
        entry = topic_breakdown.setdefault(t_name, {"subject": t_subj, "correct": 0, "total": 0, "gaps": [], "strengths": []})
        entry["total"] += 1
        if is_correct:
            entry["correct"] += 1
            entry["strengths"].append(f"Mastered: {server_q['question'][:75]}")
        else:
            entry["gaps"].append(f"Needs review: {server_q['question'][:75]}")

        details.append(
            {
                "id": q.get("id"),
                "topic": t_name,
                "subject": t_subj,
                "question": server_q["question"],
                "options": server_q["options"],
                "selected_index": selected_index,
                "correct_index": correct_idx,
                "is_correct": is_correct,
                "explanation": server_q["explanation"],
                "source_document": server_q["source_document"],
                "source_section": server_q["source_section"],
                "source_page": server_q["source_page"],
            }
        )

    total = len(questions)
    score_percent = round((correct_count / total) * 100.0, 1)

    # Use Groq to analyze student misconceptions across the test
    groq_analysis = analyze_diagnostic_results_with_groq(user.id, details)

    # Save overall QuizAttempt
    main_topic = active_quiz.get("topic") or (list(topic_breakdown.keys())[0] if topic_breakdown else "Diagnostic Assessment")
    main_subject = active_quiz.get("subject") or "General"

    attempt = QuizAttempt(
        user_id=user.id,
        subject=main_subject,
        topic_name=main_topic,
        score_percent=score_percent,
        correct_count=correct_count,
        total_count=total,
        details_json=json.dumps(details),
    )
    db.session.add(attempt)

    # Update diagnosis for each topic covered in the exam
    diagnosed_topics = []
    for t_name, data in topic_breakdown.items():
        t_acc = round((data["correct"] / data["total"]) * 100.0, 1)
        # Combine specific gaps with Groq's high-level critical gaps if relevant
        t_gaps = data["gaps"] + [g for g in groq_analysis.get("critical_gaps", []) if t_name.lower() in g.lower()]
        t_strengths = data["strengths"]
        topic_diag = update_topic_diagnosis(
            user_id=user.id,
            subject=data["subject"],
            topic_name=t_name,
            accuracy=t_acc,
            strengths=t_strengths,
            gaps=t_gaps,
        )
        diagnosed_topics.append(topic_diag.to_dict())

    user.hours_studied = round((user.hours_studied or 0.0) + 0.5, 1)

    # Record today's StudyLog
    today = datetime.now(timezone.utc).date()
    day_label = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][today.weekday()]
    today_log = StudyLog.query.filter_by(user_id=user.id, logged_date=today).first()
    if today_log:
        today_log.hours = round(today_log.hours + 0.5, 1)
    else:
        today_log = StudyLog(
            user_id=user.id,
            day_label=day_label,
            day_order=today.weekday(),
            hours=0.5,
            logged_date=today,
        )
        db.session.add(today_log)

    if not user.study_streak or user.study_streak == 0:
        user.study_streak = 1

    db.session.commit()
    session.pop("active_quiz", None)

    return jsonify(
        {
            "attempt": attempt.to_dict(),
            "score_percent": score_percent,
            "ai_analysis": groq_analysis,
            "weak_topics": groq_analysis.get("weak_topics", []),
            "diagnosed_topics": diagnosed_topics,
            "details": details,
        }
    )
