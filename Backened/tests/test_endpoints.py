import io
import os
import tempfile
import unittest
import uuid

_TEST_DB = os.path.join(tempfile.gettempdir(), f"gapfinder_endpoints_{uuid.uuid4().hex[:8]}.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB}"
os.environ["UPLOAD_FOLDER"] = os.path.join(tempfile.gettempdir(), "gapfinder_test_uploads")
os.environ.setdefault("GROQ_API_KEY", "")

import fitz
from app import create_app
from security import limiter


class GapFinderAllEndpointsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(TESTING=True)
        limiter.enabled = False

    def setUp(self):
        self.client = self.app.test_client()

    def _login_demo(self):
        res = self.client.post("/api/auth/demo")
        self.assertEqual(res.status_code, 200)
        return res.get_json()["user"]

    def test_01_health_and_middleware_fallbacks(self):
        for path in ("/api/health", "/health"):
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200, f"Failed on {path}")
            self.assertEqual(res.get_json()["status"], "ok")

    def test_02_unauthenticated_protection(self):
        protected = [
            ("GET", "/api/auth/me"),
            ("GET", "/api/materials"),
            ("GET", "/api/topics"),
            ("GET", "/api/diagnosis/dashboard"),
            ("GET", "/api/diagnosis/report"),
            ("GET", "/api/study/plan"),
            ("GET", "/api/study/progress"),
        ]
        for method, path in protected:
            res = self.client.open(path, method=method)
            self.assertEqual(res.status_code, 401, f"Expected 401 for {method} {path}, got {res.status_code}")

    def test_03_auth_register_login_me_patch_logout(self):
        email = "endpoint_tester@gapfinder.ai"
        reg = self.client.post(
            "/api/auth/register",
            json={"name": "Endpoint Tester", "email": email, "password": "Password123!", "program": "CS"},
        )
        self.assertEqual(reg.status_code, 201)
        self.assertEqual(reg.get_json()["user"]["email"], email)

        me = self.client.get("/api/auth/me")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.get_json()["user"]["name"], "Endpoint Tester")

        patch = self.client.patch(
            "/api/auth/me",
            json={"name": "Updated Tester", "program": "AI", "active_course": "DBMS"},
        )
        self.assertEqual(patch.status_code, 200)
        self.assertEqual(patch.get_json()["user"]["name"], "Updated Tester")
        self.assertEqual(patch.get_json()["user"]["active_course"], "DBMS")

        logout = self.client.post("/api/auth/logout")
        self.assertEqual(logout.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

        login = self.client.post("/api/auth/login", json={"email": email, "password": "Password123!"})
        self.assertEqual(login.status_code, 200)

    def test_04_google_oauth_endpoints(self):
        cfg = self.client.get("/api/auth/google/config")
        self.assertEqual(cfg.status_code, 200)
        self.assertIn("configured", cfg.get_json())

        google_start = self.client.get("/api/auth/google")
        self.assertIn(google_start.status_code, (302, 400))

        # Stripped path fallback test (used by Vercel rewrites if /api is stripped)
        google_fallback = self.client.get("/auth/google")
        self.assertIn(google_fallback.status_code, (302, 400))

        # Callback CSRF state mismatch check
        cb = self.client.get("/api/auth/google/callback?state=invalid&code=fake")
        self.assertEqual(cb.status_code, 302)
        self.assertIn("auth_error", cb.headers.get("Location", ""))

        # Token endpoint rejects missing token with 400
        tok_missing = self.client.post("/api/auth/google/token", json={})
        self.assertEqual(tok_missing.status_code, 400)

    def test_05_materials_upload_text_list_topics_delete(self):
        self._login_demo()

        # Upload real PDF
        pdf = fitz.open()
        page = pdf.new_page()
        page.insert_text((72, 72), "B+ Trees keep all keys in sorted leaf nodes for efficient range queries.")
        pdf_bytes = pdf.tobytes()
        pdf.close()

        up_pdf = self.client.post(
            "/api/materials",
            data={"file": (io.BytesIO(pdf_bytes), "btree_notes.pdf"), "subject": "DBMS", "category": "Notes"},
            content_type="multipart/form-data",
        )
        self.assertEqual(up_pdf.status_code, 201)
        doc_id = up_pdf.get_json()["material"]["id"]

        # Reject fake PDF executable
        fake_pdf = self.client.post(
            "/api/materials",
            data={"file": (io.BytesIO(b"MZfakebinary"), "evil.pdf"), "subject": "DBMS"},
            content_type="multipart/form-data",
        )
        self.assertEqual(fake_pdf.status_code, 400)

        # Browser-extracted large PDF pages ingest via /api/materials/text
        up_pages = self.client.post(
            "/api/materials/text",
            json={
                "title": "Operating Systems",
                "subject": "OS",
                "filename": "os_book.pdf",
                "file_type": "PDF",
                "pages": [
                    {"page": 1, "text": "Deadlock requires mutual exclusion, hold and wait, no preemption, and circular wait."},
                    {"page": 2, "text": "Banker's algorithm checks safe sequences before allocating resources."},
                ],
            },
        )
        self.assertEqual(up_pages.status_code, 201)
        self.assertEqual(up_pages.get_json()["material"]["file_type"], "PDF")

        # List materials & topics
        mats = self.client.get("/api/materials")
        self.assertEqual(mats.status_code, 200)
        self.assertGreaterEqual(len(mats.get_json()["materials"]), 2)

        topics = self.client.get("/api/topics")
        self.assertEqual(topics.status_code, 200)
        self.assertIn("by_subject", topics.get_json())

        # Delete material
        dele = self.client.delete(f"/api/materials/{doc_id}")
        self.assertEqual(dele.status_code, 200)
        self.assertEqual(dele.get_json()["deleted"], doc_id)

    def test_06_full_quiz_diagnosis_study_and_feedback_flow(self):
        self._login_demo()

        # Generate quiz
        gen = self.client.post(
            "/api/quiz/generate",
            json={"topic": "Transactions & ACID", "subject": "DBMS", "num_questions": 5},
        )
        self.assertEqual(gen.status_code, 200)
        questions = gen.get_json()["questions"]
        self.assertGreaterEqual(len(questions), 1)
        self.assertNotIn("correct_index", gen.get_data(as_text=True))

        # Submit quiz
        answers = {str(q["id"]): 0 for q in questions}
        sub = self.client.post("/api/quiz/submit", json={"questions": questions, "answers": answers})
        self.assertEqual(sub.status_code, 200)
        self.assertIn("score_percent", sub.get_json())
        self.assertIn("attempt", sub.get_json())

        # Diagnosis dashboard & report
        dash = self.client.get("/api/diagnosis/dashboard")
        self.assertEqual(dash.status_code, 200)
        self.assertIn("knowledge_levels", dash.get_json())
        self.assertIn("performance_topics", dash.get_json())

        rep = self.client.get("/api/diagnosis/report")
        self.assertEqual(rep.status_code, 200)
        self.assertIn("summary", rep.get_json())

        # Study plan, recalculate, toggle
        rec = self.client.post("/api/study/plan/recalculate")
        self.assertEqual(rec.status_code, 200)
        plan = self.client.get("/api/study/plan")
        self.assertEqual(plan.status_code, 200)
        tasks = plan.get_json()["tasks"]
        if tasks:
            tog = self.client.post(f"/api/study/plan/{tasks[0]['id']}/toggle")
            self.assertEqual(tog.status_code, 200)

        # Progress & Explain topic stream
        prog = self.client.get("/api/study/progress")
        self.assertEqual(prog.status_code, 200)
        self.assertIn("distribution", prog.get_json())

        exp = self.client.post("/api/study/explain", json={"query": "What is ACID?", "subject": "DBMS"})
        self.assertEqual(exp.status_code, 200)
        self.assertGreater(len(exp.get_data(as_text=True)), 10)

        # Feedback
        fb = self.client.post(
            "/api/feedback",
            json={"category": "Feature", "subject": "Great app", "message": "Testing feedback endpoint cleanly."},
        )
        self.assertEqual(fb.status_code, 201)
        self.assertTrue(fb.get_json()["success"])

    def test_07_bearer_token_fallback_without_cookies(self):
        res = self.client.post("/api/auth/demo")
        self.assertEqual(res.status_code, 200)
        token = res.get_json().get("token")
        self.assertTrue(token)

        # Fresh client with zero cookies simulates serverless container without session cookie
        cookieless_client = self.app.test_client()
        me = cookieless_client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(me.status_code, 200)

        pdf = fitz.open()
        page = pdf.new_page()
        page.insert_text((72, 72), "Bearer token fallback keeps serverless uploads authenticated.")
        pdf_bytes = pdf.tobytes()
        pdf.close()

        up = cookieless_client.post(
            "/api/materials",
            data={"file": (io.BytesIO(pdf_bytes), "token_test.pdf"), "subject": "Cloud"},
            headers={"Authorization": f"Bearer {token}"},
            content_type="multipart/form-data",
        )
        self.assertEqual(up.status_code, 201)


if __name__ == "__main__":
    unittest.main()
