"""Get a photo ready for ASCII conversion. Run once per photo.

  python scripts/prep_photo.py my-photo.jpg

1. rembg cuts out the background so only I am left
2. CLAHE adds local contrast so a flat face gets real highlights and shadows
3. everything goes onto pure white, which becomes blank space in the ASCII
Writes source-prepped.png (grayscale).
"""

import sys

import cv2
import numpy as np
from PIL import Image
from rembg import remove


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python scripts/prep_photo.py <photo>")
    img = Image.open(sys.argv[1]).convert("RGB")
    cut = remove(img)  # RGBA, transparent background

    rgba = np.array(cut)
    alpha = rgba[:, :, 3:4] / 255.0
    gray = cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    gray = clahe.apply(gray)[:, :, None]

    out = (gray * alpha + 255 * (1 - alpha)).astype(np.uint8)[:, :, 0]

    # crop to the subject with a little breathing room
    ys, xs = np.where(alpha[:, :, 0] > 0.1)
    if len(xs):
        pad = 20
        out = out[max(ys.min() - pad, 0):ys.max() + pad, max(xs.min() - pad, 0):xs.max() + pad]

    Image.fromarray(out).save("source-prepped.png")
    print("wrote source-prepped.png")


if __name__ == "__main__":
    main()
