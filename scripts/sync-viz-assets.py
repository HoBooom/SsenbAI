#!/usr/bin/env python3
"""시각화 에셋 동기화 — _workspace/content → frontend fixtures.

각 레슨의 visualizations/index.json을 frontend/src/content로 복사하고,
- HTML 에셋(type: interactive|animation|plot)은 mock 모드에서 import 가능한
  assets.ts(문자열 상수)로 생성한다.
  (api 모드는 백엔드 GET /lessons/{id}/visualizations/{viz_id}로 서빙 — 0006 viz_assets)
- frames 에셋(type: "frames", content-schema §6.1 — 프레임 이미지·전환 클립)은
  frontend/public/content/{track}/{slug}/visualizations/frames/ 로 복사한다
  (진짜 이미지 URL로 서빙 — 캐시·lazy 자연 동작, assets.ts 인라인 제외.
   프론트는 VizBundle.assetBaseUrl="/content/{track}/{slug}/visualizations" 기준 상대 해석.
   src/*.py 렌더 소스는 런타임 불필요라 복사하지 않는다).
  대상 frames/ 디렉토리는 복사 전 선삭제해 stale 파일을 정리한다(멱등).
- 셀 출력 이미지(outputs/, contracts/notebook-cell-outputs.md §4·§7.5)는
  frontend/public/content/{track}/{slug}/outputs/ 로 복사한다.
  프론트 `lib/outputs.ts::outputsBase(lessonId)` = "/content/{track}/{slug}/outputs"가
  이 경로의 정본이며, `ImageOutput.src`는 그 아래 상대 경로다.
  frames와 동일 규약: 선삭제 후 복사(멱등), 재현 소스 `src/*.py`는 런타임 불필요라 제외.

실행: python3 scripts/sync-viz-assets.py
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "_workspace" / "content"
DST = ROOT / "frontend" / "src" / "content"
PUB = ROOT / "frontend" / "public" / "content"

HEADER = "// 자동 생성 파일 — scripts/sync-viz-assets.py. 직접 수정 금지.\n"


def sync_outputs(lesson_dir: Path, rel: Path) -> int:
    """{lesson}/outputs/** → public/content/{track}/{slug}/outputs/** (최상위 src/ 제외).

    반환: 복사한 파일 수. 소스에 outputs/가 없으면 대상만 정리하고 0을 반환한다
    (저자가 outputs/를 지우면 public 사본도 따라 사라진다 — frames와 같은 멱등 규약).
    """
    pub_outputs = PUB / rel / "outputs"
    if pub_outputs.exists():
        shutil.rmtree(pub_outputs)
    src_outputs = lesson_dir / "outputs"
    if not src_outputs.is_dir():
        return 0

    def ignore(dir_path: str, names: list[str]) -> set[str]:
        # 재현 소스는 **최상위 outputs/src/**만 제외한다(§4.5 레이아웃). 셀 id가 우연히
        # "src"인 하위 디렉토리까지 지우지 않도록 경로를 비교한다.
        return {"src"} & set(names) if Path(dir_path) == src_outputs else set()

    shutil.copytree(src_outputs, pub_outputs, ignore=ignore)
    return sum(1 for p in pub_outputs.rglob("*") if p.is_file())


def main() -> None:
    count = 0
    for index_path in sorted(SRC.glob("*/*/visualizations/index.json")):
        viz_dir = index_path.parent
        lesson_dir = viz_dir.parent
        rel = lesson_dir.relative_to(SRC)  # {track}/{slug}
        out_dir = DST / rel / "visualizations"
        out_dir.mkdir(parents=True, exist_ok=True)

        index = json.loads(index_path.read_text(encoding="utf-8"))
        (out_dir / "index.json").write_text(
            json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        # html 계열만 assets.ts 인라인 — frames는 이미지라 제외(§6.1)
        assets: dict[str, str] = {}
        n_frames = 0
        for item in index.get("items", []):
            if item.get("type") == "frames":
                n_frames += 1
                continue
            html = (viz_dir / item["asset"]).read_text(encoding="utf-8")
            assets[item["id"]] = html

        ts = HEADER + "export const VIZ_ASSETS: Record<string, string> = " + json.dumps(
            assets, ensure_ascii=False, indent=2
        ) + ";\n"
        (out_dir / "assets.ts").write_text(ts, encoding="utf-8")

        # frames/ → public/ 복사 (선삭제로 stale 정리)
        pub_frames = PUB / rel / "visualizations" / "frames"
        if pub_frames.exists():
            shutil.rmtree(pub_frames)
        src_frames = viz_dir / "frames"
        n_files = 0
        if src_frames.is_dir():
            shutil.copytree(src_frames, pub_frames)
            n_files = sum(1 for p in pub_frames.rglob("*") if p.is_file())

        print(
            f"synced {rel} — {len(assets)} html assets"
            + (f", {n_frames} frames viz ({n_files} files → public)" if n_frames or n_files else "")
        )
        count += 1
    if count == 0:
        print("no visualizations found")

    # outputs/ 는 visualizations/ 유무와 독립이다 — 레슨 디렉토리를 직접 훑는다
    # (셀 출력 이미지만 있고 시각자료가 없는 레슨이 정상적으로 존재할 수 있다).
    out_lessons = out_files = 0
    for lesson_dir in sorted(p for p in SRC.glob("*/*") if p.is_dir()):
        rel = lesson_dir.relative_to(SRC)
        n = sync_outputs(lesson_dir, rel)
        if n:
            out_lessons += 1
            out_files += n
            print(f"synced {rel} — {n} cell output files → public")
    print(
        f"cell outputs: {out_files} files in {out_lessons} lessons"
        if out_files
        else "cell outputs: none yet (outputs/ 디렉토리를 가진 레슨 0개)"
    )


if __name__ == "__main__":
    main()
