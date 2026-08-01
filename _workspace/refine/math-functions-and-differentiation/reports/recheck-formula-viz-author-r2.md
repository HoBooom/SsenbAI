# 챕터 3 수식·시각자료 개선 — 저자 Round 2

## 결과

Round 1 독립 검증의 유일한 FAIL만 수정했습니다. §3.3·§3.5와 §3.6의 수치·로그축 설명·code·visual 배열은 보호했습니다.

- 본문 두 곳의 존재하지 않는 `파란 밴드/구간`을 실제 화면과 같은 `연한 주황색 밴드/주황색 구간`으로 교정했습니다.
- `full` 상태의 SVG accessible name에서 `실무 통용 범위`를 제거했습니다. 이제 `현재 float64·앞쪽 차분 fixture에서 비교할 참고 구간`이며 `보편 정답 범위가 아님`을 직접 밝힙니다.
- index 자기 항목 제목도 `두 오차와 fixture 참고 구간`으로 맞췄습니다.
- 밴드의 수치 `10^-6~10^-4`, 주황 토큰, 최저점 `h=10^-8 / error=2.4e-8`, 3상태 계약은 바꾸지 않았습니다.

## 증거

- 본문 `파란 ... 밴드/구간` 0건, current HTML `실무 통용 범위` 0건.
- `fd-error-ushape-states.html` mathcheck PASS; 장 노출 current HTML **21/21 PASS**.
- 생성 소스 재실행 전후 target SHA-1 동일: `023be4605ad79fcee269d4784d5e044d06032b6f`.
- staging 전 절을 canonical에 메모리 병합한 `validate_concept` 위반 0.
- index 29개·unique 29개 유지. 해당 자산은 3상태·기존 fixture를 유지합니다.

## 수정 범위

- staging §3.6 `06-gradient-check.json`
- current builder `visualizations/src/build-v3-html.py`
- `fd-error-ushape-states.html`
- index의 `fd-error-ushape-states` 제목 1개

독립 검증자가 지적한 색 지목과 범위 위계의 인과를 직접 제거했으며, 추가 비차단 변경은 없습니다.
