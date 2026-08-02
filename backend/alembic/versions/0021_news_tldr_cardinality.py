"""widen Tech News TLDR cardinality from three to three-to-five

Revision ID: 0021
Revises: 0020

0017 originally required exactly three TLDR points. The news.v2 contract later
expanded to three-to-five, but editing an already-applied migration did not
update existing databases. This forward migration repairs both upgraded and
fresh databases without changing the public API shape.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0021"
down_revision: str | None = "0020"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("ck_news_items_tldr_cardinality", "news_items", type_="check")
    op.create_check_constraint(
        "ck_news_items_tldr_cardinality",
        "news_items",
        "cardinality(tldr) BETWEEN 3 AND 5",
    )


def downgrade() -> None:
    # The old schema cannot represent fourth/fifth points. Keep each row and
    # retain its first three points before restoring the narrower constraint.
    op.drop_constraint("ck_news_items_tldr_cardinality", "news_items", type_="check")
    op.execute("UPDATE news_items SET tldr = tldr[1:3] WHERE cardinality(tldr) > 3")
    op.create_check_constraint(
        "ck_news_items_tldr_cardinality",
        "news_items",
        "cardinality(tldr) = 3",
    )
