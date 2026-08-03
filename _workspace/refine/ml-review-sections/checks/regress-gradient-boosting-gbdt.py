# -*- coding: utf-8 -*-
"""Regression suite for ml/gradient-boosting-gbdt :: churn-e2e-review.

WHY THIS FILE EXISTS
--------------------
`content-refinement` §6: a gate is proven by REJECTED versions FAILING, not by the
current draft passing. A gate that only passes its own target is worse than none,
because "PASS" then gets reported as evidence. This suite runs the gate against
deliberately damaged copies of the current section and asserts each one is caught.

HOW TO RUN
    python3 regress-gradient-boosting-gbdt.py            # full suite
    python3 regress-gradient-boosting-gbdt.py -v         # per-case detail

Mutations are derived FROM THE CURRENT section file at run time, so they stay valid
as the manuscript evolves. Every mutation is asserted non-no-op: if a rewrite makes
a case's search string disappear, the suite errors loudly instead of silently
"passing" a mutation that changed nothing (this exact accident happened in round 2 —
M4 became a no-op after an edit and trivially reported FAIL for the wrong reason).

!!!! KNOWN GAPS — READ BEFORE TREATING A GATE PASS AS EVIDENCE !!!!
The gate is strong on (a) deletion of protected sentences, (b) counts contradicting
the asset, (c) values/quotes absent from the screen, (d) button names that are not
real buttons, (e) tokens exclusive to one frame claimed for another.

It is BLIND to "misattribution of a token that is common to several frames" —
i.e. which node / which row / which item a true-on-screen value belongs to. Four
such holes are reproduced below as KNOWN_GAPS and currently PASS the gate ON PURPOSE,
so the next author can see exactly what is NOT protected. Leader ruled these out of
scope for rounds 3-4; they remain open. Do not read a gate PASS as "the body agrees
with the figures" — it means "none of the checked axes was violated".
"""
import json, subprocess, sys, copy, tempfile, os

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, 'gate-gradient-boosting-gbdt.py')
SECT = os.path.abspath(os.path.join(HERE, '..', 'sections', 'gradient-boosting-gbdt.json'))
BASE = os.path.abspath(os.path.join(HERE, '..', 'sections', 'gradient-boosting-gbdt.baseline.json'))

# (name, find, replace, axis the gate should catch it on)
# All expected FAIL.
MUTATIONS = [
 # --- leader/critic-authored cases (round 3). These 6 all PASSED an earlier gate. ---
 ('CR_A_traffic_text',   '트래픽 5%만 받는 canary', '트래픽 50%만 받는 canary',
  'protected string — prose %-value was outside the visual-block number check'),
 ('CR_B_forbidden_item', '이탈 라벨·`Status`·연령·`anonymous_id`', '이탈 라벨·`Status`·요금제·`anonymous_id`',
  'protected string — bare (un-backticked) term was outside the screen check'),
 ('CR_C_state_flip',     '`불일치`에서는', '`일치`에서는',
  'state attribution — `deploy: 정지` is exclusive to the mismatch frame'),
 ('CR_D_label_month',    '12개월 말에야 확정되고', '6개월 말에야 확정되고',
  'protected string — month value outside the anchor sentences'),
 ('CR_E_hidden_token',   '`모델 파일`·`전체 bundle`·`임곗값 변경`', '`model-file`·`full-bundle`·`threshold-change`',
  'button existence — internal data-s ids exist in the HTML but are not visible labels'),
 ('CR_F_gate_polarity',  '라벨 준비 게이트는 `대기`로 남습니다', '라벨 준비 게이트는 `통과`로 바뀝니다',
  'gate polarity — value parsed from the named frame'),
 # --- improver-authored cases (rounds 2-4) ---
 ('M1_stage_count',      '네 단계 상자', '아홉 단계 상자',        'count vs asset (canary stage boxes = 4)'),
 ('M2_component_count',  '일곱 노드', '열두 노드',                'count vs asset (evidence-chain nodes = 7)'),
 ('M3_shadow_meaning',   '요청을 흘려보내되 결과는 쓰지 않는 shadow', '요청과 결과를 모두 반영하는 shadow',
  'protected string — semantic inversion of shadow'),
 ('M4_traffic_pct',      'canary 트래픽이 `5%`에서 `0%`로', 'canary 트래픽이 `9%`에서 `0%`로',
  'percentage absent from every screen'),
 ('M5_rollback_para',    '되돌릴 때도 같은 단위를 씁니다. 임곗값만 옛 값으로 되돌리면 '
                         '새 전처리기(transformer)가 만든 특징 위에서 옛 임곗값이 돌고, '
                         '연락 여부를 정하는 행동 정책(policy)도 어긋난 조합이 남습니다. ', '',
  'protected strings — wholesale deletion of the rollback causality paragraph'),
 ('M6_psi_value',        '0.2282', '0.2280',                      'decimal absent from the screen'),
 ('M7_fake_button',      '`관측`·`계획 간격`·`라벨` 버튼', '`단계 1`·`단계 2`·`단계 3` 버튼',
  'button existence — `단계 1` exists in the mobile panel but is not a button'),
 ('M8_hash_count',       '여섯 해시', '일곱 해시',                'protected string (asset shows 6 `sha:`)'),
 # M9-M11 re-protect fixes made in rounds 3-4. Each PASSED when first written:
 # fixing a defect without pinning it leaves the same defect free to return.
 ('M9_version_fixed',    '연결선의 강조와 버전 표기를 바꿉니다', '연결선의 강조를 바꿉니다',
  'protected string — reverts the round-3 evidence-chain fix'),
 ('M10_lock_fixed',      '세 지표의 잠금만 바꿉니다', '세 지표도 고정입니다',
  'protected string — reverts the round-4 delayed-label fix'),
 ('M11_lock_direction',  '`[잠김]`이 `라벨 준비`에서 `[사용 가능]`으로', '`[사용 가능]`이 `라벨 준비`에서 `[잠김]`으로',
  'protected string — inverts the lock direction'),
]

# Expected to PASS: documented blind spots, all of the form
# "token is genuinely on screen but attributed to the wrong node/row/item".
KNOWN_GAPS = [
 ('G1_polarity_evasion', '라벨 준비 게이트는 `대기`로 남습니다', '라벨 준비는 `통과`로 남습니다',
  'dropping the word 게이트 evades the gate-polarity check entirely'),
 ('G2_sha_misattribution', '`sha:9f3a`는 그대로인 채', '`sha:1d7c`는 그대로인 채',
  'model hash swapped for the serving-schema hash; both are real and frame-common'),
 ('G3_forbidden_as_allowed', '`subscription_length`·`seconds_of_use`)뿐이고', '`subscription_length`·`Status`)뿐이고',
  'a forbidden column presented as allowed; `Status` is on screen in the same frame'),
 ('G4_champion_traffic', 'champion(지금 운영 중인 bundle v11)', 'champion(지금 운영 중인 bundle v11 트래픽 0%)',
  'champion given shadow traffic; `트래픽 0%` is real but belongs to another box'),
]


def run_gate(path):
    r = subprocess.run([sys.executable, GATE, path], capture_output=True, text=True)
    return r.returncode == 0, r.stdout


def mutate(src, find, repl, name):
    d = copy.deepcopy(src); hits = 0
    for b in d['body']['flow']:
        if b['type'] == 'collapse':
            continue
        if find in b['body_md']:
            b['body_md'] = b['body_md'].replace(find, repl); hits += 1
    if not hits:
        raise SystemExit(
            f"\nNO-OP MUTATION: {name}\n  search string not found in the current section:\n"
            f"  {find[:90]!r}\n  The manuscript changed. Update this case so it still damages "
            f"something real, or the suite is testing nothing.\n")
    return d


def main():
    verbose = '-v' in sys.argv
    src = json.load(open(SECT, encoding='utf-8'))
    tmp = tempfile.mkdtemp(prefix='regress-gbdt-')
    bad = []

    print(f"section : {SECT}")
    print(f"gate    : {GATE}\n")

    print(f"--- {len(MUTATIONS)} mutations (expect FAIL) ---")
    for name, find, repl, axis in MUTATIONS:
        p = os.path.join(tmp, name + '.json')
        json.dump(mutate(src, find, repl, name), open(p, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=2)
        passed, out = run_gate(p)
        ok = not passed
        bad.append(name) if not ok else None
        reason = next((l.strip()[2:] for l in out.splitlines() if l.startswith('   - ')), '')
        print(f"  {'ok  ' if ok else 'MISS'} {name:22s} {reason[:58]}")
        if verbose:
            print(f"        axis: {axis}")

    print(f"\n--- {len(KNOWN_GAPS)} known gaps (expect PASS — NOT protected) ---")
    for name, find, repl, why in KNOWN_GAPS:
        p = os.path.join(tmp, name + '.json')
        json.dump(mutate(src, find, repl, name), open(p, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=2)
        passed, _ = run_gate(p)
        # A gap that starts being caught is good news — report it so this list shrinks.
        print(f"  {'open' if passed else 'NOW CAUGHT (remove from KNOWN_GAPS)'} {name:22s} {why[:56]}")

    print("\n--- endpoints ---")
    base_pass, _ = run_gate(BASE)
    cur_pass, out = run_gate(SECT)
    print(f"  {'MISS' if base_pass else 'ok  '} baseline (previously rejected)  expect FAIL")
    print(f"  {'ok  ' if cur_pass else 'MISS'} current draft                   expect PASS")
    if base_pass: bad.append('baseline')
    if not cur_pass:
        bad.append('current')
        print(out)

    print()
    if bad:
        print(f"SUITE FAILED — {len(bad)} case(s) not behaving as expected: {bad}")
        return 1
    print(f"SUITE OK — {len(MUTATIONS)}/{len(MUTATIONS)} mutations caught, "
          f"baseline rejected, current passes, {len(KNOWN_GAPS)} documented gaps still open.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
