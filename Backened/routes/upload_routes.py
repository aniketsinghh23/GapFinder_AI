import json
import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename

from models import db
from models.document import Document, DocumentChunk
from models.topic import Topic
from routes.auth_routes import get_active_user
from services.pdf_service import extract_pages, chunk_pages
from services.rag_service import embed_text, generate_json_with_groq
from security import limiter, sanitize_input, validate_file_security

upload_bp = Blueprint("upload", __name__, url_prefix="/api")

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


@upload_bp.route("/materials", methods=["GET"])
def list_materials():
    user = get_active_user()
    docs = Document.query.filter_by(user_id=user.id).order_by(Document.uploaded_at.desc()).all()
    return jsonify({"materials": [d.to_dict() for d in docs]})


@upload_bp.route("/materials", methods=["POST"])
@limiter.limit("15 per minute")
def upload_material():
    user = get_active_user()
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    is_valid, validation_msg = validate_file_security(file, ALLOWED_EXTENSIONS)
    if not is_valid:
        return jsonify({"error": validation_msg}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    safe_name = secure_filename(file.filename)
    if not safe_name or not safe_name.lower().endswith(ext):
        stem = os.path.splitext(safe_name)[0] if safe_name and safe_name != ext.lstrip(".") else f"document_{uuid.uuid4().hex[:6]}"
        safe_name = f"{stem}{ext}"
    upload_dir = current_app.config.get("UPLOAD_FOLDER", "/tmp/uploads")
    try:
        os.makedirs(upload_dir, exist_ok=True)
    except OSError:
        upload_dir = "/tmp/uploads"
        try:
            os.makedirs(upload_dir, exist_ok=True)
        except OSError:
            pass
    saved_name = f"{user.id}_{uuid.uuid4().hex}_{safe_name}"
    saved_path = os.path.join(upload_dir, saved_name)

    # Path traversal verification
    if not os.path.abspath(saved_path).startswith(os.path.abspath(upload_dir)):
        return jsonify({"error": "Illegal file path detected"}), 400

    file.save(saved_path)

    subject = sanitize_input((request.form.get("subject") or "General").strip(), max_length=100)
    category = sanitize_input((request.form.get("category") or "Study Notes").strip(), max_length=100)
    title = sanitize_input((request.form.get("title") or os.path.splitext(safe_name)[0]).strip(), max_length=150)

    try:
        pages = extract_pages(saved_path)
    except Exception:
        try:
            os.remove(saved_path)
        except OSError:
            pass
        return jsonify({"error": "Could not read the uploaded PDF or TXT file"}), 400

    if not pages:
        try:
            os.remove(saved_path)
        except OSError:
            pass
        return jsonify({
            "error": "No readable text found in this PDF (it appears to be scanned/image-only). Please paste the text or upload a text-based PDF."
        }), 400

    chunks = chunk_pages(pages)

    doc = Document(
        user_id=user.id,
        title=title,
        filename=safe_name,
        category=category,
        subject=subject,
        file_type=ext.replace(".", "").upper(),
        page_count=max(len(pages), 1),
        chunk_count=len(chunks),
    )
    db.session.add(doc)
    db.session.flush()

    for ch in chunks:
        vec = embed_text(ch["content"])
        chunk_row = DocumentChunk(
            document_id=doc.id,
            user_id=user.id,
            page_number=ch["page_number"],
            section_title=ch["section_title"],
            content=ch["content"],
            embedding_json=json.dumps(vec),
        )
        db.session.add(chunk_row)

    # Optionally extract a topic if none exists for this document's subject/title
    sample_text = "\n".join(c["content"] for c in chunks[:3])
    topic_name = title
    subtopics = [c["section_title"] for c in chunks[:3]]

    llm_topics = generate_json_with_groq(
        "Extract 1 main academic subject matter topic name and up to 4 core concept subtopics from the study material. "
        "DO NOT extract professor names, department names, course codes, or grading policies. Only extract the academic topic to study. "
        "Return JSON: {\"topic\": str, \"subtopics\": [str]}.",
        f"Subject: {subject}\nTitle: {title}\nContent:\n{sample_text[:1500]}",
    )
    if llm_topics and llm_topics.get("topic"):
        topic_name = llm_topics["topic"]
        if isinstance(llm_topics.get("subtopics"), list):
            subtopics = [str(s) for s in llm_topics["subtopics"][:4]]

    existing_topic = Topic.query.filter_by(user_id=user.id, name=topic_name).first()
    if not existing_topic:
        new_topic = Topic(
            user_id=user.id,
            document_id=doc.id,
            subject=subject,
            unit_label=f"{subject} — Uploaded Material",
            name=topic_name,
            subtopics_json=json.dumps(subtopics),
            accuracy=50.0,
            status="Medium",
            modules_completed=1,
            gaps_count=1,
            strengths_json=json.dumps([f"Material ingested ({len(chunks)} searchable chunks)"]),
            gaps_json=json.dumps(["Diagnostic quiz not yet completed for this material"]),
            suggested_action=f"Run a diagnostic quiz on {topic_name}.",
        )
        db.session.add(new_topic)

    db.session.commit()
    return jsonify({"material": doc.to_dict(), "chunks_indexed": len(chunks)}), 201


@upload_bp.route("/materials/text", methods=["POST"])
@limiter.limit("15 per minute")
def upload_text_material():
    """Ingest pasted syllabus or study notes directly into the RAG pipeline."""
    user = get_active_user()
    data = request.get_json(silent=True) or {}
    content = (data.get("content") or "").strip()
    if len(content) < 40:
        return jsonify({"error": "Please provide at least 40 characters of study notes or syllabus text."}), 400
    if len(content) > 500_000:
        return jsonify({"error": "Pasted study material is too long."}), 413

    subject = sanitize_input((data.get("subject") or "General").strip(), max_length=100)
    category = sanitize_input((data.get("category") or "Study Notes").strip(), max_length=100)
    title = sanitize_input((data.get("title") or f"{subject} Notes").strip(), max_length=150)

    # Split into ~650-char chunks with page 1 metadata
    step = 650
    pages = [{"page": 1, "text": content}]
    chunks = chunk_pages(pages, chunk_size=step, overlap=80)

    doc = Document(
        user_id=user.id,
        title=title,
        filename=f"{secure_filename(title) or 'notes'}.txt",
        category=category,
        subject=subject,
        file_type="TEXT",
        page_count=1,
        chunk_count=len(chunks),
    )
    db.session.add(doc)
    db.session.flush()

    for ch in chunks:
        vec = embed_text(ch["content"])
        db.session.add(
            DocumentChunk(
                document_id=doc.id,
                user_id=user.id,
                page_number=ch["page_number"],
                section_title=ch["section_title"],
                content=ch["content"],
                embedding_json=json.dumps(vec),
            )
        )

    sample_text = "\n".join(c["content"] for c in chunks[:3])
    topic_name = title
    subtopics = [c["section_title"] for c in chunks[:3]]

    llm_topics = generate_json_with_groq(
        "Extract 1 main academic subject matter topic name and up to 4 core concept subtopics from the study material. "
        "DO NOT extract professor names, department names, course codes, or grading policies. Only extract the academic topic to study. "
        "Return JSON: {\"topic\": str, \"subtopics\": [str]}.",
        f"Subject: {subject}\nTitle: {title}\nContent:\n{sample_text[:1500]}",
    )
    if llm_topics and llm_topics.get("topic"):
        topic_name = llm_topics["topic"]
        if isinstance(llm_topics.get("subtopics"), list):
            subtopics = [str(s) for s in llm_topics["subtopics"][:4]]

    existing_topic = Topic.query.filter_by(user_id=user.id, name=topic_name).first()
    if not existing_topic:
        new_topic = Topic(
            user_id=user.id,
            document_id=doc.id,
            subject=subject,
            unit_label=f"{subject} — Pasted Material",
            name=topic_name,
            subtopics_json=json.dumps(subtopics),
            accuracy=50.0,
            status="Medium",
            modules_completed=1,
            gaps_count=1,
            strengths_json=json.dumps([f"Material indexed ({len(chunks)} RAG chunks ready)"]),
            gaps_json=json.dumps(["Diagnostic quiz not yet completed for this material"]),
            suggested_action=f"Run a diagnostic quiz on {topic_name}.",
        )
        db.session.add(new_topic)

    db.session.commit()
    return jsonify({"material": doc.to_dict(), "topic": topic_name, "chunks_indexed": len(chunks)}), 201


@upload_bp.route("/materials/<int:doc_id>", methods=["DELETE"])
def delete_material(doc_id: int):
    user = get_active_user()
    doc = Document.query.filter_by(id=doc_id, user_id=user.id).first()
    if not doc:
        return jsonify({"error": "Material not found"}), 404
    for topic in Topic.query.filter_by(user_id=user.id, document_id=doc.id).all():
        db.session.delete(topic)
    for chunk in DocumentChunk.query.filter_by(document_id=doc.id, user_id=user.id).all():
        db.session.delete(chunk)
    upload_dir = current_app.config["UPLOAD_FOLDER"]
    prefix = f"{user.id}_"
    try:
        for stored_name in os.listdir(upload_dir):
            if stored_name.startswith(prefix) and stored_name.endswith(f"_{doc.filename}"):
                os.remove(os.path.join(upload_dir, stored_name))
    except (FileNotFoundError, OSError):
        pass
    db.session.delete(doc)
    db.session.commit()
    return jsonify({"deleted": doc_id})


@upload_bp.route("/topics", methods=["GET"])
def get_topics():
    user = get_active_user()
    topics = Topic.query.filter_by(user_id=user.id).order_by(Topic.subject, Topic.id).all()
    grouped = {}
    for t in topics:
        grouped.setdefault(t.subject, []).append(t.to_dict())
    return jsonify({"topics": [t.to_dict() for t in topics], "by_subject": grouped})
