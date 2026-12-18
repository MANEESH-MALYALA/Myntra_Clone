import unittest
from app import app, USERS


class StorefrontTest(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, SECRET_KEY="test-only")
        self.client = app.test_client()

    def submit(self, path, data):
        with self.client.session_transaction() as session:
            session["_csrf_token"] = "test-token"
        return self.client.post(path, data={**data, "_csrf_token": "test-token"})

    def test_csrf_required(self):
        self.assertEqual(self.client.post("/login", data={}).status_code, 400)

    def test_invalid_login(self):
        result = self.submit("/login", {"email": "demo@myntra.com", "password": "incorrect"})
        self.assertEqual(result.status_code, 200)
        with self.client.session_transaction() as session:
            self.assertNotIn("user", session)

    def test_login_rejects_external_redirect(self):
        result = self.submit("/login?next=https://example.com", {"email": "demo@myntra.com", "password": "demo123"})
        self.assertEqual(result.status_code, 302)
        self.assertEqual(result.location, "/")
        self.assertNotIn("password", USERS["demo@myntra.com"])

    def test_logout_requires_post(self):
        self.assertEqual(self.client.get("/logout").status_code, 405)
