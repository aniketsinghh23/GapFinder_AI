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
MAX_TEXT_INGEST_CHARS = 600_000


def _sanitize_safe_filename(raw_name: str, fallback_ext: str = ".txt") -> str:
    """Ensure a safe filename while preserving extension for Unicode names."""
    ext = os.path.splitext(raw_name or "")[1].lower() or fallback_ext
    safe_name = secure_filename(raw_name or "")
    if not safe_name or not safe_name.lower().endswith(ext):
        stem = (
            os.path.splitext(safe_name)[0]
            if safe_name and safe_name != ext.lstrip(".")
            else f"document_{uuid.uuid4().hex[:6]}"
        )
        safe_name = f"{stem}{ext}"
    return safe_name


def _index_document_pages(
    user,
    pages: list[dict],
    title: str,
    subject: str,
    category: str,
    filename: str,
    file_type: str,
    unit_source_label: str,
    chunk_size: int = 650,
    overlap: int = 100,
) -> tuple[Document, str, int]:
    """Chunk pages, compute embeddings, extract main topic, and persist to DB."""
    chunks = chunk_pages(pages, chunk_size=chunk_size, overlap=overlap)
    doc = Document(
        user_id=user.id,
        title=title,
        filename=filename,
        category=category,
        subject=subject,
        file_type=file_type,
        page_count=max(len(pages), 1),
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
        db.session.add(
            Topic(
                user_id=user.id,
                document_id=doc.id,
                subject=subject,
                unit_label=f"{subject} — {unit_source_label}",
                name=topic_name,
                subtopics_json=json.dumps(subtopics),
                accuracy=50.0,
                status="Medium",
                modules_completed=1,
                gaps_count=1,
                strengths_json=json.dumps([f"Material indexed ({len(chunks)} searchable chunks)"]),
                gaps_json=json.dumps(["Diagnostic quiz not yet completed for this material"]),
                suggested_action=f"Run a diagnostic quiz on {topic_name}.",
            )
        )

    db.session.commit()
    return doc, topic_name, len(chunks)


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
    safe_name = _sanitize_safe_filename(file.filename, fallback_ext=ext or ".pdf")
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

    doc, _topic_name, chunks_count = _index_document_pages(
        user=user,
        pages=pages,
        title=title,
        subject=subject,
        category=category,
        filename=safe_name,
        file_type=ext.replace(".", "").upper(),
        unit_source_label="Uploaded Material",
        chunk_size=650,
        overlap=100,
    )
    return jsonify({"material": doc.to_dict(), "chunks_indexed": chunks_count}), 201


@upload_bp.route("/materials/text", methods=["POST"])
@limiter.limit("15 per minute")
def upload_text_material():
    """Ingest pasted notes or browser-extracted PDF pages directly into the RAG pipeline."""
    user = get_active_user()
    data = request.get_json(silent=True) or {}

    raw_pages = data.get("pages")
    pages = []
    if isinstance(raw_pages, list) and raw_pages:
        total_chars = 0
        for idx, item in enumerate(raw_pages, start=1):
            if not isinstance(item, dict):
                continue
            page_text = (item.get("text") or "").strip()
            if not page_text:
                continue
            try:
                page_num = max(1, int(item.get("page", idx)))
            except (TypeError, ValueError):
                page_num = idx
            total_chars += len(page_text)
            if total_chars > MAX_TEXT_INGEST_CHARS:
                return jsonify({"error": f"Extracted study material exceeds {MAX_TEXT_INGEST_CHARS:,} characters."}), 413
            pages.append({"page": page_num, "text": page_text})
        if total_chars < 40:
            return jsonify({
                "error": "No readable text found in this PDF (it appears to be scanned/image-only). Please paste the text or upload a text-based PDF."
            }), 400
    else:
        content = (data.get("content") or "").strip()
        if len(content) < 40:
            return jsonify({"error": "Please provide at least 40 characters of study notes or syllabus text."}), 400
        if len(content) > MAX_TEXT_INGEST_CHARS:
            return jsonify({"error": "Pasted study material is too long."}), 413
        pages = [{"page": 1, "text": content}]

    subject = sanitize_input((data.get("subject") or "General").strip(), max_length=100)
    category = sanitize_input((data.get("category") or "Study Notes").strip(), max_length=100)
    title = sanitize_input((data.get("title") or f"{subject} Notes").strip(), max_length=150)

    requested_type = str(data.get("file_type") or ("PDF" if isinstance(raw_pages, list) and raw_pages else "TEXT")).upper()
    file_type = "PDF" if requested_type == "PDF" else "TEXT"
    default_ext = ".pdf" if file_type == "PDF" else ".txt"
    safe_name = _sanitize_safe_filename(data.get("filename") or f"{title}{default_ext}", fallback_ext=default_ext)

    doc, topic_name, chunks_count = _index_document_pages(
        user=user,
        pages=pages,
        title=title,
        subject=subject,
        category=category,
        filename=safe_name,
        file_type=file_type,
        unit_source_label="Uploaded Material" if file_type == "PDF" else "Pasted Material",
        chunk_size=650,
        overlap=80,
    )
    return jsonify({"material": doc.to_dict(), "topic": topic_name, "chunks_indexed": chunks_count}), 201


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
