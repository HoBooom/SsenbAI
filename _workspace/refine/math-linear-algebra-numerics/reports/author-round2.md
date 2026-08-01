# 챕터 2 개선 저자 보고 — Round 2

## R1 FAIL 해소

| 지적 | 실제 변경 |
|---|---|
| §1 전치 설명 위치·shape 수리 규칙 | 잘못 들어간 flow 5 해설을 구분선으로 복원하고, 전치 해설을 실제 `transpose-flip` visual의 `body_md`로 이동했습니다. 훅과 주 설명에서 “안쪽 차원만”, “모양이 어긋나면 전치” 규칙을 제거하고, 어텐션 $K^T$의 축 의미와 임의 전치의 조용한 오류를 명시했습니다. |
| §2 rank 상태 선공개 | §2 본문은 `concept.json`과 exact로 보호했습니다. HTML의 그림자 상태는 `z` 제거 규칙만 보여 주고 `S`·충돌·역변환 결론을 노출하지 않습니다. 겹침 상태에서만 두 투영선·같은 출력 `S`·복원 불가 결론이 나타납니다. 고정 note도 중립적인 상태 탐색 안내로 바꿨습니다. |
| route-C 600px 잘림 | 세 자산을 `bbox_inches=tight`가 아닌 고정 캔버스로 재생성하고 높이를 3.4in으로 줄였습니다. 718px 무대 폭에서 문서 chrome 190px을 보수적으로 더한 총높이 추정은 sensitivity 529.1px, ellipse/loss 538.7px로 모두 600px 미만입니다. |
| sensitivity 상태 점프 | 두 상태의 `viewBox`를 `0 0 518.4 244.8` 하나로 고정했습니다. 상태 전환 시 표시 비율이 동일합니다. |

## 함께 정리한 남은 관찰

- broadcasting 버튼과 본문 라벨을 `[벡터] → [가상 확장] → [결과]` 한국어로 통일하고 영어는 `data-en`에 유지했습니다.
- index의 `condition-number-ellipsoid` 제목을 실제 2D 화면과 같은 “단위 원→타원”으로 교정했습니다.
- float64 ULP의 JS는 IEEE-754 다음 비트 패턴을 직접 계산하고, 독립 ref는 `np.spacing(large)`로 재유도합니다. 상수 2 대 상수 2 비교를 제거했습니다.
- R1에서 통과한 broadcasting fixture, 실제 float 소실, condition 상대오차 척도, normalization/regularization 구분, CPU/GPU 모델은 변경하지 않았습니다.

## 독립 검산

- 신규 HTML `mathcheck`: **9/9 PASS**.
- §2 staging과 `concept.json`의 section 객체: **exact**.
- rank 상태별 DOM 검사: 그림자 상태에 `같은 출력 S`·`출력만으로` **0건**, 겹침 상태에 두 문면 존재.
- route-C 고유 `viewBox`: sensitivity `1개`, ellipsoid `1개`, loss landscape `1개`.
- 시스템 Python 코드→`static_output`: **7/7 exact**.
- 재생성 전후 SHA-256: **9/9 동일**.
- index 불변식: **13 items**, `interactive=11, plot=1, frames=1` 유지.

## 실제 R1→R2 편집 범위

- staging: §1 flow 0·5·12·14, §3 broadcasting visual 해설 1블록.
- visual source: rank 3상태 단계 분리, broadcasting 라벨, float ULP 계산, route-C 고정 캔버스.
- index: ellipsoid 제목 1건.
- §2 staging 본문, §4·§5·§6의 R1 교정, fixture, 코드, frames, `.v2-frames.py.bak`은 되돌리지 않았습니다.
