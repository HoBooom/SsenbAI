# 챕터 3 §3.6 수식·시각자료 개선 독립 검증 — Round 2

## 이전 라운드 지적 해소 확인

| Round 1 FAIL | 직접 확인한 결과 | 판정 |
|---|---|---|
| 본문은 참고 밴드를 “파란”이라고 부르지만 actual HTML은 `orange-soft` | staging 본문은 `연한 주황색`·`주황색 구간`으로 일치한다. 파란 밴드/구간 문자열은 0개이며 actual SVG band는 `fill/stroke: var(--viz-orange-soft)`다. | 해소 |
| 자산 accessible name이 조건 없는 “실무 통용 범위”로 남음 | source와 생성 HTML의 `full` 상태 accessible name은 “현재 float64·앞쪽 차분 fixture에서 비교할 참고 구간”, “보편 정답 범위가 아님”, “연한 주황색 밴드”를 모두 명시한다. `실무 통용 범위` 문자열은 0개다. | 해소 |

## 판정: PASS

Round 1의 유일한 학습 방해 결함이 본문·생성 source·actual HTML·index에서 모두 해소됐다. 로그축을 처음 읽는 학습자는 접기 없이 축의 방향과 한 칸의 의미를 해독하고, 주황색 참고 구간을 화면에서 찾은 뒤 그것이 현재 fixture에만 속한다는 범위를 읽을 수 있다. 기존 수치·코드·하류 연결과 장의 21개 시각자료에도 회귀가 없다.

### 섹션 점수

| 절 | 점수 | 판정 |
|---|---:|---|
| 3.6 gradient check | 98 | PASS |

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- staging §3.6의 R1 로그축 설명과 fixture 제한은 유지되고, visual 해설의 색 지목 두 곳만 actual asset의 주황색으로 정렬됐다.
- `build-v3-html.py`의 `fd-error-ushape-states` full-state accessible name이 fixture·색·비보편 범위를 말하도록 바뀌었다.
- 생성 HTML은 같은 accessible name과 `--viz-orange-soft` band를 포함한다.
- index의 해당 항목 제목은 `유한차분 오차의 U자 곡선 — 두 오차와 fixture 참고 구간`이며 id·type·bound section·asset·높이 920 계약은 유지된다.
- §3.6의 visual id 배열과 code·`static_output`·code 해설 해시는 canonical과 동일하다.

## 접힘 통독 검사

- §3.6에는 collapse가 없다. 로그 한 칸=10배, 왼쪽 한 칸=`h` 1/10, 아래 한 칸=오차 1/10, `2.4×10^-8=0.000000024`, 큰 `h`의 근사오차와 작은 `h`의 반올림오차, fixture 비보편 경계가 모두 주 흐름에 있다.
- 수식 설명을 열기 위한 별도 조작 없이 U자 곡선의 최저점과 참고 구간을 판단할 수 있다.

## 하류 인용 보존 확인

- gradient check는 학습기가 아니라 검산기라는 역할, 앞쪽 유한차분 식, `f(x,y)=x²y`의 `[12,4]` fixture, dropout·랜덤성 통제, §3.7 역전파 대비가 모두 보존됐다.
- visual 배열과 code 계약은 canonical과 byte-normalized hash가 같고, 새 색·범위 문구 외 수치 상태는 바뀌지 않았다.

## 결함 10유형 재검사

1. **본문 주장이 그림에서 거짓:** 해소. 본문·SVG 모두 연한 주황색이다.
2. **목록 판본 어긋남:** 없음. `h가 클 때/너무 작을 때/전체 U자` 3상태가 유지된다.
3. **인용 문자열이 화면에 없음:** 해소. 지목한 주황색 band가 actual SVG에 있다.
4. **결론 변수 미노출:** 로그축, U자 곡선, 최저점, 참고 band가 노출된다.
5. **고정 높이 잘림:** index 높이 920과 기존 제품 폭 PASS 계약이 유지된다.
6. **색 충돌:** 해소. 본문·source·HTML의 의미색이 일치한다.
7. **무출처 빈도·최상급:** `실무 통용/흔히/보통` 주장이 없다.
8. **근거 없는 순서:** 상태 순서는 오차 원인 두 가지를 합쳐 U자를 읽는 논거가 있다.
9. **자산 간 상호작용:** 다른 visual과 fixture·색 역할 변경이 없어 새 충돌이 없다.
10. **반영 주장 불일치:** 저자 신고를 source·생성물·index·실행으로 독립 확인했고 불일치가 없다.

## 아쉬운 점

없음.

## 남은 관찰 (PASS 사유 아님)

- band는 특정 `h` 후보를 비교하기 쉽게 표시하는 보조 영역이고 최저점 표식 자체는 아니다. 본문이 둘을 명시적으로 구분하므로 오해를 만들지 않는다.

## 자가신고 8건에 대한 판단

- 본문 파란 문자열 0, HTML `실무 통용 범위` 0, accessible name의 fixture·비보편 범위, index 제목, 3상태와 수치 보존: 모두 실제 파일과 일치한다.
- 생성 source를 독립 재실행했다. target SHA-1은 재실행 전후 `023be4605ad79fcee269d4784d5e044d06032b6f`, index SHA-256은 `5dfeb463eb9fe91cbd6823aa89e7a1966800fa0f27aebab18978614b17e29484`로 동일했다. 21개 HTML의 결합 hash도 재실행 전후 동일했다.
- `mathcheck.py`는 현행 노출 자산 21/21 PASS다. 전체 staging 병합 `validate_concept` 위반은 `[]`, index는 29개·unique 29개다.
- 수치를 독립 재계산하면 float64 앞쪽 차분의 최저점은 `h=1e-8`, 오차 `2.43098838836886e-8`이고, `h=1e-4` 기울기는 `4.0001000000078335`다. 본문·asset fixture와 일치한다.

## 잘 된 점 (되돌리지 말 것)

- 본문·source·actual SVG·accessible name의 `연한 주황색` 의미색 일치를 되돌리지 말 것.
- 참고 구간을 현재 float64·앞쪽 차분·`f(x)=x²` fixture에 한정하고 보편 정답 범위가 아니라고 명시한 경계를 되돌리지 말 것.
- 로그축의 10배 읽기와 과학적 표기 풀이, U자의 두 오차 원인, 최저점 수치를 되돌리지 말 것.
- 기존 3상태·fixture·visual id·code/`static_output`·하류 역전파 연결을 되돌리지 말 것.
- 결정론적 생성, index 29개 정합, 현행 21개 `mathcheck` PASS를 되돌리지 말 것.
