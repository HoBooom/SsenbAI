"""stack enum에 seaborn 추가 — CHECK 제약 갱신

프로그래밍 트랙 9장 시각화 절 확장(matplotlib+seaborn 실무)을 위해 등록 스택에 seaborn을 추가한다.
경계면 4곳(backend schemas.Stack · frontend types.ts · engine schemas · DB CHECK)이 일치해야 하므로
cell_variants·user_cell_state의 stack CHECK 제약을 seaborn 포함 목록으로 재정의한다.

Revision ID: 0015
Revises: 0014
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0015"
down_revision: Union[str, None] = "0014"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# 이 리비전 시점의 스택 목록을 고정 보유한다(애플리케이션 상수 import 시 이후 enum 변경이 과거
# 리비전을 흔든다 — 0011 관례 동일). = 0011 목록 + seaborn.
STACKS = (
    "python", "numpy", "pandas", "sql", "matplotlib", "seaborn", "sklearn",
    "xgboost", "pytorch", "torchvision", "transformers", "openai_compat_api",
    "diffusers", "gymnasium", "dockerfile", "yaml", "cli", "onnx", "cpp", "tensorflow",
)
_STACK_IN = ",".join(f"'{s}'" for s in STACKS)
# seaborn 이전(0011) 목록 — downgrade 복원용
PREV = tuple(s for s in STACKS if s != "seaborn")
_PREV_IN = ",".join(f"'{s}'" for s in PREV)


def upgrade() -> None:
    for table in ("cell_variants", "user_cell_state"):
        op.drop_constraint(f"ck_{table}_stack", table, type_="check")
        op.create_check_constraint(f"ck_{table}_stack", table, f"stack IN ({_STACK_IN})")


def downgrade() -> None:
    # seaborn 행이 있으면 CHECK 재생성이 실패하므로 먼저 제거(파괴적 — 0011 관례 동일)
    for table in ("cell_variants", "user_cell_state"):
        op.drop_constraint(f"ck_{table}_stack", table, type_="check")
        op.execute(f"DELETE FROM {table} WHERE stack NOT IN ({_PREV_IN})")
        op.create_check_constraint(f"ck_{table}_stack", table, f"stack IN ({_PREV_IN})")
