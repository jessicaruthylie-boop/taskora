"""Store professional positions separately from authorization roles."""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"


def upgrade():
    op.add_column("users", sa.Column("position", sa.Text(), nullable=True))
    positions = {
        "supervisor@taskora.com": "Project Manager",
        "jessica@taskora.com": "Frontend Developer",
        "nia@taskora.com": "QA Engineer",
        "raka@taskora.com": "Backend Developer",
    }
    for email, position in positions.items():
        op.get_bind().execute(
            sa.text("UPDATE users SET position=:position WHERE email=:email"),
            {"email": email, "position": position},
        )


def downgrade():
    op.drop_column("users", "position")
