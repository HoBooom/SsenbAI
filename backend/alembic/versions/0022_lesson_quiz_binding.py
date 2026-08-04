"""lesson quiz section binding, concept_check / true_false, hint and viz ref

Revision ID: 0022
Revises: 0021

F-QUIZ-001 — 섹션 점검 문제(계약: _workspace/contracts/decision-section-quiz.md).
assessment.v1은 이미 bound_section을 정의하고 있었으나 적재 계층에 빠져 있어
섹션 바인딩이 DB까지 도달하지 못했다. 그 구멍을 메우고 enum 두 개를 넓힌다.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0022"
down_revision: str | None = "0021"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "diagnostic_items", sa.Column("bound_section", sa.String(length=120), nullable=True)
    )
    op.add_column("diagnostic_items", sa.Column("hint_md", sa.Text(), nullable=True))
    op.add_column(
        "diagnostic_items", sa.Column("viz_ref", sa.String(length=120), nullable=True)
    )

    # concept_check — 기존 6유형은 전부 엔지니어링 판단형이라 "개념을 이해했는가"를
    # 담을 그릇이 없었다(계약 §2-1).
    op.drop_constraint("ck_diagnostic_items_item_type", "diagnostic_items", type_="check")
    op.create_check_constraint(
        "ck_diagnostic_items_item_type",
        "diagnostic_items",
        "item_type IN ('math_model_link','code_reading','data_eval_judgment',"
        "'ai_code_verification','next_prompt_choice','pipeline_judgment','concept_check')",
    )

    # true_false — OX를 2선택지 single_choice로 위장하면 UI가 O/X 렌더를 판단할
    # 계약상 근거가 없다(계약 §2-2).
    op.drop_constraint("ck_diagnostic_items_answer_format", "diagnostic_items", type_="check")
    op.create_check_constraint(
        "ck_diagnostic_items_answer_format",
        "diagnostic_items",
        "answer_format IN ('single_choice','multi_choice','block_placement','true_false')",
    )

    op.create_check_constraint(
        "ck_diagnostic_items_lesson_quiz_binding",
        "diagnostic_items",
        "NOT (usage @> '[\"lesson_quiz\"]'::jsonb) OR bound_section IS NOT NULL",
    )
    op.create_index(
        "ix_diagnostic_items_lesson_section",
        "diagnostic_items",
        ["binds_lesson", "bound_section"],
    )


def downgrade() -> None:
    op.drop_index("ix_diagnostic_items_lesson_section", table_name="diagnostic_items")
    op.drop_constraint(
        "ck_diagnostic_items_lesson_quiz_binding", "diagnostic_items", type_="check"
    )

    # 좁힌 enum으로 되돌리기 전에 표현 불가능해지는 행을 먼저 지운다 —
    # concept_check / true_false 문항은 좁은 스키마에 담을 자리가 없다.
    op.execute(
        "DELETE FROM diagnostic_items "
        "WHERE item_type = 'concept_check' OR answer_format = 'true_false'"
    )
    op.drop_constraint("ck_diagnostic_items_answer_format", "diagnostic_items", type_="check")
    op.create_check_constraint(
        "ck_diagnostic_items_answer_format",
        "diagnostic_items",
        "answer_format IN ('single_choice','multi_choice','block_placement')",
    )
    op.drop_constraint("ck_diagnostic_items_item_type", "diagnostic_items", type_="check")
    op.create_check_constraint(
        "ck_diagnostic_items_item_type",
        "diagnostic_items",
        "item_type IN ('math_model_link','code_reading','data_eval_judgment',"
        "'ai_code_verification','next_prompt_choice','pipeline_judgment')",
    )

    op.drop_column("diagnostic_items", "viz_ref")
    op.drop_column("diagnostic_items", "hint_md")
    op.drop_column("diagnostic_items", "bound_section")
