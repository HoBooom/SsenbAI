"""Keep finite-state matplotlib frames at one browser height."""
from pathlib import Path
import re


def lock_frame_geometry(path: str, width: float, height: float) -> None:
    """Give tight-cropped state SVGs stable desktop and readable mobile frames."""
    target = Path(path)
    doc = target.read_text(encoding="utf-8")
    marker = ".frame{display:none}.frame.on{display:block}"
    boxes = re.findall(r'<svg[^>]*viewBox="[0-9.]+ [0-9.]+ ([0-9.]+) ([0-9.]+)"', doc)
    if not boxes:
        raise RuntimeError(f"SVG viewBox missing: {target}")
    # On a narrow screen, a wide figure-aspect frame shrinks a tight-cropped
    # plot by height.  The narrowest real SVG aspect keeps every state
    # width-bound; the 15-unit label floor then renders at >=10 physical px.
    mobile_ratio = min(float(w) / float(h) for w, h in boxes)
    css = (
        marker
        + f".frame{{aspect-ratio:{width}/{height}}}"
        + ".frame svg{width:100%;height:100%}"
        + "@media(max-width:430px){"
        + f".frame{{aspect-ratio:{mobile_ratio:.6f}}}"
        + ".frame svg text{font-size:17px!important}"
        + "}"
    )
    if marker not in doc:
        raise RuntimeError(f"mplsvg frame marker missing: {target}")
    target.write_text(doc.replace(marker, css, 1), encoding="utf-8")
