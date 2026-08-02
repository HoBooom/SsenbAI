import fs from "node:fs";

const dir = "_workspace/refine/ml-dimensionality-reduction/sections";
const files = fs.readdirSync(dir).filter((name) => /^\d\d-.*\.json$/.test(name) && !name.endsWith(".baseline.json")).sort();

const genericHook = " 처음 배우는 사람은 이 부분을 '어떤 실제 문제에서 이 모델 계열을 꺼내는가'로 읽으면 됩니다. 현업에서는 데이터 전처리, 후보 모델 비교, 오류 분석, 배포 조건까지 이어지는 선택 기준으로 씁니다.";
const genericTldr = /> <span data-color="muted">\*\*TL;DR\*\* — .*?<\/span>/s;

for (const name of files) {
  const path = `${dir}/${name}`;
  const section = JSON.parse(fs.readFileSync(path, "utf8"));
  let flow = section.body.flow;

  for (const block of flow) {
    if (block.type !== "text") continue;
    block.body_md = block.body_md.replace(genericHook, "");
    block.body_md = block.body_md.replace(genericTldr, '> <span data-color="muted">**핵심** — 그림의 모양보다 보존 지표·실행 경계·artifact 계약으로 판단합니다.</span>');
  }

  // Notebook에 실제 prompt+harness가 생겼으므로 중복된 개념부 회고 문단은 삭제합니다.
  flow = flow.filter((block) => !(block.type === "text" && /^### 2026 (prompt와 하네스|하네스)/.test(block.body_md)));

  if (section.id === "tsne-neighbor-map") {
    flow = flow.map((block) => block.type === "text" && block.body_md.startsWith("### (심화) heavy tail")
      ? {type:"collapse", title:"심화 — heavy tail이 crowded center를 펼치는 이유", default_open:false, blocks:[block]}
      : block);
  }

  if (section.id === "umap-neighborhoods") {
    flow = flow.map((block) => {
      if (block.type !== "text") return block;
      if (block.body_md.startsWith("### (심화) 지역 거리 척도")) {
        return {type:"collapse", title:"심화 — 지역 거리 척도와 밀도 차이", default_open:false, blocks:[block]};
      }
      if (block.body_md.startsWith("### (심화) fuzzy union")) {
        return {type:"collapse", title:"심화 — 방향성 이웃을 합치는 fuzzy union", default_open:false, blocks:[block]};
      }
      return block;
    });
  }

  if (section.id === "embedding-projection-search") {
    const textAt = flow.findIndex((block) => block.type === "text" && block.body_md.startsWith("### 코드 실습 · recall@k"));
    if (textAt >= 0 && flow[textAt + 1]?.type === "code") {
      const blocks = [flow[textAt], flow[textAt + 1]];
      flow.splice(textAt, 2, {type:"collapse", title:"보충 실습 — 중복 문서가 recall@k를 부풀리는 과정", default_open:false, blocks});
    }
  }

  // 문면상 같은 판단을 바로 되풀이하던 문장을 삭제하고, 실행 경계가 있는 문장은 남깁니다.
  const duplicates = [
    "\n\nloading은 특성 가중치, score는 표본 좌표이므로 두 표의 행 의미가 다릅니다. 전처리 뒤 loading 단위도 달라지므로 원 특성명·scale과 함께 제시하지 못하면 해석을 보류해야 합니다.",
    "\n\n열 순서·평균·scale·components 중 하나라도 serving과 다르면 좌표가 조용히 틀어집니다. schema hash와 고정 샘플 좌표가 일치하지 않으면 artifact 배포를 중단해야 합니다.",
    "\n\n누적 90% 같은 기준은 후보를 좁히는 출발점일 뿐입니다. elbow 주변의 여러 $k$를 저장량·latency·복원·task 성능으로 비교해야 합니다.",
    "\n\n표준화 공간과 0~1 공간의 MSE를 섞지 말고, 단위·전처리·특성별 잔차를 명시해야 합니다.",
    "\n\n한 지표만 최고인 $k$를 자동 채택하지 말고, 사용 사례별 허용 비용을 기록해야 합니다.",
    "\n\n전체 자료로 축을 정한 evidence는 누수이므로, Pipeline 안에서 split별 fit을 다시 실행해야 합니다.",
    "\n\n재학습 뒤 예전 임계값을 재사용하지 말고, 새 기준 분포와 상위 분위수를 다시 봉인해야 합니다.",
    "\n\nt-SNE 축에는 PCA loading 같은 원 특성 의미가 없습니다. 축 이름을 임의 개념으로 붙이면 안 됩니다.",
    "\n\n정적 탐색 좌표를 온라인 artifact처럼 배포하면 안 됩니다.",
    "\n\n2D 값을 원공간 cluster 품질이나 label 타당성으로 확대 해석하면 안 됩니다.",
    "\n\nt-SNE 섬 중심 사이의 거리는 보존 목표가 아니므로 간격 비율을 원공간 차이로 읽을 수 없습니다.",
    "\n\n성별·섬·결측·표본 구성을 함께 보지 못하면 인과 서술을 보류해야 합니다.",
    "\n\n2D 그림이 좋아도 recall과 latency가 기준을 못 넘으면 검색용 투영으로 채택하면 안 됩니다.",
    "\n\n후보 유사성을 원시 사진의 지각적 유사성으로 확대 해석하지 말고 표현 범위를 명시해야 합니다.",
    "\n\n원공간 top-k 대비 recall과 label agreement를 비교하지 않은 차원 선택은 보류해야 합니다.",
    "\n\ndigits label agreement를 실제 검색 만족도로 바꾸어 말하지 말고 제품별 판단 set을 따로 마련해야 합니다.",
    "\n\nsource ID group split과 자기 자신 제외가 증명되지 않으면 retrieval metric을 다시 계산해야 합니다.",
    "\n\n권한 없는 candidate는 좌표가 있어도 원본을 표시하지 않아야 합니다.",
    "\n\nencoder·PCA·index를 한 bundle로 shadow 검증하고 원자적으로 전환해야 합니다."
  ];
  for (const block of flow) {
    if (block.type !== "text") continue;
    for (const duplicate of duplicates) block.body_md = block.body_md.replace(duplicate, "");
  }

  section.body.flow = flow;
  fs.writeFileSync(path, JSON.stringify(section, null, 2) + "\n");
}
