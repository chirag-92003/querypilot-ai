"""new Db

Revision ID: 403ef92a0479
Revises: 
Create Date: 2026-11-26 17:31:21.398976

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '403ef92a0479'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("employees") as batch_op:
        batch_op.create_unique_constraint(batch_op.f("uq_employees_email"), ["email"])
        batch_op.create_unique_constraint(batch_op.f("uq_employees_user_id"), ["user_id"])
        batch_op.create_foreign_key(
            batch_op.f("fk_employees_project_id_projects"),
            "projects",
            ["project_id"],
            ["id"],
        )
        batch_op.create_foreign_key(
            batch_op.f("fk_employees_dept_id_departments"),
            "departments",
            ["dept_id"],
            ["id"],
        )

    with op.batch_alter_table("users") as batch_op:
        batch_op.create_unique_constraint(batch_op.f("uq_users_email"), ["email"])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_constraint(batch_op.f("uq_users_email"), type_="unique")

    with op.batch_alter_table("employees") as batch_op:
        batch_op.drop_constraint(batch_op.f("fk_employees_dept_id_departments"), type_="foreignkey")
        batch_op.drop_constraint(batch_op.f("fk_employees_project_id_projects"), type_="foreignkey")
        batch_op.drop_constraint(batch_op.f("uq_employees_user_id"), type_="unique")
        batch_op.drop_constraint(batch_op.f("uq_employees_email"), type_="unique")
