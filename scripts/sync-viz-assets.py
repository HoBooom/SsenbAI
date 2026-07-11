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


if __name__ == "__main__":
    main()
