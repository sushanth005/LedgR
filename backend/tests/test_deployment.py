from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.database import make_engine
from app.main import create_app


class DeploymentTest(TestCase):
    def test_configured_database_never_falls_back_to_sqlite(self):
        for url in ("", "sqlite:///ledger.db", "postgresql:///ledger"):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "DATABASE_URL"):
                make_engine("unused.sqlite3", database_url=url)

    def test_render_requires_database_and_origin(self):
        with patch.dict("os.environ", {"RENDER": "true", "DATABASE_URL": "", "LEDGR_PUBLIC_ORIGIN": ""}):
            with self.assertRaisesRegex(ValueError, "Render requires"):
                create_app()

    def test_exact_origin_preflight(self):
        with TemporaryDirectory() as folder, patch.dict(
            "os.environ", {"LEDGR_PUBLIC_ORIGIN": "https://ledgr.example.test"},
        ):
            with TestClient(create_app(Path(folder) / "cors.sqlite3")) as client:
                headers = {
                    "Origin": "https://ledgr.example.test",
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "Content-Type, Idempotency-Key",
                }
                allowed = client.options("/api/v1/drafts", headers=headers)
                self.assertEqual(allowed.status_code, 200)
                self.assertEqual(allowed.headers["Access-Control-Allow-Origin"], headers["Origin"])
                rejected = client.options("/api/v1/drafts", headers={**headers, "Origin": "https://other.example"})
                self.assertEqual(rejected.status_code, 400)
                self.assertNotIn("Access-Control-Allow-Origin", rejected.headers)
