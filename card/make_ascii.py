"""Turn a picture into the ASCII block on the left of the card.  Needs Pillow.

    python card/make_ascii.py photo.jpg                        # whole picture
    python card/make_ascii.py photo.jpg 0.1 0.3 1.0 0.8        # crop first: left top right bottom, as fractions
    python card/make_ascii.py photo.jpg 0.1 0.3 1.0 0.8 120    # ...and treat anything lighter than 120 (of 255) as empty
    python card/make_ascii.py photo.jpg 0 0 1 1 255 110        # ...with 110 columns
"""
import sys
from PIL import Image, ImageOps

RAMP = " .:;itfLCG08@"       # light to dark
COLS = int(sys.argv[7]) if len(sys.argv) > 7 else 46      # more columns = finer picture (the card shrinks the letters to fit)

img = ImageOps.autocontrast(Image.open(sys.argv[1]).convert("L"), cutoff=2)
if len(sys.argv) > 5:
    l, t, r, b = map(float, sys.argv[2:6]); w, h = img.size
    img = img.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
white = int(sys.argv[6]) if len(sys.argv) > 6 else 255
rows_n = max(1, round(COLS * img.height / img.width * 0.5))       # a character is about twice as tall as it is wide
img = img.resize((COLS, rows_n), Image.LANCZOS)
shade = lambda p: RAMP[min(len(RAMP) - 1, max(0, white - p) * len(RAMP) // (white + 1))]
rows = ["".join(shade(p) for p in img.crop((0, y, COLS, y + 1)).get_flattened_data()).rstrip() for y in range(rows_n)]
open("card/ascii.txt", "w").write("\n".join(rows) + "\n")
print("\n".join(rows))
