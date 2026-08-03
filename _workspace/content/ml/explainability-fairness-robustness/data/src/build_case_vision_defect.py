"""Rebuild `vision_defect_cases.csv`, the deterministic fixture used by ML 15.10.

Educational audit fixture only. These rows are NOT an extract of Adult, WDBC or any
real manufacturing-inspection corpus, and they contain no image files. Each row holds
what a vision detector *reported* about one inspected unit (box count, maximum
confidence, defect area ratio) together with the line sensors read at the same moment,
so that the 15.10 cells can practise `pd.read_csv` -> schema check -> safety rule ->
risk policy without network access and without any image decoding.

The last five rows are hand-set, not sampled: unit_176/177/178 share exactly the same
detector output so that only the sensor context differs, unit_179 carries a sensor
fault together with a very low risk score, and unit_180 exceeds the temperature limit
while the detector saw nothing. They exist to make the section's two judgements
observable in real measured output.

Rebuild from the repository root with:

    python3 _workspace/content/ml/explainability-fairness-robustness/data/src/build_case_vision_defect.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

rng = np.random.default_rng(15010)
n = 176

line = rng.choice(["L1", "L2"], size=n, p=[0.55, 0.45])
shift = rng.choice(["day", "night"], size=n, p=[0.55, 0.45])
lot = rng.choice([f"lot_{letter}" for letter in "abcdef"], size=n)
defect_actual = (rng.random(n) < 0.30).astype(int)

# Detector output. Real defects are usually seen with more boxes and higher
# confidence, but the L2 night shift is dimmer, so the same defect is reported
# with lower confidence there.
boxes = np.where(defect_actual == 1, 1 + rng.poisson(1.1, size=n), rng.poisson(0.55, size=n))
# About one normal unit in eight carries a reflection that the detector reports
# with high confidence, so confidence alone does not separate defect from normal.
reflection = (defect_actual == 0) & (rng.random(n) < 0.13)
raw_conf = np.where(
    (defect_actual == 1) | reflection,
    rng.beta(6.0, 3.0, size=n),
    rng.beta(2.0, 7.0, size=n),
)
dim = (line == "L2") & (shift == "night")
conf = np.clip(raw_conf - np.where(dim, 0.14, 0.0), 0.01, 0.99)
area = np.where(
    (defect_actual == 1) | reflection,
    rng.gamma(2.0, 0.014, size=n),
    rng.gamma(1.2, 0.006, size=n),
)
# Some real defects are on the far side, under a fastener, or too fine for this
# camera, and the dim L2 night shift makes that more likely. The detector reports
# nothing for them, so no confidence threshold can ever catch them.
unseen = (defect_actual == 1) & (rng.random(n) < np.where(dim, 0.60, 0.34))
boxes = np.where(unseen, 0, boxes)
conf = np.where(boxes == 0, 0.0, conf)
area = np.where(boxes == 0, 0.0, area)

# Line sensors read at the same moment. Overheating and vibration carry defect
# information that the camera alone does not have.
temp_c = 62.0 + rng.gamma(2.0, 2.1, size=n) + np.where(defect_actual == 1, 5.2, 0.0)
vibration = rng.gamma(2.0, 0.52, size=n) + np.where(defect_actual == 1, 0.95, 0.0)
sensor_fault = rng.random(n) < 0.03

frame = pd.DataFrame(
    {
        "unit_id": [f"unit_{index:03d}" for index in range(n)],
        "line": line,
        "shift": shift,
        "lot": lot,
        "det_boxes": boxes.astype(int),
        "det_conf_max": np.round(conf, 3),
        "det_area_ratio": np.round(area, 4),
        "temp_c": np.round(temp_c, 1),
        "vibration": np.round(vibration, 2),
        "sensor_fault": sensor_fault,
        "defect_actual": defect_actual,
    }
)

# Hand-set rows. unit_176/177/178 share the same detector output on purpose.
explicit = pd.DataFrame(
    [
        ["unit_176", "L1", "day", "lot_c", 2, 0.640, 0.0330, 64.0, 1.10, False, 0],
        ["unit_177", "L1", "day", "lot_c", 2, 0.640, 0.0330, 68.9, 1.85, False, 0],
        ["unit_178", "L1", "day", "lot_c", 2, 0.640, 0.0330, 72.5, 2.60, False, 1],
        ["unit_179", "L2", "night", "lot_e", 1, 0.180, 0.0020, 66.0, 0.90, True, 1],
        ["unit_180", "L2", "day", "lot_e", 0, 0.000, 0.0000, 79.2, 1.00, False, 1],
    ],
    columns=frame.columns,
)
frame = pd.concat([frame, explicit], ignore_index=True)

frame.to_csv(ROOT / "vision_defect_cases.csv", index=False)
print("wrote", ROOT / "vision_defect_cases.csv", frame.shape)
