import json
from datetime import datetime, timezone
from . import db


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject = db.Column(db.String(120), nullable=False)
    topic_name = db.Column(db.String(180), nullable=False)
    score_percent = db.Column(db.Float, nullable=False)
    correct_count = db.Column(db.Integer, nullable=False)
    total_count = db.Column(db.Integer, nullable=False)
    details_json = db.Column(db.Text, default="[]")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject": self.subject,
            "topic_name": self.topic_name,
            "score_percent": round(self.score_percent, 1),
            "correct_count": self.correct_count,
            "total_count": self.total_count,
            "details": json.loads(self.details_json or "[]"),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class RevisionTask(db.Model):
    __tablename__ = "revision_tasks"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=True)
    priority = db.Column(db.Integer, default=1)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(300), nullable=False)
    duration_minutes = db.Column(db.Integer, default=25)
    status = db.Column(db.String(30), default="Weak")
    completed = db.Column(db.Boolean, default=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "topic_id": self.topic_id,
            "priority": self.priority,
            "title": self.title,
            "description": self.description,
            "duration_minutes": self.duration_minutes,
            "status": self.status,
            "completed": self.completed,
        }


class StudyLog(db.Model):
    __tablename__ = "study_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    day_label = db.Column(db.String(16), nullable=False)
    day_order = db.Column(db.Integer, nullable=False)  # 0 for Mon ... 6 for Sun
    hours = db.Column(db.Float, default=0.0)
    logged_date = db.Column(db.Date, default=lambda: datetime.now(timezone.utc).date())

    def to_dict(self) -> dict:
        return {
            "day": self.day_label,
            "hours": round(self.hours, 1),
            "date": self.logged_date.isoformat() if self.logged_date else None,
        }
