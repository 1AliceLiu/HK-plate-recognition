#!/usr/bin/env python3
"""Stratified visual sampling of a YOLO dataset (bbox/polygon/empty labels)."""
import argparse, glob, os, random
from PIL import Image, ImageDraw

COLORS = ["red", "lime", "cyan", "yellow", "magenta", "orange"]

def label_kind(lines):
    if not lines:
        return "empty"
    n = len(lines[0])
    if n == 5:
        return "bbox"
    k = f"poly{(n-1)//2}pt"
    return k if k == "poly4pt" else "poly5pt+"

def draw_labels(im, lines):
    im = im.copy()
    d = ImageDraw.Draw(im)
    W, H = im.size
    for p in lines:
        c = int(float(p[0]))
        v = [float(x) * (W if j % 2 == 0 else H) for j, x in enumerate(p[1:])]
        color = COLORS[c % len(COLORS)]
        if len(p) == 5:
            cx, cy, w, h = v
            box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
            d.rectangle(box, outline=color, width=3)
            d.text((box[0], max(0, box[1] - 12)), str(c), fill=color)
        else:
            pts = list(zip(v[0::2], v[1::2]))
            d.line(pts + [pts[0]], fill=color, width=3)
    return im

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("out", help="output prefix")
    ap.add_argument("--n", type=int, default=4, help="images per bucket")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--split", default=None, help="only sample this split")
    ap.add_argument("--by-class", action="store_true", help="bucket by contained class id")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    pattern = f"{args.root}/{args.split}/labels/*.txt" if args.split else f"{args.root}/*/labels/*.txt"
    entries = []
    for lf in sorted(glob.glob(pattern)):
        lines = [l.split() for l in open(lf) if l.strip()]
        entries.append((lf, lines))
    buckets = {}
    for lf, lines in entries:
        if args.by_class:
            if not lines:
                buckets.setdefault("empty", []).append((lf, lines))
            else:
                for c in sorted({line[0] for line in lines}):
                    buckets.setdefault(f"cls{c}", []).append((lf, lines))
        else:
            buckets.setdefault(label_kind(lines), []).append((lf, lines))
    picks, seen = [], set()
    for kind in sorted(buckets):
        pool = buckets[kind]
        rng.shuffle(pool)
        for lf, lines in pool:
            if lf not in seen and sum(1 for p in picks if p[0] == kind) < args.n:
                seen.add(lf)
                picks.append((kind, lf, lines))
    tile_w, tile_h, cols = 600, 390, 4
    rows = (len(picks) + cols - 1) // cols
    for mode in ("raw", "annotated"):
        sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), "white")
        d = ImageDraw.Draw(sheet)
        for i, (kind, lf, lines) in enumerate(picks):
            img_rel = lf.replace("/labels/", "/images/")
            img_path = next(p for p in [img_rel.rsplit(".txt", 1)[0] + ext for ext in (".jpg", ".png", ".jpeg")] if os.path.exists(p))
            im = Image.open(img_path).convert("RGB")
            if mode == "annotated":
                im = draw_labels(im, lines)
            im.thumbnail((tile_w, tile_h - 26))
            x, y = (i % cols) * tile_w, (i // cols) * tile_h + 26
            sheet.paste(im, (x, y))
            d.text((x + 4, y - 20), f"{kind} | {lf.split('/')[-3]} | {os.path.basename(img_path)[:42]}", fill="black")
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        out = f"{args.out}-{mode}-001.jpg"
        sheet.save(out, quality=88)
        print("saved", out, "tiles", len(picks))
    for kind, lf, lines in picks:
        print(kind, lf.split("/")[-3], os.path.basename(lf).split(".rf.")[0][:70], len(lines))

if __name__ == "__main__":
    main()
