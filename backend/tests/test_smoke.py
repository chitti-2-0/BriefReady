import os
import sys
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient


class BriefReadySmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory()
        db_path = Path(cls._tmpdir.name) / "test_smoke.db"
        os.environ["DATABASE_URL"] = f"sqlite:///{db_path.as_posix()}"
        os.environ["JWT_SECRET"] = "test-smoke-secret-key-not-for-prod"
        os.environ.setdefault("FRONTEND_ORIGINS", "http://localhost:5173")

        backend_dir = str(Path(__file__).resolve().parents[1])
        if backend_dir not in sys.path:
            sys.path.insert(0, backend_dir)

        from app.main import app  # noqa: E402

        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        from app.main import engine

        engine.dispose()
        cls._tmpdir.cleanup()

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload.get("status"), "ok")
        self.assertEqual(payload.get("service"), "briefready-api")

    def test_auth_workspace_and_brief_flow(self):
        reg = self.client.post(
            "/auth/register",
            json={
                "name": "Smoke Tester",
                "email": "smoke@example.com",
                "password": "password123",
            },
        )
        self.assertEqual(reg.status_code, 200, reg.text)
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        me = self.client.get("/auth/me", headers=headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["email"], "smoke@example.com")

        workspaces = self.client.get("/workspaces", headers=headers)
        self.assertEqual(workspaces.status_code, 200)
        ws_list = workspaces.json()
        self.assertGreaterEqual(len(ws_list), 1)
        wid = ws_list[0]["id"]

        created = self.client.post(
            f"/workspaces/{wid}/briefs",
            headers=headers,
            json={
                "title": "Smoke Test Brief",
                "source_text": "Client wants a launch page in 2 weeks.",
                "content": {"objective": "Launch product page"},
            },
        )
        self.assertEqual(created.status_code, 200, created.text)
        brief = created.json()
        self.assertEqual(brief["title"], "Smoke Test Brief")
        self.assertEqual(brief["status"], "draft")
        self.assertEqual(brief["version"], 1)

        listed = self.client.get(f"/workspaces/{wid}/briefs", headers=headers)
        self.assertEqual(listed.status_code, 200)
        self.assertTrue(any(b["id"] == brief["id"] for b in listed.json()))

        approved = self.client.post(
            f"/briefs/{brief['id']}/status",
            params={"status": "approved"},
            headers=headers,
        )
        self.assertEqual(approved.status_code, 200, approved.text)
        self.assertEqual(approved.json()["status"], "approved")


if __name__ == "__main__":
    unittest.main()
