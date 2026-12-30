import unittest

import httpx
import jwt
from sqlalchemy.orm import Session

from app.auth import COOKIE, signing_key
from app.db import engine, get_session, settings
from app.main import app
from app.seed import USERS


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        connection = engine.connect()
        self.addCleanup(connection.close)
        transaction = connection.begin()
        self.addCleanup(transaction.rollback)

        def session():
            with Session(connection, join_transaction_mode="create_savepoint") as db:
                yield db

        app.dependency_overrides[get_session] = session
        self.addCleanup(app.dependency_overrides.pop, get_session)
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url=settings.app_origin,
            headers={"Origin": settings.app_origin},
        )
        self.addAsyncCleanup(self.client.aclose)

    async def login(self, index=0):
        response = await self.client.post("/api/auth/login", json={
            "email": USERS[index][1].upper(),
            "password": settings.demo_password.get_secret_value(),
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {"id", "name", "role"})
        self.assertIn("HttpOnly", response.headers["set-cookie"])
        return response.json()

    async def test_session(self):
        c = self.client
        self.assertEqual((await c.get("/api/tasks")).status_code, 401)
        bad = await c.post("/api/auth/login", json={"email": USERS[0][1], "password": "incorrect"})
        self.assertEqual(bad.status_code, 401)
        user = await self.login()
        self.assertEqual((await c.get("/api/auth/me")).json(), user)
        self.assertEqual((await c.post("/api/auth/logout")).status_code, 204)
        self.assertEqual((await c.get("/api/auth/me")).status_code, 401)
        expired = jwt.encode({"sub": str(user["id"]), "exp": 1}, signing_key(), algorithm="HS256")
        for token in (expired, "malformed"):
            c.cookies.set(COOKIE, token, path="/api")
            self.assertEqual((await c.get("/api/users")).status_code, 401)

    async def test_policy(self):
        c = self.client
        self.assertEqual((await c.post("/api/tasks", json={}, headers={"Origin": "https://example.org"})).status_code, 403)
        self.assertEqual((await c.post("/api/tasks", content="{}")).status_code, 415)
        self.assertEqual((await c.post("/api/tasks", json={})).status_code, 401)

    async def test_shared_tasks(self):
        c = self.client
        await self.login()
        users = (await c.get("/api/users")).json()
        self.assertTrue(all(set(u) == {"id", "name", "role"} for u in users))
        data = {"title": " Review ", "description": "Demo", "deadline": "2027-01-15T12:00:00+07:00",
                "assignee_id": users[0]["id"]}
        created = await c.post("/api/tasks", json=data)
        self.assertEqual(created.status_code, 201)
        task = created.json()
        self.assertEqual(task["status"], "todo")
        self.assertEqual(task["title"], "Review")
        url = f"/api/tasks/{task['id']}"
        await self.login(1)
        self.assertIn(task, (await c.get("/api/tasks")).json())
        await self.login()
        for patch in ({}, {"status": None}, {"title": " "}, {"status": "invalid"},
                      {"deadline": "2027-02-29"}, {"assignee_id": 2147483647},
                      {"id": 5}, {"description": "\t"}, {"assignee_id": True}):
            res = await c.patch(url, json=patch)
            self.assertEqual(res.status_code, 422)
            self.assertIn("fields", res.json())
        self.assertEqual((await c.get(url)).json(), task)
        edited = await c.patch(url, json={"assignee_id": users[1]["id"], "title": "Changed"})
        self.assertEqual(edited.json()["assignee"], users[1])
        done = await c.patch(url, json={"status": "done"})
        self.assertEqual(done.json()["title"], "Changed")
        self.assertEqual(done.json()["status"], "done")
        self.assertEqual((await c.delete(url)).status_code, 204)
        self.assertEqual((await c.get(url)).status_code, 404)
