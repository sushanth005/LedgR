from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import unittest

from fastapi.testclient import TestClient
from sqlalchemy import inspect, select

from app.main import create_app
from app.schema import customers, sessions

API = "/api/v1"


class StorageTest(unittest.TestCase):
    def test_restart_preserves_session_and_seed_customers(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "ledger.sqlite3"
            app = create_app(path)
            with TestClient(app) as client:
                self.assertEqual(client.get("/api/health").json(), {"status": "ok"})
                demo = client.post(API + "/auth/demo", json={})
                self.assertEqual(demo.status_code, 201, demo.text)
                cookie = client.cookies.get("ledgr_session")
                self.assertIn("HttpOnly", demo.headers["set-cookie"])
                self.assertIn("ledger_entries", inspect(app.state.engine).get_table_names())
                with app.state.engine.connect() as connection:
                    self.assertEqual(connection.exec_driver_sql("PRAGMA foreign_keys").scalar(), 1)
                    self.assertEqual(connection.exec_driver_sql("PRAGMA journal_mode").scalar(), "wal")
                    self.assertNotEqual(connection.scalar(select(sessions.c.token_digest)), cookie)

            restarted = create_app(path)
            with TestClient(restarted) as client:
                client.cookies.set("ledgr_session", cookie)
                self.assertEqual(client.get(API + "/auth/session").json(), demo.json())
                with restarted.state.engine.connect() as connection:
                    self.assertEqual(len(connection.execute(select(customers)).all()), 3)

    def test_parallel_demos_are_isolated(self):
        with TemporaryDirectory() as folder:
            app = create_app(Path(folder) / "ledger.sqlite3")
            with TestClient(app):
                def start_demo(_):
                    response = TestClient(app).post(API + "/auth/demo", json={})
                    self.assertEqual(response.status_code, 201, response.text)
                    return response.json()["business_id"]

                with ThreadPoolExecutor(max_workers=4) as pool:
                    workspaces = set(pool.map(start_demo, range(4)))
                self.assertEqual(len(workspaces), 4)
                with app.state.engine.connect() as connection:
                    self.assertEqual(len(connection.execute(select(customers)).all()), 12)

    def test_auth_register_login_logout_and_csrf(self):
        with TemporaryDirectory() as folder:
            with TestClient(create_app(Path(folder) / "ledger.sqlite3")) as client:
                self.assertEqual(client.get(API + "/auth/session").status_code, 401)
                self.assertEqual(client.post(API + "/auth/demo", json={},
                                             headers={"Origin": "https://unrelated.example"}).status_code, 403)
                record = {"email": "Merchant@example.test", "password": "example password",
                          "display_name": "Sample Owner", "business_name": "Sample Shop", "category": "kirana"}
                registered = client.post(API + "/auth/register", json=record)
                self.assertEqual(registered.status_code, 201, registered.text)
                token = client.cookies.get("ledgr_session")
                self.assertEqual(client.post(API + "/auth/logout").status_code, 204)
                client.cookies.set("ledgr_session", token)
                self.assertEqual(client.get(API + "/auth/session").status_code, 401)
                client.cookies.clear()
                credentials = {"email": "merchant@example.test", "password": "example password"}
                self.assertEqual(client.post(API + "/auth/login", json=credentials).json(), registered.json())
                credentials["password"] = "wrong password"
                self.assertEqual(client.post(API + "/auth/login", json=credentials).status_code, 401)
