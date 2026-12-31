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
            "password": (settings.supervisor_password if index == 0 else settings.demo_password).get_secret_value(),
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

    async def test_collaboration(self):
        from io import BytesIO
        from PIL import Image
        from pypdf import PdfWriter
        c = self.client
        worker = await self.login(1)
        await self.login()
        data = dict(title="Evidence", description="QA", assignee_id=worker["id"],
                    deadline="2030-05-01T10:00:00+07:00")
        task = (await c.post("/api/tasks", json=data)).json()
        path = f"/api/tasks/{task['id']}"

        async def workspace():
            response = await c.get(path + "/workspace")
            self.assertEqual(response.status_code, 200)
            return response.json()

        async def post(route, body, code=201):
            response = await c.post(path + route, json=body)
            self.assertEqual(response.status_code, code, response.text)

        await self.login(2)
        self.assertEqual((await c.get(path + "/workspace")).status_code, 403)
        await post("/messages", {"message": "denied"}, 403)
        await self.login(1)
        self.assertEqual((await c.delete(path)).status_code, 403)
        self.assertEqual((await c.patch(path, json={"title": "denied"})).status_code, 403)
        self.assertEqual((await c.post("/api/tasks", json=data)).status_code, 403)
        await post("/messages", {"message": "Testing", "actor_id": 99}, 422)
        await post("/messages", {"message": "Testing"})
        await post("/notes", dict(completed="Design", current="QA", blockers="None"))
        await post("/subtasks", {"title": "Run checks"})
        state = await workspace()
        self.assertEqual(state["events"][-1]["kind"], "Task assigned")
        self.assertEqual(state["events"][-2]["actor"], worker)
        item = path + "/subtasks/" + str(state["subtasks"][0]["id"])
        await c.patch(item, json={"done": True})
        self.assertEqual((await workspace())["percent"], 100)
        self.assertEqual((await c.delete(item)).status_code, 200)
        ext = dict(proposed="2099-05-03T10:00:00+07:00", reason="Need time")
        await post("/extensions", ext)
        await post("/extensions", ext, 409)
        decision = path + "/extensions/" + str((await workspace())["requests"][0]["id"])
        self.assertEqual((await c.patch(decision, json={"decision": "approved"})).status_code, 403)
        await self.login()
        self.assertEqual((await c.patch(decision, json={"decision": "approved"})).status_code, 200)
        self.assertEqual((await c.patch(decision, json={"decision": "rejected"})).status_code, 409)
        self.assertTrue((await workspace())["task"]["deadline"].startswith("2099-05-03"))
        await self.login(1)
        await post("/submissions", {}, 409)
        png = BytesIO()
        Image.new("RGB", (3, 3)).save(png, "PNG")
        upload = path + "/evidence?name=sample.png"
        headers = {"Content-Type": "image/png"}
        for payload, code in [(b"invalid", 422), (b"x"*5242881, 413), (png.getvalue(), 201)]:
            self.assertEqual((await c.post(upload, content=payload, headers=headers)).status_code, code)
        state = await workspace()
        self.assertEqual(state["task"]["review_status"], "not_submitted")
        download = path + "/evidence/" + str(state["files"][0]["id"])
        await post("/submissions", {}, 200)
        review = dict(revision=1, decision="revision_required", comment="Add PDF")
        await post("/reviews", review, 403)
        await self.login(2)
        self.assertEqual((await c.get(download)).status_code, 403)
        await self.login()
        self.assertEqual((await c.get(download)).content, png.getvalue())
        await post("/reviews", review, 200)
        await self.login(1)
        pdf = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(100, 100)
        writer.write(pdf)
        res = await c.post(path+"/evidence?name=test.pdf", content=pdf.getvalue(),
                           headers={"Content-Type":"application/pdf"})
        self.assertEqual(res.status_code, 201)
        await post("/submissions", {}, 200)
        await self.login()
        await post("/reviews", review, 409)
        await post("/reviews", dict(revision=2, decision="approved", comment="OK"), 200)
        final = (await workspace())["task"]
        self.assertEqual(final["status"], "todo")
        self.assertEqual(final["review_status"], "approved")

    async def test_deadline_and_reassignment(self):
        c = self.client
        worker = await self.login(1)
        other = await self.login(2)
        await self.login()
        res = await c.post("/api/tasks", json=dict(
            title="Deadline", description="Test", assignee_id=worker["id"],
            deadline="2031-01-01T09:00:00+07:00"))
        path = "/api/tasks/" + str(res.json()["id"])
        for deadline in ["2031-01-02T12:00:00", "2031-01-02T12:00:00+07:00"]:
            self.assertEqual((await c.patch(path, json={"deadline": deadline})).status_code, 422)
        await self.login(1)
        await c.post(path+"/extensions", json=dict(proposed="2099-01-01T12:00:00Z", reason="QA"))
        key = (await c.get(path+"/workspace")).json()["requests"][0]["id"]
        await self.login()
        self.assertEqual((await c.patch(path+"/extensions/"+str(key), json={"decision":"rejected"})).status_code, 200)
        self.assertEqual((await c.patch(path, json={"assignee_id":other["id"]})).status_code, 200)
        await self.login(1)
        self.assertEqual((await c.get(path+"/workspace")).status_code, 403)
        self.assertEqual((await c.patch(path, json={"status":"done"})).status_code, 403)
        await self.login(2)
        self.assertEqual((await c.get(path+"/workspace")).status_code, 200)
