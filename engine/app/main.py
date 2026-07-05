"""SsenbAI 블록 검증 엔진 — 내부 서비스(Core API만 호출, CORS 불필요).

POST /validate : 결정론 슬롯 매칭 (LLM 0 · 실행 0 · DB/Redis 0)
GET  /healthz  : liveness
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .matcher import validate_content, verify_placement
from .schemas import BlockVerifyResponse, ValidateRequest

app = FastAPI(title="SsenbAI Block Validation Engine", version="0.1.0")


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/validate", response_model=BlockVerifyResponse)
def validate(req: ValidateRequest):
    violations = validate_content(req.variant, req.difficulty)
    if violations:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "CONTENT_INVALID",
                    "message": "; ".join(violations),
                }
            },
        )
    return verify_placement(
        cell_id=req.cell_id,
        difficulty=req.difficulty,
        framework=req.framework,
        variant=req.variant,
        intentional_error=req.intentional_error,
        placements=req.placements,
    )
