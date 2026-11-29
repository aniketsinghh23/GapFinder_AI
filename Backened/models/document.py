from datetime import datetime, timezone
from . import db


class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(220), nullable=False)
    filename = db.Column(db.String(260), nullable=False)
    category = db.Column(db.String(80), default="Study Notes")
    subject = db.Column(db.String(120), default="DBMS")
    file_type = db.Column(db.String(20), default="PDF")
    page_count = db.Column(db.Integer, default=1)
    chunk_count = db.Column(db.Integer, default=0)
    uploaded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    chunks = db.relationship("DocumentChunk", backref="document", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "filename": self.filename,
            "category": self.category,
            "subject": self.subject,
            "file_type": self.file_type,
            "page_count": self.page_count,
            "chunk_count": self.chunk_count,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }


class DocumentChunk(db.Model):
    __tablename__ = "document_chunks"

    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    page_number = db.Column(db.Integer, default=1)
    section_title = db.Column(db.String(200), default="General")
    content = db.Column(db.Text, nullable=False)
    embedding_json = db.Column(db.Text, nullable=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "document_id": self.document_id,
            "page_number": self.page_number,
            "section_title": self.section_title,
            "content": self.content,
        }
