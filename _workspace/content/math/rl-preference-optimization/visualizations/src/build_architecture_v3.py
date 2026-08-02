#!/usr/bin/env python3
"""Build four path-A architecture diagrams for chapter 10.

This entrypoint intentionally generates only the new architecture assets.  It
does not call ``build_v3.update_index`` and therefore cannot rewrite the 14
existing HTML assets or the shared visualization index.
"""
from __future__ import annotations

import html
import json
from pathlib import Path


HERE = Path(__file__).resolve()
BASE = HERE.parent.parent

TOKENS = """
:root{--viz-ink:#37352f;--viz-ink-70:rgba(55,53,47,.7);--viz-muted:#787774;
--viz-hairline:#E9E9E7;--viz-faint:#D3D1CB;--viz-paper:#ffffff;--viz-cream:#F7F6F3;
--viz-accent:#EB5757;--viz-accent-soft:rgba(235,87,87,.12);--viz-primary:#2a6fdb;
--viz-primary-deep:#1c4fa0;--viz-primary-soft:#e3ecfb;--viz-orange:#e07b16;
--viz-orange-soft:#f8e8d4;--viz-magenta:#c2408e;--viz-teal:#2a9d8f;
--viz-yellow:#f2b705;--viz-purple:#7a4fd0;--viz-green:#1f9d76;
--viz-font:'Inter','Pretendard',-apple-system,system-ui,sans-serif;
--viz-radius-btn:3px;--viz-radius-panel:4px}
"""

MATH_JS = """var VIZMATH=(function(){function id(x){return x}return{id:id}})();
if(typeof module!==\"undefined\")module.exports=VIZMATH;"""

CSS = r"""
*{box-sizing:border-box}html,body{margin:0;max-width:100%;overflow:hidden}
body{padding:12px 12px 14px;background:var(--viz-paper);color:var(--viz-ink);
font-family:var(--viz-font);-webkit-font-smoothing:antialiased}
.kicker{margin:0 0 3px;color:var(--viz-accent);font-size:10px;font-weight:850;letter-spacing:.08em}
h1{margin:0 0 9px;font-size:17px;line-height:1.25;font-weight:900}
.steps{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:9px}
.steps button{min-height:34px;padding:6px 9px;border:1px solid var(--viz-ink);border-radius:3px;
background:var(--viz-paper);color:var(--viz-ink);font:700 12px/1.2 var(--viz-font);cursor:pointer}
.steps button[aria-pressed=true]{background:var(--viz-ink);color:var(--viz-paper)}
.stage{position:relative;border:1px solid var(--viz-hairline);border-radius:4px;padding:10px;
background:var(--viz-cream)}
.panel{display:none}.panel.on{display:block}
.flow{display:flex;align-items:stretch;justify-content:center;gap:6px;margin:4px 0;min-width:0}
.branches{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:10px}
.branch{min-width:0;padding:8px;border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-paper)}
.branch-title{margin:0 0 6px;font-size:11px;font-weight:850;color:var(--viz-muted);text-align:center}
.lane{margin:8px 0;padding:7px;border:1px solid var(--viz-hairline);border-radius:4px;background:var(--viz-paper)}
.lane.focus{outline:2px solid var(--viz-primary);outline-offset:-2px;background:var(--viz-primary-soft)}
.lane-title{margin:0 0 5px;font-size:11px;font-weight:850;color:var(--viz-muted);text-align:center}
.join{display:flex;align-items:center;justify-content:center;gap:6px;margin:4px 0}
.join .node{max-width:180px}.plus{color:var(--viz-muted);font-size:16px;font-weight:900}
.merge{display:grid;grid-template-columns:minmax(0,3fr) 24px minmax(120px,1fr);align-items:center;gap:6px;margin:5px 0}
.merge-inputs{display:grid;grid-template-columns:repeat(auto-fit,minmax(105px,1fr));gap:6px}
.merge-label{margin:0 0 4px;color:var(--viz-muted);font-size:10px;font-weight:800;text-align:center}
.merge-output .node{height:100%}
.node{flex:1 1 0;min-width:0;padding:8px 7px;border:1.5px solid var(--viz-ink);border-radius:3px;
background:var(--viz-paper);text-align:center;font-size:11px;line-height:1.32;overflow-wrap:anywhere}
.node strong{display:block;margin-bottom:3px;font-size:12px;line-height:1.25}
.node.module{border:2px solid var(--viz-primary);background:var(--viz-primary-soft)}
.node.module strong{color:var(--viz-primary-deep)}
.node.frozen{border:2px dashed var(--viz-faint);background:var(--viz-cream);color:var(--viz-muted)}
.node.signal{border:2px solid var(--viz-orange);background:var(--viz-orange-soft)}
.node.signal strong{color:var(--viz-orange)}
.node.action{border:2px solid var(--viz-accent);background:var(--viz-accent-soft)}
.node.action strong{color:var(--viz-accent)}
.node.loss{border:2px solid var(--viz-accent);background:var(--viz-paper)}
.edge{position:relative;flex:0 0 24px;align-self:center;height:14px;color:var(--viz-muted)}
.edge:before{content:"";position:absolute;left:1px;right:5px;top:6px;border-top:2px solid var(--viz-ink)}
.edge:after{content:"";position:absolute;right:1px;top:2px;border-left:6px solid var(--viz-ink);
border-top:5px solid transparent;border-bottom:5px solid transparent}
.feedback{margin:8px auto 0;max-width:78%;padding:5px 7px;border-top:2px dashed var(--viz-accent);
color:var(--viz-accent);font-size:11px;font-weight:800;text-align:center}
.feedback:before{content:"←  ";font-size:15px;vertical-align:-1px}
.badge{display:inline-block;margin-top:4px;padding:2px 4px;border:1px solid var(--viz-faint);
border-radius:3px;background:var(--viz-paper);color:var(--viz-ink);font:700 10px/1.2 ui-monospace,SFMono-Regular,monospace;
font-variant-numeric:tabular-nums;max-width:100%;white-space:normal}
.status{display:inline-block;margin-top:4px;padding:2px 4px;border:1px solid var(--viz-primary);
border-radius:3px;color:var(--viz-primary-deep);font-size:9.5px;font-weight:850}
.status.frozen{border-style:dashed;border-color:var(--viz-faint);color:var(--viz-muted)}
.legend{display:flex;flex-wrap:wrap;gap:5px 11px;margin:8px 1px 0;color:var(--viz-muted);font-size:10px}
.key{display:inline-flex;align-items:center;gap:4px}.line{width:20px;border-top:2px solid var(--viz-ink)}
.line.feedback-line{border-top-style:dashed;border-top-color:var(--viz-accent)}
.box-key{width:17px;height:11px;border:2px solid var(--viz-primary);background:var(--viz-primary-soft)}
.box-key.frozen-key{border-color:var(--viz-faint);border-style:dashed;background:var(--viz-cream)}
.formula-row{display:flex;justify-content:center;align-items:center;gap:7px;margin:9px 0;padding:7px;
border:1px solid var(--viz-hairline);border-radius:3px;background:var(--viz-paper);font-size:12px}
.note{margin:9px 1px 0;color:var(--viz-ink-70);font-size:11.5px;line-height:1.45}
math{font-family:serif;font-size:1.03em}
@media(max-width:620px){.flow{flex-direction:column}.edge{flex:0 0 18px;width:14px;align-self:center}
.edge:before{left:6px;right:auto;top:1px;bottom:5px;height:auto;border-top:0;border-left:2px solid var(--viz-ink)}
.edge:after{left:2px;right:auto;top:auto;bottom:0;border-left:5px solid transparent;border-right:5px solid transparent;
border-top:6px solid var(--viz-ink);border-bottom:0}.merge{grid-template-columns:1fr}.merge-inputs{grid-template-columns:repeat(2,minmax(0,1fr))}.merge>.edge{justify-self:center}.join{flex-direction:column}.join .node{width:100%;max-width:none}.feedback{max-width:96%}}
@media(max-width:420px){body{padding:10px}.stage{padding:8px}
h1{font-size:15px}.steps button{font-size:11.5px;flex:1 1 calc(50% - 6px)}.node{font-size:10.5px}.node strong{font-size:11.5px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""


def text(ko: str, en: str, *, cls: str = "") -> str:
    cls_attr = f' class="{html.escape(cls)}"' if cls else ""
    return f'<span{cls_attr} data-en="{html.escape(en)}">{ko}</span>'


def badge(shape: str) -> str:
    return f'<span class="badge">{html.escape(shape)}</span>'


def status(ko: str, en: str, *, frozen: bool = False) -> str:
    cls = "status frozen" if frozen else "status"
    return text(ko, en, cls=cls)


def node(title_ko: str, title_en: str, body_ko: str, body_en: str, *, kind: str = "data", shape: str = "", state: str = "") -> str:
    state_html = ""
    if state == "trainable":
        state_html = "<br>" + status("학습 중", "trainable")
    elif state == "frozen":
        state_html = "<br>" + status("고정", "frozen", frozen=True)
    shape_html = "<br>" + badge(shape) if shape else ""
    return (
        f'<div class="node {html.escape(kind)}"><strong data-en="{html.escape(title_en)}">{title_ko}</strong>'
        f'{text(body_ko, body_en)}{shape_html}{state_html}</div>'
    )


def edge() -> str:
    return '<span class="edge" aria-hidden="true"></span>'


def feedback(ko: str, en: str) -> str:
    return text(ko, en, cls="feedback")


def lane(title_ko: str, title_en: str, body: str, *, focus: bool = False) -> str:
    focus_cls = " focus" if focus else ""
    return f'<section class="lane{focus_cls}"><p class="lane-title" data-en="{html.escape(title_en)}">{title_ko}</p>{body}</section>'


def merge_inputs(inputs: list[str], output: str, *, label_ko: str, label_en: str) -> str:
    return '<div class="merge"><div><p class="merge-label" data-en="' + html.escape(label_en) + '">' + label_ko + '</p><div class="merge-inputs">' + ''.join(inputs) + '</div></div>' + edge() + '<div class="merge-output">' + output + '</div></div>'


def legend() -> str:
    return (
        '<div class="legend" aria-label="도식 범례">'
        '<span class="key"><i class="line"></i>' + text("순전파", "forward") + '</span>'
        '<span class="key"><i class="line feedback-line"></i>' + text("기울기·업데이트", "gradient / update") + '</span>'
        '<span class="key"><i class="box-key"></i>' + text("학습 중", "trainable") + '</span>'
        '<span class="key"><i class="box-key frozen-key"></i>' + text("고정", "frozen") + '</span></div>'
    )


def formula(inner: str, ko: str, en: str) -> str:
    return f'<div class="formula-row"><math>{inner}</math>{text(ko, en)}</div>'


def write_asset(viz_id: str, title_ko: str, title_en: str, purpose: str, states: list[tuple[str, str, str, str, str]], note_html: str) -> None:
    buttons = '<div class="steps" role="group" aria-label="그림 상태 선택">' + "".join(
        f'<button type="button" data-s="{sid}" aria-pressed="{"true" if i == 0 else "false"}" data-en="{html.escape(label_en)}">{label_ko}</button>'
        for i, (sid, label_ko, label_en, _, _) in enumerate(states)
    ) + '</div>'
    panels = "".join(
        f'<section class="panel {"on" if i == 0 else ""}" data-s="{sid}" role="img" tabindex="0" aria-label="{html.escape(aria)}">{body}{legend()}</section>'
        for i, (sid, _, _, aria, body) in enumerate(states)
    )
    math_spec = json.dumps({"kind": "diagram", "fixture": {}, "claims": []}, separators=(",", ":"))
    script = r"""
<script>(function(){var bs=[].slice.call(document.querySelectorAll('button[data-s]'));
var ps=[].slice.call(document.querySelectorAll('.panel'));
function show(id){bs.forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.s===id))});ps.forEach(function(p){p.classList.toggle('on',p.dataset.s===id)})}
bs.forEach(function(b){b.addEventListener('click',function(){show(b.dataset.s)})});var requested=new URLSearchParams(location.search).get('state');if(ps.some(function(p){return p.dataset.s===requested})){show(requested)}})();</script>
"""
    doc = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title_ko}</title><!-- Purpose: {purpose} | Data: deterministic tensor-shape fixture | Seed: n/a -->
<style>{TOKENS}{CSS}</style></head><body><p class="kicker" data-en="RL · MODEL ARCHITECTURE">강화학습 · 모델 구조</p>
<h1 data-en="{html.escape(title_en)}">{title_ko}</h1>{buttons}<main class="stage">{panels}</main>
<p class="note">{note_html}</p><script type="application/json" id="viz-math">{math_spec}</script>
<script id="viz-math-js">{MATH_JS}</script>{script}</body></html>'''
    (BASE / f"{viz_id}.html").write_text(doc, encoding="utf-8")


def build_critic() -> None:
    def topology(focus: str) -> str:
        prediction = '<div class="flow">' + node("상태 s", "state s", "현재 관측", "current observation", shape="[B, d_s]") + edge() + node("Critic φ", "critic phi", "현재 상태 가치 예측", "predicts current-state value", kind="module", state="trainable") + edge() + node("V(s)", "V(s)", "TD loss의 예측", "prediction in TD loss", kind="signal", shape="[B, 1]") + '</div>'
        next_value = '<div class="flow">' + node("다음 상태 s′", "next state s'", "다음 관측", "next observation", shape="[B, d_s]") + edge() + node("같은 Critic φ", "same critic phi", "다음 상태 가치 읽기", "reads next-state value", kind="module") + edge() + node("stopgrad V(s′)", "stop-gradient V(s')", "이 경로의 기울기 중단", "gradient blocked on this path", kind="frozen", shape="[B, 1]", state="frozen") + '</div>'
        target = next_value + merge_inputs([node("보상 r", "reward r", "배치별 즉시 보상 열", "one reward column per batch", kind="signal", shape="[B, 1]"), node("γV(s′)", "gamma V(s')", "할인된 다음 가치", "discounted next value", kind="signal", shape="[B, 1]")], node("TD target", "TD target", "r + γV(s′)", "r + gamma V(s')", kind="signal", shape="[B, 1]", state="frozen"), label_ko="두 [B,1] 열을 원소별로 더함", label_en="elementwise add two [B,1] columns")
        loss = merge_inputs([node("V(s)", "V(s)", "예측", "prediction", kind="signal", shape="[B, 1]"), node("y_TD", "y_TD", "고정 목표", "detached target", kind="frozen", shape="[B, 1]", state="frozen")], node("TD loss", "TD loss", "배치 평균 제곱오차", "batch mean squared error", kind="loss", shape="scalar"), label_ko="예측과 목표의 차이", label_en="difference between prediction and target") + feedback("TD loss → 예측 경로 Critic φ만 gradient 연결", "TD loss has a gradient path only to the prediction critic")
        return lane("예측 경로", "prediction path", prediction, focus=focus == "prediction") + lane("Bellman 목표 경로", "Bellman target path", target, focus=focus == "target") + lane("오차와 업데이트", "loss and update", loss, focus=focus == "target")

    prediction = topology("prediction")
    update = topology("target")
    note = '<math><mrow><msub><mi>y</mi><mi>TD</mi></msub><mo>=</mo><mi>r</mi><mo>+</mo><mi>γ</mi><mi>stopgrad</mi><mo>(</mo><mi>V</mi><mo>(</mo><msup><mi>s</mi><mo>′</mo></msup><mo>)</mo><mo>)</mo></mrow></math> — ' + text("r과 V(s′)는 모두 [B,1]이라 배치끼리 섞이지 않습니다.", "r and V(s') are both [B,1], so batches never mix")
    write_asset("critic-bellman-target-flow", "Critic 학습 — 예측과 Bellman 목표", "Critic learning — prediction and Bellman target", "show that the stop-gradient target never receives the TD-loss update", [
        ("prediction", "1. 예측", "1. prediction", "상태 배치가 critic을 통과해 가치 스칼라가 되는 순전파", prediction),
        ("target-update", "2. 목표·갱신", "2. target and update", "예측과 stop-gradient TD target을 비교하고 critic만 갱신하는 구조", update),
    ], note)


def build_policy() -> None:
    def topology(focus: str) -> str:
        forward_lane = '<div class="flow">' + node("상태 s", "state s", "정책이 보는 관측", "policy observation", shape="[B, d_s]") + edge() + node("정책망", "policy network", "행동 점수를 계산", "computes action scores", kind="module", state="trainable") + edge() + node("logits", "logits", "행동별 정규화 전 점수", "unnormalized action scores", kind="signal", shape="[B, A]") + edge() + node("softmax π", "softmax policy", "행동 확률 분포", "action probability distribution", kind="signal", shape="[B, A]") + edge() + node("표본 행동 a", "sampled action a", "확률에서 하나 선택", "one action sampled", kind="action", shape="[B]") + edge() + node("보상 R", "reward R", "환경이 돌려준 결과 신호", "feedback from environment", kind="signal", shape="[B]") + '</div>'
        update_lane = merge_inputs([node("보상 R", "reward R", "미분하지 않는 가중치", "non-differentiated weight", kind="signal", shape="[B]"), node("선택 행동 log π", "sampled-action log pi", "정책망에서 온 log-확률", "log-probability from policy", kind="signal", shape="[B]")], node("policy loss", "policy loss", "보상 가중 log-확률", "reward-weighted log-probability", kind="loss", shape="scalar"), label_ko="R과 log π(a|s)가 함께 입력", label_en="R and log pi(a|s) enter together") + formula('<mrow><mi>L</mi><mo>=</mo><mo>−</mo><mi>R</mi><mi>log</mi><mi>π</mi><mo>(</mo><mi>a</mi><mo>|</mo><mi>s</mi><mo>)</mo></mrow>', "보상은 미분하지 않고 가중치로 씁니다.", "reward is used as a weight, not differentiated") + feedback("policy loss → 정책망 가중치만 gradient 연결", "policy loss has a gradient path only to policy weights")
        return lane("상태에서 보상까지", "state-to-reward forward path", forward_lane, focus=focus == "forward") + lane("보상 가중 loss와 업데이트", "reward-weighted loss and update", update_lane, focus=focus == "update")

    forward = topology("forward")
    update = topology("update")
    note = '<math><mrow><mi>s</mi><mo>→</mo><mi>logits</mi><mo>→</mo><mi>π</mi><mo>→</mo><mi>a</mi><mo>→</mo><mi>R</mi></mrow></math> — ' + text("정책 기울기는 가치를 예측하는 것이 아니라 행동 확률을 옮깁니다.", "policy gradient moves action probabilities; it does not predict value")
    write_asset("policy-network-feedback", "Policy network — 행동 선택과 보상 피드백", "Policy network — action selection and reward feedback", "connect policy tensor shapes to the reward-weighted log-probability update", [
        ("forward", "1. 순전파", "1. forward", "상태에서 logits·행동 확률·표본 행동·보상으로 이어지는 순전파", forward),
        ("update", "2. 보상 업데이트", "2. reward update", "보상이 policy loss를 통해 정책망 가중치로 되돌아가는 구조", update),
    ], note)


def build_actor_critic() -> None:
    # Each button owns one complete subgraph.  Keeping future phases in every
    # panel made the buttons cosmetic and tripled the mobile reading distance.
    stem = '<div class="flow">' + node("상태 배치", "state batch", "rollout 상태 열", "state sequence", shape="[B, T, d_s]") + edge() + node("공유 state encoder", "shared state encoder", "공유 상태 표현 h", "shared state representation h", kind="module", shape="[B, T, d]", state="trainable") + '</div>'
    head_split = '<div class="branches"><div class="branch"><p class="branch-title" data-en="shared h to actor">공유 h → Actor</p><div class="flow">' + node("공유 표현 h", "shared representation h", "encoder 출력", "encoder output", shape="[B, T, d]") + edge() + node("Actor head", "actor head", "행동 logits를 계산", "computes action logits", kind="module", shape="[B, T, A]", state="trainable") + edge() + node("Actor logits", "actor logits", "Actor head의 출력 tensor", "output tensor of the actor head", kind="signal", shape="[B, T, A]") + '</div></div><div class="branch"><p class="branch-title" data-en="shared h to critic">공유 h → Critic</p><div class="flow">' + node("공유 표현 h", "shared representation h", "encoder 출력", "encoder output", shape="[B, T, d]") + edge() + node("Critic head", "critic head", "상태 가치를 계산", "computes state value", kind="module", shape="[B, T, 1]", state="trainable") + edge() + node("Critic V_t", "critic V_t", "rollout에 저장할 가치 tensor", "value tensor saved in the rollout", kind="signal", shape="[B, T]") + '</div></div></div>'
    policy_fanout = '<div class="branches"><div class="branch"><p class="branch-title" data-en="same logits to sampled action">같은 logits → 행동</p><div class="flow">' + node("Actor logits", "actor logits", "현재 정책의 출력 tensor", "current policy output tensor", kind="signal", shape="[B, T, A]") + edge() + node("행동 a_t", "action a_t", "정책에서 표본 추출", "sampled from policy", kind="action", shape="[B, T]") + '</div></div><div class="branch"><p class="branch-title" data-en="same logits to saved log-probability">같은 logits → 확률 기록</p><div class="flow">' + node("Actor logits", "actor logits", "동일한 출력 tensor", "same output tensor", kind="signal", shape="[B, T, A]") + edge() + node("옛 log π_old", "old log pi", "표본 행동의 확률을 저장", "saved probability of sampled action", kind="frozen", shape="[B, T]", state="frozen") + '</div></div></div>'
    environment_path = '<div class="flow">' + node("행동 a_t", "action a_t", "환경에 실행", "sent to environment", kind="action", shape="[B, T]") + edge() + node("환경", "environment", "행동 결과를 반환", "returns action outcome") + edge() + node("보상 r_t", "reward r_t", "환경이 돌려준 신호", "signal returned by environment", kind="signal", shape="[B, T]") + '</div>'
    rollout = lane("rollout · 모델 분기와 데이터 수집", "rollout · model split and data collection", stem + head_split + policy_fanout + environment_path, focus=True)

    gae_inputs = merge_inputs([node("보상 r_t", "reward r_t", "rollout에 저장된 보상", "reward saved in the rollout", kind="signal", shape="[B, T]"), node("Critic V_t", "critic V_t", "상태별 기준선", "state-wise baseline", kind="signal", shape="[B, T]")], node("GAE", "GAE", "TD 오차를 시간축으로 누적", "aggregates TD errors over time", kind="signal"), label_ko="reward와 value가 함께 입력", label_en="reward and value enter together")
    gae_outputs = '<div class="branches"><div class="branch"><p class="branch-title" data-en="GAE to actor signal">GAE → Actor 신호</p><div class="flow">' + node("GAE", "GAE", "시간축 오차 누적", "temporal error aggregation", kind="signal") + edge() + node("advantage Â_t", "advantage A-hat_t", "actor 학습 신호", "actor training signal", kind="signal", shape="[B, T]") + '</div></div><div class="branch"><p class="branch-title" data-en="GAE to critic target">GAE → Critic 목표</p><div class="flow">' + node("GAE", "GAE", "같은 rollout 계산", "same rollout calculation", kind="signal") + edge() + node("return target", "return target", "critic 학습 목표", "critic training target", kind="frozen", shape="[B, T, 1]", state="frozen") + '</div></div></div>'
    advantage = lane("advantage · reward + value → GAE → 두 출력", "advantage · reward plus value to GAE and two outputs", gae_inputs + gae_outputs, focus=True)

    actor_inputs = merge_inputs([node("log π_new", "log pi new", "현재 Actor 출력", "current actor output", kind="signal", shape="[B, T]"), node("log π_old", "log pi old", "옛 정책에서 저장", "saved from old policy", kind="frozen", shape="[B, T]", state="frozen"), node("advantage Â", "advantage A-hat", "행동 평가", "action evaluation", kind="signal", shape="[B, T]")], node("PPO clipped loss", "PPO clipped loss", "ratio × advantage", "ratio times advantage", kind="loss", shape="scalar"), label_ko="새·옛 log-확률 + advantage", label_en="new and old log-probs plus advantage") + feedback("PPO loss → Actor head → 공유 encoder", "PPO loss updates actor head and shared encoder")
    critic_inputs = merge_inputs([node("Critic V", "critic V", "현재 Critic 예측", "current critic prediction", kind="signal", shape="[B, T, 1]"), node("return target", "return target", "고정 목표", "detached target", kind="frozen", shape="[B, T, 1]", state="frozen")], node("value loss", "value loss", "가치 오차", "value error", kind="loss", shape="scalar"), label_ko="value와 target의 차이", label_en="difference between value and target") + feedback("value loss → Critic head → 공유 encoder", "value loss updates critic head and shared encoder")
    update_paths = '<div class="flow"><div class="branch" style="flex:1 1 0"><p class="branch-title" data-en="actor update">Actor 업데이트</p>' + actor_inputs + '</div><div class="branch" style="flex:1 1 0"><p class="branch-title" data-en="critic update">Critic 업데이트</p>' + critic_inputs + '</div></div>'
    update = lane("PPO update · 두 loss와 업데이트 소유권", "PPO update · two losses and update ownership", update_paths, focus=True)

    note = text("버튼마다 현재 단계의 완결 경로 하나로 패널이 교체됩니다.", "each button replaces the panel with one complete path for the current phase")
    write_asset("actor-critic-architecture", "Actor–Critic과 PPO — 두 head의 다른 업데이트", "Actor–Critic and PPO — separate updates for two heads", "separate rollout, GAE advantage creation, and actor/critic update targets", [
        ("rollout", "1. rollout", "1. rollout", "공유 state encoder에서 actor logits과 critic value가 분기되고 rollout 데이터와 옛 정책을 저장하는 구조", rollout),
        ("advantage", "2. advantage", "2. advantage", "rollout 보상과 critic 가치로 GAE advantage와 return target을 만드는 구조", advantage),
        ("ppo-update", "3. PPO update", "3. PPO update", "PPO loss는 actor를, value loss는 critic을 갱신하고 옛 정책은 고정하는 구조", update),
    ], note)


def build_rlhf_dpo() -> None:
    def topology(focus: str) -> str:
        rlhf_generate = '<div class="flow">' + node("프롬프트 token", "prompt tokens", "입력 token id", "input token ids", shape="[B, T_x]") + edge() + node("정책 LM", "policy LM", "답변과 token log-prob 생성", "generates response and token log-probs", kind="module", state="trainable") + edge() + node("답변 + policy logp", "response plus policy logp", "생성 token과 현재 정책 확률", "response tokens and current-policy log-probs", kind="action", shape="token [B,T_y] · logp [B,T_y]") + '</div>'
        rlhf_branches = '<div class="branches"><div class="branch"><p class="branch-title" data-en="response to reward model">답변 → Reward model</p><div class="flow">' + node("답변 token", "response tokens", "채점 입력", "scoring input", shape="[B, T_y]") + edge() + node("Reward model", "reward model", "답변별 점수", "one score per response", kind="frozen", state="frozen") + edge() + node("reward", "reward", "스칼라 보상", "scalar reward", kind="signal", shape="[B]") + '</div></div><div class="branch"><p class="branch-title" data-en="response to reference LM">답변 → 기준 LM</p><div class="flow">' + node("답변 token", "response tokens", "기준 확률 입력", "reference-probability input", shape="[B, T_y]") + edge() + node("기준 LM", "reference LM", "기준 token log-prob", "reference token log-probs", kind="frozen", state="frozen") + edge() + node("reference logp", "reference logp", "KL 비교값", "KL comparison values", kind="frozen", shape="[B, T_y]", state="frozen") + '</div></div></div>'
        rlhf_loss = merge_inputs([node("reward", "reward", "보상 입력", "reward input", kind="signal", shape="[B]"), node("policy logp", "policy logp", "현재 token 확률", "current token log-probs", kind="signal", shape="[B, T_y]"), node("reference logp", "reference logp", "KL 기준", "KL reference", kind="frozen", shape="[B, T_y]", state="frozen")], node("PPO + KL loss", "PPO plus KL loss", "보상 최대화 + 이탈 제한", "maximize reward and limit drift", kind="loss", shape="scalar"), label_ko="reward와 두 logp가 loss로 합류", label_en="reward and both log-probs merge into the loss") + feedback("PPO + KL loss → 정책 LM만 업데이트", "PPO plus KL loss updates only the policy LM")
        rlhf_lane = rlhf_generate + rlhf_branches + rlhf_loss

        dpo_branches = '<div class="branches"><div class="branch"><p class="branch-title" data-en="pair to policy LM">선호쌍 → 정책 LM</p><div class="flow">' + node("prompt + chosen/rejected", "prompt plus chosen/rejected", "같은 선호쌍 입력", "same preference-pair input", shape="[B, 2, T_y]") + edge() + node("정책 LM", "policy LM", "두 답변 token log-prob", "token log-probs for both responses", kind="module", state="trainable") + edge() + node("policy pair logp", "policy pair logp", "chosen/rejected 확률", "chosen/rejected log-probs", kind="signal", shape="[B, 2, T_y]") + '</div></div><div class="branch"><p class="branch-title" data-en="pair to reference LM">선호쌍 → 기준 LM</p><div class="flow">' + node("prompt + chosen/rejected", "prompt plus chosen/rejected", "같은 선호쌍 입력", "same preference-pair input", shape="[B, 2, T_y]") + edge() + node("기준 LM", "reference LM", "두 답변 기준 log-prob", "reference log-probs for both responses", kind="frozen", state="frozen") + edge() + node("reference pair logp", "reference pair logp", "고정 비교값", "frozen comparison", kind="frozen", shape="[B, 2, T_y]", state="frozen") + '</div></div></div>'
        dpo_loss = merge_inputs([node("policy pair logp", "policy pair logp", "학습 중인 상대 확률", "trainable relative log-probs", kind="signal", shape="[B, 2, T_y]"), node("reference pair logp", "reference pair logp", "고정 기준", "frozen reference", kind="frozen", shape="[B, 2, T_y]", state="frozen")], node("DPO loss", "DPO loss", "chosen ↑ · rejected ↓", "chosen up and rejected down", kind="loss", shape="scalar"), label_ko="정책·기준 pair logp를 함께 비교", label_en="compare policy and reference pair log-probs together") + feedback("DPO loss → 정책 LM만 업데이트 · RM/PPO 없음", "DPO loss updates only policy LM; no reward model or PPO")
        dpo_lane = dpo_branches + dpo_loss
        # A state is a reading mode, not a dimming mode.  Rendering the entire
        # other method below the active one kept all of its cognitive and
        # vertical cost.  Each state now owns one complete input→signal→loss
        # path; the buttons provide arbitrary comparison and return.
        if focus == "rlhf":
            return lane("RLHF · scalar reward → PPO + KL", "RLHF · scalar reward to PPO plus KL", rlhf_lane, focus=True)
        return lane("DPO · 두 모델의 선호쌍 logp → 직접 loss", "DPO · pair log-probs from two models to direct loss", dpo_lane, focus=True)

    rlhf = topology("rlhf")
    dpo = topology("dpo")
    note = '<math><mrow><mi>RLHF</mi><mo>:</mo><mi>reward</mi><mo>+</mo><mi>PPO</mi><mo>+</mo><mi>KL</mi><mspace width="1em"/><mi>DPO</mi><mo>:</mo><mi>pair</mi><mo>→</mo><mi>loss</mi></mrow></math> — ' + text("두 경로에서 갱신되는 모델은 정책 LM 하나입니다.", "in both paths, only the policy LM is updated")
    write_asset("rlhf-vs-dpo-update-paths", "RLHF vs DPO — 동일한 선호, 다른 업데이트 경로", "RLHF vs DPO — same preference, different update paths", "contrast explicit scalar reward and PPO with direct chosen/rejected log-probability optimization", [
        ("rlhf", "RLHF", "RLHF", "정책 LM이 답변을 생성하고 고정 reward model과 기준 LM을 통해 PPO와 KL로 갱신되는 구조", rlhf),
        ("dpo", "DPO", "DPO", "chosen과 rejected의 정책·기준 log-probability를 비교해 정책 LM을 직접 갱신하는 구조", dpo),
    ], note)


if __name__ == "__main__":
    build_critic()
    build_policy()
    build_actor_critic()
    build_rlhf_dpo()
    print("built 4/4 chapter-10 architecture HTML assets; index untouched")
