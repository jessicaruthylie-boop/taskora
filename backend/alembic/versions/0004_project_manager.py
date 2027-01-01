"""Rename the manager role and demo login without replacing users."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def rename(old, new, source, target):
    op.drop_constraint("user_role", "users", type_="check")
    for table in ("users", "task_events"):
        op.execute(
            sa.text(f"UPDATE {table} SET role = :new WHERE role = :old")
            .bindparams(old=old, new=new)
        )
    op.execute(
        sa.text("UPDATE users SET email = :target WHERE email = :source AND role = :role")
        .bindparams(source=source, target=target, role=new)
    )
    op.create_check_constraint("user_role", "users", f"role IN ('{new}', 'member')")


def upgrade():
    rename("supervisor", "project_manager", "supervisor@taskora.com", "projectmanager@taskora.com")


def downgrade():
    rename("project_manager", "supervisor", "projectmanager@taskora.com", "supervisor@taskora.com")
