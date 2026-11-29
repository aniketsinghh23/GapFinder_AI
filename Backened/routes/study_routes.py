from flask import Blueprint, request, jsonify, Response, stream_with_context
from models import db
from models.quiz_attempt import RevisionTask, QuizAttempt
from models.topic import Topic
from routes.auth_routes import get_active_user
from services.diagnosis_service import recalculate_revision_plan
from services.rag_service import retrieve_relevant_chunks, stream_explain_topic
from security import limiter, sanitize_input

study_bp = Blueprint("study", __name__, url_prefix="/api/study")


@study_bp.route("/plan", methods=["GET"])
def get_revision_plan():
    user = get_active_user()
    tasks = RevisionTask.query.filter_by(user_id=user.id).order_by(RevisionTask.priority).all()
    total_minutes = sum(t.duration_minutes for t in tasks if not t.completed)
    return jsonify({"tasks": [t.to_dict() for t in tasks], "remaining_minutes": total_minutes})


@study_bp.route("/plan/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id: int):
    user = get_active_user()
    task = RevisionTask.query.filter_by(id=task_id, user_id=user.id).first()
    if not task:
        return jsonify({"error": "Task not found"}), 404
    task.completed = not task.completed
    db.session.commit()
    return jsonify({"task": task.to_dict()})


@study_bp.route("/plan/recalculate", methods=["POST"])
def rebuild_plan():
    user = get_active_user()
    tasks = recalculate_revision_plan(user.id)
    return jsonify({"tasks": [t.to_dict() for t in tasks]})


@study_bp.route("/progress", methods=["GET"])
def get_progress():
    user = get_active_user()
    attempts = (
        QuizAttempt.query.filter_by(user_id=user.id)
        .order_by(QuizAttempt.created_at.asc())
        .all()
    )
    topics = Topic.query.filter_by(user_id=user.id).all()
    distribution = [
        {"name": "Weak", "value": sum(1 for t in topics if t.status == "Weak")},
        {"name": "Medium", "value": sum(1 for t in topics if t.status == "Medium")},
        {"name": "Strong", "value": sum(1 for t in topics if t.status == "Strong")},
    ]
    return jsonify(
        {
            "attempts": [a.to_dict() for a in attempts],
            "distribution": distribution,
            "topics": [t.to_dict() for t in topics],
        }
    )


@study_bp.route("/explain", methods=["POST"])
@limiter.limit("25 per minute")
def explain_topic():
    """Stream RAG-grounded topic explanation (compatible with Vercel AI SDK text streaming)."""
    user = get_active_user()
    data = request.get_json(silent=True) or {}

    # Support both direct { query, subject } and Vercel AI SDK { messages: [...] }
    query = data.get("query")
    if not query and isinstance(data.get("messages"), list) and data["messages"]:
        last_msg = data["messages"][-1]
        query = last_msg.get("content") or ""
        if not query and isinstance(last_msg.get("parts"), list):
            query = " ".join(p.get("text", "") for p in last_msg["parts"] if p.get("type") == "text")

    query = (query or "Transactions & ACID").strip()
    subject = data.get("subject")
    chunks = retrieve_relevant_chunks(user_id=user.id, query=query, top_k=3, subject=subject)

    def generate():
        for token in stream_explain_topic(query, chunks):
            yield token

    return Response(stream_with_context(generate()), mimetype="text/plain; charset=utf-8")
