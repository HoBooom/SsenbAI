#!/usr/bin/env python3
import runpy
from pathlib import Path
ns=runpy.run_path(str(Path(__file__).with_name("followup-code-viz.py")))
ns["BUILDERS"]["pca-principal-axes-states"]()
