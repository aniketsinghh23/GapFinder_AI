import os
import tempfile
import unittest

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.gettempdir(), "gapfinder_test.db")

from app import create_app


class GapFinderApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()

    def test_authentication_is_required(self):
        response = self.client.get("/api/auth/me")
        self.assertEqual(response.status_code, 401)

    def test_login_logout_flow(self):
        response = self.client.post(
            "/api/auth/login",
            json={"email": "aniket@gapfinder.ai", "password": "demo1234"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 200)
        self.assertEqual(self.client.post("/api/auth/logout").status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_quiz_rejects_invalid_count(self):
        self.client.post(
            "/api/auth/login",
            json={"email": "aniket@gapfinder.ai", "password": "demo1234"},
        )
        response = self.client.post("/api/quiz/generate", json={"num_questions": "bad"})
        self.assertEqual(response.status_code, 400)

    def test_quiz_response_has_no_answer_key(self):
        self.client.post(
            "/api/auth/login",
            json={"email": "aniket@gapfinder.ai", "password": "demo1234"},
        )
        response = self.client.post(
            "/api/quiz/generate",
            json={"topic": "Transactions & ACID", "subject": "DBMS", "num_questions": 1},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("correct_index", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
