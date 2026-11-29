import json
import os
from models import db
from models.user import User
from models.document import Document, DocumentChunk
from models.topic import Topic
from models.quiz_attempt import QuizAttempt, RevisionTask, StudyLog
from services.rag_service import embed_text


def seed_demo_data() -> None:
    """Populate initial demo account, materials, RAG chunks, topics, and study logs if DB is empty."""
    if User.query.filter_by(email="aniket@gapfinder.ai").first():
        return

    user = User(
        name="Aniket",
        email="aniket@gapfinder.ai",
        program="Computer Science Student",
        active_course="CS402 Data Engineering",
        hours_studied=42.0,
        weekly_hours_delta=4.5,
        study_streak=7,
    )
    user.set_password(os.getenv("DEMO_PASSWORD", "demo1234"))
    db.session.add(user)
    db.session.flush()

    # Sample study documents + searchable RAG chunks
    dbms_doc = Document(
        user_id=user.id,
        title="Relational Database Systems — Unit 2 & 3 Notes",
        filename="dbms_unit2_3_notes.pdf",
        category="Study Notes",
        subject="DBMS",
        file_type="PDF",
        page_count=38,
        chunk_count=3,
    )
    py_doc = Document(
        user_id=user.id,
        title="Python Programming & Data Structures Syllabus",
        filename="python_ds_syllabus.pdf",
        category="Syllabus",
        subject="Python Programming",
        file_type="PDF",
        page_count=26,
        chunk_count=2,
    )
    db.session.add_all([dbms_doc, py_doc])
    db.session.flush()

    sample_chunks = [
        (
            dbms_doc.id,
            28,
            "Unit 3 — Transactions & ACID Properties",
            "ACID stands for Atomicity, Consistency, Isolation, and Durability. Atomicity guarantees all-or-nothing execution via undo logging and rollback. Consistency preserves database invariants before and after a transaction. Isolation prevents concurrent transactions from interfering through isolation levels (Read Committed, Repeatable Read, Serializable). Dirty reads occur when reading uncommitted data; non-repeatable reads occur when a row changes between two reads.",
        ),
        (
            dbms_doc.id,
            34,
            "Unit 3 — Two-Phase Locking (2PL)",
            "Two-Phase Locking (2PL) guarantees conflict serializability by dividing lock management into a growing phase (locks are acquired, none released) and a shrinking phase (locks are released, none acquired). Strict 2PL holds exclusive locks until commit or abort to avoid cascading rollbacks.",
        ),
        (
            dbms_doc.id,
            18,
            "Unit 2 — SQL Joins & Aggregations",
            "INNER JOIN returns matching rows across tables; LEFT OUTER JOIN preserves all left-table rows with NULLs for unmatched right rows. SQL evaluation order processes FROM/JOIN, then WHERE, then GROUP BY, then HAVING, then SELECT, and finally ORDER BY. Self-joins on unindexed foreign keys can degrade into O(N^2) nested-loop scans.",
        ),
        (
            py_doc.id,
            12,
            "Module 2 — Dictionaries, Functions & Generators",
            "Python dictionaries use hash tables for O(1) average lookup. Mutable default arguments like lists are evaluated once at function definition time and shared across invocations. Generator expressions yield items lazily with O(1) memory overhead compared to eager list comprehensions.",
        ),
        (
            py_doc.id,
            22,
            "Module 4 — Error Handling & Iterators",
            "Custom exceptions inherit from Exception. Context managers implement __enter__ and __exit__ to guarantee deterministic resource cleanup even when exceptions occur.",
        ),
    ]
    for doc_id, page, section, text in sample_chunks:
        db.session.add(
            DocumentChunk(
                document_id=doc_id,
                user_id=user.id,
                page_number=page,
                section_title=section,
                content=text,
                embedding_json=json.dumps(embed_text(text)),
            )
        )

    # Topics matching the dashboard UI
    topics = [
        Topic(
            user_id=user.id,
            document_id=dbms_doc.id,
            subject="DBMS",
            unit_label="Relational Database Systems - Unit 3",
            name="Transactions & ACID",
            subtopics_json=json.dumps(["Atomicity & Rollback", "Isolation Levels", "Two-Phase Locking (2PL)"]),
            accuracy=48.0,
            status="Weak",
            modules_completed=3,
            gaps_count=2,
            strengths_json=json.dumps([
                "Clear understanding of Atomicity and basic rollback principles",
                "Correct identification of commit states in simple transactions",
            ]),
            gaps_json=json.dumps([
                "Isolation Levels (Dirty reads vs Non-repeatable reads in PostgreSQL)",
                "Two-Phase Locking (2PL) conflict serializability mechanics",
            ]),
            suggested_action="15-min interactive quiz on Isolation Anomalies.",
            exam_priority=1,
        ),
        Topic(
            user_id=user.id,
            document_id=dbms_doc.id,
            subject="DBMS",
            unit_label="Relational Database Systems - Unit 2",
            name="SQL Joins & Aggregations",
            subtopics_json=json.dumps(["INNER & LEFT OUTER Joins", "GROUP BY & HAVING", "Self-Join Indexing"]),
            accuracy=72.0,
            status="Medium",
            modules_completed=3,
            gaps_count=1,
            strengths_json=json.dumps([
                "Proficient with INNER and LEFT OUTER joins syntax and multi-table filtering",
                "Solid grasp of GROUP BY with standard aggregate functions (COUNT, SUM)",
            ]),
            gaps_json=json.dumps([
                "Self-joins optimization on unindexed foreign keys",
                "HAVING clause filtering vs WHERE clause evaluation order",
            ]),
            suggested_action="4 query optimization challenges.",
            exam_priority=2,
        ),
        Topic(
            user_id=user.id,
            document_id=dbms_doc.id,
            subject="DBMS",
            unit_label="Relational Database Systems - Unit 1",
            name="Normalization (1NF–3NF)",
            subtopics_json=json.dumps(["Functional Dependencies", "1NF & 2NF", "3NF & BCNF"]),
            accuracy=82.0,
            status="Strong",
            modules_completed=2,
            gaps_count=0,
            strengths_json=json.dumps([
                "Accurate identification of partial and transitive dependencies",
                "Clean decomposition into 3NF relations",
            ]),
            gaps_json=json.dumps([]),
            suggested_action="Maintain mastery with occasional recap.",
            exam_priority=4,
        ),
        Topic(
            user_id=user.id,
            document_id=py_doc.id,
            subject="Python Programming",
            unit_label="Python & Data Structures - Module 3",
            name="Python Programming",
            subtopics_json=json.dumps(["Dictionaries & Hashing", "Mutable Defaults", "Generators & Iterators"]),
            accuracy=42.0,
            status="Weak",
            modules_completed=5,
            gaps_count=6,
            strengths_json=json.dumps([
                "Good command of list comprehensions and dictionary lookups",
            ]),
            gaps_json=json.dumps([
                "Mutable default argument side-effects in function definitions",
                "Lazy evaluation and memory behavior of generator expressions",
            ]),
            suggested_action="Complete a 15-min Python internals diagnostic retest.",
            exam_priority=1,
        ),
    ]
    db.session.add_all(topics)
    db.session.flush()

    # Daily Study Activity (Mon-Sun, Thu peak 5.5h)
    days = [
        ("Mon", 1, 2.4),
        ("Tue", 2, 4.1),
        ("Wed", 3, 3.0),
        ("Thu", 4, 5.5),
        ("Fri", 5, 4.0),
        ("Sat", 6, 1.8),
        ("Sun", 7, 3.2),
    ]
    for label, order, hrs in days:
        db.session.add(StudyLog(user_id=user.id, day_label=label, day_order=order, hours=hrs))

    # Sample Quiz Attempt History
    attempts = [
        QuizAttempt(
            user_id=user.id,
            subject="DBMS",
            topic_name="Transactions & ACID",
            score_percent=35.0,
            correct_count=1,
            total_count=3,
        ),
        QuizAttempt(
            user_id=user.id,
            subject="DBMS",
            topic_name="Transactions & ACID",
            score_percent=48.0,
            correct_count=2,
            total_count=4,
        ),
        QuizAttempt(
            user_id=user.id,
            subject="DBMS",
            topic_name="SQL Joins & Aggregations",
            score_percent=72.0,
            correct_count=3,
            total_count=4,
        ),
        QuizAttempt(
            user_id=user.id,
            subject="Python Programming",
            topic_name="Python Programming",
            score_percent=42.0,
            correct_count=2,
            total_count=5,
        ),
    ]
    db.session.add_all(attempts)

    # Prioritized Revision Tasks
    tasks = [
        RevisionTask(
            user_id=user.id,
            topic_id=topics[3].id,
            priority=1,
            title="Python Programming — Functions & Generators",
            description="Review mutable default arguments & generator memory behavior, then retest.",
            duration_minutes=25,
            status="Weak",
            completed=False,
        ),
        RevisionTask(
            user_id=user.id,
            topic_id=topics[0].id,
            priority=2,
            title="Transactions & ACID (DBMS Unit 3)",
            description="15-min interactive review on Isolation Anomalies & 2PL serializability.",
            duration_minutes=25,
            status="Weak",
            completed=False,
        ),
        RevisionTask(
            user_id=user.id,
            topic_id=topics[1].id,
            priority=3,
            title="SQL Joins & Aggregations (DBMS Unit 2)",
            description="Practice 4 query optimization challenges & HAVING vs WHERE evaluation.",
            duration_minutes=20,
            status="Medium",
            completed=False,
        ),
        RevisionTask(
            user_id=user.id,
            topic_id=topics[2].id,
            priority=4,
            title="Normalization (1NF–3NF) Quick Recap",
            description="Light spaced-repetition check to maintain 82% mastery.",
            duration_minutes=10,
            status="Strong",
            completed=True,
        ),
    ]
    db.session.add_all(tasks)
    db.session.commit()
