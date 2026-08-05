#!/usr/bin/env bash
#
# 운영 DB 반영 — 마이그레이션 + 시드 (docs/배포-체크리스트.md 5단계)
#
# Render 무료·스타터 요금제에는 Shell이 없어 이 두 가지를 로컬에서 돌린다.
# 비밀번호를 명령줄에 적으면 화면에도 남고 ~/.zsh_history에도 남는다. 그래서 이
# 스크립트는 **비밀번호만 가려서 입력받고**, 나머지 접속 정보(호스트·프로젝트 ref)는
# .env.prod-db에 한 번만 저장해 둔다(.gitignore의 `.env.*`에 걸려 커밋되지 않는다).
#
# 사용법:
#   scripts/prod-db.sh              # 마이그레이션 → 시드
#   scripts/prod-db.sh --migrate    # 마이그레이션만
#   scripts/prod-db.sh --seed       # 시드만
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMPLATE_FILE="$ROOT/backend/.env.prod-db"

DO_MIGRATE=1
DO_SEED=1
case "${1:-}" in
  --migrate) DO_SEED=0 ;;
  --seed)    DO_MIGRATE=0 ;;
  "")        ;;
  *) echo "알 수 없는 인자: $1 (--migrate | --seed | 없음)" >&2; exit 2 ;;
esac

# ── 접속 URL 틀 — 비밀번호 자리를 {password}로 비워 둔 문자열 ────────────────────
if [[ -f "$TEMPLATE_FILE" ]]; then
  TEMPLATE="$(<"$TEMPLATE_FILE")"
else
  cat <<'GUIDE'
운영 DB 접속 URL을 한 번만 등록합니다. 비밀번호 자리는 {password}로 비워 주세요.

  예) postgresql+psycopg://postgres.abcd1234:{password}@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres?sslmode=require

Supabase → Project Settings → Database → Connection string → URI에서 가져오고,
앞의 postgresql:// 를 postgresql+psycopg:// 로 바꾸면 됩니다.
GUIDE
  read -r -p "URL 틀: " TEMPLATE
  if [[ "$TEMPLATE" != *"{password}"* ]]; then
    echo "오류: {password} 자리가 없습니다. 비밀번호는 여기 적지 않습니다." >&2
    exit 1
  fi
  printf '%s' "$TEMPLATE" > "$TEMPLATE_FILE"
  chmod 600 "$TEMPLATE_FILE"
  echo "저장했습니다: $TEMPLATE_FILE (비밀번호는 담기지 않습니다)"
fi

# ── 비밀번호 — 화면·히스토리 어디에도 남기지 않는다 ─────────────────────────────
read -r -s -p "DB 비밀번호: " DB_PASSWORD
echo

if [[ -z "$DB_PASSWORD" ]]; then
  echo "오류: 비밀번호가 비어 있습니다." >&2
  exit 1
fi

# 비밀번호에 @ / : ? # 같은 글자가 있으면 URL 구조가 깨진다 — 퍼센트 인코딩한다.
SSENBAI_DATABASE_URL="$(
  DB_PASSWORD="$DB_PASSWORD" TEMPLATE="$TEMPLATE" python3 - <<'PY'
import os
from urllib.parse import quote

print(os.environ["TEMPLATE"].replace("{password}", quote(os.environ["DB_PASSWORD"], safe="")), end="")
PY
)"
export SSENBAI_DATABASE_URL
unset DB_PASSWORD

# 실패해도 셸에 URL이 남지 않게 한다.
cleanup() { unset SSENBAI_DATABASE_URL; }
trap cleanup EXIT

cd "$ROOT/backend"

if [[ "$DO_MIGRATE" == 1 ]]; then
  echo
  echo "── 마이그레이션 ─────────────────────────────"
  .venv/bin/alembic upgrade head
  echo "현재 리비전: $(.venv/bin/alembic current 2>/dev/null | tail -1)"
fi

if [[ "$DO_SEED" == 1 ]]; then
  echo
  echo "── 콘텐츠 시드 ──────────────────────────────"
  .venv/bin/python scripts/seed.py --profile production
fi

echo
echo "완료했습니다."
