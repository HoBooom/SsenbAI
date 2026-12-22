# SsenbAI

AI 엔지니어를 준비하는 학습자의 부족한 개념을 진단하고, 거기에 맞는 학습을 이어 주는 웹 플랫폼입니다. 현재 서비스 운영은 종료했고, 로컬에서 실행해 볼 수 있습니다.

![SsenbAI](assets/design_v2/images/ssenbai_logo.png)

## 왜 만들었나

생성형 AI 덕분에 코드는 쉽게 얻지만, 그 코드가 왜 맞는지 설명하고 검증하기는 여전히 어렵습니다. SsenbAI는 강의 목록 대신 진단에서 출발해 수학, 모델, 코드가 어떻게 이어지는지 학습하도록 구성했습니다.

## 주요 기능

- **실력 진단:** 문제를 풀면 부족한 개념과 추천 학습을 보여줍니다.
- **학습:** 개념 설명과 실습을 한 화면에 둡니다. 수학, 프로그래밍, 머신러닝, 컴퓨터비전 과목이 있습니다.
- **블록 실습:** 코드 블록을 빈칸에 끼워 넣어 풉니다. 정답은 규칙으로 판정하므로 채점에 GPU나 LLM을 쓰지 않습니다.
- **논문·뉴스:** AI 논문과 소식을 요약해 보여줍니다.
- **관리자 화면:** 콘텐츠 등록과 검수를 관리합니다.

## 구조

```text
Next.js 프론트엔드 ── FastAPI 백엔드 ── PostgreSQL (pgvector)
                          │        └── Redis
                          └── FastAPI 채점 엔진
```

| 폴더 | 내용 |
|---|---|
| `frontend/` | Next.js 15, React 19, TypeScript, Tailwind CSS 4 |
| `backend/` | 인증, 진단, 커리큘럼, 진도, 논문 API (FastAPI, SQLAlchemy) |
| `engine/` | 블록 실습 채점 서비스 |
| `docs/` | 기획서, 기술 명세, 콘텐츠 형식 |
| `_workspace/` | 학습 콘텐츠 원본과 개발 기록 |
| `scripts/` | 콘텐츠 검증, 논문·뉴스 갱신 |

## 실행

Docker, Python 3.12 이상, Node.js가 필요합니다.

```bash
./init.sh          # DB 준비, 예시 데이터 입력, 서버 3개 실행
./init.sh --stop   # DB 컨테이너 종료
```

실행이 끝나면 터미널에 접속 주소가 나옵니다. 로컬 데모 계정은 `init.sh` 상단에 있습니다.

## 문서

[기획서](docs/개발기획서.md) · [기술 명세](docs/개발명세서.md) · [콘텐츠 형식](docs/content-schema.md) · [디자인](design.md)

개발과 콘텐츠 작성에 AI 코딩 에이전트를 활용했으며, 작업 규칙은 `CLAUDE.md`와 `AGENTS.md`에 있습니다.
