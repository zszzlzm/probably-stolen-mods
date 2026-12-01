"""Self-check for the 19x19 scenario icons (SCENARIO_ICON_BRIEF.md section 5).

    python scripts/check_scenario_icon.py mod/Textures/Items/cc_icon_barista.png
"""
import sys
import pathlib
import numpy as np
from PIL import Image

INK = (41, 34, 52)
SIZE = 19


def check(path):
    fails, notes = [], []
    im = Image.open(path)
    a = np.array(im.convert("RGBA"))
    if im.size != (SIZE, SIZE):
        fails.append(f"size {im.size} != (19, 19)")
    colours = {tuple(px) for px in a.reshape(-1, 4).tolist()}
    allowed = {(INK[0], INK[1], INK[2], 255), (INK[0], INK[1], INK[2], 0)}
    extra = colours - allowed
    if extra:
        fails.append(f"extra colours: {sorted(extra)[:4]} ({len(extra)})")
    m = a[:, :, 3] > 0
    notes.append(f"ink {int(m.sum())} px")

    # ring closed on the four axes
    for name, line in (("top", m[:, 9]), ("bottom", m[:, 9][::-1]),
                       ("left", m[9, :]), ("right", m[9, :][::-1])):
        if not line.any():
            fails.append(f"ring not hit scanning {name} midline")
    if not (m[0, 9] and m[18, 9] and m[9, 0] and m[9, 18]):
        fails.append("ring does not touch the four edge midpoints")

    # corners transparent
    for cy, cx in ((0, 0), (0, 18), (18, 0), (18, 18)):
        if m[cy, cx]:
            fails.append(f"corner ({cx},{cy}) not transparent")

    # connectivity (8-neighbour, diagonal steps are steps)
    seen = np.zeros_like(m)
    blobs = []
    for y in range(SIZE):
        for x in range(SIZE):
            if m[y, x] and not seen[y, x]:
                stack, cells = [(y, x)], []
                seen[y, x] = True
                while stack:
                    cy, cx = stack.pop()
                    cells.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if not (dy or dx):
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < SIZE and 0 <= nx < SIZE and m[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = True
                                stack.append((ny, nx))
                ys = [c[0] for c in cells]
                xs = [c[1] for c in cells]
                blobs.append((len(cells), (min(xs), min(ys), max(xs), max(ys))))
    blobs.sort(reverse=True)
    notes.append("blobs " + ", ".join(f"{n}px[{b[0]}-{b[2]},{b[1]}-{b[3]}]" for n, b in blobs))
    if len(blobs) > 3:
        fails.append(f"{len(blobs)} separate ink blobs (max 3: ring, body, handle)")

    return fails, notes


def main():
    paths = sys.argv[1:] or [r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Items\cc_icon_barista.png"]
    bad = 0
    for p in paths:
        f, n = check(p)
        state = "PASS" if not f else "FAIL"
        print(f"{pathlib.Path(p).name:24s} {state}  {'; '.join(n)}")
        for x in f:
            print("    -", x)
        bad += bool(f)
    sys.exit(1 if bad else 0)


main()