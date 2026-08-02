# 결정 기록 — Tech News MVP v2

- 날짜: 2026-08-02
- 기능: `F-NEWS-001`(수동 주간 MVP), `F-NEWS-002`(자동화 후속)
- 상태: 확정

## 결정

1. F-NEWS-001은 운영자가 주 1회 준비한 뉴스의 **저장(data) → 공개 조회(backend) → 표시(frontend)**만 구현한다. 실행 엔진·스케줄러·LLM 호출·cloud 잡은 범위 밖이다.
2. 공개 문서는 `news.v2`이며 항목은 `id`, `week_start`, `rank`, `tags`, `title`, `tldr`(정확히 3개), `source_name`, `original_url`, `source_published_at` 9개 키만 가진다.
3. 구형 `category`, `level`, `related_lesson`/`related_course_ids`는 제거한다. `source`, `url`, `summary`, `date`도 v2 키로 대체되어 공개 응답에 남지 않는다.
4. `GET /news`는 발행분 전체를 `week_start DESC, rank ASC`로 반환한다. 빈 저장소는 같은 wrapper의 빈 `items`로 응답한다.
5. 자동 수집·중복 제거·LLM 요약·자동 발행은 `F-NEWS-002`로 유예한다. 후속 자동화도 동일한 `NewsItemV2`를 생산해야 하며 공개 계약을 확장하지 않는다.
6. `rank`는 주차 내 1..10, `tags`는 1..4개, `original_url`은 HTTPS만 허용한다. `source_published_at`은 `YYYY-MM-DD` 날짜이며 `week_start`부터 7일 범위 안이어야 한다.
7. 편집 근거 `evidence_urls`는 canonical JSON에만 보존한다. DB와 공개 API/공유 타입에는 넣지 않는다.
8. 운영 주차는 월요일~일요일이며, 운영자가 다음 월요일 09:00 KST에 직전 주차 10건을 정본에 반영해 배포한다.

## 편집·권리 안전 정책

- 선별 대상은 공식 연구소·회사·정부·법원·논문 원문·GitHub 저장소/릴리스처럼 적법한 1차 출처로 제한한다. 언론 기사는 이슈 발견에만 쓰고 단독 근거로 축약·번역하지 않는다.
- `tldr`는 원문 문장을 줄이거나 번역하지 않고, 확인한 사실·아이디어를 독립적인 한국어 문장으로 다시 쓴다. 원문 본문·리드문·사진·썸네일·도표·캡션은 저장하거나 노출하지 않는다.
- 공개 화면은 출처명·원문 발행일·원문 직접 링크와 “중요한 내용은 원문 확인” 안내를 함께 표시한다. 권리침해·정정 창구는 `support@ssenbai.dev`로 고정하고, 요청된 항목은 확인 중 정본에서 제거해 즉시 비노출할 수 있다.
- 자동 크롤링·RSS/API 수집·LLM 자동 발행은 F-NEWS-001에서 금지한다. F-NEWS-002 착수 전 소스별 이용약관·robots/API 정책과 국내 법률 검토를 다시 수행한다.
- 운영 근거: [한국저작권위원회 뉴스 요약·링크 FAQ](https://www.copyright.or.kr/customer-center/faq/list.do?counselfaqno=44187&searchcounselfaqno=44187), [저작권법 제35조의5 공정이용](https://law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1020155981), [대법원 2004도5350 사실 보도 판결](https://law.go.kr/LSW/precInfoP.do?precSeq=216041), [대법원 2021도10903 침해물 링크 판결 안내](https://www.scourt.go.kr/portal/news/NewsViewAction.work?gubun=4&pageIndex=1&searchOption=&searchWord=&seqnum=8097&type=5).
- 위 조치는 위험 저감 정책이지 무침해 보증이 아니다. 상용 출시 전 기사별 승인이 아닌 템플릿·운영정책에 대한 국내 변호사 1회 검토를 권장한다.

## MVP 검증 기준

2026-08-02 현재 수동 큐레이션 콘텐츠는 5개 완료 주차, 총 50건(주당 10건)이다. API·DB·UI 수용 검증은 이 50건을 주차별로 손실 없이 노출하는 것을 기준으로 한다.

## 근거

자동화 전에 수동 주간 발행으로 독자 수요와 편집 품질을 검증하면 저작권·운영·LLM 비용 위험을 낮추면서도 공개 API와 UI 경계를 먼저 안정화할 수 있다.

## 호환성

`news.v1` 및 구형 무버전 fixture shape과의 하위 호환은 제공하지 않는다. backend·frontend는 F-NEWS-001 단일 배포 단위로 v2로 전환한다. DB의 `created_at`·`updated_at`은 내부 감사 필드이며 공개 shape에 포함하지 않는다.
