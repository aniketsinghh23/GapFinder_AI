import json
from typing import List, Tuple
from models import db
from models.topic import Topic
from models.quiz_attempt import RevisionTask


def classify_accuracy(accuracy: float) -> str:
    """Classify knowledge level per README thresholds (<50% Weak, 50-74% Medium, >=75% Strong)."""
    if accuracy < 50.0:
        return "Weak"
    if accuracy < 75.0:
        return "Medium"
    return "Strong"


def update_topic_diagnosis(
    user_id: int,
    subject: str,
    topic_name: str,
    accuracy: float,
    strengths: List[str],
    gaps: List[str],
) -> Topic:
    """Update or create a Topic diagnosis record and sync prioritized RevisionTasks."""
    status = classify_accuracy(accuracy)
    topic = Topic.query.filter_by(user_id=user_id, subject=subject, name=topic_name).first()
    if not topic:
        topic = Topic(
            user_id=user_id,
            subject=subject,
            name=topic_name,
            unit_label=f"{subject} — Diagnostic Unit",
        )
        db.session.add(topic)

    topic.accuracy = round(accuracy, 1)
    topic.status = status
    topic.gaps_count = len(gaps)
    if strengths:
        topic.strengths_json = json.dumps(strengths[:3])
    if gaps:
        topic.gaps_json = json.dumps(gaps[:3])
    elif status == "Strong":
        topic.gaps_json = json.dumps(["No critical gaps detected — maintain with occasional review"])
        topic.gaps_count = 0

    if status == "Weak":
        topic.suggested_action = f"15-min interactive review & focused retest on {topic_name}."
    elif status == "Medium":
        topic.suggested_action = f"Practice targeted applied questions on {topic_name}."
    else:
        topic.suggested_action = "Mastery achieved — schedule light spaced repetition."

    db.session.flush()
    recalculate_revision_plan(user_id)
    return topic


def recalculate_revision_plan(user_id: int) -> List[RevisionTask]:
    """Rebuild prioritized revision tasks ordered by Weak -> Medium -> Strong and exam priority."""
    topics = Topic.query.filter_by(user_id=user_id).all()
    status_weight = {"Weak": 0, "Medium": 1, "Strong": 2}
    ordered = sorted(
        topics,
        key=lambda t: (status_weight.get(t.status, 1), t.accuracy, t.exam_priority),
    )

    existing_completed = {
        t.topic_id: t.completed
        for t in RevisionTask.query.filter_by(user_id=user_id).all()
        if t.topic_id is not None
    }
    RevisionTask.query.filter_by(user_id=user_id).delete()

    created: List[RevisionTask] = []
    for idx, topic in enumerate(ordered, start=1):
        duration = 25 if topic.status == "Weak" else (20 if topic.status == "Medium" else 10)
        task = RevisionTask(
            user_id=user_id,
            topic_id=topic.id,
            priority=idx,
            title=f"{topic.name} ({topic.subject})",
            description=topic.suggested_action,
            duration_minutes=duration,
            status=topic.status,
            completed=existing_completed.get(topic.id, False) if topic.status != "Weak" else False,
        )
        db.session.add(task)
        created.append(task)

    db.session.commit()
    return created
