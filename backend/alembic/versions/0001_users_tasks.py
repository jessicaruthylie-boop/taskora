"""Create shared tasks and assignees."""

from alembic import op
import sqlalchemy as sa

revision = "0001_users_tasks"
down_revision = None


def timestamp(name):
    return sa.Column(name, sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now())


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("email", sa.Text, nullable=False, unique=True),
        sa.Column("password_hash", sa.Text, nullable=False),
        timestamp("created_at"),
    )
    op.create_table(
        "tasks",
        sa.Column("id", sa.Integer, sa.Identity(), primary_key=True),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("status", sa.Text, nullable=False, server_default="todo"),
        sa.Column("deadline", sa.Date, nullable=False),
        sa.Column("assignee_id", sa.Integer, sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        timestamp("created_at"),
        timestamp("updated_at"),
        sa.CheckConstraint("title ~ '[^[:space:]]'", name="task_title_nonblank"),
        sa.CheckConstraint("description ~ '[^[:space:]]'", name="task_description_nonblank"),
        sa.CheckConstraint("status IN ('todo','in_progress','done')", name="task_status_valid"),
    )
    op.create_index("ix_tasks_assignee_id", "tasks", ["assignee_id"])


def downgrade():
    op.drop_table("tasks")
    op.drop_table("users")
