# 레슨 저작 템플릿

새 레슨은 이 디렉토리를 `_workspace/content/{track}/{lesson_slug}/`로 복사해 시작한다.
정본 스키마: [docs/content-schema.md](../../../docs/content-schema.md).

## 체크리스트
- [ ] `lesson.json` 메타 채움 (track/level/slug/prerequisites/tags/is_model_lesson)
- [ ] `concept.json` 채움 — math concept-only는 `body` 단일 본문, 기존 실습/모델 레슨은 `depth.easy` + `depth.master` 양쪽 채움(쓰지 않는 형태는 삭제)
- [ ] `notebook.json` 모든 코드 셀에 numpy/pytorch/tensorflow 3종 × easy/medium/hard 채움
- [ ] `applied.json` — 모델 레슨이면 채우고, 기초 레슨이면 **파일 삭제**
- [ ] `visualizations/` — `.html` 에셋 + index.json (샌드박스·토큰 준수, 자체완결, 외부 네트워크 0)
- [ ] `golden/` — ai-compiler-engineer가 SIMULATE 셀에 대해 생성 (저작자는 비워둠)
- [ ] `notes.md` — 검수자용 설계 의도

## 품질 게이트(단계 2 Validate)가 검사하는 것
3프레임워크 완전성 · 개념 본문 완전성(math `body` 또는 기존 easy/master) · viz 샌드박스·외부 네트워크 금지 · 모델 레슨 응용/아키텍처 정합 · 난이도 3종 완전성 · 개념↔실습 정합.
