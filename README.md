
# GapFinder AI 🌿

### Know what you know. Discover what you don't.

> **Don't study everything again. Study what you're missing.**

GapFinder AI is an AI-powered learning and assessment platform that helps students identify knowledge gaps, understand their weaknesses, and improve through personalized revision.

Instead of revising every chapter equally, students can upload their syllabus, notes, textbooks, and previous question papers. GapFinder analyzes the material, generates source-grounded assessments, evaluates student performance, identifies weak topics, and creates an adaptive study plan.

The goal is simple: help students spend less time revising what they already know and more time improving what they don't.

---

## 📌 Table of Contents

- [The Problem](#-the-problem)
- [Our Solution](#-our-solution)
- [How GapFinder Works](#-how-gapfinder-works)
- [Features](#-features)
- [AI &amp; RAG Architecture](#-ai--rag-architecture)
- [Knowledge Gap Diagnosis](#-knowledge-gap-diagnosis)
- [Adaptive Revision System](#-adaptive-revision-system)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [Demo Account](#-demo-account)
- [Privacy &amp; Data Handling](#-privacy--data-handling)
- [Limitations](#-limitations)
- [Future Scope](#-future-scope)
- [Hackathon Problem Statement](#-hackathon-problem-statement)
- [Contributors](#-contributors)

---

## 🎯 The Problem

Students often spend hours studying but still perform poorly because they don't know which concepts they haven't fully understood.

Traditional learning platforms generally focus on:

- Delivering content
- Answering student questions
- Providing generic quizzes
- Tracking overall scores

But a student cannot ask questions about concepts they don't even realize they misunderstand.

This creates a major learning problem: **unknown knowledge gaps**.

Students may repeatedly revise topics they already understand while neglecting concepts that need the most attention.

---

## 💡 Our Solution

GapFinder AI transforms studying from passive revision into an active, diagnostic learning process.

It works like a learning diagnostician:

1. Understands the student's uploaded study material.
2. Builds a structured topic map from the syllabus.
3. Retrieves relevant information from the uploaded content.
4. Generates a personalized diagnostic quiz.
5. Evaluates the student's answers.
6. Identifies weak, developing, and strong topics.
7. Creates a prioritized revision plan.
8. Retests the student and updates the plan based on improvement.

Rather than simply telling students what the correct answer is, GapFinder helps them understand **what they need to improve, why they need to improve it, and what to do next.**

---

## 🔄 How GapFinder Works

The complete learning cycle:

\`\`\`text
        UPLOAD MATERIAL
     Syllabus / Notes / PDFs
               │
               ▼
       CONTENT PROCESSING
   Extract text & page references
               │
               ▼
         TOPIC MAPPING
    Chapters / Topics / Subtopics
               │
               ▼
       KNOWLEDGE RETRIEVAL
    Search relevant source chunks
               │
               ▼
      DIAGNOSTIC ASSESSMENT
    Grounded questions & citations
               │
               ▼
       ANSWER EVALUATION
   Score answers & explain mistakes
               │
               ▼
       KNOWLEDGE GAP REPORT
      Weak / Medium / Strong
               │
               ▼
     PERSONALIZED REVISION PLAN
   Prioritized tasks & time allocation
               │
               ▼
            RETEST
               │
               ▼
       TRACK IMPROVEMENT & UPDATE
               └───────↻
\`\`\`

The system continuously uses assessment results to refine the student's learning priorities.

---

## ✨ Features

### 1. 📚 Study Material Upload

Upload and organize your own academic resources.

Supported material categories:

- Syllabus
- Textbook chapters
- Study notes
- Previous examination papers

Supported formats for the MVP:

- PDF
- TXT

Uploaded documents are processed to extract text and relevant source information for retrieval.

---

### 2. 🗺️ Intelligent Topic Mapping

GapFinder converts the syllabus into a structured topic hierarchy.

Example:

\`\`\`text
Database Management Systems
│
├── Introduction to DBMS
│   ├── Database concepts
│   └── Database architecture
│
├── Relational Model
│   ├── Keys
│   └── Relational constraints
│
├── Normalization
│   ├── 1NF
│   ├── 2NF
│   └── 3NF
│
├── SQL
│   ├── Joins
│   └── Nested queries
│
└── Transaction Management
    ├── ACID properties
    └── Concurrency control
\`\`\`

The topic map provides the foundation for question categorization, knowledge assessment, and revision prioritization.

---

### 3. 📝 AI Diagnostic Quiz

Students receive questions generated from their uploaded study material.

The diagnostic quiz is designed to assess understanding rather than simply test memorization.

Question types planned for the MVP:

- Multiple-choice questions (MCQs)
- Conceptual questions
- Application-based questions

Every generated question should include its source reference, such as:

\`\`\`text
Question:
Which ACID property ensures that a transaction is
completed entirely or not at all?

Source:
Chapter 4 → Transaction Management → Section 4.1

Source page:
Page 28
\`\`\`

Questions are generated using retrieved document content rather than relying solely on the LLM's general knowledge.

---

### 4. 🔍 Answer Evaluation & Feedback

After submitting a quiz, students receive:

- Correct or incorrect status
- Correct answer
- Explanation of the concept
- Why their selected answer was incorrect
- Source citation
- Topic associated with the question

The purpose of feedback is to help students understand their mistakes, not merely display a score.

---

### 5. 🩺 Knowledge Gap Report

This is the core feature of GapFinder AI.

The application analyzes quiz results topic by topic and classifies knowledge levels into three categories.

| Status    | Meaning                                                  | Suggested Action                            |
| --------- | -------------------------------------------------------- | ------------------------------------------- |
| 🔴 Weak   | The student struggles with the topic or its application. | Relearn concepts and focused practice       |
| 🟡 Medium | Partial understanding, but performance is inconsistent.  | Revise and attempt more questions           |
| 🟢 Strong | The student demonstrates good understanding.             | Maintain knowledge with occasional revision |

Each topic receives a diagnosis with supporting evidence.

Example:

\`\`\`text
Topic: Transactions & ACID Properties

Questions attempted: 5
Correct answers: 1
Accuracy: 20%

Status: WEAK

Diagnosis:
The student struggles to distinguish transaction
consistency from isolation and has difficulty
applying ACID properties to practical scenarios.

Recommended action:
Review the cited material and complete
a focused topic-level retest.
\`\`\`

GapFinder aims to make the diagnosis measurable, understandable, and actionable.

---

### 6. 🎯 Personalized Revision Plan

The revision plan is generated from the student's knowledge gap report.

It considers:

- Weak topics
- Topic-level accuracy
- Exam importance
- Past-paper frequency, when available
- Available study time
- Exam date, when provided
- Previously completed revision tasks

Example:

\`\`\`text
YOUR 2-HOUR REVISION PLAN

Priority 1 — Transactions & ACID
Review transaction concepts
Duration: 25 minutes

Priority 2 — SQL Joins
Practice join conditions and multi-table queries
Duration: 30 minutes

Priority 3 — Normalization
Review functional dependencies
Duration: 25 minutes

Priority 4 — Diagnostic Retest
Attempt 10 mixed questions
Duration: 20 minutes

Remaining time:
20 minutes for recap and mistake review
\`\`\`

The plan focuses on the topics that need the most attention instead of distributing study time equally.

---

### 7. 🔁 Adaptive Retesting

GapFinder is designed around continuous improvement.

When a student completes a revision task:

1. The student retakes questions related to the weak topic.
2. The system evaluates the new answers.
3. The topic's performance is recalculated.
4. The previous diagnosis is compared with the new result.
5. The revision plan is updated accordingly.

Example:

\`\`\`text
BEFORE REVISION
Transactions & ACID
Accuracy: 20%
Status: 🔴 Weak

        ↓ Targeted Revision

AFTER RETEST
Transactions & ACID
Accuracy: 80%
Status: 🟢 Strong

The topic is now moved lower in the revision priority.
\`\`\`

The goal is to create a feedback loop where improvement changes what the student should study next.

---

### 8. 💬 Explain This Topic

Students can request explanations of specific concepts from their uploaded material.

The topic assistant:

- Retrieves relevant source content first.
- Explains the topic in simpler language.
- Uses examples to improve understanding.
- Provides citations to the source material.
- Avoids answering beyond the available source context.
- Indicates when the uploaded documents do not contain sufficient information.

This feature is intended to help students understand their weak topics without turning GapFinder into a general-purpose chatbot.

---

### 9. 📈 Progress Dashboard

Students can track their learning journey over time.

The dashboard includes:

- Overall assessment scores
- Previous quiz attempts
- Topic-wise accuracy
- Knowledge level distribution
- Study activity
- Topics improved
- Topics still requiring attention

Example:

| Attempt   | DBMS Score | Transactions |
| --------- | ---------: | ------------ |
| Attempt 1 |        42% | 🔴 Weak      |
| Attempt 2 |        58% | 🟡 Medium    |
| Attempt 3 |        76% | 🟢 Strong    |

The dashboard highlights measurable improvement rather than presenting meaningless analytics.

---

### 10. 🔐 Authentication & Saved Student Data

GapFinder includes a student authentication system.

Planned capabilities:

- Student registration
- Login and logout
- Secure password hashing
- Individual student accounts
- Saved uploaded materials
- Saved quiz attempts
- Saved diagnosis reports
- Saved revision plans
- Persistent progress tracking

A demo account will be provided for hackathon judges and evaluators, once configured.

---

## 🧠 AI & RAG Architecture

GapFinder AI uses **Retrieval-Augmented Generation (RAG)** to ground AI-generated questions, explanations, and recommendations in the student's own learning materials.

### What is RAG?

RAG combines two separate processes:

**Retrieval** — Finding relevant information from the student's uploaded documents.

**Generation** — Using the retrieved information as context for an AI model to generate a response.

Instead of generating questions from general AI knowledge, GapFinder first searches the student's own material and then uses the relevant content to generate learning assessments.

### RAG Pipeline

\`\`\`text
DOCUMENT INGESTION
        │
        ▼
  PDF / TXT UPLOAD
        │
        ▼
   TEXT EXTRACTION
  Text + Page Metadata
        │
        ▼
   TEXT CHUNKING
  Small searchable segments
        │
        ▼
 EMBEDDINGS GENERATION
  Numerical representations
        │
        ▼
 EMBEDDING STORAGE
 Chunks + Source Metadata
        │
        │       STUDENT QUERY
        │             │
        ▼             ▼
      SEMANTIC SIMILARITY SEARCH
             │
             ▼
      RELEVANT CHUNKS RETRIEVED
             │
             ▼
     CONTEXT SENT TO GROQ LLM
             │
             ▼
      GROUNDED AI GENERATION
             │
             ▼
 Questions / Explanations / Feedback
             │
             ▼
       SOURCE CITATIONS
\`\`\`

### Where Retrieval is Used

Retrieval is used to:

- Find information relevant to a syllabus topic.
- Identify the source sections needed for a quiz.
- Retrieve evidence for answer explanations.
- Provide supporting material for topic explanations.
- Ground revision recommendations.
- Return source citations and page references.

### Where Generation is Used

Generation is used to:

- Generate diagnostic questions.
- Generate answer explanations.
- Explain concepts in simpler language.
- Summarize knowledge gaps.
- Create personalized revision tasks.

### How Retrieval and Generation are Kept Separate

GapFinder follows a retrieval-first workflow:

1. Retrieve relevant chunks from the student's uploaded material.
2. Check whether enough relevant source content is available.
3. Send retrieved content to the LLM as context.
4. Generate the response using the retrieved evidence.
5. Attach source references to the generated output.
6. Reject or clearly indicate requests that cannot be supported by the available material.

Retrieval is responsible for finding evidence. The LLM is responsible for generating a response from that evidence.

This separation helps reduce unsupported AI responses and makes the learning experience more transparent.

---

## ⚙️ AI Question Generation Workflow

\`\`\`text
Selected Topic
     │
     ▼
Retrieve Relevant Study Chunks
     │
     ▼
Validate Available Context
     │
     ▼
Construct AI Prompt
     │
     ▼
Groq API / LLM
     │
     ▼
Structured Question Output
     │
     ▼
Validate Question & Citation
     │
     ▼
Display Quiz
\`\`\`

Each generated question should contain:

- Question text
- Answer options, when applicable
- Correct answer
- Explanation
- Topic ID
- Difficulty
- Source document
- Source section
- Source page, when available

The application should validate the generated structure before displaying questions to the student.

---

## 🩺 Knowledge Gap Diagnosis Logic

GapFinder converts individual question performance into topic-level insights.

### Step 1 — Map questions to topics

Every generated quiz question is associated with a syllabus topic or subtopic.

### Step 2 — Evaluate answers

Each answer is evaluated and recorded as correct or incorrect.

### Step 3 — Calculate topic performance

For each topic:

\`Accuracy = (Correct\ Answers / Attempted\ Questions) \times 100\`

### Step 4 — Classify knowledge levels

Initial MVP classification:

| Accuracy         | Classification |
| ---------------- | -------------- |
| Below 50%        | 🔴 Weak        |
| 50% to below 75% | 🟡 Medium      |
| 75% and above    | 🟢 Strong      |

These thresholds are configurable and may be refined through testing.

### Step 5 — Generate evidence-based diagnosis

The system summarizes:

- What the student understands
- What the student misunderstands
- Common mistakes
- Areas requiring practice
- Recommended next action

### Step 6 — Prioritize topics

Weak topics with higher exam importance or past-paper frequency receive higher revision priority, when that information is available.

---

## 📅 Adaptive Revision System

GapFinder creates a revision plan that adapts to assessment results.

### Prioritization factors

| Factor             | Purpose                                             |
| ------------------ | --------------------------------------------------- |
| Knowledge level    | Weak topics receive more attention                  |
| Accuracy           | Lower scores indicate greater need                  |
| Exam frequency     | Frequently asked topics can receive higher priority |
| Available time     | Tasks are fitted into the student's schedule        |
| Improvement        | Topics showing improvement can be deprioritized     |
| Retest performance | New results update the plan                         |

### Revision cycle

\`\`\`text
IDENTIFY WEAK TOPIC
       │
       ▼
ASSIGN REVISION TASK
       │
       ▼
STUDENT STUDIES MATERIAL
       │
       ▼
       TAKE RETEST
       │
       ▼
EVALUATE NEW PERFORMANCE
       │
       ▼
UPDATE KNOWLEDGE STATUS
       │
       ▼
RECALCULATE PRIORITIES
       │
       └───────↻
\`\`\`

The revision plan is intended to evolve with the student's progress instead of remaining a fixed timetable.

---

## 🛠️ Technology Stack

### Frontend

| Technology    | Purpose                                                           |
| ------------- | ----------------------------------------------------------------- |
| React         | Interactive frontend and component-based UI                       |
| Vite          | Development server and build tool                                 |
| CSS           | Styling and responsive layouts                                    |
| Vercel AI SDK | AI interaction interface, streaming responses and chat experience |
| Recharts      | Charts for study activity and progress                            |
| Lucide Icons  | Consistent interface iconography                                  |

### Backend

| Technology | Purpose                                      |
| ---------- | -------------------------------------------- |
| Python     | Core processing and AI application logic     |
| Flask      | REST APIs, authentication and backend routes |
| PyMuPDF    | PDF text extraction                          |
| SQLite     | Local persistence for student data           |
| SQLAlchemy | Database models and operations               |

### AI & Retrieval

| Technology            | Purpose                                  |
| --------------------- | ---------------------------------------- |
| Groq API              | LLM inference and AI response generation |
| Groq Python SDK       | Connect the Flask backend to Groq        |
| Sentence Transformers | Generate semantic embeddings             |
| NumPy                 | Vector similarity calculations           |
| Cosine Similarity     | Retrieve semantically relevant chunks    |

### Development & Deployment

| Technology         | Purpose                                        |
| ------------------ | ---------------------------------------------- |
| Git                | Version control                                |
| GitHub             | Source code repository                         |
| Vercel             | Frontend deployment                            |
| Local Flask server | Backend API during development and MVP testing |

---

## 🤖 Vercel AI SDK & Groq Integration

Both Vercel AI SDK and Groq are important parts of the GapFinder AI implementation.

### Vercel AI SDK

The Vercel AI SDK is used on the frontend to simplify AI interaction experiences, particularly the Explain Topic assistant and streaming responses.

Planned usage:

- React AI interaction components
- Chat state management
- Streaming AI responses
- Handling user messages and assistant responses
- Connecting the AI UI to backend endpoints

The frontend AI interface communicates with the backend through an API route compatible with the AI SDK's streaming UI protocol, where implemented.

### Groq API

Groq provides the LLM inference layer for GapFinder AI.

It is used for:

- Diagnostic question generation
- Answer explanations
- Topic explanation
- Knowledge gap summaries
- Personalized revision recommendations

Groq is called from the backend so that API keys remain private and are never exposed in the browser.

### Why Groq?

- Fast inference
- Developer-friendly API
- Suitable for hackathon prototyping
- Supports structured AI output workflows
- Helps reduce waiting time during question generation and evaluation

### AI Request Flow

\`\`\`text
React Frontend
      │
      ▼
Vercel AI SDK Interface
      │
      ▼
Flask Backend API
      │
      ▼
RAG Retrieval Engine
      │
      ▼
Retrieved Study Context
      │
      ▼
Groq API
      │
      ▼
Validated AI Response
      │
      ▼
Frontend Display
\`\`\`

**Security note:** Groq API credentials must only be stored in backend environment variables. Never expose the API key in frontend code or commit it to GitHub.

---

## 🖥️ User Interface

GapFinder is designed around a calm, academic and approachable visual experience.

### Design Direction

- Warm cream and beige backgrounds
- Muted forest-green accents
- Educational book illustrations
- Minimal data visualizations
- Soft rounded cards
- Clean typography
- Simple navigation
- Focused quiz experience
- Clear diagnostic statuses

The dashboard is designed to prioritize the student's next learning action rather than overwhelm them with statistics.

### Main Screens

| Screen          | Purpose                                                 |
| --------------- | ------------------------------------------------------- |
| Dashboard       | Overview of learning status and recommended next action |
| My Materials    | Upload and manage study documents                       |
| Topic Map       | Explore syllabus topics and subtopics                   |
| Diagnosis       | Understand knowledge gaps with evidence                 |
| Diagnostic Quiz | Test topic understanding                                |
| Revision Plan   | Follow prioritized study tasks                          |
| Progress        | Track performance and improvement                       |
| Explain Topic   | Learn concepts from uploaded material                   |

---

## 📂 Project Structure

The planned repository structure:

\`\`\`text
GapFinder-AI/
│
├── frontend/
│   ├── public/
│   │   └── illustrations/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── StatCard.jsx
│   │   │   ├── TopicCard.jsx
│   │   │   └── QuizQuestion.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Materials.jsx
│   │   │   ├── TopicMap.jsx
│   │   │   ├── Diagnosis.jsx
│   │   │   ├── Quiz.jsx
│   │   │   ├── RevisionPlan.jsx
│   │   │   └── Progress.jsx
│   │   ├── styles/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   └── package.json
│
├── backend/
│   ├── routes/
│   │   ├── auth_routes.py
│   │   ├── upload_routes.py
│   │   ├── quiz_routes.py
│   │   ├── diagnosis_routes.py
│   │   └── study_routes.py
│   │
│   ├── services/
│   │   ├── pdf_service.py
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── retrieval_service.py
│   │   ├── quiz_service.py
│   │   ├── evaluation_service.py
│   │   ├── diagnosis_service.py
│   │   └── revision_service.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── document.py
│   │   ├── topic.py
│   │   └── quiz_attempt.py
│   │
│   ├── database/
│   ├── uploads/
│   ├── app.py
│   └── requirements.txt
│
├── .env.example
├── .gitignore
└── README.md
\`\`\`

The structure may evolve during development to keep the MVP simple and maintainable.

---

## 🚀 Getting Started

### Prerequisites

Install the following before running the project:

- [Python](https://www.python.org/downloads/) (3.10 or later recommended)
- [Node.js](https://nodejs.org/) (LTS recommended)
- npm
- [Git](https://git-scm.com/)

### 1. Clone the Repository

\`\`\`bash
git clone https://github.com/aniketsinghh23/GapFinder-AI.git
cd GapFinder-AI
\`\`\`

### 2. Setup the Backend

Navigate to the backend directory:

\`\`\`bash
cd backend
\`\`\`

Create a virtual environment:

**Windows**

\`\`\`bash
python -m venv venv
venv\Scripts\activate
\`\`\`

**macOS / Linux**

\`\`\`bash
python3 -m venv venv
source venv/bin/activate
\`\`\`

Install backend dependencies:

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 3. Configure Backend Environment Variables

Create a `.env` file inside the backend directory.

Copy the template:

\`\`\`bash

# Windows

copy .env.example .env

# macOS / Linux

cp .env.example .env
\`\`\`

Add your API credentials and configuration.

### 4. Run the Backend

\`\`\`bash
python app.py
\`\`\`

The Flask backend should be available at:

\`\`\`text
http://127.0.0.1:5000
\`\`\`

### 5. Setup the Frontend

Open a second terminal and navigate to the frontend:

\`\`\`bash
cd frontend
npm install
\`\`\`

Install the Vercel AI SDK dependencies if they are not already included:

\`\`\`bash
npm install ai @ai-sdk/react
\`\`\`

### 6. Run the Frontend

\`\`\`bash
npm run dev
\`\`\`

Vite will provide a local URL, generally:

\`\`\`text
http://localhost:5173
\`\`\`

Open the URL in your browser.

---

## 🔑 Environment Variables

Example configuration:

\`\`\`env

# Groq

GROQ_API_KEY=your_groq_api_key

# Application

SECRET_KEY=replace_with_a_secure_secret_key
FLASK_ENV=development
FLASK_DEBUG=false
COOKIE_SECURE=false
MAX_UPLOAD_MB=10
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
DEMO_PASSWORD=change_this_demo_password

# Database

DATABASE_URL=sqlite:///gapfinder.db

# Frontend

FRONTEND_URL=http://localhost:5173
\`\`\`

### Obtaining a Groq API Key

1. Visit [Groq Console](https://console.groq.com/).
2. Create or sign into your account.
3. Generate an API key.
4. Add it to the backend `.env` file.
5. Restart your backend.

Do not share your API key or commit your `.env` file.

---

## 🌐 Deployment

### Frontend — Vercel

GapFinder's frontend can be deployed to Vercel.

Planned deployment process:

1. Push the project to GitHub.
2. Import the repository into Vercel.
3. Set the frontend root directory to `frontend`.
4. Configure required frontend environment variables.
5. Deploy the React + Vite application.
6. Configure the deployed frontend to communicate with the hosted backend.

### Backend

The Flask backend requires a Python-compatible hosting environment.

The backend deployment must provide:

- Python runtime
- Environment variables
- API access
- CORS configuration
- Persistent database storage
- Persistent document storage

**Note:** Deploying the frontend to Vercel does not automatically deploy the Flask backend. The backend must be hosted separately, and the frontend API URL must point to its deployment address.

---

## 🔐 Demo Account

A demo login will be prepared for hackathon judges to explore the application.

| Field    | Value                |
| -------- | -------------------- |
| Email    | aniket@gapfinder.ai  |
| Password | demo1234 (or DEMO_PASSWORD) |
| Mode     | Demo student account |

Demo account credentials will be updated before the final submission.

The demo account should contain sample study materials, quiz history, topic diagnosis, and revision progress only if these have been configured in the application.

---

## 📊 Example Diagnosis

Example output generated from a diagnostic assessment:

\`\`\`text
GAPFINDER DIAGNOSTIC REPORT

Subject: Database Management Systems
Assessment: Diagnostic Quiz #1

Overall Score: 58%

TOPIC PERFORMANCE

Normalization
Accuracy: 90%
Status: STRONG

SQL Joins
Accuracy: 60%
Status: MEDIUM

Transactions & ACID
Accuracy: 20%
Status: WEAK

Indexing
Accuracy: 80%
Status: STRONG

PRIMARY KNOWLEDGE GAP

Transactions & ACID Properties

Observed difficulty:

- Confusing isolation and consistency
- Difficulty applying transaction properties
- Incorrect responses to scenario-based questions

Recommended next step:
Review the transaction management section
and complete a focused retest.
\`\`\`

This is an illustrative example, not an actual student result.

---

## 🔒 Privacy & Data Handling

GapFinder processes personal study materials and student performance information.

The project aims to follow these principles:

- Student documents are used for their learning experience.
- AI API credentials are stored on the backend.
- Uploaded documents should not be publicly accessible.
- Student progress should be associated with the correct account.
- Authentication credentials must be securely hashed.
- Documents and student data should not be exposed through public API routes.
- Demo accounts should not contain private student information.

Security and data handling practices will continue to improve as the project evolves.

---

## ⚠️ Limitations

The MVP may have the following limitations:

- AI-generated questions may occasionally be inaccurate.
- Topic mapping may require student correction.
- PDF text extraction may not work correctly on scanned documents.
- Source citations depend on available document metadata.
- Diagnosis accuracy depends on question quality and sufficient attempts.
- Small quiz samples may not fully represent a student's understanding.
- Exam frequency analysis depends on the availability of previous question papers.
- Revision recommendations are educational guidance, not a guarantee of exam performance.
- The quality of explanations depends on retrieved material.

GapFinder is intended to support learning, not replace textbooks, teachers, or independent understanding.

---

## 🔮 Future Scope

GapFinder AI can expand into a more comprehensive personalized learning ecosystem.

### Student Features

- Spaced-repetition learning
- Smart revision reminders
- Flashcard generation
- Additional question types
- Exam countdown and revision scheduling
- Subject-specific learning analytics
- Exportable study reports

### Teacher Features

- Class-wide knowledge gap analytics
- Topic difficulty reports
- Student performance comparison
- Common misconception detection
- Class revision recommendations

### Platform Improvements

- Multi-subject support
- OCR for scanned documents
- Better semantic search
- Advanced retrieval ranking
- LMS integration
- Parent progress views
- Mobile-friendly learning experience

---

## 🏆 Hackathon Problem Statement

**GapFinder AI** is developed in response to the Hackathon PS 2026 problem statement:

### GapFinder AI — Find What the Student Doesn't Know

The project addresses the challenge of students spending time revising topics they already understand while overlooking important knowledge gaps.

Our solution uses AI-powered retrieval, diagnostic assessments, topic-level analysis, and adaptive revision recommendations to make learning more targeted and measurable.

The central idea is:

> A student shouldn't have to know what they don't know. GapFinder should help them discover it.

---

## 👨‍💻 Contributors

**Aniket & Team**

Built with curiosity, teamwork, and a mission to make studying smarter. 🌱

---

## 📄 License

This project is developed for educational and hackathon purposes.

A formal open-source license will be added when the repository is ready for public release.
