import fs from "node:fs";

const path = "_workspace/content/ml/dimensionality-reduction/notebook.json";
const doc = JSON.parse(fs.readFileSync(path, "utf8"));
const code = new Map(doc.cells.filter((cell) => cell.type === "code").map((cell) => [cell.id, cell]));

const sections = [
  {
    n: "13.1", slug: "pca-axis", title: "PCA 축과 변환 artifact를 점검합니다",
    scenario: "64열 숫자 표현을 두 좌표로 줄여 탐색 화면에 올려야 합니다. 좌표가 다시 계산될 때마다 달라지거나 열 순서가 바뀌어도 조용히 통과하면 분석 결과를 비교할 수 없습니다.",
    rows: [["입력", "sklearn digits 1,797행 × 64열"], ["표현", "32×32 원시 사진이 아니라 8×8 block-count 계열"], ["첫 출력", "분산 비율·loading shape"], ["둘째 출력", "독립 재학습 뒤 첫 5개 학습행 score"]],
    request: "64열을 같은 설정으로 두 번 독립 실행해 결정론성을 확인해 주세요. 두 번째 실행은 전체 자료에 다시 fit한 뒤 첫 다섯 학습행의 좌표만 출력하고, 운영에서는 이 재실행을 artifact 재사용으로 오해하지 않도록 구분해 주세요.",
    choices: [["원 단위 PCA", "구현은 단순하지만 열별 분산 크기가 축 선택을 지배할 수 있습니다."], ["표준화 후 PCA", "상대적 변화를 비교할 수 있지만 평균·scale도 artifact로 묶어야 합니다."], ["t-SNE 2차원", "탐색 지도에는 유용하지만 새 표본 transform 계약이 없어 이번 serving 요구와 맞지 않습니다."]],
    pick: "표준화 후 PCA를 고릅니다. 이 선택은 두 좌표가 label을 가장 잘 설명한다는 뜻이 아니라, 같은 전처리 계약 아래 분산이 큰 선형 축을 재현한다는 뜻입니다.",
    tree: ["configs/pca.yaml        # 두 셀 모두 같은 설정", "src/replay_fit.py        # 각 셀이 전체 자료에 독립 fit", "src/inspect_train_rows.py # 둘째 셀은 첫 5개 학습행만 transform", "docs/serving-contract.md # 운영은 저장 Pipeline 재사용"],
    prompt: "digits 64열을 같은 설정으로 두 번 독립 실행해줘. 두 번째도 전체 데이터에 scaler랑 PCA를 새로 fit한 다음 첫 5개 학습행 좌표만 보여주고, 이 결과가 저장 artifact를 재사용한 증거는 아니라고 써줘. 운영 계약은 별도로 정리해줘.",
    harness: {name:"pca-projection", situation:"두 교육 셀은 sklearn digits 전체 64열에 각각 독립 fit합니다.", contract:"둘째 셀은 첫째 artifact를 불러오지 않고 같은 설정으로 재실행하며, 첫 5개 학습행만 transform합니다.", require:"현재 실행과 운영 목표를 분리해 기록합니다. 운영에서는 학습된 scaler·PCA Pipeline과 열 순서를 저장해 새 표본에 재사용해야 합니다.", forbid:"독립 재실행을 artifact 재사용이나 새 표본 serving 검증으로 부르지 않고, 8×8 값을 원시 사진이라고 부르지 않습니다."},
    first:"ml-13-01-pca-fit", second:"ml-13-01-pca-transform",
    firstLead:"전체 digits에 scaler와 PCA를 fit해 분산 비율과 loading shape를 확인합니다. 이 셀은 artifact 파일을 저장하지 않습니다.",
    secondLead:"같은 설정으로 scaler와 PCA를 다시 fit한 뒤 첫 5개 학습행의 score를 출력합니다. 셀의 기존 학습 목표·힌트에 적힌 ‘같은 artifact’와 ‘새 표본’은 운영 목표이며, 이 고정 코드는 그 재사용 경로를 실행하지 않습니다.",
    bridge:"첫 셀은 전체 1,797행으로 scaler와 PCA를 학습해 분산 비율 `[0.1203, 0.0956]`과 `(2, 64)` loading shape를 확인했습니다. 다음 셀은 첫 셀의 객체를 불러오지 않고, **같은 전체 자료에 scaler와 PCA를 다시 독립 fit**한 뒤 첫 5개 학습행만 `transform`합니다. 따라서 같은 숫자는 고정 데이터·설정의 재현성을 보일 뿐, 저장 artifact 재사용이나 새 표본 serving을 증명하지 않습니다.",
    codeLines:"X_scaled = StandardScaler().fit_transform(X)\npca = PCA(n_components=2, random_state=42).fit(X_scaled)\nZ = pca.transform(X_scaled[:5])",
    output:"[0.1203, 0.0956]\n(2, 64)\n[[-1.914, -0.955], [-0.589, 0.925], [-1.302, -0.317], [3.021, -0.869], [-4.529, -1.093]]",
    judgments:["**위험** — `fit_transform(X)`를 serving batch에 다시 실행하면 평균·scale·축이 바뀌어 좌표를 비교할 수 없습니다.", "**판정** — loading shape `(2, 64)`는 두 축이 64개 특성에 대응함을 보입니다. 두 분산 비율의 합이 낮으므로 2차원은 탐색용 요약이지 무손실 표현이 아닙니다.", "**한계** — score의 부호와 절대 위치는 component 부호에 따라 뒤집힐 수 있습니다. 거리·복원과 artifact hash를 함께 비교합니다."],
    pitfalls:[["serving에서 다시 fit", "`StandardScaler().fit_transform(batch)`", "batch마다 좌표계가 달라집니다."], ["열 순서 미검증", "`pca.transform(df.to_numpy())`", "오류 없이 다른 특성이 같은 loading에 곱해집니다."], ["표현 provenance 생략", "`X.reshape(-1, 8, 8)`만 보고 raw image라고 기록", "32×32→4×4 블록 집계 경계를 잃습니다."]]
  },
  {
    n:"13.2", slug:"explained-variance-reconstruction", title:"남길 성분 수를 복원 오차와 함께 고릅니다",
    scenario:"64열 block-count 표현을 저장·검색 비용 때문에 줄여야 합니다. 누적 분산 90%만 맞추면 된다는 요청이 왔지만, 특정 획 위치의 손실과 계산 비용도 함께 봐야 합니다.",
    rows:[["입력", "digits 전체 1,797행 × 64열"], ["scale", "각 count를 16으로 나눈 0~1 공간"], ["후보 k", "5·10·20·40"], ["판정", "누적 분산 + reconstruction MSE"]],
    request:"k=20의 누적 분산과 복원 MSE를 먼저 계산하고, k 후보 표를 만들어 저장량과 품질의 trade-off를 검토해 주세요.",
    choices:[["누적 분산 임계값만 사용", "한 숫자로 고르기 쉽지만 작은 분산 방향의 중요한 패턴을 놓칠 수 있습니다."], ["복원 MSE만 최소화", "원공간 평균 오차는 보지만 큰 k를 자동 선택해 비용 판단을 놓칩니다."], ["분산·복원·비용을 함께 비교", "결정표가 필요하지만 선택 이유와 대가가 남습니다."]],
    pick:"세 번째를 고릅니다. 이 셀은 비용 자체를 측정하지 않으므로 k를 확정하지 않고, 같은 scale에서 분산과 MSE의 후보 표까지만 만듭니다.",
    tree:["configs/pca-grid.yaml        # k=[5,10,20,40]", "src/evaluate_reconstruction.py # 같은 0~1 공간에서 fit·inverse", "reports/component_tradeoff.csv # variance·MSE·향후 latency", "artifacts/pca-k20/manifest.json # 선택 시 새 artifact로 봉인"],
    prompt:"digits 64열을 0~1로 맞추고 PCA 20개 성분으로 복원해봐. 누적 분산이랑 reconstruction MSE를 같이 찍고, k를 5·10·20·40으로 바꾼 표도 만들어줘. 90% 넘었다고 바로 최적이라고 결론내리지는 말아줘.",
    harness:{name:"pca-component-selection", situation:"Optical Digits 계열의 8×8 block-count를 0~1 공간에서 비교합니다.", contract:"모든 k는 같은 데이터 순서·scale·seed에서 평가합니다.", require:"누적 분산과 MSE를 함께 출력하고 단위와 k 목록을 기록합니다.", forbid:"누적 분산을 label 성능으로 부르거나 inverse_transform을 무손실 복원으로 부르지 않습니다."},
    first:"ml-13-02-reconstruction", second:"ml-13-02-component-table",
    bridge:"첫 셀은 전체 digits와 0~1 scale을 고정하고 `k=20` 한 점에서 `variance 0.8943`, `mse 0.00775`를 확인했습니다. 다음 셀은 **같은 fixture를 그대로 유지**하고 k만 5·10·20·40으로 바꿉니다. 따라서 출력 차이는 성분 수에서 왔다고 비교할 수 있습니다.",
    codeLines:"Z = pca.fit_transform(X)\nX_hat = pca.inverse_transform(Z)\nmse = np.mean((X - pca.inverse_transform(Z)) ** 2)",
    output:"variance 0.8943\nmse 0.00775\n5 var=0.545 mse=0.0334\n10 var=0.738 mse=0.0192\n20 var=0.894 mse=0.0078\n40 var=0.988 mse=0.0009",
    judgments:["**위험** — MSE의 공간이 0~1인지 표준화 공간인지 빠지면 서로 다른 실행을 같은 숫자처럼 비교하게 됩니다.", "**판정** — k가 5→40으로 늘 때 누적 분산은 0.545→0.988, MSE는 0.0334→0.0009로 움직입니다. 좋아지는 방향은 보이지만 latency·downstream 품질이 없어 k=40을 자동 선택할 수는 없습니다.", "**한계** — 평균 MSE가 낮아도 특정 block-count 위치의 잔차가 클 수 있으므로 표본별 잔차와 오류 slice를 따로 확인합니다."],
    pitfalls:[["전체 데이터로 축 fit", "`PCA(...).fit(X_all)` 후 holdout MSE", "holdout 구조가 축에 들어가 오차가 낙관적입니다."], ["서로 다른 scale 비교", "표준화 MSE와 0~1 MSE를 한 열에 적음", "숫자 크기의 의미가 달라집니다."], ["90% 자동 승인", "`if variance > .9: deploy()`", "label 성능·비용·위치별 손실을 건너뜁니다."]]
  },
  {
    n:"13.3", slug:"tsne-neighbor-map", title:"t-SNE 지도를 이웃 보존 증거와 함께 읽습니다",
    scenario:"digits 일부의 오류군을 2차원에서 찾으려 합니다. 한 장의 예쁜 배치만 보고 군집을 보고하면 seed와 perplexity를 바꿨을 때 사라지는 모양을 진실처럼 선택할 위험이 있습니다.",
    rows:[["입력", "digits 첫 200행, 64열을 0~1로 scale"], ["고정", "init=pca, max_iter=500, seed=42, n_jobs=1"], ["비교", "perplexity 10·30"], ["판정", "좌표가 아니라 trustworthiness(k=5)"]],
    request:"같은 digits 200행으로 t-SNE를 재현하고 trustworthiness를 같이 계산해 주세요. perplexity 10과 30을 같은 조건에서 비교하되 축 이름이나 섬 사이 거리에 의미를 붙이지 마세요.",
    choices:[["가장 선명한 지도 한 장", "설명은 쉽지만 설정 선택 편향과 거짓 이웃을 숨깁니다."], ["여러 설정의 좌표만 저장", "재현은 가능하지만 어떤 이웃이 보존됐는지 판단할 수 없습니다."], ["설정표 + trustworthiness", "좌표 모양과 국소 보존을 분리해 비교할 수 있습니다."]],
    pick:"세 번째를 고릅니다. 좌표 앞 두 행은 재현 지문으로만 쓰고, 품질 판단은 원공간을 기준으로 한 trustworthiness와 표본별 이웃 대조에 둡니다.",
    tree:["configs/tsne-grid.yaml      # subset·perplexity·seed·iteration", "src/run_tsne.py            # n_jobs=1 고정 실행", "artifacts/tsne/coords.npy  # 좌표는 탐색 artifact", "reports/neighbors.csv      # 원공간·2D 이웃 ID와 trust"],
    prompt:"digits 첫 200개로 t-SNE 지도를 만들어줘. perplexity 10이랑 30을 seed 42, 500 iteration으로 똑같이 돌리고 trustworthiness도 같이 찍어줘. 좌표 절댓값이나 축 방향은 해석하지 말고 재현 확인용으로만 남겨줘.",
    harness:{name:"tsne-neighbor-audit", situation:"오류 후보 탐색용 정적 t-SNE 배치를 비교합니다.", contract:"subset·scale·init·seed·iteration·n_jobs를 고정하고 perplexity만 바꿉니다.", require:"좌표 hash, trustworthiness의 k, 원공간·2D 이웃표를 저장합니다.", forbid:"섬 사이 간격을 원공간 거리로 읽거나 sklearn TSNE에 일반 transform이 있다고 쓰지 않습니다."},
    first:"ml-13-03-tsne-map", second:"ml-13-03-perplexity",
    bridge:"첫 셀은 digits 첫 200행·seed 42·perplexity 30에서 좌표 두 행과 `trust 0.994`를 확인했습니다. 다음 셀도 **같은 200행과 실행 조건을 유지**하고 perplexity만 10과 30으로 바꿉니다. 첫 좌표가 크게 이동해도 품질은 `trust=0.995`와 `0.994`처럼 별도로 읽어야 합니다.",
    codeLines:'Z = TSNE(n_components=2, perplexity=perplexity, init="pca",\n             learning_rate="auto", max_iter=500, random_state=42,\n             method="barnes_hut", n_jobs=1).fit_transform(A)\nscore = trustworthiness(A, Z, n_neighbors=5)',
    output:"[[11.41, -13.638], [2.014, -3.074]]\ntrust 0.994\n10 [6.285, -30.658] trust=0.995\n30 [11.41, -13.638] trust=0.994",
    judgments:["**위험** — `random_state`, subset 또는 `n_jobs`가 빠지면 좌표 차이를 perplexity 효과로 잘못 돌릴 수 있습니다.", "**판정** — perplexity 10과 30의 첫 좌표는 크게 다르지만 trust는 0.995와 0.994입니다. 절대 좌표보다 국소 이웃과 표본 수준의 차이를 봅니다.", "**한계** — trustworthiness 하나는 놓친 이웃과 전역 관계를 보장하지 않습니다. 이웃 overlap과 대표 표본 감사가 더 필요합니다."],
    pitfalls:[["축에 의미 부여", "`plt.xlabel('stroke width')`", "회전·반사 가능한 좌표를 원 특성처럼 오해합니다."], ["한 설정만 보고", "`TSNE(perplexity=30)` 결과 PNG만 보관", "선택 편향과 재현 실패를 감사할 수 없습니다."], ["온라인 transform 가정", "`tsne.transform(new_X)`", "sklearn TSNE에는 그 일반 계약이 없어 serving이 멈춥니다."]]
  },
  {
    n:"13.4", slug:"umap-neighborhoods", title:"UMAP 실행과 이웃 그래프 모사를 구분합니다",
    scenario:"UMAP 파라미터 교육 예시가 필요하지만 현재 환경에는 `umap-learn`이 없습니다. 설치되지 않은 패키지의 좌표나 성능을 만들어 낸 것처럼 보여 주지 않으면서, 이웃 그래프의 핵심 판단은 실행으로 확인해야 합니다.",
    rows:[["환경", "umap-learn 미설치"], ["실행 범위", "sklearn NearestNeighbors"], ["fixture", "고정 2차원 점 5개"], ["비교", "n_neighbors 2·3·4"]],
    request:"UMAP을 실행한 척하지 말고, 고정 점 5개에서 kNN 거리와 감소 가중치 직관만 보여 주세요. n_neighbors를 2·3·4로 바꾸면서 이웃 ID와 반경이 어떻게 늘어나는지도 출력해 주세요.",
    choices:[["가짜 UMAP 좌표를 합성", "화면은 만들 수 있지만 실행 증거와 package version이 없어 허위 결과가 됩니다."], ["패키지를 즉석 설치", "정식 환경 계약을 벗어나고 재현 가능한 lockfile이 남지 않습니다."], ["kNN 개념 모사", "최종 UMAP 배치는 못 보지만 실행 범위를 정직하게 고정할 수 있습니다."]],
    pick:"세 번째를 고릅니다. `exp(-d)`는 감소 방향만 보여 주며 UMAP의 공식 membership strength라고 부르지 않습니다.",
    tree:["configs/neighborhood.yaml # metric=euclidean, k=[2,3,4]", "src/knn_fixture.py       # 고정 점 5개의 정확한 kNN", "reports/neighbors.txt   # ID·거리·반경", "docs/umap-boundary.md   # 미설치·미실행 단계 명시"],
    prompt:"지금 환경엔 umap-learn이 없으니까 UMAP 좌표를 만든 것처럼 쓰지 말아줘. 대신 점 5개짜리 fixture로 kNN 거리랑 exp(-d) 감소 방향만 보여주고, k를 2·3·4로 바꿨을 때 이웃 ID와 radius가 어떻게 달라지는지 출력해줘.",
    harness:{name:"umap-concept-boundary", situation:"umap-learn이 없는 환경에서 이웃 그래프 직관만 검증합니다.", contract:"실행한 것은 sklearn kNN과 교육용 exp(-d)뿐이며 최적화·transform은 미실행입니다.", require:"fixture 좌표·metric·k·거리·이웃 ID와 패키지 부재를 기록합니다.", forbid:"출력을 UMAP 좌표·UMAP 성능·공식 membership strength라고 부르지 않습니다."},
    first:"ml-13-04-fuzzy-concept", second:"ml-13-04-neighbor-count",
    bridge:"첫 셀은 고정 점 5개에서 query 0의 자기 자신과 이웃 `[0, 1, 2]`, 거리 `[0.0, 1.0, 2.0]`, 교육용 가중치 `[0.368, 0.135]`를 확인했습니다. 다음 셀은 **같은 점·같은 Euclidean metric**을 유지하고 k만 2·3·4로 바꿉니다. 둘 다 UMAP 좌표가 아니라 입력 이웃 그래프의 개념 실험입니다.",
    codeLines:"model = NearestNeighbors(n_neighbors=3).fit(P)\ndist, index = model.kneighbors(P)\nfor k in [2, 3, 4]:",
    output:"[0, 1, 2]\n[0.0, 1.0, 2.0]\n[0.368, 0.135]\n2 [0, 1] radius=1.000\n3 [0, 1, 2] radius=2.000\n4 [0, 1, 2, 3] radius=3.000",
    judgments:["**위험** — `np.exp(-dist)`를 UMAP 공식 가중치라고 이름 붙이면 지역 보정과 fuzzy union을 실행한 것처럼 보입니다.", "**판정** — k가 2→4로 늘며 query 0의 후보가 `[0,1]`→`[0,1,2,3]`, 반경이 1→3으로 커집니다. k가 그래프 범위를 바꾼다는 것만 증명합니다.", "**한계** — 최종 저차원 배치·min_dist·transform은 실행하지 않았습니다. 실제 도입 시 umap-learn version과 fit log로 새 evidence를 만들어야 합니다."],
    tuning:"| n_neighbors | query 0 이웃 ID | radius |\n|---:|---|---:|\n| 2 | [0, 1] | 1.000 |\n| 3 | [0, 1, 2] | 2.000 |\n| 4 | [0, 1, 2, 3] | 3.000 |",
    pitfalls:[["UMAP 실행으로 오표기", "`weights = np.exp(-dist)` 뒤 제목을 UMAP result로 지정", "미실행 좌표와 성능이 만들어집니다."], ["metric 누락", "`NearestNeighbors(n_neighbors=k)`", "거리 의미가 artifact에서 사라집니다."], ["큰 k가 항상 낫다고 가정", "`best_k = max(candidates)`", "국소 구조와 비용의 trade-off를 건너뜁니다."]]
  },
  {
    n:"13.5", slug:"visual-cluster-traps", title:"예쁜 투영을 반례와 반복 실행으로 검증합니다",
    scenario:"분석 보고서에 2차원에서 label이 또렷이 갈라진 그림이 들어왔습니다. 이 모양이 원공간 이웃을 보존하는지, seed를 바꿔도 반복되는지 증거가 없습니다.",
    rows:[["반례", "원공간과 label이 무관한 합성 100행 × 8열"], ["2D 배치", "label만 이용해 선명하게 분리한 좌표"], ["반복 실행", "digits 첫 150행, t-SNE seed 1·2"], ["판정", "silhouette·trust·10-NN overlap"]],
    request:"2D silhouette가 높아도 원공간 trust가 낮을 수 있는 반례를 만들어 주세요. 그 다음에는 실제 digits subset으로 seed 두 개를 돌려 좌표가 아니라 이웃 overlap과 trust를 비교해 주세요.",
    choices:[["silhouette만 보고 승인", "2D에서 잘 갈라진 사실만 답하며 원공간 왜곡을 숨깁니다."], ["그림을 눈으로 나란히 비교", "회전·반사된 같은 구조와 실제 이웃 변화를 구분하기 어렵습니다."], ["반례 + 이웃 지표", "겉보기 분리와 원공간 보존, seed 안정성을 서로 다른 질문으로 측정합니다."]],
    pick:"세 번째를 고릅니다. 첫 셀은 규칙을 깨는 합성 반례이고, 둘째 셀은 실제 digits subset의 seed 안정성이라 fixture가 바뀐다는 점을 숨기지 않습니다.",
    tree:["configs/projection-audit.yaml # seed·perplexity·k", "src/pretty_counterexample.py  # silhouette/trust 반례", "src/seed_stability.py         # 10-NN set overlap", "artifacts/audit/manifest.json # 모든 배치·실패 예·사람 검토"],
    prompt:"투영이 예쁘다는 이유만으로 승인 못 하게 반례를 만들어줘. 원공간은 label과 무관한데 2D만 선명하게 갈라서 silhouette랑 trust를 같이 찍고, 별도로 digits 150개를 seed 1·2로 돌려 10-NN overlap과 trust도 비교해줘.",
    harness:{name:"projection-distortion-audit", situation:"2D 분리와 원공간 보존을 다른 질문으로 검증합니다.", contract:"반례와 digits 안정성 실행은 서로 다른 fixture이며 각 provenance를 따로 기록합니다.", require:"silhouette 공간, trust의 원공간·k, seed별 좌표 hash와 neighbor overlap을 남깁니다.", forbid:"예쁜 섬을 실제 class·인과 구조로 단정하거나 유리한 seed만 보고하지 않습니다."},
    first:"ml-13-05-pretty-trap", second:"ml-13-05-seed-stability",
    bridge:"첫 셀은 **고정 seed 합성 100행 × 8열**에서 원공간을 label과 무관하게 만들고 2D만 분리한 반례입니다. `silhouette 0.929`와 `trust 0.503`이 함께 나왔습니다. 다음 셀은 fixture를 **sklearn digits 첫 150행**으로 바꾸고 perplexity 20에서 seed 1·2를 비교합니다. 두 셀의 숫자를 직접 순위 비교하지 않고, 앞은 왜곡 반례·뒤는 반복 실행 안정성이라는 각자의 질문에만 씁니다.",
    codeLines:"print(f\"silhouette {silhouette_score(Z_pretty, labels):.3f}\")\nprint(f\"trust {trustworthiness(X_original, Z_pretty, n_neighbors=5):.3f}\")\noverlap = np.mean([len(a & b) / 10 for a, b in zip(left, right)])",
    output:"silhouette 0.929\ntrust 0.503\noverlap 0.925\ntrust 0.995 0.994",
    judgments:["**위험** — 첫 셀과 둘째 셀은 fixture가 다릅니다. 0.503과 0.995를 알고리즘 개선 폭처럼 빼면 거짓 비교가 됩니다.", "**판정** — 반례에서는 높은 2D silhouette와 낮은 원공간 trust가 공존합니다. digits 실행에서는 두 seed의 10-NN overlap이 0.925이고 trust가 0.995·0.994라 좌표 방향보다 국소 관계가 비교적 반복됩니다.", "**한계** — overlap과 trust는 전역 거리·label 타당성·인과를 보증하지 않습니다. 의심 표본은 8×8 block-count와 provenance로 돌아가 사람이 확인합니다."],
    pitfalls:[["fixture 혼합 비교", "`trust_real - trust_synthetic`", "서로 다른 데이터의 숫자를 개선 폭으로 오해합니다."], ["선택한 seed만 저장", "`best_layout.png`만 보관", "실패 배치와 선택 편향을 감사할 수 없습니다."], ["투영에서 label 오류 확정", "겹친 점에 곧바로 `bad_label=True`", "모델 한계·애매 사례·전처리 오류를 구분하지 못합니다."]]
  },
  {
    n:"13.6", slug:"embedding-projection-search", title:"PCA 검색과 drift를 같은 artifact 계약으로 묶습니다",
    scenario:"64차원 숫자 표현으로 유사 표본 검색을 운영하려 합니다. 압축한 index와 query가 다른 PCA version을 쓰면 거리가 무의미해지고, 입력 표현이 달라져도 검색 결과만 보면 원인을 찾기 어렵습니다.",
    rows:[["검색 입력", "digits 전체 64열을 0~1로 scale"], ["검색 공간", "PCA 30차원, 최근접 6개 중 자기 자신 제외"], ["drift 기준", "첫 300행에 fit한 PCA 20차원"], ["변화 fixture", "base에 +0.05 후 0~1 clip"]],
    request:"digits 표현을 PCA 공간에서 검색하고 query 세 개의 자기 자신을 뺀 이웃 label을 보여 주세요. 별도 기준 batch에는 PCA를 fit한 뒤 +0.05 변화 batch의 복원 MSE 비율을 계산해 주세요. query와 index version은 항상 같아야 합니다.",
    choices:[["64차원 원공간 검색", "압축 오차는 없지만 index 용량과 거리 계산 비용이 큽니다."], ["PCA 검색", "비용은 줄지만 이웃 순위가 바뀔 수 있어 원공간 대비 recall 검증이 필요합니다."], ["2D t-SNE 검색", "새 query transform 계약이 없어 운영 index로 부적합합니다."]],
    pick:"PCA 검색을 후보로 고르되 이 실습의 같은-label 결과만으로 품질을 확정하지 않습니다. drift MSE도 원인 진단이 아니라 artifact·입력 변화 조사 신호로 사용합니다.",
    tree:["configs/retrieval.yaml       # pca_dim·metric·top_k", "src/build_index.py          # corpus와 PCA bundle 생성", "src/query.py                # 같은 bundle version 강제", "monitor/reconstruction.py   # 기준 MSE·ratio", "artifacts/index/manifest.json # feature·PCA·index 원자 버전"],
    prompt:"digits 64열을 PCA 30차원으로 줄여 최근접 검색을 만들고 query 3개의 자기 자신은 빼줘. 이웃 label을 출력한 다음, 별도 base 300행에 PCA를 fit해서 +0.05 변화 batch의 reconstruction MSE 비율도 계산해줘. query랑 corpus가 다른 PCA 버전을 쓰면 바로 막아줘.",
    harness:{name:"projection-retrieval-ops", situation:"압축 검색과 입력 drift를 같은 표현 계약 아래 점검합니다.", contract:"query·corpus는 같은 feature·scale·PCA·index version을 사용하며 PCA는 base에만 fit합니다.", require:"자기 자신 제외 규칙, top-k ID, base/new MSE, ratio와 manifest hash를 기록합니다.", forbid:"같은 label 이웃을 실제 검색 만족도로 부르거나 reconstruction ratio만으로 원인을 확정하지 않습니다."},
    first:"ml-13-06-pca-retrieval", second:"ml-13-06-drift-monitor",
    bridge:"첫 셀은 **digits 전체**를 0~1로 바꾸고 PCA 30차원 index에서 query 0·1·2의 이웃 label을 확인합니다. 다음 셀은 목적이 검색에서 drift 감시로 바뀌므로 fixture도 **첫 300행 base와 +0.05 변화 batch**로 바뀌고 PCA 성분 수도 20이 됩니다. 두 셀의 PCA는 같은 객체가 아니며, 각각의 artifact 계약 안에서만 결과를 읽습니다.",
    codeLines:"neighbors = index.kneighbors(Z[:3], return_distance=False)\npca = PCA(n_components=20, random_state=42).fit(base)\nnew_mse = reconstruction_mse(new)",
    output:"0 label 0 neighbors [0, 0, 0, 0, 0]\n1 label 1 neighbors [1, 1, 1, 1, 1]\n2 label 2 neighbors [2, 2, 2, 2, 2]\nbase_mse 0.00550\nnew_mse 0.00616\nratio 1.120",
    judgments:["**위험** — `row[1:]`가 빠지면 query 자기 자신이 항상 1등이라 검색이 실제보다 좋아 보입니다.", "**판정** — query 세 개의 top-5 label이 모두 자기 label과 같지만 교육용 proxy일 뿐입니다. 별도 drift fixture에서는 복원 MSE ratio가 1.120으로 기준 부분공간과의 차이가 커졌습니다.", "**한계** — ratio 1.120은 +0.05 변화의 존재를 알릴 뿐 원인을 밝히지 않습니다. feature version·업무 이벤트·원본 잔차를 함께 조사합니다."],
    pitfalls:[["자기 자신 포함", "`kneighbors(Z[:3])`의 첫 ID를 그대로 평가", "가장 쉬운 정답이 metric을 부풀립니다."], ["query만 새 PCA", "`new_pca.transform(query)` 후 old index 검색", "서로 다른 좌표계의 거리를 계산합니다."], ["MSE 경보를 원인으로 확정", "`if ratio > 1.1: label='sensor failure'`", "정상 신규 class나 version 변화도 같은 경보를 냅니다."]]
  }
];

function md(id, source) { return {id, type:"markdown", source}; }
function table(rows) { return rows.map((r) => `| ${r[0]} | ${r[1]} |`).join("\n"); }
function group(s) {
  const prefix = `nb-${s.slug}`;
  const cells = [];
  cells.push(md(`${prefix}-situation`, `## ${s.n} 실습 — ${s.title}\n\n### 상황 — ${s.scenario.split(".")[0]}\n\n${s.scenario}\n\n**데이터 상황**\n\n| 항목 | 값 |\n|---|---|\n${table(s.rows)}\n\n**요청** — \"${s.request}\"`));
  cells.push(md(`${prefix}-approach`, `### 후보와 판단 — 같은 그림보다 같은 질문을 비교합니다\n\n| 후보 | 판단 |\n|---|---|\n${s.choices.map((r) => `| ${r[0]} | ${r[1]} |`).join("\n")}\n\n**선택** — ${s.pick}`));
  cells.push(md(`${prefix}-structure`, `### 구조 — 실행 결과가 artifact와 검수표로 이어집니다\n\n\`\`\`text\nproject/\n${s.tree.map((x, i) => `${i === s.tree.length-1 ? "└" : "├"}─ ${x}`).join("\n")}\n\`\`\`\n\n\`input → fit 경계 → 변환/평가 → 수치 evidence → 사람 검수\` 순서를 고정합니다. 결과 그림만 남기지 않고, 어떤 데이터·전처리·설정으로 만들었는지 manifest에서 다시 확인할 수 있어야 합니다.`));
  cells.push(md(`${prefix}-prompt`, `### 프롬프트\n\n<span data-color="primary">**prompt &gt;**</span> ${s.prompt}\n\n### 하네스 — ${s.harness.name}\n\n\`\`\`markdown\n# ${s.harness.name}.md\n\n## 상황\n- ${s.harness.situation}\n\n## 계약\n- ${s.harness.contract}\n\n## 요구\n- ${s.harness.require}\n\n## 금지\n- ${s.harness.forbid}\n\`\`\`\n\n**아래 셀** — ${s.firstLead ?? `${code.get(s.first).learning_objective} 실행 결과를 먼저 고정합니다.`}`));
  cells.push(code.get(s.first));
  cells.push(md(`${prefix}-bridge`, `### 첫 결과에서 다음 판단으로 이어갑니다\n\n${s.bridge}\n\n**아래 셀** — ${s.secondLead ?? `${code.get(s.second).learning_objective} 실행 결과를 확인합니다.`}`));
  cells.push(code.get(s.second));
  cells.push(md(`${prefix}-reading`, `### 읽는 법 — 코드와 출력이 답하는 범위를 분리합니다\n\n**코드에서 먼저 볼 곳**\n\n\`\`\`python\n${s.codeLines}\n\`\`\`\n\n${s.judgments[0]}\n\n**출력에서 확인할 값**\n\n\`\`\`text\n${s.output}\n\`\`\`\n\n- ${s.judgments[1]}\n- ${s.judgments[2]}`));
  if (s.tuning) cells.push(md(`${prefix}-tuning`, `### 파라미터 조정 — 이웃 수는 그래프의 관찰 범위를 바꿉니다\n\n첫 실행의 k=3은 출발점일 뿐입니다. 같은 fixture에서 아래 줄의 값만 바꿉니다.\n\n\`\`\`python\nfor k in [2, 3, 4]:\n\`\`\`\n\n${s.tuning}\n\n- **변화** — k가 커질수록 후보 이웃과 도달 반경이 함께 늘어납니다.\n- **대가** — 더 넓은 연결은 계산량을 늘리고 아주 국소적인 구조를 흐릴 수 있습니다.\n- **결정** — 이 교육 fixture는 세 설정을 모두 남깁니다. 실제 UMAP 설정은 package를 도입한 뒤 원공간 이웃 보존과 지연을 다시 측정해 정합니다.`));
  cells.push(md(`${prefix}-pitfalls`, `### 자주 하는 실수 — 코드에서는 이렇게 보입니다\n\n| 실수 | 코드에서의 모습 | 증상 |\n|---|---|---|\n${s.pitfalls.map((r) => `| ${r[0]} | \`${r[1]}\` | ${r[2]} |`).join("\n")}`));
  return cells;
}

doc.cells = sections.flatMap(group);
fs.writeFileSync(path, JSON.stringify(doc, null, 2) + "\n");

for (const s of sections) {
  const sectionPath = `_workspace/refine/ml-dimensionality-reduction/sections/${String(sections.indexOf(s)+1).padStart(2,"0")}-${s.slug}.json`;
  const section = JSON.parse(fs.readFileSync(sectionPath, "utf8"));
  section.binds_cells = group(s).map((cell) => cell.id);
  fs.writeFileSync(sectionPath, JSON.stringify(section, null, 2) + "\n");
}
