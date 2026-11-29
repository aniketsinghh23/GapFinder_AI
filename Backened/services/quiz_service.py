import json
import re
from typing import List, Dict, Optional
from models.topic import Topic
from models.document import DocumentChunk
from services.rag_service import retrieve_relevant_chunks, generate_json_with_groq


def generate_diagnostic_quiz(
    user_id: int,
    topic_name: Optional[str] = None,
    subject: Optional[str] = None,
    num_questions: int = 18,
    mode: str = "comprehensive",  # "comprehensive" | "weak_areas" | "single_topic"
) -> List[Dict]:
    """
    Generate 15-20 systematic questions grouped by topic sections using Groq.
    """
    # 1. Gather all topics for this user
    all_user_topics = Topic.query.filter_by(user_id=user_id).all()

    # 2. Determine target topics based on mode
    target_topics = []
    if mode == "weak_areas":
        weak_topics = [t for t in all_user_topics if t.status == "Weak"]
        target_topics = weak_topics if weak_topics else all_user_topics
    elif topic_name and topic_name not in ("all", "comprehensive", "weak_areas", ""):
        matched = [t for t in all_user_topics if t.name.lower() == topic_name.lower()]
        target_topics = matched if matched else [Topic(name=topic_name, subject=subject or "General")]
    else:
        # Default: Comprehensive across all user topics
        target_topics = all_user_topics

    # Ensure num_questions is within 15-20 range by default
    if not (15 <= num_questions <= 25):
        num_questions = 18

    # 3. Collect study context chunks for each target topic
    collected_chunks = []
    if target_topics:
        for t in target_topics:
            chunks = retrieve_relevant_chunks(
                user_id=user_id,
                query=f"{t.subject} {t.name}",
                top_k=3,
                subject=t.subject,
            )
            collected_chunks.extend(chunks)
    else:
        collected_chunks = retrieve_relevant_chunks(
            user_id=user_id,
            query="fundamentals core concepts syllabus",
            top_k=6,
        )

    # Filter out administrative, faculty, and syllabus preamble chunks
    ADMINISTRATIVE_PATTERNS = re.compile(
        r"(professor|faculty|instructor|office hours|grading policy|course credit|prerequisite|semester|contact email|lecture timings|department of|dean|ta name|room no)",
        re.IGNORECASE,
    )

    clean_chunks = []
    for c in collected_chunks:
        text = c.get("content", "")
        admin_hits = len(ADMINISTRATIVE_PATTERNS.findall(text))
        if admin_hits >= 2 and len(text) < 500:
            continue
        clean_chunks.append(c)

    if not clean_chunks and collected_chunks:
        clean_chunks = collected_chunks

    # Format context for Groq
    context_lines = []
    for c in clean_chunks[:10]:
        context_lines.append(
            f"Topic: {c.get('subject', 'General')} — {c.get('document_title', 'Notes')} ({c.get('section_title', 'General')}):\n{c.get('content', '')[:650]}"
        )
    context_block = "\n\n".join(context_lines)

    target_topics_summary = ", ".join(t.name for t in target_topics[:8]) if target_topics else (subject or "Computer Science Core")

    # 4. Generate with Groq (Always attempt Groq for high-quality, topic-divided 15-20 questions)
    system_prompt = (
        "You are a rigorous academic subject matter examination generator. "
        "Your SOLE objective is to evaluate a student's technical, theoretical, and conceptual knowledge of the subject matter itself.\n\n"
        "STRICT RULES & CONSTRAINTS:\n"
        f"1. Generate exactly {num_questions} questions (between 15 and 20 questions) evenly distributed across the target academic topics.\n"
        "2. ONLY ask questions testing actual study concepts, algorithms, definitions, principles, mechanisms, formulas, or practical problem solving.\n"
        "3. NEVER ask meta or administrative questions about faculty names, professor details, course credits, grading rubrics, exam dates, university departments, book edition numbers, or syllabus logistics.\n"
        "4. If the provided context contains professor names or administrative policies, COMPLETELY IGNORE THEM and focus solely on the academic concepts taught.\n"
        "5. Each question must have 4 clear, plausible answer choices with exactly one unequivocally correct answer.\n"
        "6. Group each question under its corresponding topic name from the target list.\n"
        "Return valid JSON matching this exact structure: "
        "{\"questions\": [{\"question\": str, \"options\": [str, str, str, str], \"correct_index\": int, \"explanation\": str, \"difficulty\": str, \"topic\": str, \"subject\": str}]}"
    )

    if context_block:
        study_context = f"Study Material & Conceptual Content:\n{context_block}"
    else:
        study_context = f"Formulate rigorous academic examination questions testing core theory, algorithms, equations, and applications for: {target_topics_summary}."

    user_prompt = (
        f"Mode: {mode}\n"
        f"Academic Topics to test: {target_topics_summary}\n"
        f"Subject: {subject or (target_topics[0].subject if target_topics else 'Computer Science')}\n"
        f"Total Questions Requested: Exactly {num_questions} questions\n\n"
        f"{study_context}"
    )

    llm_result = generate_json_with_groq(system_prompt, user_prompt)
    if llm_result and isinstance(llm_result.get("questions"), list) and llm_result["questions"]:
        validated = []
        for idx, q in enumerate(llm_result["questions"][:num_questions]):
            if (
                isinstance(q, dict)
                and q.get("question")
                and isinstance(q.get("options"), list)
                and len(q["options"]) >= 2
            ):
                assigned_topic = q.get("topic") or (target_topics[idx % len(target_topics)].name if target_topics else "General Concept")
                assigned_subj = q.get("subject") or (target_topics[idx % len(target_topics)].subject if target_topics else (subject or "General"))
                validated.append(
                    {
                        "id": idx + 1,
                        "topic": assigned_topic,
                        "subject": assigned_subj,
                        "question": q["question"],
                        "options": q["options"][:4],
                        "correct_index": int(q.get("correct_index", 0)),
                        "explanation": q.get("explanation", "Review the core concepts for this topic."),
                        "difficulty": q.get("difficulty", "Applied"),
                        "source_document": clean_chunks[0]["document_title"] if clean_chunks else "Academic Curriculum",
                        "source_section": clean_chunks[0]["section_title"] if clean_chunks else "Module Reference",
                        "source_page": int(clean_chunks[0]["page_number"]) if clean_chunks else 1,
                    }
                )
        if len(validated) >= 10:
            return validated

    # 5. Fallback from user's chunks if Groq request fails or context is brief
    if collected_chunks:
        dynamic_questions = []
        for idx, ch in enumerate(collected_chunks[:num_questions]):
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", ch["content"]) if len(s.strip()) > 35]
            if not sentences:
                continue
            target_sent = sentences[0]
            words = [w.strip(".,;:()") for w in target_sent.split() if len(w.strip(".,;:()")) > 5]
            key_term = words[min(len(words) // 2, len(words) - 1)] if words else "concept"
            masked = target_sent.replace(key_term, "________", 1)
            distractors = [w for w in words if w.lower() != key_term.lower()][:3]
            while len(distractors) < 3:
                distractors.append(["Principle", "Abstraction", "System"][len(distractors)])
            options = [key_term] + distractors[:3]
            dynamic_questions.append(
                {
                    "id": idx + 1,
                    "topic": ch.get("subject", "General"),
                    "subject": ch.get("subject", "General"),
                    "question": f"Based on {ch['document_title']}, identify the core principle: \"{masked}\"",
                    "options": options,
                    "correct_index": 0,
                    "explanation": f"Source reference: {target_sent}",
                    "difficulty": "Applied",
                    "source_document": ch["document_title"],
                    "source_section": ch["section_title"],
                    "source_page": ch["page_number"],
                }
            )
        if len(dynamic_questions) >= 10:
            return dynamic_questions

    # Systematic emergency multi-topic question fallback (15 questions distributed across topics)
    fallback_topics = [t.name for t in target_topics] if target_topics else ["Foundations", "Algorithms", "Optimization", "System Architecture"]
    emergency_questions = []
    sample_templates = [
        ("What is the primary conceptual objective in {topic}?", [
            "To formalize algorithmic invariants and optimize performance",
            "To replace procedural testing with arbitrary heuristics",
            "To duplicate system states across disconnected memory",
            "To eliminate the need for time and space complexity analysis"
        ], 0, "Formalizing principles and optimizing performance is the core objective."),
        ("In {topic}, which trade-off is most critical when scaling operations?", [
            "Time complexity versus space complexity",
            "Display color depth versus network latency",
            "Font rendering speed versus disk sectors",
            "User interface layout versus operating system kernel size"
        ], 0, "Time vs space complexity governs operational scalability."),
        ("Which principle best guarantees consistency and correctness in {topic}?", [
            "Strict invariant verification and transactional atomicity",
            "Unchecked asynchronous mutations without locks",
            "Ignoring edge cases during data transformations",
            "Overriding system exceptions silently"
        ], 0, "Invariant validation guarantees correctness under concurrent execution."),
        ("How does abstraction improve system design in {topic}?", [
            "By isolating implementation details behind clean modular interfaces",
            "By exposing private registers directly to user-space code",
            "By hardcoding internal memory addresses across modules",
            "By compiling code without type checking"
        ], 0, "Modular interfaces encapsulate complexity and reduce coupled errors.")
    ]

    for i in range(num_questions):
        top_name = fallback_topics[i % len(fallback_topics)]
        tpl = sample_templates[i % len(sample_templates)]
        q_text = tpl[0].format(topic=top_name)
        emergency_questions.append({
            "id": i + 1,
            "topic": top_name,
            "subject": subject or (target_topics[0].subject if target_topics else "Computer Science"),
            "question": q_text,
            "options": tpl[1],
            "correct_index": tpl[2],
            "explanation": f"{tpl[3]} (Topic: {top_name})",
            "difficulty": "Conceptual",
            "source_document": "Course Curriculum",
            "source_section": "Core Foundations",
            "source_page": 1,
        })
    return emergency_questions


def analyze_diagnostic_results_with_groq(
    user_id: int,
    questions_with_answers: List[Dict],
) -> Dict:
    """
    Use Groq to analyze test results, uncover concept misconceptions, 
    diagnose weak areas, and generate customized remediation advice.
    """
    total = len(questions_with_answers)
    if total == 0:
        return {"summary": "No answers submitted.", "weak_topics": [], "strengths": [], "gaps": []}

    incorrect_items = [q for q in questions_with_answers if not q.get("is_correct")]
    correct_items = [q for q in questions_with_answers if q.get("is_correct")]

    incorrect_context = []
    for item in incorrect_items:
        opts = item.get("options", [])
        chosen_idx = item.get("selected_index")
        chosen_text = opts[chosen_idx] if chosen_idx is not None and chosen_idx < len(opts) else "No answer"
        correct_idx = item.get("correct_index", 0)
        correct_text = opts[correct_idx] if correct_idx < len(opts) else ""
        incorrect_context.append(
            f"- Topic: {item.get('topic', 'General')}\n"
            f"  Question: {item.get('question')}\n"
            f"  Student Chose: {chosen_text}\n"
            f"  Correct Answer: {correct_text}\n"
            f"  Explanation: {item.get('explanation')}"
        )

    correct_topics = list({q.get("topic", "General") for q in correct_items})

    system_prompt = (
        "You are an expert academic diagnostic evaluator. "
        "Analyze a student's quiz results to identify root misconceptions and pinpoint weak areas. "
        "Return a valid JSON object matching: "
        "{\n"
        "  \"overall_evaluation\": str,\n"
        "  \"weak_topics\": [str],\n"
        "  \"critical_gaps\": [str],\n"
        "  \"validated_strengths\": [str],\n"
        "  \"suggested_remediation\": str\n"
        "}"
    )

    user_prompt = (
        f"Diagnostic Test Performance: {len(correct_items)} / {total} Correct.\n\n"
        f"Correct topics validated: {', '.join(correct_topics) if correct_topics else 'None'}\n\n"
        f"Mistakes Breakdown:\n"
        + ("\n".join(incorrect_context) if incorrect_context else "The student scored 100% on all questions.")
    )

    llm_analysis = generate_json_with_groq(system_prompt, user_prompt)
    if llm_analysis and isinstance(llm_analysis, dict):
        return {
            "overall_evaluation": llm_analysis.get("overall_evaluation", ""),
            "weak_topics": llm_analysis.get("weak_topics", []),
            "critical_gaps": llm_analysis.get("critical_gaps", []),
            "validated_strengths": llm_analysis.get("validated_strengths", []),
            "suggested_remediation": llm_analysis.get("suggested_remediation", "Review flagged sections in My Materials."),
        }

    # Fallback heuristic analysis if Groq response is unavailable
    gaps = [f"Misconception in {q.get('topic')}: {q.get('question')[:60]}..." for q in incorrect_items]
    strengths = [f"Mastered core question on {q.get('topic')}" for q in correct_items]
    weak_topics = list({q.get("topic", "General") for q in incorrect_items})
    return {
        "overall_evaluation": f"Completed diagnostic review with {len(correct_items)}/{total} accuracy.",
        "weak_topics": weak_topics,
        "critical_gaps": gaps[:3],
        "validated_strengths": strengths[:3],
        "suggested_remediation": f"Focus revision on {', '.join(weak_topics) if weak_topics else 'maintaining mastery'}.",
    }
