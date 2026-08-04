#!/usr/bin/env bash
# SsenbAI 원클릭 로컬 실행 스크립트
#
#   ./init.sh          # 인프라(docker) + 마이그레이션 + 시드 + 서버 3종(엔진/백엔드/프론트) 기동
#   ./init.sh --stop   # docker 컨테이너까지 내리고 종료
#
# 서버는 포그라운드로 돌고 Ctrl-C 로 전부 정리된다.
# 포트가 점유돼 있으면 자동으로 다음 포트를 찾고 CORS/API URL도 함께 맞춘다.
#
# 데모 계정: learner@ssenbai.dev / instructor@ssenbai.dev / admin@ssenbai.dev (비번 ssenbai-dev)

set -euo pipefail
cd "$(dirname "$0")"

BOLD=$(tput bold 2>/dev/null || true); RESET=$(tput sgr0 2>/dev/null || true)
log()  { echo "${BOLD}[init]${RESET} $*"; }
fail() { echo "${BOLD}[init] ERROR:${RESET} $*" >&2; exit 1; }

if [[ "${1:-}" == "--stop" ]]; then
  log "docker 컨테이너 정지"
  docker compose down
  exit 0
fi

command -v docker >/dev/null || fail "docker가 필요합니다 (https://docs.docker.com/desktop/)"
command -v python3 >/dev/null || fail "python3가 필요합니다"
command -v npm >/dev/null || fail "npm(Node.js)이 필요합니다"

# ---- 포트 선택 (점유 시 +1 탐색) ----
free_port() {
  local port=$1
  while lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; do port=$((port + 1)); done
  echo "$port"
}
ENGINE_PORT=$(free_port "${ENGINE_PORT:-8100}")
BE_PORT=$(free_port "${BE_PORT:-8000}")
FE_PORT=$(free_port "${FE_PORT:-3000}")

# ---- 1) 인프라: postgres(5433) + redis ----
log "docker compose up -d (postgres:5433, redis)"
docker compose up -d
log "postgres 헬스 대기..."
for i in $(seq 1 30); do
  if docker compose exec -T db pg_isready -U ssenbai -d ssenbai >/dev/null 2>&1; then break; fi
  [[ $i == 30 ]] && fail "postgres가 30초 내에 준비되지 않았습니다 (docker compose logs db)"
  sleep 1
done

# ---- 2) 브랜치별 로컬 DB 선택 (worktree 간 Alembic 충돌 방지) ----
select_local_database() {
  if [[ -n "${SSENBAI_DATABASE_URL:-}" ]]; then
    log "database → 명시된 SSENBAI_DATABASE_URL 사용"
    return
  fi

  local db_name="${SSENBAI_DB_NAME:-}"
  if [[ -z "$db_name" ]]; then
    local branch_name
    branch_name=$(git branch --show-current 2>/dev/null || true)
    if [[ -z "$branch_name" ]]; then
      branch_name="detached_$(git rev-parse --short HEAD 2>/dev/null || echo local)"
    fi

    branch_name=$(printf '%s' "$branch_name" \
      | LC_ALL=C tr '[:upper:]' '[:lower:]' \
      | LC_ALL=C tr -cs 'a-z0-9' '_')
    branch_name="${branch_name#_}"
    branch_name="${branch_name%_}"
    [[ -n "$branch_name" ]] || branch_name="local"
    db_name="ssenbai_${branch_name:0:55}"
  fi

  [[ "$db_name" =~ ^[a-zA-Z_][a-zA-Z0-9_]{0,62}$ ]] \
    || fail "SSENBAI_DB_NAME은 영문자·숫자·밑줄만 사용하고 63자 이하여야 합니다"

  if ! docker compose exec -T db psql -U ssenbai -d postgres -Atqc \
    "SELECT 1 FROM pg_database WHERE datname = '$db_name'" | grep -qx '1'; then
    log "branch database 생성 → $db_name"
    docker compose exec -T db createdb -U ssenbai "$db_name"
  fi

  export SSENBAI_DATABASE_URL="postgresql+psycopg://ssenbai:ssenbai@localhost:5433/$db_name"
  log "database → $db_name (branch-isolated)"
}
select_local_database

# ---- 3) 파이썬 의존성 (없을 때만 설치) ----
setup_venv() {
  local dir=$1
  if [[ ! -x "$dir/.venv/bin/python" ]]; then
    log "$dir: venv 생성 + 의존성 설치 (최초 1회)"
    (cd "$dir" && python3 -m venv .venv && .venv/bin/pip install -q -e ".[dev]")
  fi
}
setup_venv backend
setup_venv engine

# ---- 4) 프론트 의존성 (없을 때만) ----
if [[ ! -d frontend/node_modules ]]; then
  log "frontend: npm install (최초 1회)"
  (cd frontend && npm install --silent)
fi

# ---- 5) 마이그레이션 + 시드 (멱등) ----
log "alembic upgrade head + seed"
(cd backend && .venv/bin/alembic upgrade head >/dev/null && .venv/bin/python scripts/seed.py)

# ---- 6) 서버 기동 ----
PIDS=()
cleanup() {
  echo
  log "서버 종료 중... (docker는 유지 — 내리려면 ./init.sh --stop)"
  for pid in "${PIDS[@]}"; do kill "$pid" 2>/dev/null || true; done
  wait 2>/dev/null || true
}
trap cleanup INT TERM EXIT

log "engine  → http://localhost:$ENGINE_PORT"
(cd engine && .venv/bin/uvicorn app.main:app --port "$ENGINE_PORT" --log-level warning) &
PIDS+=($!)

log "backend → http://localhost:$BE_PORT"
(cd backend && SSENBAI_ENGINE_URL="http://localhost:$ENGINE_PORT" \
  SSENBAI_PAPER_INCLUDE_IN_REVIEW=true \
  SSENBAI_DIAG_INCLUDE_IN_REVIEW=true \
  SSENBAI_CORS_ORIGINS="[\"http://localhost:$FE_PORT\"]" \
  .venv/bin/uvicorn app.main:app --port "$BE_PORT" --log-level warning) &
PIDS+=($!)

# 백엔드 준비 확인
for i in $(seq 1 20); do
  if curl -sf "http://localhost:$BE_PORT/healthz" >/dev/null 2>&1; then break; fi
  [[ $i == 20 ]] && fail "backend가 기동되지 않았습니다"
  sleep 0.5
done

log "frontend → http://localhost:$FE_PORT (api 모드)"
(cd frontend && NEXT_PUBLIC_DATA_SOURCE=api \
  NEXT_PUBLIC_API_BASE_URL="http://localhost:$BE_PORT" \
  npm run dev -- --port "$FE_PORT") &
PIDS+=($!)

sleep 3
echo
log "======================================================"
log "  SsenbAI 개발 환경 준비 완료"
log "  학습자 웹 : http://localhost:$FE_PORT"
log "  Core API  : http://localhost:$BE_PORT/healthz"
log "  검증 엔진 : http://localhost:$ENGINE_PORT/healthz"
log "  데모 계정 : learner@ssenbai.dev / ssenbai-dev"
log "  종료      : Ctrl-C (docker까지 내리기: ./init.sh --stop)"
log "======================================================"
echo

wait
