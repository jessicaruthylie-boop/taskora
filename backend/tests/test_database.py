"""Run against the migrated and seeded local development database."""

import unittest
from datetime import datetime, timezone

from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import engine, settings
from app.models import Task, User
from app.seed import USERS


class DatabaseTest(unittest.TestCase):
    def setUp(self):
        self.session = Session(engine)
        self.addCleanup(self.session.close)  # Roll back all uncommitted fixture rows.
        self.users = self.session.scalars(
            select(User).where(User.email.in_([email for _, email in USERS])).order_by(User.email)
        ).all()
        self.assertEqual(len(self.users), len(USERS))
        self.data = dict(title="Sample", description="Test", deadline=datetime.now(timezone.utc),
                         assignee_id=self.users[0].id)

    def test_demo_passwords(self):
        hasher = PasswordHash.recommended()
        for user in self.users:
            self.assertTrue(user.password_hash.startswith("$argon2id$"))
            self.assertTrue(hasher.verify((settings.supervisor_password if user.role == "supervisor" else settings.demo_password).get_secret_value(), user.password_hash))

    def test_task_lifecycle(self):
        task = Task(**self.data)
        self.session.add(task)
        self.session.flush()
        self.assertEqual(task.status, "todo")
        self.assertIs(task.assignee, self.users[0])
        task.assignee = self.users[1]
        task.status = "done"
        self.session.flush()
        self.session.refresh(task)
        self.assertEqual(task.assignee_id, self.users[1].id)
        self.assertEqual(task.status, "done")
        self.session.delete(task)
        self.session.flush()
        self.assertIsNone(self.session.get(Task, task.id))

    def test_invalid_inputs(self):
        for change, code in [
            ({"title": "  "}, "23514"), ({"description": "\t\n"}, "23514"),
            ({"status": "invalid"}, "23514"), ({"assignee_id": -1}, "23503"),
            ({"deadline": None}, "23502"),
        ]:
            with self.subTest(change=change), self.assertRaises(IntegrityError) as error:
                with self.session.begin_nested():
                    self.session.add(Task(**(self.data | change)))
            self.assertEqual(error.exception.orig.sqlstate, code)
