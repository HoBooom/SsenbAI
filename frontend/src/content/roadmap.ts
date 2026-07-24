/**
 * AI 엔지니어 커리큘럼 로드맵 (2026-07-11) — 커리큘럼 페이지 좌측 "흐름 맵" + 우측 목차.
 *
 * 설계 원칙(사용자 확정):
 * - 입문자 친화: 과목 카드는 번호·제목·대표 토픽 칩만. 별표(⭐)·"계보 맵/병행 앵커" 같은
 *   내부 라벨은 넣지 않는다(처음 보는 유저가 이해 못하는 요소 제거).
 * - 흐름 우선: 기초 → 코어 → LLM·에이전트 코어 → 전공 브랜치 → 수렴 5단계.
 * - 기초·코어 단계는 2과목을 가로로 배치(columns:2), 나머지는 세로 1열.
 * - 우측 상세: 챕터를 접고/펼쳐 세부목차(subs)를 본다(수학 과목의 세부 목차와 같은 감각).
 * 실제 레슨 콘텐츠는 현재 수학 과목만 존재(trackId) — 나머지는 로드맵 미리보기.
 */
import type { TrackId } from "@/lib/types";

export interface RoadmapChapter {
  title: string;
  hint?: string;
  /** 세부 목차(펼치면 보이는 하위 항목) */
  subs?: string[];
}

export interface RoadmapSubject {
  no: number;
  id: string;
  title: string;
  oneLiner: string;
  tag?: { label: string; tone: "info" | "hot" | "muted" };
  chips: string[];
  trackId?: TrackId;
  status: "available" | "preview";
  chapters: RoadmapChapter[];
}

export interface RoadmapStage {
  key: string;
  label: string;
  sub: string;
  required: boolean;
  note?: string;
  /** 과목 배치 열 수 — 기초·코어는 2(가로), 그 외 1 */
  columns: 1 | 2;
  subjects: RoadmapSubject[];
}

export const ROADMAP: RoadmapStage[] = [
  {
    key: "foundation",
    label: "기초",
    sub: "FOUNDATION",
    required: true,
    columns: 2,
    note: "AI를 다루는 데 필요한 도구와 수학을 손에 익힙니다.",
    subjects: [
      {
        no: 1,
        id: "programming-data",
        title: "프로그래밍·데이터 for 인공지능",
        oneLiner: "데이터를 다루는 파이썬·pandas·SQL을 압축해서 손에 익힙니다.",
        chips: ["파이썬", "numpy", "pandas", "SQL", "시각화·EDA"],
        status: "preview",
        chapters: [
          { title: "파이썬 브리지", hint: "데이터에 필요한 파이썬만 압축", subs: ["리스트와 딕셔너리 — 데이터를 담는 두 그릇", "함수와 반환 — 코드를 부품으로", "컴프리헨션 — 반복문을 한 줄로", "에러 메시지 읽기 — 원인을 찾기", "AI 연결: AI가 쓴 데이터 코드 검증하기"] },
          { title: "numpy와 텐서 감각", hint: "shape로 세상을 읽는 눈", subs: ["배열 생성과 dtype — 숫자의 그릇 고르기", "인덱싱·슬라이싱 — 원하는 조각만", "shape와 축(axis) — 덩어리의 모양 읽기", "브로드캐스팅 — 모양이 다른 배열 계산 규칙", "벡터화 — 반복문 없이 한 방에", "실무: shape 버그 사냥 · 벡터화 리팩터링"] },
          { title: "pandas I — 불러오고 자르기", hint: "어떤 파일이든 DataFrame으로", subs: ["Series와 DataFrame — 표를 다루는 두 단위", "csv·excel·json 로딩", "인덱싱과 필터링 — 조건으로 행 고르기", "정렬과 요약 — 데이터의 첫인상", "AI 연결: 학습 데이터셋의 최소 요건"] },
          { title: "pandas II — 다듬기", hint: "정제가 성능의 절반", subs: ["결측치 — 비어있음 처리하기", "이상치 — 튀는 값의 탐지·판단", "groupby — 집단으로 묶어 요약", "병합(merge·concat) — 흩어진 테이블 합치기", "시계열 기초 — 시간 축으로 다루기", "실무: 로그 → 학습 테이블 파이프라인"] },
          { title: "SQL for AI", hint: "데이터는 DB에 산다", subs: ["SELECT와 WHERE — 필요한 것만", "JOIN — 테이블과 테이블 잇기", "집계와 GROUP BY — DB에서 바로 요약", "서브쿼리 — 질의 속의 질의", "AI 연결: 서비스 DB → 피처 추출 쿼리"] },
          { title: "시각화와 EDA", hint: "그려봐야 보인다", subs: ["matplotlib 기본기 — 축·범례·서브플롯", "분포 보기 — 히스토그램·박스플롯", "관계 보기 — 산점도·상관", "범주 비교 — 막대·히트맵", "AI 연결: EDA 리포트 → 모델링 의사결정"] },
          { title: "개발자 기본기", hint: "가상환경·JSON·API 기초", subs: ["가상환경과 패키지 — 프로젝트마다 다른 방", "JSON — 시스템들의 공용어", "HTTP와 API 기초 — 요청과 응답", "AI 연결: LLM API 호출 한 번 뜯어보기"] },
          { title: "통합: 데이터 파이프라인", hint: "수집→적재→정제→검증→EDA" },
        ],
      },
      {
        no: 2,
        id: "math",
        title: "수학 for 인공지능",
        oneLiner: "GPU 없이 체화하는 AI 수학 — 데이터 표현부터 트랜스포머 수학까지.",
        tag: { label: "학습 가능", tone: "info" },
        chips: ["선형대수", "미분", "확률·통계", "최적화"],
        trackId: "math",
        status: "available",
        chapters: [],
      },
    ],
  },
  {
    key: "core",
    label: "코어",
    sub: "CORE",
    required: true,
    columns: 2,
    note: "정형 데이터의 머신러닝과 신경망의 기본기를 세웁니다.",
    subjects: [
      {
        no: 3,
        id: "machine-learning",
        title: "머신러닝",
        oneLiner: "정형 데이터 실무의 표준 — 베이스라인부터 부스팅·비지도까지.",
        chips: ["회귀", "랜덤포레스트", "XGBoost·LightGBM", "k-means·PCA", "평가·검증"],
        // 실제 ml 트랙 연결(2026-07-24) — 18장 v2 콘텐츠. math와 동일하게 trackId로
        // 실 커리큘럼을 로드한다(정적 chapters는 trackId 미설정 시 미리보기 폴백용).
        trackId: "ml",
        tag: { label: "학습 가능", tone: "info" },
        status: "available",
        chapters: [
          { title: "학습이라는 문제", hint: "과적합·일반화·편향-분산", subs: ["지도와 비지도 — 정답이 있는/없는 학습", "학습/검증/테스트 분할", "과적합과 일반화 — 외운 모델 vs 이해한 모델", "편향-분산 트레이드오프", "AI 연결: 새 데이터에서도 될까"] },
          { title: "선형·로지스틱 회귀", hint: "실무의 영원한 베이스라인", subs: ["선형회귀 — 직선 하나로 예측", "손실과 경사하강 — 오차를 줄이는 방향", "로지스틱 회귀 — 직선으로 확률 만들기", "규제(릿지·라쏘) — 과적합 브레이크", "실무: 베이스라인 파이프라인 · 확률 스코어"] },
          { title: "단일 모델의 시대 (계보)", hint: "kNN·나이브베이즈·SVM·결정트리", subs: ["kNN — 비슷한 것끼리, 차원의 저주", "나이브베이즈 — 독립 가정의 힘과 한계", "SVM — 마진 최대화", "결정트리 — 읽을 수 있는 규칙", "아이디어 생존 지도 — RAG·부스팅으로"] },
          { title: "랜덤포레스트", hint: "여러 그루의 투표", subs: ["배깅 — 흔들어 뽑아 여러 모델", "랜덤포레스트 — 트리들의 앙상블", "OOB와 검증 — 공짜 검증 데이터", "피처 중요도 — 무엇을 보고 있나", "실무: 해석 가능한 ML 리포트"] },
          { title: "XGBoost·LightGBM", hint: "정형 데이터 실무의 심장", subs: ["부스팅 — 앞 모델의 오차를 보정", "그래디언트 부스팅", "XGBoost의 정규화 — 과적합 제어", "LightGBM — 더 빠르게, 더 크게", "조기 종료와 튜닝", "실무: 이탈 예측·신용 스코어링·수요 예측·대회형 워크플로"] },
          { title: "비지도: k-means·PCA·UMAP", hint: "정답 없이 구조 찾기", subs: ["k-means — 할당과 갱신의 반복", "군집 개수와 한계", "PCA — 분산이 큰 방향으로 요약", "t-SNE·UMAP — 고차원을 2D로", "실무: 세그먼테이션 · 이상 탐지 전처리"] },
          { title: "평가와 검증", hint: "숫자 하나로 속지 않기", subs: ["혼동행렬 — 맞음과 틀림의 네 얼굴", "정밀도와 재현율", "F1과 ROC-AUC", "교차검증 — 운에 속지 않는 평가", "하이퍼파라미터 튜닝", "AI 연결: 불균형 데이터의 지표 함정"] },
          { title: "sklearn 파이프라인·특성공학", hint: "누수를 막는 순서", subs: ["인코딩과 스케일링", "파이프라인 — 전처리와 모델을 하나로", "데이터 누수 — 미래를 훔쳐보는 실수", "특성 선택 — 덜어내서 좋아지는 경우", "AI 연결: 프로덕션 전처리 파이프라인"] },
          { title: "통합: 정형 ML 엔드투엔드", hint: "전처리→베이스라인→부스팅→평가" },
        ],
      },
      {
        no: 4,
        id: "deep-learning",
        title: "딥러닝",
        oneLiner: "퍼셉트론에서 트랜스포머까지 — 현대 AI의 공용 엔진을 조립합니다.",
        chips: ["MLP", "PyTorch", "CNN·ResNet", "Transformer", "임베딩"],
        status: "preview",
        chapters: [
          { title: "퍼셉트론에서 신경망으로 (계보)", hint: "선형의 벽과 층의 발견", subs: ["퍼셉트론 — 뉴런을 수학으로", "XOR 문제 — 직선 하나로 안 되는 것", "층을 쌓다 — 비선형과 표현력", "한계와 계승 — 그래서 MLP로"] },
          { title: "MLP", hint: "순전파와 역전파를 손으로", subs: ["순전파 — 입력이 출력이 되기까지", "손실 함수 — 얼마나 틀렸나", "역전파 — 틀린 만큼 거꾸로", "활성화 함수 — 꺾어야 배운다", "numpy로 MLP 조립", "실무: 모든 모델의 마지막 층"] },
          { title: "PyTorch 학습 루프", hint: "학습 코드의 표준 구조", subs: ["텐서와 autograd", "nn.Module — 모델을 부품으로", "Dataset과 DataLoader", "학습 루프 조립 — 순전파→손실→역전파→갱신", "실무: AI가 쓴 학습 코드 검증"] },
          { title: "학습 안정화", hint: "초기화·배치정규화·드롭아웃", subs: ["가중치 초기화 — 시작점이 운명", "배치 정규화 — 분포를 고르게", "드롭아웃 — 일부러 빼먹으며 배우기", "learning rate와 스케줄", "AI 연결: 과적합 진단 시나리오"] },
          { title: "CNN과 ResNet", hint: "공간을 읽는 눈, 잔차 연결", subs: ["합성곱 — 필터가 훑으며 특징 찾기", "풀링과 수용영역", "shape 추적 — 층마다 모양 계산", "깊이의 벽 — 그냥 쌓으면 나빠진다", "잔차 연결(ResNet)", "실무: 전이학습 · 백본 선택"] },
          { title: "RNN·LSTM — 순서의 문제 (계보)", hint: "상태 전달의 발명과 병목", subs: ["순서가 있는 데이터", "상태 전달 — 이전 기억을 다음으로", "LSTM 게이트 — 잊을 것과 남길 것", "한계와 계승 — 그래서 어텐션으로"] },
          { title: "Transformer", hint: "어텐션 — 현대 AI의 공용 엔진", subs: ["어텐션의 직관 — 어디를 볼지 배우기", "Q·K·V — 질의, 열쇠, 값", "scaled dot-product attention", "multi-head — 여러 관점으로", "positional encoding — 순서 주입", "residual과 layer norm", "실무: GPT 디코더 · 확장 지도(ViT·SASRec)"] },
          { title: "토크나이저·임베딩", hint: "의미를 공간으로", subs: ["토큰화와 BPE", "임베딩 공간 — 의미가 거리로", "사전학습→파인튜닝", "스케일링 법칙", "실무: RAG·추천·시맨틱 캐시"] },
          { title: "통합: 미니 언어모델", hint: "토크나이저→임베딩→블록→헤드→샘플링" },
        ],
      },
    ],
  },
  {
    key: "llm-core",
    label: "LLM·에이전트 코어",
    sub: "LLM · AGENT CORE",
    required: true,
    columns: 1,
    note: "완성된 LLM을 시스템으로 부리는 기술 — 이 커리큘럼의 척추.",
    subjects: [
      {
        no: 5,
        id: "llm-agent",
        title: "LLM·에이전트 엔지니어링",
        oneLiner: "프롬프트 → 컨텍스트 → 하네스 → 루프. LLM을 시스템으로 만드는 척추.",
        tag: { label: "2026 핵심", tone: "hot" },
        chips: ["컨텍스트 엔지니어링", "RAG", "하네스 설계", "루프 엔지니어링", "LoRA·QLoRA"],
        status: "preview",
        chapters: [
          { title: "임베딩과 사전학습의 진화 (계보)", hint: "word2vec에서 챗봇까지", subs: ["word2vec — 단어를 벡터로", "BERT — 양방향 문맥, 생성 불가", "GPT 계열 — 다음 토큰 예측", "인스트럭션 튜닝과 RLHF", "생존 지도: BERT는 리랭커·분류로"] },
          { title: "LLM 다루기", hint: "샘플링·컨텍스트·구조화 출력", subs: ["모델 계열과 선택 기준", "샘플링 파라미터 — temperature·top-p", "컨텍스트 윈도우", "구조화 출력 — JSON으로 받기", "실무: 비용·로깅 내장 호출 · 모델 티어링"] },
          { title: "컨텍스트 엔지니어링", hint: "무엇을 보여줄 것인가", subs: ["프롬프트 구조 — 지시·컨텍스트·형식", "few-shot과 CoT", "컨텍스트 소스 — 검색·메모리·도구 출력", "컨텍스트 예산 — 요약·컴팩션", "방어적 설계 — 인젝션 대비", "실무: 버전 관리 · 컨텍스트 조립기"] },
          { title: "도구 연결 프로토콜", hint: "tool calling·MCP·권한", subs: ["tool calling — 모델이 도구를 고르게", "function schema — 지킬 계약서", "MCP — 현재의 표준 사례", "권한과 보안 모델", "AI 연결: 자연어 → 정형 API 게이트웨이"] },
          { title: "RAG", hint: "모델 밖 지식을 붙이는 표준", subs: ["왜 RAG인가 — 환각·최신성", "청킹과 인덱싱", "임베딩 검색과 벡터DB", "하이브리드 검색 — BM25+벡터", "리랭킹 — BERT 계보의 부활", "실무: 사내 Q&A · 하이브리드+리랭커 · 시맨틱 캐시 · 검색 평가"] },
          { title: "하네스 설계", hint: "도구·권한·가드레일·상태", subs: ["하네스란 — 모델과 세계의 안전한 접점", "도구 설계 — 쥐여줄 손 고르기", "메모리와 상태", "가드레일 — 실행 전 확인·후 검증", "권한 경계 — 도구별 분리", "실무: 고객지원 에이전트 · 휴먼 체크포인트"] },
          { title: "루프 엔지니어링", hint: "reason-act에서 검증 루프까지", subs: ["reason-act 루프", "ReAct와 계획", "검증 루프 — 스스로 확인·수정", "멀티에이전트 — 역할을 나눈 루프", "평가 인 더 루프", "실무: 리서치 에이전트 · 실패 모드 설계"] },
          { title: "오픈 웨이트 LLM·자체 호스팅", hint: "내 모델을 내 서버에서", subs: ["오픈 웨이트 생태계·라이선스", "로컬 추론", "AI 연결: API vs 자체 호스팅 의사결정"] },
          { title: "LoRA·QLoRA 커스터마이징", hint: "얇게 덧대어 고치기", subs: ["의사결정: 프롬프트 vs RAG vs 파인튜닝", "LoRA — 저랭크 어댑터의 원리", "QLoRA와 양자화", "학습 데이터셋 구축", "실무: 도메인 파인튜닝 파이프라인"] },
          { title: "LLM 평가", hint: "생성물 품질을 재는 법", subs: ["골든셋 — 평가의 출발점", "LLM-as-judge와 그 한계", "페어와이즈와 Elo", "RAG·에이전트 평가", "AI 연결: 산출물에 평가 파이프라인 부착"] },
          { title: "통합: 도메인 Q&A 에이전트 서비스", hint: "컨텍스트+하네스+루프+평가를 서비스로" },
        ],
      },
    ],
  },
  {
    key: "branch",
    label: "전공 브랜치",
    sub: "BRANCH",
    required: false,
    columns: 1,
    note: "관심 분야를 골라 심화합니다 — 순서는 자유.",
    subjects: [
      {
        no: 6,
        id: "cv-multimodal",
        title: "컴퓨터비전·멀티모달",
        oneLiner: "이미지를 읽고, 오려내고, 언어와 잇습니다.",
        chips: ["전이학습", "YOLO", "ViT", "SAM", "CLIP", "VLM·VLA"],
        status: "preview",
        chapters: [
          { title: "비전 데이터와 증강", hint: "모델보다 데이터가 먼저", subs: ["이미지의 표현 — 픽셀·채널·해상도", "전처리와 정규화", "데이터 증강 — 하나를 열처럼", "AI 연결: 데이터셋 구축 전략"] },
          { title: "수작업 특징에서 CNN으로 (계보)", hint: "특징을 학습하는 전환", subs: ["SIFT·HOG — 사람이 만든 특징", "한계 — 도메인마다 다시 설계", "계승 — 특징을 학습하는 CNN으로"] },
          { title: "분류와 전이학습", hint: "사전학습 백본 위에서", subs: ["백본의 계보 — AlexNet→ResNet→ViT", "전이학습 전략 — 얼리고·녹이고·다듬기", "파인튜닝 실전 — 작은 데이터로 큰 성능", "실무: 제조 불량 검사 · 의료·문서 분류"] },
          { title: "객체 탐지: R-CNN에서 YOLO로", hint: "무엇이 어디에, 실시간으로", subs: ["R-CNN 계열 (계보) — 정확하지만 느림", "IoU와 NMS", "YOLO — 한 번 보고 전부 찾기", "앵커와 그리드", "실무: CCTV 탐지 · 엣지 배포"] },
          { title: "SAM과 분할", hint: "픽셀 단위로 오려내기", subs: ["분할의 종류 — 시맨틱·인스턴스", "SAM — 프롬프트로 오려내는 파운데이션", "실무: SAM 기반 라벨링 자동화"] },
          { title: "ViT", hint: "이미지를 토큰으로", subs: ["패치 임베딩 — 이미지를 단어처럼", "CNN vs ViT — 귀납 편향과 데이터 크기", "실무: 백본 결정 구조"] },
          { title: "CLIP과 멀티모달 임베딩", hint: "이미지와 텍스트가 한 공간에", subs: ["대조학습 — 짝을 가깝게", "제로샷 분류 — 학습 없이 새 클래스", "실무: 이미지 검색 · 제로샷 태깅"] },
          { title: "VLM·VLA", hint: "보고, 말하고, 움직이다", subs: ["멀티모달 LLM — 이미지가 컨텍스트로", "VLM 활용 — 이미지 Q&A·문서 이해", "VLA — 비전-언어-행동", "실무: 로봇 제어 스택에서 VLA의 위치"] },
          { title: "통합: 매장 영상 분석 서비스", hint: "탐지+분할+검색+리포트" },
        ],
      },
      {
        no: 7,
        id: "generative",
        title: "생성형 모델링",
        oneLiner: "분류가 아니라 창조 — 분포를 배워 새로 뽑습니다.",
        chips: ["VAE", "DDPM", "Latent Diffusion", "ControlNet", "Flow Matching"],
        status: "preview",
        chapters: [
          { title: "생성이라는 문제", hint: "경계 긋기 vs 세계 그리기", subs: ["판별과 생성", "latent variable — 보이지 않는 손잡이", "AI 연결: 생성 모델 계보 한눈에"] },
          { title: "AE에서 VAE로", hint: "잠재공간에 확률을 입히다", subs: ["AE (계보) — 압축은 되지만 생성은 안 됨", "VAE — 잠재공간을 확률로", "잠재공간 보간", "실무: Latent Diffusion의 압축기로 현역"] },
          { title: "GAN (계보)", hint: "적대가 만든 선명함", subs: ["생성자와 판별자 — 위조범과 감별사", "모드 붕괴와 학습 불안정", "계승 — 안정적인 확산모델로"] },
          { title: "DDPM", hint: "노이즈를 걷어내며 그리기", subs: ["forward — 이미지를 노이즈로", "reverse — 노이즈에서 이미지로", "샘플링 스텝 — 품질과 속도", "실무: 이미지·오디오·분자 설계"] },
          { title: "Latent Diffusion", hint: "텍스트에서 이미지로", subs: ["왜 latent에서 — 압축 공간에서 확산", "텍스트 인코더 — 프롬프트가 조건으로", "파이프라인 — 인코더→UNet→VAE", "실무: 생성 서비스 · 파라미터 튜닝"] },
          { title: "ControlNet과 제어 생성", hint: "정확히 이렇게", subs: ["조건 주입 — 스케치·포즈·깊이", "실무: 스케치→시안 생성"] },
          { title: "Flow Matching과 최신 동향", hint: "더 적은 스텝, 곧은 경로", subs: ["확산 vs 플로우", "영상 생성 — 시간 축이 추가되면", "AI 연결: 영상 생성 서비스의 구조·비용"] },
          { title: "생성물 평가와 안전", hint: "내보내도 되는가", subs: ["생성물 평가 — FID·CLIP score·인간 평가", "안전 필터 — 입력·출력 이중 차단", "저작권과 워터마킹", "실무: 이중 필터 생성 서비스"] },
          { title: "통합: 생성 서비스 전체 흐름", hint: "제어→생성→평가·안전" },
        ],
      },
      {
        no: 8,
        id: "reinforcement",
        title: "강화학습",
        oneLiner: "정답 대신 보상으로 배우는 세계 — RLHF까지.",
        chips: ["MDP", "DQN", "PPO", "RLHF", "DPO"],
        status: "preview",
        chapters: [
          { title: "MDP와 보상", hint: "행동하고, 받고, 배우고", subs: ["에이전트와 환경", "MDP — 상태·행동·보상", "가치함수와 벨만 방정식", "탐험과 활용", "AI 연결: 그리드월드 손계산"] },
          { title: "가치 학습: Q-테이블에서 DQN으로", hint: "가치를 표로, 표가 터지면 신경망", subs: ["Q-learning (계보)", "상태 공간 폭발", "DQN — Q함수를 신경망으로", "경험 재생과 타깃 네트워크", "실무: 시뮬레이션 최적화"] },
          { title: "REINFORCE (계보)", hint: "정책을 직접 미분하다", subs: ["policy gradient", "분산 폭발 — 왜 그대로는 못 쓰나", "계승 — baseline·critic으로"] },
          { title: "Actor-Critic과 PPO", hint: "실무 RL의 기본기", subs: ["actor-critic — 정책과 가치의 분업", "신뢰영역 — 한 번에 너무 많이 바꾸지 않기", "PPO — 클리핑으로 안전하게", "실무: 로보틱스·제어 · RLHF의 엔진"] },
          { title: "RLHF", hint: "사람의 선호가 모델을 길들이다", subs: ["선호 데이터 — 더 나은 답", "보상 모델 — 선호를 점수로", "PPO 정렬", "실무: 챗봇 정렬 파이프라인 · 보상 해킹"] },
          { title: "DPO", hint: "보상 모델 없이 선호를 직접", subs: ["RLHF의 단순화", "DPO 손실 — 선호 쌍에서 바로", "실무: 선호 데이터셋 구축"] },
          { title: "통합: LLM 후학습 파이프라인", hint: "선호 수집→정렬→평가" },
        ],
      },
      {
        no: 9,
        id: "recsys-gnn",
        title: "추천·GNN",
        oneLiner: "클릭과 관계에서 취향을 배웁니다.",
        chips: ["행렬분해", "Two-Tower", "시퀀스 추천", "GNN"],
        status: "preview",
        chapters: [
          { title: "추천이라는 문제", hint: "상호작용 데이터의 문법", subs: ["명시적과 암묵적 피드백", "희소성 — 대부분의 칸은 비어있다", "콜드 스타트", "AI 연결: 추천 평가의 함정"] },
          { title: "이웃 기반 CF (계보)", hint: "나와 비슷한 사람이 산 것", subs: ["유저 기반과 아이템 기반", "한계 — 유저가 늘면 계산 폭발", "계승 — 잠재 요인(MF)으로"] },
          { title: "행렬분해(MF)", hint: "빈칸을 두 행렬로", subs: ["잠재 요인 — 취향을 숨은 축으로", "행렬분해 학습", "임베딩 내적 — 궁합 점수", "실무: 죽지 않는 베이스라인"] },
          { title: "NCF — 딥러닝 추천 1세대 (계보)", hint: "내적의 일반화", subs: ["MLP로 상호작용 학습", "한계와 계승 — 검색 효율 좋은 Two-Tower로"] },
          { title: "Two-Tower", hint: "수억 개 중에서 수백 개로", subs: ["유저 타워와 아이템 타워", "근사 최근접 검색(ANN)", "실무: 커머스 후보 생성 · 임베딩 검색 삼형제"] },
          { title: "시퀀스 추천", hint: "방금 본 것이 다음을 말한다", subs: ["세션과 시퀀스", "SASRec — 어텐션으로 다음 아이템", "실무: 세션 기반 실시간 추천"] },
          { title: "GNN", hint: "관계 그 자체를 배우기", subs: ["그래프 표현 — 노드·엣지·이웃", "메시지 패싱", "GraphSAGE·LightGCN", "실무: 그래프 추천 · 이상 거래 탐지"] },
          { title: "통합: 실서비스 추천 시스템", hint: "후보 생성→랭킹→재랭킹→피드백" },
        ],
      },
    ],
  },
  {
    key: "production",
    label: "수렴",
    sub: "PRODUCTION",
    required: true,
    columns: 1,
    note: "만든 모델을 살아있는 서비스로 배포·운영합니다.",
    subjects: [
      {
        no: 10,
        id: "mlops",
        title: "배포·운영 (MLOps / LLMOps)",
        oneLiner: "잘 만든 모델과 잘 돌아가는 서비스 사이의 거리를 좁힙니다.",
        chips: ["FastAPI 서빙", "Docker", "실험 관리", "추론 최적화", "관측·모니터링", "가드레일"],
        status: "preview",
        chapters: [
          { title: "서빙이라는 문제", hint: "지연·처리량·비용", subs: ["수동 배포에서 컨테이너로 (계보)", "배치와 실시간", "지연·처리량·비용 — 서빙의 세 지표", "AI 연결: 내 브랜치 결과물을 서비스로"] },
          { title: "Git·CLI와 협업 기본기", hint: "코드가 팀과 서버로", subs: ["CLI 감각", "Git — add→commit→push", "브랜치와 PR", "테스트와 디버깅 감각", "AI 연결: AI가 쓴 코드 리뷰 PR"] },
          { title: "FastAPI 모델 서빙", hint: "모델을 API로 감싸기", subs: ["추론 API의 구조", "직렬화 — 모델을 파일로", "비동기 처리", "실무: 배치 vs 실시간 의사결정"] },
          { title: "Docker와 환경 재현", hint: "내 컴퓨터에선 됐는데를 없애기", subs: ["컨테이너 — 환경째로 포장", "이미지 레이어", "실무: 학습≠서빙 문제 해결"] },
          { title: "실험·모델 계보 관리", hint: "재현성이 절반", subs: ["실험 추적 — MLflow·W&B", "모델 레지스트리", "데이터·모델 버전관리", "워크플로 오케스트레이션", "feature store", "실무: 감사 가능한 ML 조직"] },
          { title: "추론 최적화", hint: "양자화·ONNX·vLLM", subs: ["양자화 — 정밀도를 팔아 속도를", "ONNX — 프레임워크를 벗어나", "TensorRT — GPU에 딱 맞게", "vLLM — 연속 배칭·KV 캐시", "실무: LLM 서빙 · 엣지 배포 · 벤치마크"] },
          { title: "관측과 모니터링", hint: "서비스는 조용히 나빠진다", subs: ["로깅과 tracing", "드리프트 — 세상이 변하면 모델은 늙는다", "운영 중 평가", "실무: 로깅→드리프트 알림→재학습 루프"] },
          { title: "가드레일과 안전", hint: "해서는 안 되는 일을 구조로 막기", subs: ["입출력 필터", "PII 보호", "프롬프트 인젝션 방어", "AI 연결: 필터를 아키텍처 어디에"] },
          { title: "운영 자동화", hint: "CI/CD·재학습·A/B", subs: ["CI/CD — 코드가 스스로 배포", "재학습 파이프라인", "A/B 테스트"] },
          { title: "통합: 풀 사이클 (졸업)", hint: "학습→실험추적→서빙→관측→개선" },
        ],
      },
    ],
  },
];

/** id → 과목 빠른 조회 */
export const ROADMAP_SUBJECTS: RoadmapSubject[] = ROADMAP.flatMap((s) => s.subjects);
