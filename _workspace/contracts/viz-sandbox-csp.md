# 시각자료 iframe 샌드박스 · CSP 소유권 계약

> **상태: 초안 (리더 판단 대기).** 방향 결정 §2는 리더 제시안(병합)과 **다르다** — 채택 여부를 리더가 판정한다.
> 정본 반영: `docs/content-schema.md` §6·§6.2 개정 완료(이 문서 §7).
>
> **소유**: tech-lead. **구현**: frontend-engineer(`VisualizationFrame.tsx`·`next.config.ts`·`types.ts`).
> **범위**: `type:"interactive"|"plot"|"animation"` 자산을 srcDoc iframe으로 렌더할 때의
> CSP·토큰·폰트·높이 계약. `type:"frames"`는 iframe을 쓰지 않으므로 대상 밖(§6).
> **MVP 실행 0 불변** — 이 계약은 코드를 실행하지 않는다. 자산은 여전히 자체완결 정적 HTML이다.
> **콘텐츠 파일 무변경** — `_workspace/content/**`를 한 건도 고치지 않고 성립하도록 설계했다.

---

## 0. 실측 사실 (2026-07-30, 전 레슨 스캔)

| 항목 | 실측 |
|---|---:|
| `type:"frames"` | 659 (asset·sandbox 없음 — iframe 경로 아님) |
| `type:"interactive"` | 130 |
| `type:"plot"` | 2 |
| `type:"animation"` | 4 |
| **iframe 렌더 대상 HTML 자산** | **136** |
| `sandbox.csp` 보유 | 136 / 136 |
| csp 값이 표준 3-directive 문자열 | 135 |
| csp 값이 그 외 | **1** (`math/optimization` `lr-schedule` — `script-src` 없음) |

**적용 여부: 0건.** `VisualizationFrame.tsx`는 `item.sandbox?.max_height_px`만 읽고 `csp`를 읽지 않는다.
`<iframe>`에 `csp` 속성도, srcDoc 안에 `<meta http-equiv="Content-Security-Policy">`도 없다.
즉 136개 선언은 **한 번도 집행된 적이 없다**. 자산 HTML은 실질 CSP 무방비 상태다.

첫 집행이 기존 자산을 깨는지 사전 검증(136건 전수):

| 검사 | 결과 | 함의 |
|---|---:|---|
| `data:` URI (`src=`/`url()`) | 0 | `img-src data:` 불요 |
| `<img>` 태그 | 0 | `img-src` 불요 |
| 외부 `https://` 참조 | 0 | `connect-src`·`script-src <host>` 불요 |
| MathML `<math>` | 7 | CSP가 가져오는 리소스 아님 — 영향 없음 |
| `lr-schedule.html`의 `<script>` | **0** | 유일한 비표준 csp는 스크립트 없는 자산 |

→ **`default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'` + `font-src`로
136건 전부가 현행 그대로 동작한다.** 첫 집행에 따른 회귀는 없다(단 §4의 높이 파급은 별개).

---

## 1. 왜 이게 계약 문제인가

`sandbox.csp`는 **콘텐츠 저작자가 쓰는 필드**인데, 그 값이 옳은지는 **배포 토폴로지**(폰트가 어느
오리진에서 오는가, 앱 오리진이 무엇인가)에 달려 있다. 저작자는 그 정보를 갖고 있지 않고, 갖게
해서도 안 된다. 반대로 렌더러는 그 정보를 전부 갖고 있다.

여기에 검증 공백이 겹친다. 게이트 §8-3은 "`sandbox` 선언 존재"만 본다. `mathcheck.py`는 외부
`https://` 부재·inline hex·결정론만 본다. **`csp` 문자열이 그 자산에 실제로 맞는지 검사하는 게이트는
없다.** 검증되지 않는 보안 정책 입력을 136개 파일에 흩어 두는 구조 자체가 결함이다.

---

## 2. 방향 결정 — **(b) 렌더러 단독 소유**. 리더 제시안(c 병합)을 채택하지 않는다

세 안의 비교:

| 안 | 내용 | 판정 |
|---|---|---|
| (a) | 자산 136건 일괄 갱신 | **기각** |
| (b) | `csp` 폐기 — 렌더러 단독 소유 | **채택** |
| (c) | base + 자산 csp 병합(자산의 좁힘 허용, `font-src`는 렌더러 보장) | **기각** |

**(a) 기각** — 배포 토폴로지를 136개 콘텐츠 파일에 복사해 넣는다. 폰트 호스트가 바뀔 때마다
136파일 콘텐츠 마이그레이션이 된다. 콘텐츠 개선 루프와 상시 충돌한다.

**(c) 기각 — 근거 셋.**

1. **좁힘의 실이익이 0으로 실측된다.** 좁힌 자산은 136 중 1건(`lr-schedule`)이고, 그 자산은
   `<script>`가 0개다. `script-src`를 빼든 넣든 관측 가능한 차이가 없다. 나머지 135건은
   동일 상수의 복사본이다 — 저작자가 판단해서 쓴 값이 아니라 템플릿에서 딸려온 값이다.
2. **좁힘은 게이트가 못 잡는 무성(silent) 파손 클래스를 만든다.** 자산에 나중에 `<script>`가
   추가되고 `csp`가 갱신되지 않으면, 그 자산은 런타임에 조용히 죽는다. 이 불일치를 검사하는
   게이트는 존재하지 않고(§1), 만들려면 자산 HTML을 파싱해 필요 directive를 역산해야 한다 —
   그건 곧 "렌더러가 계산하면 될 것을 저작자에게 시키고 다시 검사한다"는 뜻이다.
3. **`font-src`만 렌더러가 보장한다는 규칙은 유지될 수 없다.** 실제로 렌더러가 보장해야 하는 건
   `font-src`만이 아니다 — 자산이 소비하는 폰트는 렌더러가 srcDoc에 주입하는 `@font-face`에서
   오고(§3), 그 `@font-face`가 어떤 오리진을 참조하느냐에 따라 필요 directive가 바뀐다. 경계가
   "font-src 한 줄"에 머무르지 않으므로, 병합 규칙은 곧 예외 목록으로 번진다.

**(b) 채택.** 집행된 적 없는 필드를 무시하는 것이므로 **회귀가 정의상 없다**(§0). 유효 CSP는
렌더러 한 곳에서 계산되고, 배포 토폴로지 변경은 코드 한 파일 변경으로 끝난다.

**단, 필드를 삭제하지 않는다.** `sandbox.csp`는 **deprecated · 무시됨(non-authoritative)**으로 강등할
뿐 스키마에서 제거하지 않는다. 이유: (i) 콘텐츠 136건을 고치지 않아도 되고, (ii) 게이트 §8-3의
`sandbox` 선언 검사가 그대로 통과하며, (iii) `types.ts`의 `csp?: string`을 지우지 않아도 되므로
frontend-engineer 작업이 순수 additive가 된다.

> 근거 1줄(명세 §17 열린질문 처리 관례): 검증 게이트가 없는 보안 정책 입력은 계약상 신뢰할 수 없는
> 입력이며, 신뢰할 수 없는 입력을 유효 정책에 병합하지 않는다.

---

## 3. 유효 CSP 계약

### 3.1 렌더러가 계산하는 base CSP

```
default-src 'none';
script-src 'unsafe-inline';
style-src  'unsafe-inline';
font-src   <FONT_ORIGINS>;
```

- **`default-src 'none'`이 바닥이다.** 여기 열거되지 않은 fetch directive는 전부 차단된다.
  자산은 자체완결이므로(§0 실측: 외부 참조 0) 이것이 옳다.
- **`<FONT_ORIGINS>`는 렌더러가 srcDoc에 주입하는 `@font-face`의 `src` 오리진 전체**를 절대
  오리진으로 나열한 것이다. 아래 §3.3의 `'self'` 함정을 반드시 읽는다.
- 이 문자열의 유일한 소유자는 렌더러다. 콘텐츠·게이트·저작자는 관여하지 않는다.

### 3.2 집행 지점

srcDoc 문서의 `<head>` 최상단 `<meta http-equiv="Content-Security-Policy" content="…">`.

- `<iframe csp="…">` 속성(CSP Embedded Enforcement)은 브라우저 지원이 고르지 않다.
  `<meta>`는 srcDoc에서 안정적으로 동작한다.
- `<meta>`는 문서에서 **파싱되는 첫 요소**여야 한다 — 그보다 앞에 나온 리소스에는 정책이 적용되지
  않는다. 현재 `srcDoc = tokenStyleBlock() + html`이라 주입 `<style>`이 선두에 온다. 순서를
  `<meta CSP>` → 나머지로 바로잡아야 한다.
- 자산 HTML은 `<!DOCTYPE html><html><head>…`로 시작하는 완전 문서다(136건 전부). 문자열 앞에
  그냥 붙이면 `<meta>`가 DOCTYPE 앞에 놓인다 — `<head>` 내부로 삽입해야 한다.

### 3.3 `font-src 'self'`는 이 맥락에서 무효다

iframe이 `sandbox="allow-scripts"`(no `allow-same-origin`) + srcDoc이므로 문서 오리진은
**opaque(null)**이다. CSP의 `'self'`는 **문서 자신의 오리진**으로 해석되므로 opaque origin에서는
`'self'`가 아무것도 매칭하지 않는다. 자체 호스팅 폰트라도 **절대 오리진을 명시**해야 한다
(예: `https://app.example.com`, 개발 시 `http://localhost:3000`).

> 확신도: 높음(사양 정의). 다만 브라우저별 실동작은 frontend-engineer가 §6 체크리스트로 재확인한다.

### 3.4 자산이 base보다 넓은 권한을 필요로 할 때

**자산이 직접 선언하지 않는다.** 현재 그런 자산은 0건이다(§0). 장래에 필요해지면
(예: `img-src data:`), 렌더러 쪽 **자산 타입 또는 명시적 허용 목록**으로 확장하고 이 계약을
개정한다. 콘텐츠 파일의 자유 문자열로 되돌리지 않는다.

---

## 4. 폰트 — 렌더러 보장 사항으로 승격

### 4.1 왜 렌더러만 할 수 있는가

opaque origin + srcDoc이므로 부모 문서의 `@font-face`는 **상속되지 않는다**. 부모가 `--font-sans`
같은 *이름*을 주입해도, 그 이름에 해당하는 **폰트 데이터를 iframe 문서가 스스로 로드**하지 않으면
열람자 OS 로컬 폰트로 떨어진다. 자산은 자체완결이라 웹폰트를 직접 물 수 없다(그리고 물게 해서도
안 된다 — 자체완결 규율 위반).

### 4.2 세 가지가 동시에 성립해야 한다

리더 실측표가 보여주는 것은 이 결합 조건이다.

| # | 조건 | 소유 |
|---|---|---|
| 1 | srcDoc 문서 안에 `@font-face` 규칙이 존재 | 렌더러 (주입) |
| 2 | 그 `src` 오리진이 CSP `font-src`에 포함 | 렌더러 (§3.1) |
| 3 | 그 오리진이 CORS 응답 헤더를 보냄 | 렌더러 (`next.config.ts` headers) |

하나라도 빠지면 폴백이다. 자체 호스팅 `/fonts/*.woff2`는 현재 3번이 없다 —
`Access-Control-Allow-Origin`이 필요하다(폰트는 opaque origin에서 CORS-mode로 페치된다).
Google Fonts(`fonts.gstatic.com`)는 3번을 이미 만족하지만 1·2번은 여전히 렌더러 몫이다.

> **집행 순서 주의(frontend-engineer):** CSP 집행과 `font-src`+`@font-face`+CORS는 **같은 변경에
> 함께 들어가야 한다.** CSP만 먼저 켜면 `default-src 'none'`이 폰트를 확실히 차단해, 현재보다
> 나빠진다(오늘은 CSP 미집행이라 차단 자체가 없다).

### 4.3 자산이 지켜야 할 것

- 본문 폰트는 `font-family: var(--viz-font)` **하나만** 쓴다. 자산이 폰트 패밀리 이름을
  직접 적지 않는다(현행 597개 선언이 이미 이 규약을 따른다).
- 등폭은 `var(--viz-mono)`. **주의: `--viz-mono`는 `tools/viz/tokens.css`에 정의가 없다**(§8-3).
- `--viz-font` / `--viz-mono`의 **최종 값은 렌더러가 정한다.** 자산 `:root`의 값은
  iframe 밖(직접 파일 열람·저작 중 미리보기)에서만 쓰이는 **폴백**이다.

### 4.4 렌더러 주입이 자산 `:root`를 이겨야 한다

현재 136건 중 **122건이 `:root`에서 `--viz-font`를 리터럴로 하드코딩**한다
(`--viz-font:'Inter','Pretendard',…`). 주입 `<style>`이 자산보다 **앞에** 오면 같은 특이성에서
뒤에 오는 자산 선언이 이긴다 — **주입이 무효가 된다.**

계약: **렌더러의 폰트 토큰 주입은 자산 문서보다 뒤에 놓이거나(권장) 그와 동등한 우선순위 수단으로
자산의 `:root` 값을 덮어써야 한다.** 콘텐츠 122건을 고치는 방식으로 해결하지 않는다.

### 4.5 파급 — 폰트 변경 뒤 높이 재보고를 확인한다

폰트가 결정론적으로 바뀌면 **자산 렌더 높이가 바뀐다.** 렌더러는 로딩 힌트
`max_height_px`에서 시작한 뒤 iframe body가 보고한 실제 높이로 조절한다. 폰트 로드 뒤
`ResizeObserver` 재보고가 일어나며, 내부 가로 스크롤과 레이아웃 점프가 없는지 확인한다.

---

## 5. `sandbox` 필드의 확정 의미

```jsonc
"sandbox": {
  "iframe_attrs": "allow-scripts",   // 규범적이지만 값은 사실상 고정. 렌더러가 하드코딩한다.
  "csp": "…",                        // [deprecated 2026-07-30] 무시됨. 유효 CSP는 렌더러 소유.
  "max_height_px": 480               // SSR·로딩 중 높이 힌트. 로드 후 body 실측값으로 조절된다.
}
```

| 필드 | 누가 소유 | 무엇을 보장 | 신규 저작 시 |
|---|---|---|---|
| `iframe_attrs` | 렌더러 | `allow-scripts`만. `allow-same-origin` 영구 금지 | 적어도 되고 안 적어도 된다(무시) |
| `csp` | **렌더러** | 유효 CSP는 §3.1 base. 자산 값은 읽지 않음 | **적지 않는다** |
| `max_height_px` | 저작자 | SSR·로딩 중 iframe 높이 힌트 | **적는다**(생략 시 480) |

- **`sandbox` 블록 자체는 계속 필수다** — 게이트 §8-3이 존재를 검사한다. `max_height_px`만 담아도
  된다.
- **`iframe_attrs`도 실제로는 무시된다.** `VisualizationFrame.tsx`는 `sandbox="allow-scripts"`를
  리터럴로 적는다. `csp`와 같은 종류의 선언-미집행이지만, 값이 렌더러 하드코딩과 일치하므로
  실질 위험은 없다. 소유권은 동일하게 렌더러다.

### 5.1 `max_height_px`는 SSR·로딩 중 높이 힌트다

```tsx
// VisualizationFrame.tsx (요약)
const maxH = item.sandbox?.max_height_px ?? 480;
const [frameHeight, setFrameHeight] = useState(maxH);
<iframe … style={{ height: `${frameHeight}px` }} />
```

첫 렌더는 힌트 높이를 쓰고, 자산 문서 안의 보고기가 `body` 높이를 `postMessage`하면 부모가
`frameHeight`를 바꾼다. 부모는 iframe DOM을 직접 읽지 않으므로 opaque origin 계약을 깨지 않는다.

- 힌트가 실제 높이와 달라도 로드 후 공백·잘림이 유지되지 않는다.
- 자산 내부 고정 높이, `min-width`, 래스터·SVG 자체 여백은 별개다. 이들은 보고되는 body 자체를
  부풀리거나 내부 가로 스크롤을 만들므로 자산 검수에서 제거한다.
- 보고 메시지는 해당 iframe의 `contentWindow`와 인스턴스 토큰을 함께 확인한다.

필드명은 136건 콘텐츠 + 타입 + 게이트 호환을 위해 유지한다.

---

## 6. frontend-engineer 작업 목록 (이 계약이 요구하는 것)

> 파일 소유는 frontend-engineer다. 이 계약은 **무엇을 보장해야 하는지**만 정한다. 구현 방식은 자유.

1. `VisualizationFrame.tsx` — srcDoc `<head>` **최상단**에 §3.1 base CSP `<meta>` 삽입.
   자산이 완전 문서(`<!DOCTYPE html>…`)임을 전제로 `<head>` 내부에 넣는다(§3.2).
2. `VisualizationFrame.tsx` — `item.sandbox?.csp`를 **읽지 않는다**(현행 유지). 무시가 의도임을
   주석으로 남긴다.
3. `VisualizationFrame.tsx` — `@font-face` 규칙을 srcDoc에 주입하고, 그 오리진을 base CSP
   `font-src`에 반영한다. 두 값은 **한 곳에서 파생**되어야 한다(따로 적으면 반드시 어긋난다).
4. `VisualizationFrame.tsx` — 폰트 토큰(`--viz-font`·`--viz-mono`) 주입이 자산 `:root`를
   **이기도록** 배치한다(§4.4).
5. `next.config.ts` — `/fonts/*`에 CORS 응답 헤더 추가(§4.2-3).
6. `types.ts` — `VizSandbox.csp`에 deprecated 주석. **필드는 삭제하지 않는다**(§2).
7. `VisualizationFrame.tsx` — 자산 body 높이를 보고받아 iframe 높이를 조절하되,
   메시지 source·인스턴스 token을 모두 검증한다(§5.1).
8. **검증**: 개발·프로덕션 양쪽 오리진에서 iframe 내부 `document.fonts.check(...)`가 true이고,
   콘솔에 CSP violation이 0인지 확인. `lr-schedule`(스크립트 0)·Plotly 3D 자산·MathML 자산 7건을
   표본에 포함한다.

**이 계약이 요구하지 않는 것**: 토큰 주입의 색상 부분(`--color-*`) 정리는 §8-2의 별건이다.

---

## 7. `docs/content-schema.md` 반영

§6 도입부 · §6.2에 다음을 반영했다(2026-07-30 개정).

- `sandbox.csp` deprecated·렌더러 단독 소유 선언, 신규 저작 시 미기재.
- `max_height_px` = SSR·로딩 중 높이 힌트(로드 후 body 실측값으로 자동 조절).
- 폰트 = 렌더러 보장 사항, 자산은 `var(--viz-font)`만 사용.
- "부모가 iframe에 토큰을 주입해 덮어쓴다"는 기존 문면을 실제 동작에 맞게 교정(§8-2).

---

## 8. 리더 처리 대상 (내가 하지 않은 것)

### 8-1. 콘텐츠 파일 — 나는 손대지 않았다

| # | 대상 | 내용 |
|---|---|---|
| 1 | `visualizations/index.json` 136건의 `sandbox.csp` | 죽은 필드로 남는다. **지금 지울 필요 없다.** 해당 레슨을 다른 사유로 손댈 때 함께 제거하는 편승 정리를 권한다(일괄 변경은 개선 루프와 충돌). |
| 2 | 136건의 `max_height_px` | 호환용 로딩 힌트로 유지. 절 단위 검수에서는 값보다 body 가로 overflow·자산 자체 여백을 확인한다. |
| 3 | `math/optimization` `lr-schedule` | csp 비표준(무해, 위 1과 함께 정리). 별도로 이 자산은 `<script>`가 0개라 `viz-math`/`viz-math-js` 블록이 없다 — 게이트 §8-15-4(mathcheck)를 통과하는지 확인 대상. **이 계약 범위 밖.** |

### 8-2. 토큰 주입 네임스페이스 불일치 — 별건, 결정 필요

`VisualizationFrame.tsx`는 `--color-canvas`·`--color-ink`·`--color-primary`·`--font-sans`·`--font-ui`를
주입한다. 그러나 자산은:

- **122건이 `--viz-*`를 소비**하고 그 값을 자기 `:root`에 리터럴로 정의한다 → **주입이 완전히 무효**.
- **14건이 레거시 `--color-*`를 소비**한다(`--font: var(--font-ui, …)` 형태) → 주입이 유효.

즉 현행 표준(§6.2)을 따르는 자산일수록 부모 토큰 주입을 못 받는다. 두 방향이 있고 어느 쪽도
현재 코드가 아니다:

- **A. 자산 자체완결 유지** — 주입 코드를 제거(레거시 14건은 폴백으로 살아남는다). 테마(다크모드) 불가.
- **B. 부모가 테마 소유** — 렌더러가 `--viz-*`를 주입하고 자산 `:root`를 이기게 한다. 다크모드 가능.
  단 122건의 하드코딩 값을 폴백으로 재해석해야 한다.

**폰트만은 B가 강제된다**(§4.1 — 렌더러 말고는 아무도 못 한다). 색상을 A로 둘지 B로 갈지는
디자인 결정이라 리더·디자인 판단이 필요하다. 이 계약은 폰트에 한해 B를 확정하고 색상은 열어 둔다.

파급: `tools/viz/template2d.html` 주석("`:root` 토큰 블록은 … 프론트가 iframe에 주입해 덮어씀")과
`tools/viz/DESIGN.md`가 현재 사실과 다르다. **둘 다 이 계약 범위 밖이라 손대지 않았다.**

### 8-3. `--viz-mono` 미정의

9개 자산이 `var(--viz-mono)`를 쓰는데 `tools/viz/tokens.css`·`template2d.html` 어디에도 정의가 없다
(정의된 건 `--viz-font` 하나). 폴백 없는 `var()`는 무효가 되어 `font-family`가 상속값으로 떨어진다.
해당 자산은 전부 `ml/problem-design`·`programming/ai-era-coding` — **개선 루프가 진행 중인
디렉토리라 나는 건드리지 않았다.** 렌더러가 `--viz-mono`를 주입 대상에 넣으면(§4.3) 자산 변경 없이
해결된다.

### 8-4. `iframe_attrs`도 선언-미집행이다

`csp`와 같은 계열이다(§5). 값이 렌더러 하드코딩과 일치해 위험은 없지만, 스키마가 "저작자가 정하는
값"처럼 읽힌다. §7에서 문면만 교정했고 필드는 유지했다.

---

## 9. 확신하지 못하는 것

- **`<meta>` CSP가 srcDoc에서 모든 대상 브라우저에 균일하게 적용되는지** — 사양상 적용되지만
  실브라우저 검증을 하지 않았다. §6-7 체크리스트에 넣었다. 만약 어긋나면 대안은
  `<iframe csp>` 속성이며 그때 이 계약 §3.2를 개정한다.
- **필요한 정확한 폰트 오리진 집합** — 현재 Inter·Noto Sans KR은 Google Fonts(`fonts.gstatic.com`),
  Pretendard·JetBrains Mono는 자체 호스팅(`/fonts/*.woff2`)이다. iframe 안에 어느 조합까지 넣을지는
  디자인 판단이라 §3.1에서 `<FONT_ORIGINS>` 자리표시자로 두고 렌더러에 위임했다.
- **`lr-schedule`이 mathcheck를 통과하는지** — 실행해 보지 않았다(§8-1-3).
- **폰트 고정 후 실제 높이 변화폭** — 측정하지 않았다. 136건 중 몇 건이 재조정 대상인지 모른다.

---

## 개정 이력

| 날짜 | 변경 | 사유 |
|---|---|---|
| 2026-07-30 | 초판 | `sandbox.csp` 136건이 선언만 되고 집행된 적 없음이 실측으로 드러남 + opaque-origin iframe 폰트 폴백 문제 |
