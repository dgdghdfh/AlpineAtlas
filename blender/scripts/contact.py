"""contact.py - compose a contact sheet from rendered PNGs using Pillow."""
import os
import sys
import glob
from PIL import Image

def main():
    args = sys.argv[1:]
    src_dir = args[0]
    out = args[1]
    cols = int(args[2]) if len(args) > 2 else 4
    tile_w = int(args[3]) if len(args) > 3 else 640
    files = sorted(glob.glob(os.path.join(src_dir, "*.png")))
    files = [f for f in files if os.path.basename(f)[:2].isdigit()]
    if not files:
        print("no images in", src_dir)
        return
    imgs = [Image.open(f).convert("RGB") for f in files]
    w, h = imgs[0].size
    tile_h = int(round(tile_w * h / w))
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), (30, 34, 38))
    for i, im in enumerate(imgs):
        im = im.resize((tile_w, tile_h), Image.LANCZOS)
        r, c = divmod(i, cols)
        sheet.paste(im, (c * tile_w, r * tile_h))
    sheet.save(out, optimize=True)
    print("saved", out, sheet.size, "from", len(imgs), "images")

if __name__ == "__main__":
    main()
