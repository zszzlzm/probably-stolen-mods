# -*- coding: utf-8 -*-
"""Build cc_book.png (32x48) from the vanilla book sprite used by chemistry_guide.

Base: Items/items_misc / book2  (MiscItemDirectory.cs:523, 32x48 = 2x3 cells)

Only three cover colours are remapped, to the coffee browns from Appendix A;
the cream label, the greys and the dark outline stay vanilla.

    python scripts\\make_book_item.py
"""
import os
import pathlib

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
BASE = HERE / "refs" / "vanilla" / "bases" / "book2.png"
OUT = HERE / "mod" / "Textures" / "Items" / "cc_book.png"

# vanilla book2 colour -> coffee colour
TABLE = {
    (0xBB, 0x91, 0x65): (0x4A, 0x2F, 0x38),  # book body   -> cc_medium
    (0xB2, 0x6B, 0x4E): (0x8A, 0x5A, 0x3B),  # cover band  -> cc_light
    (0xCC, 0xB9, 0x87): (0x5A, 0x3A, 0x28),  # spine shade -> between the two
}


def main():
    im = Image.open(BASE).convert("RGBA")
    px = im.load()
    hits = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            t = TABLE.get((r, g, b))
            if t:
                px[x, y] = t + (a,)
                hits += 1
    im.save(OUT)
    print("wrote", OUT, im.size, "remapped", hits, "px")
    print("cells:", im.width // 16, "x", im.height // 16)


if __name__ == "__main__":
    main()
