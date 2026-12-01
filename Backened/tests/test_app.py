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

    def test_pdf_upload_with_leading_bytes_and_unicode_name(self):
        import io
        import fitz

        self.client.post(
            "/api/auth/login",
            json={"email": "aniket@gapfinder.ai", "password": "demo1234"},
        )
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), "ACID transactions ensure atomicity, consistency, isolation, and durability.")
        pdf_bytes = b"\xef\xbb\xbf  " + doc.tobytes()
        doc.close()

        response = self.client.post(
            "/api/materials",
            data={
                "file": (io.BytesIO(pdf_bytes), "नोट्स.pdf"),
                "subject": "DBMS",
                "category": "Study Notes",
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 201)
        payload = response.get_json()
        self.assertEqual(payload["material"]["file_type"], "PDF")
        self.assertGreater(payload["chunks_indexed"], 0)

    def test_large_pdf_browser_extracted_pages_ingest(self):
        self.client.post(
            "/api/auth/login",
            json={"email": "aniket@gapfinder.ai", "password": "demo1234"},
        )
        response = self.client.post(
            "/api/materials/text",
            json={
                "title": "Large Textbook",
                "subject": "OS",
                "category": "Textbook",
                "filename": "operating_systems.pdf",
                "file_type": "PDF",
                "pages": [
                    {"page": 1, "text": "Virtual memory decouples logical addresses seen by processes from physical RAM frames."},
                    {"page": 2, "text": "Page faults trigger the operating system kernel to load missing pages from backing store."},
                ],
            },
        )
        self.assertEqual(response.status_code, 201)
        payload = response.get_json()
        self.assertEqual(payload["material"]["file_type"], "PDF")
        self.assertEqual(payload["material"]["page_count"], 2)
        self.assertGreaterEqual(payload["chunks_indexed"], 2)


if __name__ == "__main__":
    unittest.main()
