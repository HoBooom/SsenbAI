#!/usr/bin/env python3
"""레슨 퀴즈 동기화 — _workspace/content/{track}/{slug}/assessment.json → frontend fixture.

mock 모드는 백엔드 없이 파일만 보고 렌더한다. 레슨 퀴즈를 레슨별 정적 import로 엮으면
아직 저작되지 않은 레슨에서 모듈 해석이 깨지므로(웹팩은 존재하지 않는 경로를 정적으로
해석할 수 없다), **존재하는 파일만 모아 하나의 생성 모듈**로 내보낸다.

생성물: `frontend/src/content/lesson-quizzes.ts`
  export const LESSON_QUIZZES: Record<string, RawQuizItem[]>  // lessonId → items(원본 그대로)

status 필터링은 하지 않는다 — 소비자(`lib/api.ts`)가 백엔드와 같은 규칙으로 거른다
(학습자 = published만). 검수 화면은 전체를 봐야 하므로 여기서 미리 버리면 안 된다.

실행: python3 scripts/sync-assessment-assets.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "_workspace" / "content"
OUT = ROOT / "frontend" / "src" / "content" / "lesson-quizzes.ts"

HEADER = "// 자동 생성 파일 — scripts/sync-assessment-assets.py. 직접 수정 금지.\n"


def main() -> None:
    quizzes: dict[str, list[dict]] = {}
    for path in sorted(SRC.glob("*/*/assessment.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("schema_version") != "assessment.v1":
            print(f"skip {path.relative_to(ROOT)} — schema_version != assessment.v1")
            continue
        lesson_path = path.parent / "lesson.json"
        lesson_id = None
        if lesson_path.is_file():
            lesson_id = json.loads(lesson_path.read_text(encoding="utf-8")).get("lesson_id")
        lesson_id = lesson_id or f"{path.parent.parent.name}.{path.parent.name}"
        items = doc.get("items", [])
        if items:
            quizzes.setdefault(lesson_id, []).extend(items)

    # 레슨 미저작 과목의 선행 저작분 — `assessments/mvp-subjects/*.json`.
    # 레슨 디렉토리가 없어 시드(게이트 19·20)를 통과할 수 없으므로 staging에 머무르지만,
    # 검수는 레슨 저작 전에 끝내야 한다. 항목의 `binds_lesson`(예약 lesson_id)으로 묶는다.
    for path in sorted((SRC / "assessments" / "mvp-subjects").glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("schema_version") != "assessment.v1":
            print(f"skip {path.relative_to(ROOT)} — schema_version != assessment.v1")
            continue
        for item in doc.get("items", []):
            lesson_id = item.get("binds_lesson")
            if not lesson_id:
                print(f"skip {item.get('id')} — binds_lesson 없음(그룹 키 부재)")
                continue
            quizzes.setdefault(lesson_id, []).append(item)

    body = json.dumps(quizzes, ensure_ascii=False, indent=2, sort_keys=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        HEADER
        + "// 레슨 퀴즈 원본(assessment.v1 items) — lessonId → items.\n"
        + "// status 필터는 소비자(lib/api.ts)가 백엔드와 같은 규칙으로 적용한다.\n"
        + "export const LESSON_QUIZZES: Record<string, Record<string, unknown>[]> =\n"
        + f"  {body} as Record<string, Record<string, unknown>[]>;\n",
        encoding="utf-8",
    )
    total = sum(len(v) for v in quizzes.values())
    print(f"synced lesson quizzes — lessons={len(quizzes)}, items={total} → {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
