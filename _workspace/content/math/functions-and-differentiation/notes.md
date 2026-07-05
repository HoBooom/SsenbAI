# notes — math.functions-and-differentiation (개념 전용 레슨)

- **개념 전용**: 수학 트랙 규칙(content-schema §3)에 따라 notebook.json 미저작, `binds_cells` 미사용. curriculum.json의 sub_topics 6개가 그대로 섹션 골격.
- **깊이 설계**: easy=비유 주도(자판기/빵 공장/기어비/안개 낀 산/믹싱 콘솔/책임 릴레이), 수식 최소. master=극한 정의→선형 근사→chain rule 유도→gradient(코시–슈바르츠 최급방향 증명)→Jacobian/Hessian(차원 명시·레이아웃 규약)→수치미분 오차 해석(Taylor)→2층 backprop 전 유도까지, 같은 친절함으로 전공·석사 깊이.
- **손계산 앵커**: f(x,y)=x²y @(2,3) 하나로 3·4·5절을 관통 — ∇f=(12,4), Hessian=[[6,4],[4,0]], 전방차분 12.0003(오차 3e-4 = ½f''h와 일치)·중심차분 12(2차식이라 정확). 전부 재계산 검증 완료. 검수 시 이 수치 사슬의 일관성을 우선 확인 요망.
- **점증성**: 선행 챕터(linear-algebra-numerics)의 벡터/행렬 곱/코시–슈바르츠/부동소수점 상쇄를 명시적으로 재사용. 6절 말미에 다음 챕터(최적화) 예고.
- **검수 포인트**: (1) chain rule 유도의 선형 근사 논증 엄밀성 수준(L1 대상 적정성), (2) matrix calculus 혼합 규약(분자 레이아웃 + gradient 열벡터) 서술의 혼동 여지, (3) gradient check 임계값(1e-7)·h 권장값의 실무 통용성.
