import json
from . import db


class Topic(db.Model):
    __tablename__ = "topics"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id"), nullable=True)
    subject = db.Column(db.String(120), nullable=False)
    unit_label = db.Column(db.String(180), default="Unit 1")
    name = db.Column(db.String(180), nullable=False)
    subtopics_json = db.Column(db.Text, default="[]")
    accuracy = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(30), default="Medium")  # Weak, Medium, Strong
    modules_completed = db.Column(db.Integer, default=0)
    gaps_count = db.Column(db.Integer, default=0)
    strengths_json = db.Column(db.Text, default="[]")
    gaps_json = db.Column(db.Text, default="[]")
    suggested_action = db.Column(db.String(260), default="Complete a diagnostic review")
    exam_priority = db.Column(db.Integer, default=2)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "document_id": self.document_id,
            "subject": self.subject,
            "unit_label": self.unit_label,
            "name": self.name,
            "subtopics": json.loads(self.subtopics_json or "[]"),
            "accuracy": round(self.accuracy, 1),
            "status": self.status,
            "modules_completed": self.modules_completed,
            "gaps_count": self.gaps_count,
            "strengths": json.loads(self.strengths_json or "[]"),
            "gaps": json.loads(self.gaps_json or "[]"),
            "suggested_action": self.suggested_action,
            "exam_priority": self.exam_priority,
        }
