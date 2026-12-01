# GapFinder AI

> **Stop re-reading everything. Identify your exact blind spots and fix only what you're missing.**

GapFinder AI is a full-stack, RAG-powered study diagnostics platform. Upload syllabi, lecture notes, or multi-megabyte PDFs—GapFinder indexes your material, builds a concept map, generates source-grounded diagnostic quizzes, classifies topic mastery (**Weak / Medium / Strong**), explains concepts with page-level citations, and creates an adaptive revision plan.

**Live App:** [gapfinderai-seven.vercel.app](https://gapfinderai-seven.vercel.app/)

---

## Core Features

* **RAG Material Ingestion (`PDF` & `TXT` + Large PDFs):** Extracts text and page numbers (`PyMuPDF` on the backend for files `<= 4.2 MB`, lazy in-browser `pdfjs-dist` extraction for large textbooks `> 4.2 MB`), chunks content, computes vector embeddings, and maps topics automatically.
* **Diagnostic Quiz Engine:** Generates conceptual MCQs grounded in your uploaded chunks via **Groq LLM**, keeping answer keys strictly on the server until submission.
* **Knowledge Gap Diagnosis:** Scores every topic into **Weak (< 50%)**, **Medium (50%–74%)**, or **Strong (≥ 75%)** with strengths, detected gaps, and next actions.
* **Adaptive Revision Plan & Retesting:** Prioritizes study tasks dynamically by weak accuracy and recalculates priorities as you retest.
* **Page-Cited AI Tutor (`Explain Topic`):** Streams explanations strictly grounded in retrieved document chunks with source page references.
* **Hardened Security:** Server-side session cookies + signed `itsdangerous` Bearer token fallback, `Werkzeug` password hashing, `1024`-byte PDF magic-header validation, `flask-limiter` rate throttling, and OWASP security headers.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | React 19, Vite 6, Recharts, Lucide Icons, `pdfjs-dist`, Vercel AI SDK (`@ai-sdk/react`) |
| **Backend** | Python, Flask 3.1, Flask-SQLAlchemy 3.1, Flask-CORS, Flask-Limiter, PyMuPDF (`fitz`), NumPy |
| **AI & RAG** | Groq SDK (`groq`), Cosine Similarity Retrieval, Deterministic NumPy Embeddings |
| **Database** | Supabase PostgreSQL (`psycopg2-binary`) in production / SQLite in local dev |
| **Deployment** | Unified **Vercel Multi-Service Project** (`Frontend` Vite + `Backened` Flask serverless) |

---

## Architecture & Project Structure

```text
GapfinderAI/
├── Frontend/
│   ├── index.html                  # App entry + cropped tab favicon
│   ├── package.json
│   └── src/
│       ├── api.js                  # Unified fetch client with Bearer token + cookie credentials
│       ├── assets/                 # Logos and palette assets
│       ├── components/             # BrandLogo, NeuralCanvas, Sidebar, Header, AuthModal, QuizModal
│       ├── pages/                  # HomePage, LoginPage, Dashboard, Materials, Diagnosis, StudyPlan, Progress, ExplainTopic, SettingsSupport
│       ├── styles/index.css
│       └── utils/pdfExtract.js     # Lazy client-side PDF text extraction for files > 4.2 MB
│
├── Backened/
│   ├── app.py                      # Flask app factory, DSN normalization, lazy DB init, /api/health
│   ├── security.py                 # Rate limiter, magic-byte file validator, XSS sanitization, OWASP headers
│   ├── requirements.txt
│   ├── models/                     # SQLAlchemy models (User, Document, DocumentChunk, Topic, QuizAttempt, RevisionTask)
│   ├── routes/                     # auth_routes, upload_routes, quiz_routes, diagnosis_routes, study_routes, feedback_routes
│   ├── services/                   # pdf_service, rag_service, quiz_service, diagnosis_service
│   └── tests/                      # API & endpoint test suites (test_app.py, test_endpoints.py)
│
├── vercel.json                     # Vercel multi-service config routing /api/* -> Backened, /* -> Frontend
└── example.env                     # Environment variable template
```

---

## Key Engineering Challenges & How They Were Overcome

| Challenge | Cause | Solution |
| :--- | :--- | :--- |
| **Full-Stack Deployment Without Server Sleep** | Hosting backend separately on free-tier PaaS caused 15-min inactivity shutdowns, while static Vercel routing swallowed `/api/*` calls into `index.html`. | Configured a unified **Vercel Multi-Service** setup in `vercel.json` (`frontend` Vite + `backend` Flask) with WSGI `ApiFallbackMiddleware` so everything runs on one domain without cold spin-down. |
| **Vercel 250 MB Serverless Limit & Read-Only FS** | Installing `sentence-transformers` + PyTorch (> 1.2 GB) broke Vercel's 250 MB bundle cap, and creating local `uploads/` or `database/` crashed with `Errno 30: Read-only file system`. | Used a fast deterministic **NumPy hashed embedding** fallback in `rag_service.py` paired with Groq inference, and routed serverless temp paths safely to `/tmp/`. |
| **Large PDFs (> 4.5 MB) Blocked on Vercel** | Vercel enforces a hard 4.5 MB HTTP body limit (`413`), rejecting larger textbooks; strict byte-0 header checks and `secure_filename` also broke valid/Unicode PDFs. | Built **lazy browser-side PDF extraction** (`pdfjs-dist` in `pdfExtract.js`) so PDFs > `4.2 MB` extract per-page text locally and post compact JSON to `/api/materials/text` while preserving page citations. |
| **Serverless `401 Authentication required` Across Containers** | Multiple Vercel Lambda instances caused mismatched random fallback secrets or dropped cookies across requests. | Implemented deterministic fallback `SECRET_KEY` derivation plus dual authentication (`Flask session` + signed `itsdangerous` `Authorization: Bearer` tokens). |
| **SQLAlchemy 2.1 + Supabase Pooler DSN Errors** | SQLAlchemy 2.1 defaults `postgresql://` to `psycopg` v3 instead of `psycopg2` (`ModuleNotFoundError`), and Supabase/Vercel URLs inject `?supa=base-pooler.x` (`invalid connection option "supa"`). | Normalized `DATABASE_URL` in `app.py` to auto-route to `postgresql+psycopg2://`, strip non-libpq query params (`supa`, `pgbouncer`), enforce `sslmode=require` + `connect_timeout=5`, and initialize DB lazily. |

---

## Local Setup

### Prerequisites
* Python 3.10+
* Node.js (LTS) & npm
* A free [Groq API Key](https://console.groq.com/)

### 1. Backend
```bash
cd Backened
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the root or `Backened/` folder (based on `example.env`):
```env
GROQ_API_KEY=your_groq_api_key
SECRET_KEY=your_64_char_random_hex_secret
FLASK_ENV=development
DATABASE_URL=sqlite:///database/gapfinder.db
```

Start the Flask API (`http://127.0.0.1:5000`):
```bash
python app.py
```

### 2. Frontend
In a separate terminal:
```bash
cd Frontend
npm install
npm run dev
```
Open **`http://localhost:5173`** (Vite automatically proxies `/api/*` to `http://127.0.0.1:5000`).

### 3. Run Endpoint Tests
From the repository root:
```bash
# PowerShell: $env:PYTHONPATH="Backened"; .venv\Scripts\python -m unittest Backened/tests/test_endpoints.py -v
PYTHONPATH=Backened python -m unittest Backened/tests/test_endpoints.py -v
```

---

## Author

**Aniket Singh** — [GitHub @aniketsinghh23](https://github.com/aniketsinghh23)
