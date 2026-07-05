# 저작 노트 — math.linear-algebra-numerics (개념 전용 레슨)

- **개념 전용 레슨**(content-schema §3): 수학 트랙이므로 notebook.json·블록 셀·binds_cells를 저작하지 않음 — concept.json 단독 완결. 섹션 6개는 curriculum.json의 sub_topics를 골격 그대로 승격(id 케밥, title 동일 순서).
- **깊이 설계**: easy = 비유 주도(여러 저울 계량=행렬곱, 그림자=rank, 도장 찍기=broadcasting, 트럭 저울 위의 동전=흡수, 가위 두 날=condition number), 수식 최소. master = 같은 친절 톤으로 전공·석사 깊이 — 행렬곱 정의·비가환·(AB)^T=B^T A^T 유도, rank-nullity·역행렬 존재 동치조건, broadcasting 알고리즘·stride-0 내부구현, IEEE 754·흡수/소거·log-sum-exp 유도, κ(A)=‖A‖‖A^{-1}‖ 상대오차 상한 유도, GPU 산술강도·혼합정밀. 모든 기호는 첫 사용 시 정의.
- **수치 예제 재계산 검증 완료**(생성 스크립트 verify()에서 순수 파이썬으로 전부 재계산·assert): AB=[[19,22],[43,50]]·BA 비가환·전치 항등식, 2×2 역행렬 [[1,-1],[-1,2]], rank-1 충돌 예제 B(1,0)=B(0,0.5)=(1,2), 3×3 det=0, broadcasting 두 표, LSE(1000,1001,1002)=1002.4076·softmax(0.0900,0.2447,0.6652), κ₂≈4.0×10⁴·실측 증폭 ≈2.8×10⁴(상한 이내), 해 점프 (1,1)→(0,2).
- **검수 포인트**: (1) KaTeX 렌더 확인 — pmatrix·underbrace·overline 포함, (2) 5·6섹션의 AI 연결 서술(preconditioning 해석, im2col, bf16/fp16 비트 구성)이 L1 독자에게 과하지 않은지 톤 확인, (3) citations 키(Strang2016/Higham2002/Hu2022/Harris2020/Goldberg1991/Micikevicius2018/Trefethen1997/Vaswani2017)는 전역 서지 레지스트리 확정 시 키 정합 필요.
- 분량: body_md 총 22,731자(목표 15k~25k 내). 각 섹션 easy 5문단 / master 6~8문단.
