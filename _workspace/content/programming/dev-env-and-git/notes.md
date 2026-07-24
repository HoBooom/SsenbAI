# notes — programming/dev-env-and-git (3장 개발 환경과 버전 관리)

## 2026-07-19 3장 개념 본문 저작

산출물: `concept.json` 6절 + frames viz 6종(17프레임) + 소스 8개(공용 헬퍼 2개 포함).
`notebook.json`은 스펙 §6에 따라 저작하지 않았다(스키마 블로커).
`lesson.json`의 `metadata.status`만 `draft` → `in_review`로 변경했다.

이 장은 **환경 의존 출력이 가장 많은 장**이라, 트랙 표준 §4의 "환경 의존 출력은 code 블록 금지"가
저작 전반의 기준선이었다. 판단 규칙을 절마다 아래에 남긴다.

### 섹션별 콘텐츠 축 적용/생략

| 절 | ①개념 | ②AI 연결 | ③표기 차이 | ④코드 | ⑤실무 |
|---|---|---|---|---|---|
| 1 venv-and-packages | 인터프리터·site-packages·가상환경·버전 고정 | 마지막 소제목 = 환경 상태를 사실로 붙여 묻기(나쁜/좋은 짝) | 생략 — 수식 없음(트랙 공통) | 1개(ModuleNotFoundError 실측) | 실험 재현·버전에 따른 성능 차이 |
| 2 paths-and-files | 절대/상대경로·작업 폴더·`__file__` 기준점 | 폴더 구조·실행 방식을 붙여 "원하는 성질"까지 요청(나쁜/좋은 짝) | 생략 | 2개(pathlib 조각, cwd 전환 실험) | 노트북→스크립트→서버 이동 시 깨지는 지점 |
| 3 git-basics | 커밋=스냅샷·status/diff·restore/revert | "커밋 후 좁게 요청"(나쁜/좋은 짝), diff 검토 습관 | 생략 | **0개(의도)** — 아래 참조 | AI 수정 전 30초 커밋, 4장 diff 읽기로 연결 |
| 4 data-file-formats | csv 타입 손실·json 중첩/부피·parquet 열 저장 | 생략(형식 판단은 사람 몫 — 억지 대화 금지) | 생략 | 3개(csv 왕복, json 왕복, 크기 비교) | 원천 json → 정제 parquet → 검토 csv 흐름 |
| 5 env-and-secrets | 환경변수·.env·.gitignore·폐기 절차 | 1장 "붙여넣으면 안 되는 정보" 회수 | 생략 | 2개(os.environ, .env 파싱) | 키 마스킹, 노트북 출력 유출, 폐기 우선순위 |
| 6 http-and-api-response | 요청 4요소·상태 코드·응답 층·실패 응답 분기 | 응답 예시를 붙여 파싱 요청(나쁜/좋은 짝) + 검증 포인트 | 생략 | 3개(층 파싱, KeyError 실측, 방어 처리) | 토큰 집계·재시도 대상 구분·예시에서 키 제거 |

- 축 ③(수학 표기 vs 코드 표기)은 6절 모두 생략했다 — 이 장에 수식이 없다. `body.katex`는 전 절 `false`, `formula` 블록 0개(트랙 표준 §3).
- 한 줄 정리: 1·2·4·5·6절 각 2개, 3절 3개(소제목 4개 이상 절의 3개 허용 — 스펙 §8-5).
- `### 흔한 오해`는 오해가 실재하는 1~5절에만 뒀다. 6절은 장 전체를 닫는 자리라 마무리로 바로 갔다.

### 환경 의존 출력 처리 — 이 장의 핵심 판단

code 블록으로 **실행 검증한 것**(실측 일치): `pathlib` 경로 조작, `os.chdir` 작업 폴더 전환,
csv/json 읽고 쓰기·크기 비교, `os.environ` 읽기, `.env` 수동 파싱, JSON 응답 파싱.
전부 코드 안에서 임시 폴더·파일을 먼저 만들어 자기완결로 구성했고 외부 파일·네트워크 의존은 없다.

text 블록의 fenced code(예시 표기)로 뺀 것:
- `python -m venv` · `activate` · `pip install` · `pip freeze`(1절)
- `git init/add/commit/log/status/diff/restore/revert`와 그 출력(3절)
- `df.to_parquet` · `pd.read_parquet`(4절 — venv에 pandas·pyarrow 미설치이기도 하고, 엔진 의존이라 출력이 환경에 따라 다름)
- `requests.post` 호출(6절 — 네트워크·유효 키 필요)
- `.env` · `.gitignore` 파일 내용(5절)

버전·해시는 전부 일반화했다: `requirements.txt` 예시는 `numpy==x.y.z`, git 커밋 식별자는
`abc1234`·`def5678`·`9a1b2c3`(프레임과 본문 동일 문자열). 타임스탬프는 등장시키지 않았다.

**3절 code 블록 0개는 의도된 설계다.** git은 출력 전부가 저장소 상태·설정·버전에 의존해
"실측 일치"가 성립하지 않는다. 대신 커밋 그래프 frames로 구조를 보이고, 명령·출력은
fenced 예시로 두되 "골격만 봐 달라"고 문맥에서 밝혔다. 트랙 표준 §3(개념 전용 절의 visual 허용 폭)과
§7(git·환경 절은 실습 셀 금지)에 정합한다.

### 시각자료 — 난점 → 표현 → 상태

난점 스캔에서 6절을 훑어 "그림이 있어야 명확해지는 지점"을 골랐다. 결과적으로 6개 절 모두에
1개씩 배치됐는데, 기계 배치가 아니라 이 장의 소재가 **구조·비교·흐름**(§6 표현 매핑의 정중앙)에
몰려 있기 때문이다. 반대로 code 블록으로 이미 대비가 드러나는 지점(csv 타입 손실, 환경변수 마스킹,
방어적 파싱)에는 추가로 만들지 않았다.

1. **`venv-isolation-states`** (1절, 3상태) — 난점: "패키지는 컴퓨터에 깔린다"는 심상 탓에
   프로젝트별 버전 요구와 환경 오류의 인과가 안 이어진다. 표현: 박스-화살표.
   `shared`(공유 → 나중 설치가 이김) → `isolated`(프로젝트별 `.venv`) → `pinned`(고정 파일로 재현).
2. **`cwd-resolution-states`** (2절, 3상태) — 난점: 상대경로가 "장소"가 아니라 "작업 폴더 + 경로"
   계산이라는 점. 표현: 폴더 트리 + 해석 결과. `tree` → `from-project`(exists=True) →
   `from-notebooks`(exists=False). 본문 code 블록의 `project`/`notebooks` 구조와 동일하고
   프레임의 에러 문구도 실측 메시지와 같다.
3. **`git-safety-net-states`** (3절, 3상태) — 난점: 커밋이 "변경 목록"으로 오해되고, 되돌리기가
   마법처럼 보인다. 표현: 커밋 그래프(실제 셸 캡처 금지 — vizstyle 렌더).
   `commits`(스냅샷 사슬 + HEAD) → `dirty`(작업본과 마지막 커밋의 차이 = diff) →
   `choose`(버리기 vs 새 커밋). code 0개 절이라 이 그림이 설명의 축이다.
4. **`file-format-layout-states`** (4절, 3상태) — 난점: csv/parquet 차이가 "글자냐 이진이냐"로만
   이해되고 열 선택 읽기의 이점이 안 붙는다. 표현: 격자 + 디스크 배치 스트립.
   `row` → `column` → `scan`(csv는 전체 스캔, parquet은 한 블록). 격자 값은 본문 `samples.csv`
   3행(`1/spam/0.92`…)과 동일.
5. **`secret-flow-states`** (5절, 2상태) — 난점: "키를 코드에 쓰지 마라"의 이유가 구조로 안 보인다.
   표현: 박스-화살표. `hardcoded`(코드→커밋→공유 저장소, 정상 동작만으로 유출) vs
   `injected`(`.env`는 무시, 저장소엔 `.env.example`).
6. **`api-response-layers-states`** (6절, 3상태) — 난점: 중첩 응답에서 값의 층을 세는 것과,
   실패 응답이 **다른 모양**이라는 점. 표현: 중첩 상자.
   `shape` → `path`(네 걸음) → `guard`(choices 없음 → KeyError). 상자 안 키·값은 본문
   `resp_001`/`resp_002` code 블록과 동일 문자열.

**한 viz를 두 소제목에서 쓰는 처리**: 6절은 `shape`·`path`를 "층 읽기" 소제목의 visual 블록에서
해설하고, `guard` 상태는 다음 소제목의 코드 해설에서 버튼 라벨로 다시 부른다. 3절도 visual 블록은
1개이고 `dirty`·`choose` 상태를 뒤 소제목에서 라벨로 회수한다 — 같은 viz id를 visual 블록으로
두 번 참조하는 것은 피했다(렌더러 계약 확인 전이라 보수적으로).

디자인: 전 프레임 vizstyle 팔레트(DESIGN.md 상수), **프레임 내 한글 0**, 각진 Rectangle,
다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용). 고정폭은 DejaVu Sans Mono, 라벨은 DejaVu Sans.
공용 헬퍼는 `src/textframe.py`(4장에서 복사) + 신규 `src/diagram.py`(박스·화살표·패널·X 표시).
`diagram.py`는 이 트랙의 박스-화살표 소재(환경·파이프라인·흐름)가 반복되므로 다른 장에서 재사용 가능하다.

렌더 후 **17프레임 전부 Read로 열어 자가 검수**했다. 수정한 것: `system python` 라벨/목록 겹침(→ `panel` 헬퍼 신설),
`HEAD`와 `last commit` 라벨 중첩, `choose` 상태의 산문과 상자 충돌, `scan` 상태 두 번째 스트립이
프레임 경계를 넘던 문제, `column` 상태 설명문 우측 넘침, `from-notebooks`의 X 마커 위치.

### code 블록 static_output 검증

11개 블록 전부를 `tools/viz/.venv/bin/python`(Python 3.13.3)으로 **빌드 시점에 실제 실행**해
출력을 받아 넣었다. 저작 순서가 "코드 작성 → 실행 → 출력 붙여넣기"가 아니라
빌더가 실행 결과를 그대로 채우는 방식이라 문자 단위 불일치가 원천적으로 발생하지 않는다.

```
[PASS] venv-and-packages     / train_model.py (ModuleNotFoundError)
[PASS] paths-and-files       / pathlib 조각
[PASS] paths-and-files       / 작업 폴더 전환 + FileNotFoundError 메시지
[PASS] data-file-formats     / csv 왕복 (타입 str)
[PASS] data-file-formats     / json 왕복 (int·list 보존)
[PASS] data-file-formats     / 파일 크기 비교 (13,906 vs 43,890 bytes)
[PASS] env-and-secrets       / os.environ 읽기·마스킹·KeyError
[PASS] env-and-secrets       / .env 수동 파싱 (BATCH_SIZE = '32' str)
[PASS] http-and-api-response / 응답 층 파싱 (토큰 합계 44)
[PASS] http-and-api-response / parse_response.py (KeyError: 'choices')
[PASS] http-and-api-response / 실패·빈 응답 방어 처리
```

traceback은 지어내지 않았다 — 실제로 그 에러를 내는 최소 스크립트를 실행해 받아왔다.

**경로 일반화(스펙 §8-1 적용):** `__main__` 절대경로 → `/home/user/project/{name}.py`.
표준 라이브러리 경로 치환 규칙도 빌더에 넣어 뒀으나 이번 장에서는 해당 프레임이 나오지 않았다.
행 번호·앵커·메시지는 실측 그대로다.

**파이썬 버전 의존 항목(3.13.3 기준):**
- `parse_response.py`의 `~~~~~~~~^^^^^^^^`·`~~~~~~~~^^^^^^^^^^^` 앵커는 3.11+ 동작이다.
- `import_error`의 traceback에는 앵커가 없다 — 문제 표현식(`import lightgbm`)이 줄 전체를
  덮는 경우 앵커가 생략되는 정상 동작이며 누락이 아니다(스펙 §8-2).
- `file_size`의 바이트 수는 파이썬 버전과 무관하지만 `json.dumps` 기본 구분자에 의존한다.
  값이 바뀌면 4절 "세 배가 넘습니다" 서술도 함께 갱신해야 한다.

### 판단이 필요했던 지점

1. **3절 code 블록 0개.** git 출력은 전부 환경 의존이라 실측 일치가 불가능하다. "코드 없는 절"을
   허용하는 근거는 트랙 표준 §3·§7에 있지만, 개념 전용 레슨에서 code 0개 절이 나온 첫 사례다.
   대신 시각자료 1개(3상태) + fenced 예시 5묶음으로 밀도를 유지했다. 검수에서 이 판단을 확정해 주면
   좋겠다(향후 10장 리뷰형 절에도 같은 상황이 온다).
2. **pandas·pyarrow가 `tools/viz/.venv`에 없다.** 4절 parquet은 code 블록으로 실증할 수 없어
   text 블록의 pandas 예시 + frames(배치 대비)로 구성했다. 대신 csv/json은 표준 라이브러리로
   전부 실측했고, "왜 parquet인가"의 근거가 되는 크기 차이는 csv vs json 실측으로 대체했다.
   6·7·9장(pandas 본진) 저작 전에는 검증용 venv에 pandas·pyarrow가 필요하다 — 리더 확인 요청.
3. **같은 viz를 두 소제목에서 참조하는 문제.** 위 "시각자료" 절에 적은 대로 visual 블록은 viz당
   1개로 제한하고 뒤 소제목에서는 상태 라벨로 회수했다. 렌더러가 동일 viz id의 복수 visual 블록을
   허용하는지 확인되면, 3절은 소제목마다 상태를 하나씩 붙이는 편이 [시각→설명] 리듬에 낫다.
4. **AI 대화 예시 4개(1·2·3·6절).** 4절은 형식 선택이 데이터 성격에 달린 사람의 판단이라, 6절은
   이미 대화가 있어, 5절은 보안 절차라 대화를 억지로 넣지 않았다. 모든 짝에서 "무엇이 추가됐는지"를
   해설 블록으로 분리해 짚었고(요청/응답/해설 독립 블록 — 스펙 §8-3), 의도적 오류를 심은 AI 응답
   예시는 이 장에 없다(응답 예시 자체를 싣지 않았다 — 요청 설계가 소재라서).
5. **나선 연결.** 3절에서 diff를 소개하되 "자세히 읽는 법은 4장"이라 명시해 4장 `reading-diffs`와
   중복되지 않게 했다. 5절은 1장 "붙여넣으면 안 되는 정보"를, 6절은 4절 json 중첩과 4장 traceback
   읽기를 각각 1문장으로 회수한다. 6절 마무리에서 2~5절을 한 문단으로 묶어 장을 닫았다.
6. **수학 트랙 중복 없음.** 이 장은 수식·shape·부동소수점을 다루지 않는다.
7. **`framework` 값은 전 블록 `"python"`**(스펙 §8-4). 표준 라이브러리만 쓴다.

### 재현 커맨드

```bash
# concept.json 재생성 (code 실행 → static_output 자동 채움)
tools/viz/.venv/bin/python <scratchpad>/build_ch3.py

# 시각자료 렌더 (src 디렉토리에서 실행 — textframe/diagram import 때문)
cd _workspace/content/programming/dev-env-and-git/visualizations/src
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python venv-isolation-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python cwd-resolution-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python git-safety-net-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python file-format-layout-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python secret-flow-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python api-response-layers-states.py
```

`scripts/sync-viz-assets.py`는 담당 디렉토리 밖 산출물을 건드리므로 실행하지 않았다(스펙 §6 — 리더 일괄).

---

## 실습 노트북(notebook.json) 저작 기록 — 2026-07-19

### 실습을 4절로 한정한 사유

트랙 표준 §7 "부분 실습" 유형에 따라 **4절(csv/json/parquet)만** 셀로 저작했다. 나머지 5개 절은
전부 환경 의존이라 블록 배치형 실습이 성립하지 않는다.

- 1절 가상환경·2절 경로 — `pip install`·`cwd`는 실행 머신마다 출력이 달라 `static_output` 실측
  일치가 불가능하다(트랙 표준 §4 "환경 의존 출력은 code 블록 금지"의 노트북 대응).
- 3절 git — 커밋 해시·타임스탬프가 매 실행 달라진다. 판단 훈련은 assessment 소관.
- 5절 비밀값 — 실습으로 만들면 학습자에게 키 취급 코드를 타이핑시키는 꼴이 된다.
- 6절 HTTP/API — 네트워크 의존. 응답 구조 읽기는 4절 json 셀이 대신 커버한다.

parquet은 `tools/viz/.venv`에 pandas·pyarrow가 없어 실측 불가(위 판단 지점 2와 동일 제약)이므로
셀 소재에서 제외하고, **표준 라이브러리만으로 성립하는 jsonl↔csv 축**으로 노트북을 구성했다.

### 셀 구성

markdown 3 + code 4. 전 code 셀 `stack: python` / `role: practice` / 3변형(easy·medium·hard).

| 셀 | 학습 목표 |
|---|---|
| `cell-write-jsonl` | 중첩 구조 로그를 한 줄 한 레코드(jsonl)로 저장 |
| `cell-read-filter` | 줄 단위로 되살리고 json이 int·list 타입을 보존했음을 확인 |
| `cell-flatten-csv` | 중첩·리스트를 평탄한 열로 눕혀 csv 저장 |
| `cell-restore-types` | csv 문자열 값을 원래 타입으로 복원, 왕복 대조로 잃은 구조 확인 |

부분 실습 유형이지만 4셀이 하나의 서사(저장→읽기→변환→검증)로 이어지므로 **연속성 규칙을 자발적으로
적용**했다: import·데이터 생성·임시 폴더는 첫 셀에 모으고, 이후 셀은 `loaded`·`work`·`csv_path`를
이어받는다. markdown 접착 셀 2개를 장면 전환(→csv, →왕복 검증) 지점에 넣었다.

### 좌우 중복 회피

좌측 4절 code 블록 3개는 (a) spam/ham 샘플 csv 쓰기·타입 손실 관찰, (b) 단일 record json
dumps/loads, (c) csv vs json 파일 크기 비교다. 우측은 **데이터도 과제도 다르다** — 추천 모델
요청 로그(`req_id`/`latency_ms`/중첩 `user`/리스트 `tags`)를 소재로, 좌측에 없는 **jsonl 줄 단위
포맷·평탄화(flatten)·타입 복원(restore)·왕복 일치 검증**을 다룬다. 크기 비교는 좌측 소유라 우측에서
반복하지 않았다. 자동 대조 결과 겹치는 substantive 라인 0줄이며, `from pathlib import Path`·
`w.writeheader()` 두 줄만 회피 불가능한 표준 라이브러리 관용구로 겹친다(검증 스크립트에서 명시적 제외).

### 난이도 설계

- easy 1슬롯 — 각 셀의 핵심 한 줄만 비운다(jsonl write / 줄 단위 loads / `"|".join` / `int()` 복원).
- medium 2슬롯 + 오답 2개. distractor는 전부 **그럴듯한 오개념**이다:
  `json.dump(events, f)`(jsonl 대신 배열 한 덩어리), `int(e["latency_ms"])`(json이 이미 타입을
  보존했는데 습관적 캐스팅), `"tags": e["tags"]`(리스트를 csv 칸에 그대로 → `"['cache_miss']"` 오염),
  `csv.writer(f)`(dict 행에 부적합), `float(...)`(원본 int와 왕복 불일치),
  `r["tags"].split("|")`(빈 문자열 행 r-103에서 `['']`이 나오는 조용한 버그).
- hard 4~5블록, 각 블록 최소 1행의 의미 단위(import / 데이터 / 경로 준비 / with 블록 / 출력).
  딕셔너리 항목·인자 단위 분해는 하지 않았다(스펙 §11-3).

### 검증

```bash
# 연속 실행 + 블록 정합 + distractor + 스택 enum + 좌우 중복 일괄 검증
python3 <scratchpad>/nb/validate.py        # ERRORS: 0
# static_output 원본 실측 (4셀 이어붙인 단일 스크립트)
tools/viz/.venv/bin/python <scratchpad>/nb/all.py
```

검증 항목: JSON 유효성 / easy·medium `blocks == [s.answer for s in slots]` / hard는 슬롯 1개
`answer == full_solution` + 블록이 순서대로·비중첩 등장하고 블록 밖 잔여물이 공백뿐 / 전 슬롯 정답의
`full_solution.count(answer) == 1`(앵커 불변식) / medium만 distractors, 개수 == 정답 블록 수 /
distractor가 `full_solution`에 등장하지 않음 / hints 관례(easy=슬롯 수, medium=1, hard=없음) /
`reveal_on_complete` easy=false·medium·hard=true / 스택 enum(`python`, tensorflow 미사용) /
4셀 이어붙여 1회 실행 성공 + 각 셀 `static_output`이 그 연속 실행 stdout에 문자 단위로 포함.

탭 병기 셀 없음(구현 전부 1개). 의도적 에러 셀 없음 — 에러 소재는 4장 소관이다.


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | 가상환경과 패키지 — 왜 환경 오류가 생기는가 (`venv-and-packages`) | — (실습 없음) |
| 2 | 경로와 파일 — 상대경로, 절대경로, 작업 폴더 (`paths-and-files`) | — (실습 없음) |
| 3 | git 기초 — 스냅샷·되돌리기·diff, AI가 바꾼 코드의 안전망 (`git-basics`) | — (실습 없음) |
| 4 | csv, json, parquet — 데이터 파일의 역할 차이 (`data-file-formats`) | `cell-intro` · `cell-write-jsonl` · `cell-read-filter` · `md-to-csv` · `cell-flatten-csv` · `md-roundtrip` · `cell-restore-types` |
| 5 | .env와 비밀값 — API 키를 안전하게 다루기 (`env-and-secrets`) | — (실습 없음) |
| 6 | 실무 — HTTP와 API 응답, 요청 결과의 모양에서 필요한 데이터 구조 읽기 (`http-and-api-response`) | — (실습 없음) |

### 판단이 필요했던 지점

- **부분 실습 레슨이다.** 노트북 7셀 전부가 jsonl→csv 왕복(중첩 구조 평탄화, 타입 복원)이라 4절 `data-file-formats` 하나에만 바인딩했다. 1·3·5·6절(가상환경·git·비밀값·HTTP)은 노트북에 대응 실습이 없어 `binds_cells`를 넣지 않았다(빈 배열 아님, 계약 §1).
- 2절 `paths-and-files`에 붙일지 검토했다 — 셀들이 임시 폴더에 파일을 만들기는 한다. 그러나 각 셀의 `learning_objective`는 경로 해석이 아니라 **형식별 표현력 차이**(json은 타입·중첩 보존, csv는 한 칸 한 값)이므로 4절로 통일했다. 셀을 쪼개 2절에 나눠 붙이는 것은 `notebook.json` 수정에 해당해 계약 §5로 금지된다.


---

# 2026-07-20 — 3장 전면 재저작 (개선본 v2 학습자료 이관, prog-v2-spec)

새 학습자료(`ssenbai_학습자료/프로그래밍.데이터 for 인공지능/03_개발_환경과_버전_관리/3.1~3.6.md`)로
`concept.json`·`notebook.json`을 **전면 교체**했다. 위 2026-07-19 저작분(개념 전용 + 4절만 부분 실습)의
기록은 이력으로 남기되, 현재 산출물의 계약은 이 절이 정본이다.

## 산출물 요약

| 절 | section_id | concept 블록(소제목/visual/code) | 노트북 셀(code/markdown) |
|---|---|---|---|
| 3.1 가상환경과 패키지 | `venv-and-packages` | 30 (5 / 1 / 0) | 8 (3 / 5) |
| 3.2 경로와 파일 | `paths-and-files` | 28 (4 / 1 / 1) | 8 (2 / 6) |
| 3.3 git 기초 | `git-basics` | 40 (5 / 1 / 0) | 9 (3 / 6) |
| 3.4 csv·json·parquet | `data-file-formats` | 30 (5 / 1 / 0) | 9 (3 / 6) |
| 3.5 .env와 비밀값 | `env-and-secrets` | 39 (5 / 1 / 1) | 10 (3 / 7) |
| 3.6 HTTP와 API 응답 | `http-and-api-response` | 36 (5 / 1 / 0) | 11 (4 / 7) |

- 노트북 총 55셀(code 18 · markdown 37), 변형 54개(18 × easy/medium/hard).
- 섹션 id·순서는 `curriculum.json`의 `sub_topics[].section_id`를 그대로 사용(변경 없음).
- 전 절이 자기 절의 셀만 바인딩(`binds_cells` 합집합 == 노트북 전 셀, 누락·중복 0).
- 스택은 전 셀 `python`, `role: practice`, 구현 1개(탭 병기 없음).

## 이 장의 핵심 판단 — 환경 의존 소재를 code 셀에서 뺀 기준 (트랙 표준 §4)

md의 ```python 블록을 하나씩 실행 가능성으로 분류했다. **실행 가능한 것만 code 셀**로 만들고,
나머지는 markdown 셀 또는 좌측 text 블록의 fenced code(예시 표기)로 옮겼다.

### code 셀로 만든 것(전부 실측 검증 완료)

`str.split`·`dict` 파싱(3.1), `pathlib.PurePosixPath` 경로 계산(3.2), 순수 함수의 입력별 동작 비교와
`assert`(3.3), `csv`·`io`·`json` 왕복과 `pyarrow` 메모리 버퍼 Parquet(3.4), `.env` 문자열 파싱·`re` 패턴
검사(3.5), 저장된 응답 dict 파싱·정규화(3.6). 전부 외부 파일·네트워크 없이 코드 안에서 자기완결이며
난수도 쓰지 않는다.

### markdown 셀 / 좌측 fenced code로 돌린 것 (code 셀 아님)

| 소재 | 위치 | 사유 |
|---|---|---|
| 환경 보고서 `project=...` 텍스트 블록 | 3.1 노트북 md 셀(`nb-venv-1`) | 데이터 제시일 뿐 실행 대상이 아님. 다음 code 셀이 같은 내용을 `report_text`로 들고 감 |
| lockfile ```diff (pandas/numpy 버전 변경) | 3.1 좌측 text 블록 | diff는 실행 대상이 아님 |
| `PROJECT_ROOT = Path(__file__).resolve().parents[1]` | 3.2 좌측 text 블록 fenced | 노트북·exec 문맥에는 `__file__`이 없어 실행·검증 불가(환경 의존). md 본문이 "노트북에는 `__file__`이 없다"고 명시하는 대목이라 예시 표기가 정확하다 |
| `Path("data/...")` → `../data/...` 두 diff | 3.2 노트북 md 셀(`nb-path-3`·`nb-path-4`) | diff 읽기 소재 |
| `git log`·`git status --short`·`git diff` 비교표·```diff 두 건 | 3.3 좌측 text 블록 | 셸 명령·출력은 실행 시점 의존(트랙 §4 금지 항목) |
| `.env`·`.env.example`·`.gitignore` 파일 내용 | 3.5 좌측 text 블록 | 파일 내용 제시. 실제 파일을 만들지 않음 |
| `$ git check-ignore -v .env` / `$ git ls-files .env` 세션 | 3.5 좌측 text 블록 | 저장소 상태 의존 |
| `import os; api_key = os.environ["MODEL_API_KEY"]` | 3.5 좌측 text 블록 fenced | 실제 환경변수가 없으면 `KeyError`. 값 주입은 실행 환경 소관이라 code 블록 부적격 |
| 위험한 diff / 안전한 diff 2건 | 3.5 노트북 md 셀(`nb-env-5`) | diff 검토 소재 |
| `POST /v1/classify` 요청·응답 ```http, 성공/실패 ```json, JSON 층 트리 | 3.6 좌측 text 블록 | 네트워크 호출·응답 예시 제시 |

`pip install`·`python -m venv`류는 새 md 자체에 없어 옮길 대상이 없었다(이전 저작본과 달라진 점).

## static_output 실측 검증

- 검증 환경: `tools/viz/.venv/bin/python` — Python 3.13.3 / pyarrow 25.0.0.
- 방식: **절별로 code 셀 `full_solution`을 등장 순서대로 한 네임스페이스에서 이어 실행**하고, 각 셀이 낸
  stdout을 그 셀의 `static_output`과 문자 단위로 대조했다(`scratchpad/ch3/validate.py` §5).
  결과 **18/18 일치, 불일치 0**. 좌측 개념 `code` 블록 2개(3.2 `parts`, 3.5 `raw_batch`)도 같은 방식으로 검증했다.
- **md의 ```text 값과 실측이 다른 곳은 없었다.** 3.4의 `pyarrow` 출력(`types: ['string', 'int64', 'bool']`)까지
  pyarrow 25.0.0에서 md 그대로 재현됐다. 따라서 본문 보정(§10-6)이 필요한 자리도 없었다.
- traceback 경로 치환은 사용하지 않았다 — 이 장의 어떤 셀도 traceback으로 끝나지 않는다.
  3.6 `nb-http-4`는 예외를 잡아 `KeyError: 'data'` 한 줄을 print하는 셀이다. traceback은 아니지만
  **출력이 의도적으로 에러로 끝나는 셀**이므로 트랙 표준 §7의 판단 기준에 따라 `intentional_error: true`로 두었다.
  그 외 17개 code 셀은 `false`.
- 난수·시간·경로 의존 출력 없음. 외부 파일·네트워크 접근 없음.

## 절별 이관 메모 · 판단 지점

- **3.1**: 개념 파트에 python 없음 → 좌측 code 블록 0개. 노트북은 [보고서 판정] → [틀린 버전 비교] →
  [순서를 지킨 분류] 세 셀이 `report` 변수를 이어받는 연속 구조다. 2번 셀(`nb-venv-4`)은 실행은 되지만
  **진단이 틀린** 코드이며, 출력이 에러가 아니라 잘못된 한글 메시지라 `intentional_error`는 `false`로 두고
  다음 markdown 셀에서 정체를 밝혔다(트랙 §5 "의도적 오류는 해설에서 반드시 해소").
- **3.2**: md 개념 파트의 `PurePosixPath` 조각 출력 예제는 **좌측에 남겼다**. 바로 뒤 산문이
  `parts[-4:]` 대 `[-3:]`의 off-by-one을 그 출력에 기대어 설명하므로, 노트북으로 옮기면 좌측 산문이
  붕 뜬다(스펙 §2 "개념에 꼭 필요한 것만 남긴다"의 적용). 노트북에는 중복 배치하지 않았다 —
  좌우 코드 중복 반려 규칙 준수.
- **3.3**: git 명령은 전부 좌측 text로 가고, 노트북은 **diff가 바꾼 코드의 의미**만 다룬다.
  `cases` 리스트를 2번 셀이 이어받으므로 셀 순서를 바꾸면 깨진다(연속성 의도).
- **3.4**: `pyarrow`는 스택 enum에 없으므로 `stack: "python"`으로 저작했다(배우는 대상이 SQL이 아니고
  표준 파이썬 호출 흐름이므로 `sql`도 아니다). 메모리 버퍼만 쓰므로 파일 생성 없음 → §10-2의
  소스 파일 생성 셀 신설은 이 절에서 불필요했다.
- **3.5**: md 개념 파트의 `parse_bool` 정의 블록은 **좌측에서 빼고 노트북 1번 셀에 통합**했다 —
  md가 같은 함수를 개념·코드 양쪽에 싣고 있어 그대로 두면 좌우 코드 중복이 된다. 좌측에는 대신
  "오른쪽 노트북에서 `parse_bool` 함수로 직접 만들어 봅니다"라는 연결 문장을 두었다(내용 창작이 아니라 위치 이동).
  반면 `raw_batch` 문자열 곱셈 예제는 바로 뒤 산문("불리언은 더 조심")이 그 출력에 붙어 있어 좌측에 남겼다.
- **3.6**: 셀 4개가 `responses` → `normalized` → 집계로 이어지는 이 장에서 가장 긴 연속 구간이다.
  `nb-http-6`(normalize)은 28행이라 hard 블록을 분기 단위 7개로 나눴다(인자 단위 분해 금지 준수).

## 난이도 2축 설계

- easy = 슬롯 2개(3.5 `nb-env-4`만 2개 유지) · 오답 없음 · 슬롯 수만큼 힌트 · `reveal_on_complete: false`.
- medium = 슬롯 3~4개 · **오답 블록 정답과 동수** · 힌트 1개 · reveal true.
- hard = 슬롯 1개(전체) · 논리 덩어리 2~7개 · 힌트 없음 · reveal true.
- distractor 소재는 이 장의 실제 오개념에서 골랐다: `split("=")`(값 안 등호 무시), 버전 부등호 방향 뒤집기,
  `parents[0]` vs `parents[1]`, `row.get` vs `row[...]`(범위 확대), `write_table` 인자 순서,
  `columns=` 누락(열 선택 실패), `config[name]`(KeyError), `re.match` vs `search`,
  `status != 200`을 429보다 앞에 두기(429가 FAIL로 묻힘), `Counter`를 원본 응답에서 세기.

## 시각자료 — 난점 → 표현 → 상태

전 6종 **신규 렌더**. 기존 6종(`venv-isolation-states`·`cwd-resolution-states`·`git-safety-net-states`·
`file-format-layout-states`·`secret-flow-states`·`api-response-layers-states`)은 실물 프레임을 열어
확인한 결과 **새 md가 쓰는 데이터·구도와 맞지 않아 재사용 불가**로 판정했다(§10-5). 근거:

| 기존 viz | 재사용 불가 사유 |
|---|---|
| `venv-isolation-states` | 두 프로젝트가 시스템 파이썬을 공유하는 구도. 새 메모는 **한 파일이 두 인터프리터로 갈라지는** 구도이고 pandas 2.2.2/1.5.3·scikit-learn 미설치라는 구체 수치를 요구한다 |
| `cwd-resolution-states` | `project/data/train.csv` 기반. 새 자료는 `penguin-lab/data/raw/penguins.csv`에 cwd가 셋(project·notebooks·workspace) |
| `git-safety-net-states` | 커밋 그래프 + 버리기/남기기 구도. 새 메모는 **네 공간(마지막 커밋·작업 트리·스테이징·새 커밋)** 흐름도 |
| `file-format-layout-states` | id·label·score 3행 예제. 새 자료는 request_id 등 6열 5행 추론 로그이고 JSON 레코드 상태가 추가로 필요 |
| `secret-flow-states` | 구도는 가깝지만 키 이름이 `API_KEY`이고 **로그 유출 경로와 배포 비밀 저장소**가 없다. 새 메모는 둘 다 요구 |
| `api-response-layers-states` | `choices[0].message.content` 층 구조(다른 API 모양). 새 메모는 **상태/헤더/본문 3층 + 200·401·429·500 4분기** |

미참조가 된 기존 6종 엔트리는 `index.json`에 그대로 남겼다(§4 — 자동 미노출).

| 신규 viz | 난점 | 표현 | 상태 |
|---|---|---|---|
| `interpreter-split-states` | 파일이 같은데 결과가 다르다는 것이 직관에 어긋남 | 박스-화살표(환경 구조) | file / split / break |
| `path-resolution-states` | 같은 문자열이면 같은 파일이라는 믿음 | 파일 트리 + 해석 화살표 | from-project / from-notebooks / from-workspace |
| `git-change-spaces-states` | 명령 절차만 외우면 "변경이 지금 어디 있는지"를 놓침 | 4칸 흐름도 + 복귀 화살표 | spaces / ai-edits / review |
| `format-layout-states` | 형식 차이를 확장자 취향으로 여김 | 숫자 격자 + 디스크 배치 스트립 | csv / json / parquet |
| `secret-injection-states` | "코드에 키 쓰지 마라"의 이유가 구조로 안 보임 | 박스-화살표 2설계 비교 | leak / inject |
| `response-branch-states` | 응답을 본문 한 덩어리로만 봄 → 상태별 대응이 사라짐 | 층 스택 + 4분기도 | layers / branches |

렌더 규칙 준수: `tools/viz/.venv/bin/python`으로 렌더, 공용 헬퍼 `textframe.py`·`diagram.py` 재사용,
**프레임 내 한글 0**(ASCII·숫자만), 각진 사각형·고대비, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용),
상태 2~4개. 전 17프레임을 Read로 열어 자가 검수했고, 검수 중 발견한 겹침·잘림(코드 패널 하단 글자 잘림,
프레임 테두리와 캡션 충돌, `.gitignore` 차단 표시가 화살표 위에 있지 않던 문제, 캔버스 밖으로 나가던 우측 주석)을
소스 수정 후 재렌더로 해소했다. 각 viz는 `visual` 블록 **하나로만** 배치했다.

## 검증 (스펙 §7 — `scratchpad/ch3/validate.py`, 전항목 통과)

1. JSON 유효성 4종(concept·notebook·visualizations·lesson) — OK
2. 섹션 id·순서·개수 == `curriculum.json` programming 트랙 — 6/6 일치
3. 훅 3라벨(emphasis 스팬 + em dash) 전 절 존재, 학습목표·스스로 확인하기 0, `katex:false`, `citations` 없음
4. 블록 정합 — easy/medium `blocks == [slot.answer]`, hard 슬롯 1개 + `"".join(blocks) == full_solution`,
   앵커 유일성(`full.count(answer) == 1`) + 등장 순서, medium만 distractors(정답 수와 동수, 정답과 불일치),
   hints(easy=슬롯 수 / medium=1 / hard=없음), reveal(easy=false / medium·hard=true) — 54변형 전수 통과
5. 연속 실행 `static_output` 대조 — code 셀 18/18 일치, 개념 code 블록 2/2 일치
6. `binds_cells` 합집합 == 노트북 전 셀 55개(누락·중복 0), 순서는 노트북 순서의 부분수열, 절 간 중복 없음
7. viz 참조 실재·프레임 파일 실재·`bound_section` 정합·상태 2~4개·`default_state` 유효·한 viz 1회 배치
8. 스택 enum 내(전 셀 `python`, `tensorflow` 미사용)
9. (추가) 프레임 렌더 코드 문자열에 한글 유입 없음

`lesson.json`은 `metadata.status: in_review`와 `manifest` 4항목을 그대로 유지했고 그 외 필드는 건드리지 않았다.
담당 디렉토리 밖 파일은 수정하지 않았다(`curriculum.json`·`frontend/`·다른 레슨 무변경).

## 남은 판단 지점 (검수자 확인 요청)

1. **`nb-http-4`의 `intentional_error: true`** — traceback이 아니라 `except`로 잡아 print한 한 줄이다.
   렌더러가 에러 스타일로 그리는 것이 학습 의도에 맞다고 보고 true로 두었으나, "traceback만 true"로
   운영한다면 false로 내리면 된다(다른 필드 변경 불필요).
2. **좌측에 남긴 code 블록 2개**(3.2 `parts`, 3.5 `raw_batch`) — 트랙 §3의 "노트북 있는 레슨은 좌측 코드 최소화"와
   스펙 §1의 "개념 파트는 concept로" 사이의 절충이다. 둘 다 바로 뒤 산문이 그 출력에 의존하고 노트북에
   중복 배치하지 않았다. 좌측 0코드를 원칙으로 삼는다면 해당 산문도 함께 노트북으로 옮겨야 한다.
3. **3.5 `parse_bool`의 위치 이동** — 좌측 개념에서 빼고 노트북 셀에 통합했다(중복 회피). 좌측에 남긴
   연결 문장("오른쪽 노트북에서 직접 만들어 봅니다")은 md에 없는 한 문장이므로, 창작 최소화 기준으로
   더 엄격히 본다면 삭제 가능하다.


---

## 델타 이관 (2026-07-21) — 절 3.3 `git-basics`

정규화 대조(개념 문장 집합 diff + 코드부 프로세스 diff + python 블록 대조) 수행.

**결과: 실질 델타 없음.** 기존 산출물(2026-07-20 이관분)이 이미 "정리" 개정판 md와 내용상 일치.
- concept.json: 개념 문장 집합 완전 일치(훅 TL;DR/왜/AI 어디에 라벨은 우리 emphasis-스팬+em대시 형식으로 이미 변환됨 — 정규화 시 동일). 하네스 diff 섹션은 기존에도 없음(수정내용.md의 "하네스 diff 제거"가 이미 반영된 상태).
- notebook.json: md 코드부 python 블록 3개(nb-git-2/4/6) 전부 full_solution과 문자 단위 일치. 기존 노트북에만 있는 문구("git 명령 자체는 이 노트북에서 실행하지 않습니다…", "좌측 개념에서 본 diff…", 소제목별 접착 문장)는 §7 노트북 접착층/좌우 교차 참조로 md에 없어도 보존(정당한 저작층).

**출력 실측 차이**: 없음. 연속 실행 결과 nb-git-2/4/6 static_output 문자 단위 일치(입력별 before/after 표, revised 표, behavior contract passed).

**viz 판단**: `git-change-spaces-states` 재사용. 메모(spaces→ai-edits→review) = 기존 3상태 프레임 정합, 프레임 Read로 한글 없음·박스-화살표 다이어그램 확인.

**판단 지점**: 델타 리스트에 포함됐으나 대조 결과 변경 불필요. 안전을 위해 전 검증(①~⑥) 재수행해 통과 확인 후 무변경 확정.

---

## v3 전면 재이관 (2026-07-21, 저녁 리더 배포 스펙)

사용자가 `03_개발_환경과_버전_관리/`의 3.1~3.6 md를 전면 재작성함. 새 md 기준으로 concept.json·notebook.json·frames(3.4/3.6)를 전면 교체 재저작. 섹션 id·순서(venv-and-packages/paths-and-files/git-basics/data-file-formats/env-and-secrets/http-and-api-response)는 유지, title은 새 md `# 3.N` 헤딩에서 갱신. lesson.json 무변경(status=in_review).

**전면 셀 재구성 (v3 판정: 3장 전 절 python 존재 → 전 절 code 셀 보유. ```text/diff/dotenv/gitignore/json 표기는 markdown 셀 fenced로)**

- **3.1 venv (10셀: code 4 / md 6)** — 새 md는 report를 dict(python_executable·python_version·expected_python·pandas·lock_pandas·pandas_location·pandas_smoke·scikit_learn·lock_scikit_learn·scikit_learn_location·sklearn_smoke)로 재작성(기존 v2의 `key=value` 텍스트 보고서에서 변경). 1~4단계 python 셀(존재 판독 / 좌표 PASS·FAIL / smoke / 문자열 버전 오판), 5단계는 잠금 파일 변경 표(markdown). report는 절 내 v2→v4→v6에 이어짐(v8은 자기완결). 결론·예시정보는 마지막 markdown 셀.
- **3.2 path (6셀: code 2 / md 4)** — code A(PurePosixPath 상대경로 해석 3케이스), code B(경로 계약 assert). 개념 파트의 `target.parts`·`__file__` 관용구는 좌측 text fenced로만(우측 노트북과 코드 중복 없음). diff 2건은 markdown 셀 fenced(실행 불가).
- **3.3 git (6셀: code 2 / md 4)** — code A(before/proposed 네 입력), code B(revised + 기존 오류 계약 assert). status·unified diff는 markdown 셀 ```text/```diff fenced.
- **3.4 fmt (8셀: code 3 / md 5)** — code A(json 왕복), code B(csv writer), code C(왕복 손실 assert). event→restored→csv_back 연속. Parquet은 실행 안 함 — 정적 아티팩트 표(8/60·5행·합계 288·5/5 유일)는 markdown 셀. 새 md 5열 표(model 열 제거)로 갱신.
- **3.5 env (8셀: code 3 / md 5)** — code A(is_configured: 빈값·`<API_KEY>`·`CHANGE_ME` 거부), code B(injected 합성 불리언), code C(case_c REVOKE_AND_ROTATE). dotenv/gitignore/git check-ignore 세션은 markdown 셀 fenced.
- **3.6 http (12셀: code 5 / md 7)** — code 1(응답 상태·본문), code 2(validate_score: bool 선거부·닫힌 0~1), code 3(normalize 정의, stdout 없음 → static_output ""), code 4(네 응답 정규화), code 5(행수·상태 장부 assert). normalize→responses→counts 연속. `isinstance(True,int)` 예시는 markdown 셀 fenced.

**변형/블록 정합**: 전 code 셀 easy/medium/hard 3변형. 인라인(easy·medium) blocks==[answers], 슬롯 앵커 full_solution.count==1·등장순, hard 1슬롯=full·blocks 이어붙임==full(≥2 논리 덩어리, `\n\n` 그룹 우선·2줄 셀은 줄 분할). distractor는 medium만·정답과 동수·정답/서로 겹침 없음. hints easy=슬롯수·medium=1·hard=0. reveal easy=false, medium/hard=true. 의도적 에러 셀 없음(3.1 v8은 "정상 실행되나 판정 오류"이지 traceback 아님 → intentional_error=false).

**static_output 실측**: `tools/viz/.venv/bin/python`(3.13.3/numpy2.5.1/pandas3.0.3)로 절별 code 셀 full_solution을 절 순서로 이어붙여 연속 실행, 각 셀 stdout과 문자 단위 일치 확인(측정 스크립트 measure.py + 빌드 검증 gen_build.py 검증 ⑤). **md ```text와 실측 차이: 없음(6절 전 셀 일치).** traceback 치환: 없음(에러 셀 없음). nb-http-6은 출력 없어 static_output "".

**수치 재검산 (수정내용.md '검증 기록' 대조)**:
- 3.1: sklearn locked FAIL·pandas locked PASS·smoke PASS/NOT_RUN — 보고서 값과 일치.
- 3.4: latency 합계 42+128+31+0+87 = 288 ✓, 8/60 열·5행·request_id 5/5 유일 — 개념 표·아티팩트 표 결속.
- 3.6: 상태 장부 {OK:1, INVALID:1, RETRY:1, FAIL:1}, len 4, normalized[0][3]==0.97 — assert 통과.
어긋남 없음.

**viz 절별 대조 (실물 프레임 Read 후 판정)**:
- 3.1 `interpreter-split-states`(file/split/break): 재사용. 메모(train.py가 두 인터프리터로 갈라져 다른 site-packages 읽음, sklearn 없어 ModuleNotFoundError) = 프레임 정합.
- 3.2 `path-resolution-states`(from-project/from-notebooks/from-workspace): 재사용. 트리+세 cwd exists 판정 정합(트리에 tests/·pyproject.toml 생략은 도해 단순화, 학습 3상태 유지).
- 3.3 `git-change-spaces-states`(spaces/ai-edits/review): 재사용. 네 자리+AI 수정 작업트리 도착+승인/restore 분기 정합.
- 3.4 `format-layout-states`(csv/json/parquet): **신규 렌더**. 사유 = 기존 프레임이 6열(model 포함)인데 새 md 3.4 표가 5열(model 제거)로 바뀜 → 데이터 불일치. src에서 COLS/ROWS/CELL_W에서 model 제거, csv on-disk 스트립 `req-102,9,128,true,cache_miss|retry`, parquet 강조 열 인덱스 2(latency_ms)·"skip the other four"로 갱신. sum 288 유지. index.json csv/parquet alt "여섯 열→다섯 열", "열 블록 여섯 개→다섯 개" 갱신. 전 프레임 Read 자가 검수(한글 없음·잘림 없음).
- 3.5 `secret-injection-states`(leak/inject): 재사용. key-in-code 정상경로 복제 + name-in-code .env/비밀저장소 주입·.gitignore 차단 정합.
- 3.6 `response-branch-states`(layers/branches): **신규 렌더**. 사유 = 기존 layers가 status/headers/body(전송 3층)이고 branches가 200/401/429/500(4분기)인데, 새 md 3.6은 상태/본문/필드 읽기 3층 + 200/401/429(3분기)로 다름. src 재작성: layers=status(200→본문, 401/429→오류 보존)/body(success data / failure error)/field(label str·score 0~1·bool 선거부), branches=200/401/429 3갈래(200 자동 OK 아님 문구). panel 높이 재조정(status 2줄이 상자 밖으로 새던 버그 수정: h 13→17, 좌표 재배치). index.json layers/branches label·alt 갱신("four branches"→"three branches"). `api-response-layers-states`(choices/message/content, OpenAI형)는 새 md와 무관 → 미참조로 index에 잔존.
- 미참조 잔존 엔트리(venv-isolation/cwd-resolution/git-safety-net/file-format-layout/secret-flow/api-response-layers): index.json에 보존, concept 미참조로 자동 미노출.

**binds_cells**: 6절 각 절이 자기 절 셀만 바인딩, 합집합==노트북 전 50셀·순서 부분수열(=동일)·누락/중복 0. 검증 gen_build ②·final_validate로 통과.

**판단 지점**:
1. 좌우 역할 분리 — 3.2 개념 파트 python 관용구(`target.parts`, `Path(__file__)`)는 좌측 text fenced로만 두고 우측 노트북과 중복시키지 않음. 노트북 code A/B는 개념 관용구와 다른 코드(케이스 해석·계약 assert)라 중복 없음.
2. 3.4 model 열 — 새 md 표가 model을 뺐으므로 viz도 5열로 재렌더해 본문 표와 시각자료 열 수를 일치시킴(리뷰어가 6열 vs 5열 불일치로 반려하는 것 방지).
3. 3.6 normalize 셀 — stdout 없는 정의 셀이라 static_output ""(억지 print 미추가). practice 3변형은 블록 배치용으로 유지.
4. `한 줄 정리` 창작 안 함 — md의 `> **판단 기준**` 등 자체 라벨 인용만 좌측 독립 text 블록으로 살림(v2 §10.4).

## v3 재이관 검수 보정 (리더 B, 2026-07-21)

- `nb-git-2`(git-basics, 3.3 네 입력 의미 변화 셀): `intentional_error`를 true→**false**로 정정. 이 셀은 before/proposed 함수의 ValueError·KeyError를 내부에서 try/except로 잡아 문자열로 출력하므로 static_output이 정상 출력(`invalid before=ValueError proposed=ValueError`)으로 끝난다 — traceback으로 끝나지 않아 렌더러 에러 스타일 대상이 아니다. 연속/독립 실행 실측과 일치 확인.
- 두 레슨 전 code 셀(ch3 19개·ch4 22개) static_output을 노트북형 실행 모델(셀별 linecache 소스 등록 + 커널 공유 네임스페이스 + 셀 로컬 행번호 + 경로 `/home/user/project/*.py` 일반화)로 재실행해 **문자 단위 일치** 재확인.

---

## v4 md 기준 전면 재이관 (2026-07-22, 리더 정정 스펙)

리더 정정: v4 md는 v3 산출물의 증분이 아니라 **별도 확장 기준본 계보**로 확정. 3장 정밀 대조 결과 (a) concept.json 6개 절이 md보다 축약(소제목·표 구성 상이), (b) 노트북 3.1(report dict·smoke 셀 = md의 report_text 파싱과 상이)·3.5(is_configured/injection/REVOKE = md의 env_text·누락설정·정규식과 상이)·3.6(4응답·토큰없음 = md의 5응답 req-101~105·usage 25·retryable와 상이)이 강하게 어긋나 **v4 md 기준 전면 재이관**으로 진행. 3.2·3.3·3.4는 일치 부분 재사용, 불일치 부분만 md 기준 재저작.

### 진행 모드 · 산출물

| 절 | 모드 | concept flow(블록/소제목/visual) | 노트북 셀(code/md) | 변형 | viz |
|---|---|---|---|---|---|
| 3.1 venv | 개념 재저작·노트북 재저작 | 33 / 5 / 1 | 10 (3/7) | 9 | interpreter-split 재사용 |
| 3.2 path | 개념 재사용·노트북 재사용+md 증분 | (기존 유지) / 4 / 1 | 6 (2/4) | 6 | path-resolution 재사용 |
| 3.3 git | 개념 재저작·노트북 재저작 | 40 / 5 / 1 | 9 (3/6) | 9 | git-change-spaces 재사용 |
| 3.4 fmt | 개념 재저작·노트북 재저작 | 30 / 5 / 1 | 6 (1/5) | 6 | format-layout **신규 렌더(6열)** |
| 3.5 env | 개념 재저작·노트북 재저작 | 39 / 5 / 1 | 8 (3/5) | 9 | secret-injection 재사용 |
| 3.6 http | 개념 재저작·노트북 재저작 | 40 / 5 / 1 | 11 (4/7) | 9 | response-branch **신규 렌더(status/headers/body+200/401/429/500)** |

- 노트북 총 **50셀**(code 16 · markdown 34), 변형 48개(16 × easy/medium/hard). 전 셀 stack=python·role=practice·구현 1개.
- 섹션 id·순서 6절 그대로 유지. title은 v4 md `# 3.N` 헤딩.

### 재사용 vs 재저작 (셀 단위)

- **재사용(md와 byte 일치)**: 3.2 `nb-path-2`(PurePosixPath 3케이스)·`nb-path-4`(경로 계약 assert) — full_solution·변형·distractor·static_output 그대로. 재실행 실측이 저장값과 일치함을 gen.py에서 assert로 확인(drift 0).
- **재저작(md와 상이)**: 3.1 3셀(report_text 파싱 판정 / 문자열 버전 오판 / MISSING 우선 분기), 3.3 3셀(before·after 네 입력 / revised 최소수정 / 계약 assert — v3는 proposed·outputs·문자열연결이었으나 md는 after·results·f-string 정렬로 상이), 3.4 1셀(json+csv 왕복 통합·model 열 추가 — v3는 json/csv 분리·model 없음), 3.5 3셀(env_text 파싱 / 누락 REGION / re 패턴), 3.6 4셀(5응답 / naive KeyError / normalize dict+retryable / Counter+token25).
- 3.2/3.3/3.4 주변 markdown 셀은 v4 md 순서로 재구성(3.2 `nb-path-1`에 v4의 "계산 전에 프로젝트 구조" 트리·run 아티팩트·예상 탐색 표 추가, `nb-path-5`에 project-paths.md·짧은 다음 요청 추가; 3.3 `nb-git-8`에 4파일 하네스 diff+판정표 추가; 3.4 Parquet은 md가 "읽기 전용 예시"로 명시 → pyarrow 코드+출력·평탄화 검증을 **markdown 셀 fenced**로 배치, code 셀 아님).

### static_output 실측 (하드)

- `tools/viz/.venv/bin/python`(3.13.3)에서 절별 code 셀 full_solution을 등장 순서로 이어붙여 한 네임스페이스에서 연속 실행, 각 셀 stdout과 문자 단위 대조. gen.py 저작 시점 + validate.py 독립 재실행 **양쪽에서 16/16 일치**.
- **md ```text와 실측 차이: 없음(6절 전 code 셀 일치).** pyarrow 정적 예시(markdown)도 pyarrow 25.0.0에서 md 그대로 재현(rows:5 / columns 3열 / types [string,int64,bool] / latency sum 288 / "5 rows, unique IDs...").
- traceback 치환: 없음(에러로 끝나는 셀 없음). `nb-http-4`는 실패 응답에서 `KeyError: 'data'`를 except로 잡아 print하는 셀 — traceback이 아니라 정상 stdout으로 끝나므로 `intentional_error=false`(v3 리더 B의 `nb-git-2` 판정 선례 준수). `nb-git-2`도 같은 이유 false.

### viz 절별 판정 (실물 프레임 Read 후)

- 3.1 interpreter-split(file/split/break)·3.2 path-resolution·3.3 git-change-spaces·3.5 secret-injection: **재사용**. v4 md 시각자료 메모가 기존 프레임 구도·수치와 일치(train.py 두 인터프리터·세 cwd·네 자리 공간·키 유출/주입). 실물 Read로 한글 없음·잘림 없음 확인.
- 3.4 `format-layout`(csv/json/parquet): **신규 렌더**. 사유 = v4 md 3.4 표가 model 열을 **재추가**해 6열(request_id/user_id/model/latency_ms/ok/tags, "5×6 표")인데 기존 프레임은 v3에서 model을 뺀 5열 → 데이터 불일치. src에서 COLS/ROWS/LAT_COL(2→3)/CELL_W 6열화, csv on-disk 스트립 `req-102,9,ranker-v2,128,true,cache_miss|retry`, json 레코드에 model 추가, parquet 6블록·"skip the other five". index.json csv/json/parquet alt "여섯 열"로 갱신. 전 3프레임 Read 자가검수(한글 0·잘림 0).
- 3.6 `response-branch`(layers/branches): **신규 렌더**. 사유 = v4 md 3.6 메모가 층=상태 코드/헤더/본문, 분기=200/401/429/**500**(4갈래)인데 기존은 층=status/body/field·분기=200/401/429(3갈래) → 불일치. src 재작성: layers 패널 status/headers/body(Retry-After는 429에만), branches 4박스(500 추가, "four codes, four next steps"). body 패널 3행이 상자 하단과 겹쳐 dy 조정 후 재렌더. index.json layers/branches label·alt 갱신. 전 2프레임 Read 자가검수.
- 미참조 잔존 엔트리(venv-isolation/cwd-resolution/git-safety-net/secret-flow/api-response-layers)는 index.json에 보존(§4 자동 미노출).

### 검증 (validate.py — 독립 재실행, 전 항목 PASS)

1. JSON 유효성 4종(concept/notebook/viz/lesson).
2. 섹션 id·순서 6절 일치.
3. 훅 3라벨(TL;DR/왜/AI 어디에) 전 절, 학습목표·스스로확인 0, katex=false, citations 없음.
4. 블록 정합 전 code 셀 전 변형: 인라인 blocks==answers / hard 1슬롯=full·join==full / 앵커 유일성 full.count(answer)==1 / distractor medium만·정답수 동수·full 미포함 / hints(easy=슬롯수·medium=1·hard 없음) / reveal(easy=false·medium/hard=true).
5. **연속 실행 static_output 대조 16/16 일치**(저작·검증 양쪽).
6. binds 합집합==노트북 50셀·순서 부분수열·중복 0.
7. viz 참조 실재·프레임 파일 실재·bound_section 정합·src 실재.
8. 스택 enum(전 셀 python, tensorflow 미사용).
9. **v4 md 누락 검사: 6개 md의 ### 소제목 전수(3.1=11·3.2=10·3.3=11·3.4=11·3.5=12·3.6=12) 0 missing** — concept 또는 노트북에 모두 반영. 표 계수(3~4개/절) 대조 완료.

### 판단 지점 (검수자 확인)

1. **3.4 Parquet = markdown 읽기 전용 셀**: v4 md가 pyarrow 셀을 "읽기 전용 예시"로 명시(설치 불요)하고 평탄화 검증 셀이 `table`(pyarrow) 의존 → 둘 다 markdown fenced로 배치. 따라서 3.4 실행 code 셀은 json+csv 왕복 1개뿐. 스펙 §3(pyarrow 읽기전용→markdown)·기존 concept "Parquet 실행하지 않습니다" 정합.
2. **3.4 model 열 재추가 → viz 신규 렌더**: v4 md가 model을 되살려(v3에서 뺐던 것) 본문 표·CSV 코드·viz를 6열로 통일. 리뷰어의 5열 vs 6열 반려 방지.
3. **3.6 viz 층/분기 변경**: v4 메모대로 status/headers/body + 4분기(500 추가)로 재렌더. concept visual body_md도 이에 맞춰 재작성.
4. **3.5 parse_bool 위치**: md 개념 파트의 parse_bool 정의는 노트북 `nb-env-2`에 통합(좌우 코드 중복 회피), 좌측 개념에는 "오른쪽 노트북에서 parse_bool 함수로 직접 만들어 확인합니다" 연결 문장(v3 선례). raw_batch 문자열 곱셈 예제는 뒤 산문이 출력에 의존해 좌측 유지.
5. **intentional_error 전 셀 false**: 에러로 끝나는 셀 없음(`nb-http-4`·`nb-git-2`는 except로 잡아 print → traceback 아님).

lesson.json: metadata.status=in_review·manifest 유지, 그 외 무변경. 담당 디렉토리 밖 미수정(frontend/·curriculum.json·다른 레슨). 미러·시드 미실행(리더 일괄).

---

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 트랙 표준 §4)

전 code 셀 `full_solution`에 흐름 주석(왜 이 단계인가)과 `def` 시그니처 타입 어노테이션을 부여했다. 3장은 2.4(함수 계약) 이후이므로 어노테이션 적극 부여 대상.

- **주석 추가 셀**: 16 / 16 code 셀(모두 최소 1개 이상). 분포: nb-venv-4=4, nb-http-6=5, nb-env-2=4, nb-git-2=3, nb-fmt-2=3, 그 외 대부분 2, nb-venv-6=1. 셀당 2~5개 원칙 준수, 미니 셀 없음(전 셀 3+ 코드행).
- **타입 어노테이션 def**: 6개 — `before`/`after`(nb-git-2), `revised`(nb-git-4, `dict[str,str]->float`), `parse_bool`(nb-env-2, `str->bool`), `naive_label`(nb-http-4, `dict->str`), `normalize`(nb-http-6, `dict->dict`).
- **슬롯 answer 갱신**: 0건(어떤 easy/medium 슬롯도 def 라인이 아니었음). 따라서 easy/medium slots·block_split 무변경, hard만 재분할(주석 포함 원문 순서 비중첩, `''.join(blocks)==full_solution`).
- **검증 ①~⑤**(tools/viz/.venv, py3.13.3): ① JSON 유효 ② 전 셀 전 변형 블록 정합 0 위반(인라인 blocks==answers, hard concat==full, 앵커 유일성 `full.count(answer)==1`) ③ 절 순서 연속 실행 static_output 문자 단위 일치(16/16, 변경 0) ④ 슬롯 id(binds) 전부 불변 ⑤ 주석 없는 3+행 셀 0.
- **static_output 불변 확인**: intentional_error 셀 없음 → traceback 재실측 대상 없음. 전 셀 누적 네임스페이스 연속 실행으로 재현, 기존 출력과 바이트 일치.
- **markdown/concept fenced 예시**: 노트북 md cell27(pyarrow Parquet 왕복, 흐름 불투명)에 흐름 주석 3개 추가(정적 예시, 실행 대상 아님 — AST 파싱만 확인). concept.json body_md의 PurePosixPath 데모에 `/` 연산자 설명 주석 1개. 나머지 fenced(Path(__file__) 기존 주석 존재, os.environ 1행, raw_batch 2행, md cell28 assert 계약)는 이미 투명해 무수정.
- **금지 준수**: 로직·데이터·출력·셀 배열·distractors·hints·reveal 무변경, lesson.json 무변경, 담당 밖 무수정. 미러·시드 미실행(리더 일괄).
