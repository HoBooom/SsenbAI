#!/usr/bin/env python3
"""Check canonical Tech News source links without storing source content.

This is an operational check, not a crawler: it requests only the configured
canonical URLs, reads at most one byte, and never follows page links.
"""

from __future__ import annotations

import argparse
import json
import ssl
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_workspace" / "content" / "news.json"
USER_AGENT = "SsenbAI-NewsLinkCheck/1.0 (+https://ssenbai.dev)"


def check(url: str, timeout: float) -> tuple[str, int | None, str | None]:
    request = Request(
        url,
        headers={"User-Agent": USER_AGENT, "Range": "bytes=0-0"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=timeout, context=ssl.create_default_context()) as response:
            response.read(1)
            return url, response.status, None
    except HTTPError as exc:
        # 401/403/429 commonly mean an official page rejects automated probes;
        # report them distinctly so an operator can open the already-recorded URL.
        return url, exc.code, None
    except (URLError, TimeoutError, OSError) as exc:
        return url, None, str(exc)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=12.0)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    doc = json.loads(SOURCE.read_text(encoding="utf-8"))
    urls = sorted({item["original_url"] for item in doc["items"]})
    failures: list[str] = []
    guarded: list[str] = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(check, url, args.timeout): url for url in urls}
        for future in as_completed(futures):
            url, status, error = future.result()
            if error:
                failures.append(f"ERROR {url} — {error}")
            elif status in {401, 403, 429}:
                guarded.append(f"GUARDED {status} {url}")
            elif status is None or not 200 <= status < 400:
                failures.append(f"HTTP {status} {url}")

    for line in sorted(guarded):
        print(line)
    for line in sorted(failures):
        print(line)
    print(
        f"checked {len(urls)} canonical links — "
        f"reachable={len(urls) - len(guarded) - len(failures)}, "
        f"guarded={len(guarded)}, failed={len(failures)}"
    )
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
