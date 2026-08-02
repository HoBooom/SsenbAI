"""Canonical Tech News만 멱등 적재하고 공개 응답 왕복을 검증한다.

전체 curriculum seed를 실행하지 않아 레슨·진도·진단 데이터에는 영향을 주지 않는다.
실행: cd backend && .venv/bin/python scripts/seed_news.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.db import get_sessionmaker
from app.domains.curriculum import service as curriculum_service
from scripts.seed import deep_diff, load_fixtures, public_news_doc, seed_news


async def main() -> None:
    fixtures = load_fixtures()
    expected = public_news_doc(fixtures["news"])
    async with get_sessionmaker()() as db:
        await seed_news(db, fixtures["news"])
        await db.commit()
        actual = await curriculum_service.get_news_doc(db)
    diffs = deep_diff(actual, expected, "news")
    for diff in diffs:
        print(f"DIFF {diff}")
    assert not diffs, f"news 왕복 검증 실패: deep-diff {len(diffs)}건"
    print(f"news seed OK — items={len(actual['items'])}, roundtrip deep-diff=0")


if __name__ == "__main__":
    asyncio.run(main())
