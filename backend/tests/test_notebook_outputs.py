"""typed 셀 출력 `outputs[]` (계약 _workspace/contracts/notebook-cell-outputs.md).

검증축:
  - **하위호환**: `outputs` 없는 레거시 변형은 직렬화에 키가 나오지 않고 왕복 무손실(D8)
  - **왕복**: typed `outputs`를 가진 변형이 적재→직렬화에서 값·정준 키 순서까지 보존
  - **구조 단언 V17~V24**: 계층 A는 구조만 본다 — 파일시스템 미접근(D9)
  - **잠금**: `outputs`는 인라인 편집 잠금 필드(422 하드 반려)
"""

import copy
import json
from pathlib import Path

import pytest
from sqlalchemy import select

from app.core.config import get_settings
from app.domains.curriculum.models import Lesson, Notebook
from app.domains.curriculum.service import (
    _serialize_notebook,
    get_notebook_doc,
    validate_notebook,
)
from app.domains.curriculum.writer import write_notebook_cells
from scripts.seed import deep_diff
from tests.app_fixtures import client, db_session, login_tokens, test_db  # noqa: F401
from tests.content_fixtures import fixtures, seeded  # noqa: F401

pytestmark = pytest.mark.integration

NB_LESSON = "programming.python-bridge"
NB_TRACK = "programming"
NB_SLUG = "python-bridge"
# 셀 id는 하드코딩하지 않는다 — 재저작으로 id가 바뀌면 테스트가 조용히 StopIteration으로
# 무너진다(test_notebook_edit.py의 현행 실패 원인). 문서에서 첫 코드 셀을 찾아 쓴다.

TYPED_OUTPUTS = [
    {"type": "stream", "text": "epoch 0 loss=2.31\n"},
    {
        "type": "table",
        "columns": ["passenger_count", "trip_distance"],
        "rows": [[1, 2.4], [2, 0.9]],
        "index": ["0", "1"],
        "dtypes": ["int64", "float64"],
        "caption": "2 rows × 2 columns",
        "truncated": {"rows_total": 995},
    },
    {
        "type": "image",
        "src": "cell-sample-plot/pytorch-1.webp",
        "alt": "CIFAR-10 샘플 2×5 격자.",
        "width": 2000,
        "height": 800,
        "source": "src/cell-sample-plot.py",
        "caption": "학습 데이터 앞 10장",
    },
    {
        "type": "error",
        "text": "Traceback (most recent call last):\nValueError: shapes not aligned",
        "ename": "ValueError",
        "evalue": "shapes not aligned",
    },
]


def _notebook(fx, lesson_id=NB_LESSON):
    bundle = next(b for b in fx["content_lessons"] if b["lesson"]["lesson_id"] == lesson_id)
    return copy.deepcopy(bundle["notebook"])


def _code_cell(doc) -> dict:
    return next(c for c in doc["cells"] if c["type"] == "code" and c.get("implementations"))


def _variant(doc, difficulty="easy"):
    impl = _code_cell(doc)["implementations"][0]
    return impl["variants"][difficulty if difficulty in impl["variants"] else "easy"]


def _set_outputs_canonical(doc, outputs) -> dict:
    """`outputs`를 정준 위치(static_output 직후)에 끼운 변형으로 교체하고 doc을 돌려준다.

    파이썬 dict에 그냥 대입하면 키가 맨 뒤(hints 뒤)에 붙어 저작 원문과 순서가 달라진다 —
    바이트 비교의 기준 문서는 계약 §7.1 순서로 만들어야 한다.
    """
    impl = _code_cell(doc)["implementations"][0]
    items = list(impl["variants"]["easy"].items())
    cut = [k for k, _ in items].index("static_output") + 1
    impl["variants"]["easy"] = dict(items[:cut]) | {"outputs": outputs} | dict(items[cut:])
    return doc


def _load_doc() -> dict:
    path = Path(get_settings().content_dir) / NB_TRACK / NB_SLUG / "notebook.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _violations(variant_mutator) -> list[str]:
    """저작 노트북 1변형만 손대고 validate_notebook 위반 목록을 얻는다."""
    doc = _load_doc()
    variant_mutator(_variant(doc))
    return validate_notebook(doc)


# ---------- 하위호환 (레거시 경로) ----------

async def test_legacy_variant_emits_no_outputs_key(db_session, seeded):
    """`outputs` 없는 변형은 직렬화에 키가 없다 — 1037 변형 바이트 불변의 근거."""
    lesson = await db_session.scalar(select(Lesson).where(Lesson.lesson_id == NB_LESSON))
    doc = await get_notebook_doc(db_session, lesson)
    for cell in doc["cells"]:
        for impl in cell.get("implementations", []) + cell.get("archived_implementations", []):
            for var in impl["variants"].values():
                assert "outputs" not in var
                assert isinstance(var["static_output"], str)  # V24 — 완화 없음


async def test_all_authored_notebooks_validate(fixtures):
    """저작된 전 노트북이 V17~V24 추가 후에도 위반 0 (기존 단언 미완화)."""
    for bundle in fixtures["content_lessons"]:
        if bundle["notebook"] is None:
            continue
        assert validate_notebook(bundle["notebook"]) == [], bundle["lesson"]["lesson_id"]


# ---------- 왕복 (typed 경로) ----------

async def test_typed_outputs_roundtrip(db_session, seeded):
    """typed `outputs`가 적재→직렬화에서 값·정준 키 순서까지 보존된다(커밋하지 않음)."""
    lesson = await db_session.scalar(select(Lesson).where(Lesson.lesson_id == NB_LESSON))
    notebook = await db_session.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    doc = _notebook(seeded)
    target_cell = _code_cell(doc)["id"]
    _set_outputs_canonical(doc, copy.deepcopy(TYPED_OUTPUTS))
    assert validate_notebook(doc) == []

    await write_notebook_cells(
        db_session, notebook, track=NB_TRACK, slug=NB_SLUG, cells=doc["cells"]
    )
    await db_session.flush()
    out = await get_notebook_doc(db_session, lesson)

    assert deep_diff(out, doc) == []
    var = _variant(out)
    assert var["outputs"] == TYPED_OUTPUTS
    # 정준 키 순서: … static_output → outputs → reveal_on_complete (§7.1)
    keys = list(var)
    assert keys[keys.index("static_output") + 1] == "outputs"
    assert keys[keys.index("outputs") + 1] == "reveal_on_complete"
    # 나머지 전 변형은 레거시 그대로 — 키 미방출
    others = 0
    for cell in out["cells"]:
        for impl in cell.get("implementations", []) + cell.get("archived_implementations", []):
            for diff, v in impl["variants"].items():
                if cell["id"] == target_cell and diff == "easy" and impl is cell[
                    "implementations"
                ][0]:
                    continue
                assert "outputs" not in v
                others += 1
    assert others > 0

    # git dual-write 바이트 불변 — JSONB가 원소 키를 재정렬(길이,알파벳)해 돌려주므로
    # `_canonical_outputs`가 계약 §2.2 순서로 되돌리지 않으면 여기서 깨진다.
    assert _serialize_notebook(out) == _serialize_notebook(doc)
    assert [list(o) for o in var["outputs"]] == [list(o) for o in TYPED_OUTPUTS]

    await db_session.rollback()  # 픽스처 DB 오염 방지


# ---------- 구조 단언 V17~V23 ----------

@pytest.mark.parametrize(
    "outputs,needle",
    [
        # V17
        ([], "비어있지 않은 배열"),
        # V18
        (["stream"], "객체가 아님"),
        ([{"type": "chart", "text": "x"}], "stream|table|image|error"),
        # V19
        ([{"type": "stream", "text": ""}], "outputs[0].text"),
        ([{"type": "error", "text": "T", "ename": 3}], "outputs[0].ename"),
        # V20
        ([{"type": "table", "columns": [], "rows": []}], "outputs[0].columns"),
        (
            [{"type": "table", "columns": ["a", "b"], "rows": [[1, 2], [3]]}],
            "outputs[0].rows[1]: 열 수 불일치(1 != 2)",
        ),
        (
            [{"type": "table", "columns": ["a"], "rows": [[{"k": 1}]]}],
            "outputs[0].rows[0][0]",
        ),
        # V21
        (
            [{"type": "table", "columns": ["a"], "rows": [[1]], "index": ["0", "1"]}],
            "outputs[0].index: rows와 길이가 같아야 함",
        ),
        (
            [{"type": "table", "columns": ["a"], "rows": [[1]], "dtypes": ["i", "f"]}],
            "outputs[0].dtypes: columns와 길이가 같아야 함",
        ),
        (
            [{"type": "table", "columns": ["a"], "rows": [[1]], "truncated": {"rows_total": -1}}],
            "outputs[0].truncated.rows_total",
        ),
        # 선택 필드는 키 생략이지 null이 아니다(FE·엔진 공통 확정)
        (
            [{"type": "table", "columns": ["a"], "rows": [[1]], "index": None}],
            "outputs[0].index",
        ),
        (
            [{"type": "table", "columns": ["a"], "rows": [[1]], "truncated": None}],
            "outputs[0].truncated",
        ),
        ([{"type": "error", "text": "T", "ename": None}], "outputs[0].ename"),
        # V22 — 경로 안전(상위 참조·확장자)
        (
            [
                {
                    "type": "image",
                    "src": "../../etc/passwd.webp",
                    "alt": "a",
                    "width": 1,
                    "height": 1,
                    "source": "src/x.py",
                }
            ],
            "outputs[0].src: 상대 경로 형식 위반",
        ),
        (
            [
                {
                    "type": "image",
                    "src": "c/x.gif",
                    "alt": "a",
                    "width": 1,
                    "height": 1,
                    "source": "src/x.py",
                }
            ],
            "outputs[0].src: 확장자",
        ),
        (
            [
                {
                    "type": "image",
                    "src": "c/x.webp",
                    "alt": "a",
                    "width": 1,
                    "height": 1,
                    "source": "src/x.ipynb",
                }
            ],
            "outputs[0].source: 확장자",
        ),
        # V23
        (
            [
                {
                    "type": "image",
                    "src": "c/x.webp",
                    "alt": "  ",
                    "width": 1,
                    "height": 1,
                    "source": "src/x.py",
                }
            ],
            "outputs[0].alt",
        ),
        (
            [
                {
                    "type": "image",
                    "src": "c/x.webp",
                    "alt": "a",
                    "width": 0,
                    "height": 1,
                    "source": "src/x.py",
                }
            ],
            "outputs[0].width: 양의 정수 필수",
        ),
        (
            [
                {
                    "type": "image",
                    "src": "c/x.webp",
                    "alt": "a",
                    "width": True,
                    "height": 1,
                    "source": "src/x.py",
                }
            ],
            "outputs[0].width: 양의 정수 필수",
        ),
    ],
)
def test_outputs_violations(outputs, needle):
    def mutate(var):
        var["outputs"] = outputs

    vs = _violations(mutate)
    assert any(needle in x for x in vs), (needle, vs)


def test_valid_typed_outputs_pass():
    def mutate(var):
        var["outputs"] = copy.deepcopy(TYPED_OUTPUTS)

    assert _violations(mutate) == []


def test_validation_does_not_touch_filesystem():
    """D9 — 워킹트리에 없는 이미지·소스를 참조해도 계층 A는 통과한다(발행 게이트 소관)."""

    def mutate(var):
        var["outputs"] = [
            {
                "type": "image",
                "src": "cell-nope/does-not-exist-42.webp",
                "alt": "존재하지 않는 자산",
                "width": 1200,
                "height": 400,
                "source": "src/does-not-exist-42.py",
            }
        ]

    assert _violations(mutate) == []


def test_static_output_still_required_with_outputs():
    """V24 — `outputs`가 있어도 `static_output` 문자열 필수 단언은 완화되지 않는다."""

    def mutate(var):
        var["outputs"] = copy.deepcopy(TYPED_OUTPUTS)
        del var["static_output"]

    assert any("static_output: 문자열 필수" in x for x in _violations(mutate))


# ---------- 잠금 필드 ----------

async def test_outputs_is_locked_field(client, db_session, seeded, tmp_path, monkeypatch):
    """`outputs` 추가 시도는 422 하드 반려 — 편집기 무가드 경로 차단(§6.1 주의)."""
    monkeypatch.setattr(get_settings(), "content_dir", str(tmp_path))
    tokens = await login_tokens(client, "instructor@ssenbai.dev", "ssenbai-dev")
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    doc = _notebook(seeded)
    target_cell = _code_cell(doc)["id"]
    _variant(doc)["outputs"] = copy.deepcopy(TYPED_OUTPUTS)
    res = await client.put(
        f"/lessons/{NB_LESSON}/notebook", json={"notebook": doc}, headers=headers
    )
    assert res.status_code == 422, res.text
    paths = [c["path"] for c in res.json()["error"]["detail"]["changes"]]
    assert f"cells[{target_cell}].implementations[0].variants.easy.outputs" in paths
