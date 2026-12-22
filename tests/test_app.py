import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import create_app

class ApiTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, {"LAB_ADMIN_PASSWORD": "test-only-password",
            "LAB_JWT_SECRET": "test-only-secret-aaaaaaaaaaaaaaaaaaaaaaaa",
            "SQLITE_PATH": str(Path(tmp.name) / "test.db"), "DATABASE_URL": ""})
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(create_app())
    def auth(self):
        r = self.client.post("/token", json={"username": "admin", "password": "test-only-password"})
        self.assertEqual(r.status_code, 200)
        return {"Authorization": "Bearer " + r.json()["access_token"]}
    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status":"ok"})
    def test_unauthorized(self):
        self.assertEqual(self.client.get("/incidents").status_code, 401)
        self.assertEqual(self.client.post("/token", json={"username":"admin","password":"wrong"}).status_code, 401)
    def test_create_update_list(self):
        headers = self.auth()
        response = self.client.post("/incidents", headers=headers, json={"title":"Demo API latency","severity":"high"})
        self.assertEqual(response.status_code, 201)
        item = response.json()
        patched = self.client.patch("/incidents/" + item["id"], headers=headers, json={"status":"resolved"})
        self.assertEqual(patched.json()["status"], "resolved")
        self.assertEqual(len(self.client.get("/incidents", headers=headers).json()), 1)
    def test_validation(self):
        headers = self.auth()
        self.assertEqual(self.client.post("/incidents", headers=headers,
            json={"title":"x","severity":"invalid"}).status_code, 422)
        self.assertEqual(self.client.patch("/incidents/absent", headers=headers,
            json={"status":"resolved"}).status_code, 404)
    def test_metrics(self):
        self.client.get("/health")
        self.assertIn('lab_http_requests_total{status="200"} 1', self.client.get("/metrics").text)
