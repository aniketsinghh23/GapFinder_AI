from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from . import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    program = db.Column(db.String(180), default="")
    active_course = db.Column(db.String(180), default="")
    hours_studied = db.Column(db.Float, default=0.0)
    weekly_hours_delta = db.Column(db.Float, default=0.0)
    study_streak = db.Column(db.Integer, default=0)
    auth_provider = db.Column(db.String(32), default="local")
    avatar_url = db.Column(db.String(512), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "program": self.program,
            "active_course": self.active_course,
            "hours_studied": self.hours_studied,
            "weekly_hours_delta": self.weekly_hours_delta,
            "study_streak": self.study_streak,
            "auth_provider": self.auth_provider or "local",
            "avatar_url": self.avatar_url,
        }
