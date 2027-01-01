import unittest
from unittest.mock import MagicMock, patch
from app import app

FORM = {"name": "Synthetic Applicant", "email": "demo@example.invalid", "age": "20", "course": "Demo", "city": "Demo"}

class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_and_invalid_input_do_not_use_external_services(self):
        with patch("app.generate") as ai, patch("app.connect_database") as db:
            self.assertEqual(self.client.get("/").status_code, 200)
            self.assertEqual(self.client.post("/submit", data={}).status_code, 400)
            self.assertEqual(self.client.post("/submit", data={**FORM, "age": "bad"}).status_code, 400)
            ai.assert_not_called()
            db.assert_not_called()

    def test_success_uses_parameterized_insert_and_closes_connection(self):
        conn = MagicMock()
        cursor = conn.cursor.return_value.__enter__.return_value
        with patch("app.generate", return_value="Synthetic reply"), patch("app.connect_database", return_value=conn):
            result = self.client.post("/submit", data=FORM)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.mimetype, "text/plain")
        query, params = cursor.execute.call_args.args
        self.assertIn("VALUES(%s,%s,%s,%s,%s,%s)", query)
        self.assertEqual(params[2], 20)
        conn.close.assert_called_once()
    
    def test_provider_and_database_errors_are_generic(self):
        with patch("app.generate", side_effect=RuntimeError("mock internal detail")):
            response = self.client.post("/submit", data=FORM)
            self.assertEqual(response.status_code, 503)
            self.assertNotIn(b"mock internal detail", response.data)
        with patch("app.generate", return_value="Synthetic reply"), patch("app.connect_database", side_effect=RuntimeError("mock internal detail")):
            response = self.client.post("/submit", data=FORM)
            self.assertEqual(response.status_code, 500)
            self.assertNotIn(b"mock internal detail", response.data)

if __name__ == "__main__":
    unittest.main()
