"""paper Korean titles and structured four-part TLDR

Revision ID: 0018
Revises: 0017
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0018"
down_revision: str | None = "0017"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("papers", sa.Column("title_ko", sa.Text(), nullable=True))
    op.execute(
        "UPDATE papers SET title_ko = title "
        "WHERE title_ko IS NULL OR btrim(title_ko) = ''"
    )
    op.alter_column("papers", "title_ko", existing_type=sa.Text(), nullable=False)

    # Preserve already-imported review data while moving to the positional
    # problem/approach/result/meaning contract. Fresh imports replace these
    # compatibility values with the authored four-part TLDR.
    op.execute(
        """
        UPDATE paper_issue_items
        SET tldr_lines = CASE jsonb_array_length(tldr_lines)
          WHEN 3 THEN tldr_lines || jsonb_build_array(weekly_rationale)
          WHEN 5 THEN jsonb_build_array(
            tldr_lines->0, tldr_lines->1, tldr_lines->2, tldr_lines->3
          )
          ELSE tldr_lines
        END
        WHERE jsonb_array_length(tldr_lines) IN (3, 5)
        """
    )
    op.drop_constraint(
        "ck_paper_issue_items_tldr_length", "paper_issue_items", type_="check"
    )
    op.create_check_constraint(
        "ck_paper_issue_items_tldr_length",
        "paper_issue_items",
        "jsonb_array_length(tldr_lines) = 4",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_paper_issue_items_tldr_length", "paper_issue_items", type_="check"
    )
    op.create_check_constraint(
        "ck_paper_issue_items_tldr_length",
        "paper_issue_items",
        "jsonb_array_length(tldr_lines) BETWEEN 3 AND 5",
    )
    op.drop_column("papers", "title_ko")
