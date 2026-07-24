"""cell implementations — frameworks{} → implementations[] 이관

계약: _workspace/contracts/notebook-implementations-migration.md §2

cell_variants: framework → stack(varchar 24), role/position/archived 추가,
CHECK를 등록 스택 18종으로 교체, UNIQUE·INDEX 재정의.
user_cell_state: framework → stack + CHECK/UNIQUE 재정의.

Revision ID: 0011
Revises: 0010
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0011"
down_revision: Union[str, None] = "0010"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# 등록 스택 19종 — content-schema §4.0. 이 리비전은 마이그레이션 시점의 스냅샷을
# 고정 보유한다(애플리케이션 상수를 import하면 이후 enum 변경 시 과거 리비전이 흔들린다).
# 'tensorflow'는 보존 전용(신규 저작 금지)이지만 enum에는 등록된다 — 저작 금지는
# 시드의 저작 게이트가 강제하며 DB CHECK는 예외 없는 단일 규칙을 유지한다.
STACKS = (
    "python", "numpy", "pandas", "sql", "matplotlib", "sklearn", "xgboost",
    "pytorch", "torchvision", "transformers", "openai_compat_api", "diffusers",
    "gymnasium", "dockerfile", "yaml", "cli", "onnx", "cpp", "tensorflow",
)
_STACK_IN = ",".join(f"'{s}'" for s in STACKS)

# downgrade 복원 대상 — 구 3종 enum
LEGACY = ("numpy", "pytorch", "tensorflow")
_LEGACY_IN = ",".join(f"'{s}'" for s in LEGACY)


def upgrade() -> None:
    # ---------- cell_variants ----------
    # 1) 구 CHECK를 먼저 떨어뜨린다 — 컬럼 개명 시 CHECK 본문이 자동 추종하지만
    #    구 3종 제약이 남아 있으면 신규 스택 적재가 즉시 거절된다.
    op.drop_constraint("ck_cell_variants_framework", "cell_variants", type_="check")
    op.drop_constraint("uq_cell_variants_cell_id_framework_difficulty", "cell_variants", type_="unique")

    op.alter_column("cell_variants", "framework", type_=sa.String(length=24), existing_nullable=False)
    op.alter_column("cell_variants", "framework", new_column_name="stack")

    # 2) 신규 컬럼 — DEFAULT로 기존 행 자동 백필
    op.add_column("cell_variants", sa.Column("role", sa.String(length=10), nullable=False, server_default=sa.text("'practice'")))
    op.add_column("cell_variants", sa.Column("position", sa.Integer(), nullable=False, server_default=sa.text("0")))
    op.add_column("cell_variants", sa.Column("archived", sa.Boolean(), nullable=False, server_default=sa.text("false")))

    # 3) 기존 행 데이터 마이그레이션 (계약 §2.3.1)
    #    1회성 이관 스크립트이며 애플리케이션 코드가 아니다 — "스택 이름 하드코딩 금지"
    #    제약은 런타임 경로(직렬화·렌더·검증)에 적용된다. 이관 이후의 role/position/
    #    archived는 전적으로 저작 데이터(픽스처)가 결정하며, 시드 재실행이 덮어쓴다.
    op.execute("UPDATE cell_variants SET role = CASE WHEN stack = 'numpy' THEN 'scratch' ELSE 'practice' END")
    op.execute(
        "UPDATE cell_variants SET position = CASE stack "
        "WHEN 'numpy' THEN 0 WHEN 'pytorch' THEN 1 WHEN 'tensorflow' THEN 2 ELSE 0 END"
    )
    op.execute("UPDATE cell_variants SET archived = (stack = 'tensorflow')")

    # 4) 제약·인덱스 재정의 — archived 여부와 무관한 단일 규칙.
    op.create_check_constraint("ck_cell_variants_stack", "cell_variants", f"stack IN ({_STACK_IN})")
    op.create_check_constraint("ck_cell_variants_role", "cell_variants", "role IN ('practice','scratch')")
    op.create_unique_constraint(
        "uq_cell_variants_cell_id_stack_difficulty", "cell_variants", ["cell_id", "stack", "difficulty"]
    )
    op.create_index("ix_cell_variants_cell_id_position", "cell_variants", ["cell_id", "position"])

    # ---------- user_cell_state ----------
    op.drop_constraint("ck_user_cell_state_framework", "user_cell_state", type_="check")
    op.drop_constraint("uq_user_cell_state_user_id_cell_id_framework_difficulty", "user_cell_state", type_="unique")

    op.alter_column("user_cell_state", "framework", type_=sa.String(length=24), existing_nullable=False)
    op.alter_column("user_cell_state", "framework", new_column_name="stack")

    # 진도는 archived 구현으로 기록될 수 없다(검증 프록시가 404) — 여기서는 VALID로 건다.
    op.execute(f"DELETE FROM user_cell_state WHERE stack NOT IN ({_STACK_IN})")
    op.create_check_constraint("ck_user_cell_state_stack", "user_cell_state", f"stack IN ({_STACK_IN})")
    op.create_unique_constraint(
        "uq_user_cell_state_user_id_cell_id_stack_difficulty",
        "user_cell_state",
        ["user_id", "cell_id", "stack", "difficulty"],
    )


def downgrade() -> None:
    """**파괴적** — 개발 전용 경로.

    18종 → 3종으로 되돌리므로 신규 스택 행은 구 CHECK를 통과할 수 없다.
    되돌리기 전에 해당 행을 DELETE한다(데이터 손실). role/position/archived도 소실된다.
    """
    # ---------- user_cell_state ----------
    op.drop_constraint("uq_user_cell_state_user_id_cell_id_stack_difficulty", "user_cell_state", type_="unique")
    op.drop_constraint("ck_user_cell_state_stack", "user_cell_state", type_="check")
    op.execute(f"DELETE FROM user_cell_state WHERE stack NOT IN ({_LEGACY_IN})")  # 파괴적
    op.alter_column("user_cell_state", "stack", new_column_name="framework")
    op.alter_column("user_cell_state", "framework", type_=sa.String(length=20), existing_nullable=False)
    op.create_check_constraint(
        "ck_user_cell_state_framework", "user_cell_state", f"framework IN ({_LEGACY_IN})"
    )
    op.create_unique_constraint(
        "uq_user_cell_state_user_id_cell_id_framework_difficulty",
        "user_cell_state",
        ["user_id", "cell_id", "framework", "difficulty"],
    )

    # ---------- cell_variants ----------
    op.drop_index("ix_cell_variants_cell_id_position", table_name="cell_variants")
    op.drop_constraint("uq_cell_variants_cell_id_stack_difficulty", "cell_variants", type_="unique")
    op.drop_constraint("ck_cell_variants_role", "cell_variants", type_="check")
    op.drop_constraint("ck_cell_variants_stack", "cell_variants", type_="check")
    op.execute(f"DELETE FROM cell_variants WHERE stack NOT IN ({_LEGACY_IN})")  # 파괴적
    op.drop_column("cell_variants", "archived")
    op.drop_column("cell_variants", "position")
    op.drop_column("cell_variants", "role")
    op.alter_column("cell_variants", "stack", new_column_name="framework")
    op.alter_column("cell_variants", "framework", type_=sa.String(length=20), existing_nullable=False)
    op.create_check_constraint(
        "ck_cell_variants_framework", "cell_variants", f"framework IN ({_LEGACY_IN})"
    )
    op.create_unique_constraint(
        "uq_cell_variants_cell_id_framework_difficulty",
        "cell_variants",
        ["cell_id", "framework", "difficulty"],
    )
