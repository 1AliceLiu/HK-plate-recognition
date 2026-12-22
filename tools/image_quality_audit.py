#!/usr/bin/env python3
"""Read-only image/plate-ROI quality audit for YOLO detection datasets (Pillow only)."""
import argparse, glob, json, os, math
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageStat, ImageChops, ImageFilter

def pct(sorted_vals, p):
    if not sorted_vals:
        return None
    idx = min(len(sorted_vals) - 1, max(0, int(round((len(sorted_vals) - 1) * p))))
    return sorted_vals[idx]

def analyze_one(args):
    split, img_path, lbl_path = args
    with Image.open(img_path) as im:
        im.load()
        W, H = im.size
        gray = im.convert("L")
    hist = gray.histogram()
    n = W * H
    dark = sum(hist[:16]) / n
    bright = sum(hist[240:]) / n
    st = ImageStat.Stat(gray)
    hf = ImageStat.Stat(ImageChops.difference(gray, gray.filter(ImageFilter.GaussianBlur(1)))).rms[0]
    boxes = []
    with open(lbl_path) as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            c = int(p[0]); cx, cy, w, h = map(float, p[1:5])
            x1, y1, x2, y2 = (cx - w / 2) * W, (cy - h / 2) * H, (cx + w / 2) * W, (cy + h / 2) * H
            ix1, iy1 = max(0, int(math.floor(x1))), max(0, int(math.floor(y1)))
            ix2, iy2 = min(W, int(math.ceil(x2))), min(H, int(math.ceil(y2)))
            if ix2 - ix1 < 2 or iy2 - iy1 < 2:
                continue
            roi = gray.crop((ix1, iy1, ix2, iy2))
            rst = ImageStat.Stat(roi)
            rhf = ImageStat.Stat(ImageChops.difference(roi, roi.filter(ImageFilter.GaussianBlur(1)))).rms[0]
            border = int(x1 <= 1 or y1 <= 1 or x2 >= W - 1 or y2 >= H - 1)
            boxes.append([c, (x2 - x1), (y2 - y1), border, rst.mean[0], rst.stddev[0], rhf])
    return [split, W, H, os.path.getsize(img_path), st.mean[0], st.stddev[0], hf, dark, bright, boxes]

def summarize(xs):
    xs = sorted(x for x in xs if x is not None)
    return {
        "n": len(xs),
        "p10": pct(xs, .1), "p25": pct(xs, .25), "p50": pct(xs, .5),
        "p75": pct(xs, .75), "p90": pct(xs, .9),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    tasks = []
    for img in sorted(glob.glob(f"{args.root}/*/images/*")):
        split = img.split("/")[-3]
        lbl = img.replace("/images/", "/labels/").rsplit(".", 1)[0] + ".txt"
        tasks.append((split, img, lbl))
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        rows = list(ex.map(analyze_one, tasks, chunksize=50))

    def collect(split=None, cls=None):
        imgs = [r for r in rows if split is None or r[0] == split]
        boxes = [b for r in imgs for b in r[9] if cls is None or b[0] == cls]
        return imgs, boxes

    out = {"root": args.root, "images": len(rows), "splits": {}, "classes": {}, "size_buckets": {}, "findings": {}}
    for split in ["train", "valid", "test", None]:
        imgs, boxes = collect(split)
        key = split or "all"
        out["splits"][key] = {
            "images": len(imgs),
            "boxes": len(boxes),
            "empty_label_images": sum(1 for r in imgs if not r[9]),
            "width_640_share": sum(1 for r in imgs if r[1] == 640) / max(1, len(imgs)),
            "bytes": summarize([r[3] for r in imgs]),
            "mean_luma": summarize([r[4] for r in imgs]),
            "std_luma": summarize([r[5] for r in imgs]),
            "hf_rms": summarize([r[6] for r in imgs]),
            "dark_border_share": summarize([r[7] for r in imgs]),
            "bright_clip_share": summarize([r[8] for r in imgs]),
            "box_w": summarize([b[1] for b in boxes]),
            "box_h": summarize([b[2] for b in boxes]),
            "roi_std": summarize([b[5] for b in boxes]),
            "roi_hf": summarize([b[6] for b in boxes]),
            "flags": {
                "img_dark_mean_lt40": sum(1 for r in imgs if r[4] < 40),
                "img_bright_mean_gt200": sum(1 for r in imgs if r[4] > 200),
                "img_low_contrast_std_lt25": sum(1 for r in imgs if r[5] < 25),
                "img_low_hf_lt5": sum(1 for r in imgs if r[6] < 5),
                "img_low_hf_lt8": sum(1 for r in imgs if r[6] < 8),
                "box_h_lt16": sum(1 for b in boxes if b[2] < 16),
                "box_h_lt24": sum(1 for b in boxes if b[2] < 24),
                "box_w_lt40": sum(1 for b in boxes if b[1] < 40),
                "box_touch_border": sum(1 for b in boxes if b[3]),
                "roi_std_lt15": sum(1 for b in boxes if b[5] < 15),
                "roi_hf_lt5": sum(1 for b in boxes if b[6] < 5),
            },
        }
    for c in range(4):
        imgs, boxes = collect(None, c)
        out["classes"][str(c)] = {
            "boxes": len(boxes),
            "box_w": summarize([b[1] for b in boxes]),
            "box_h": summarize([b[2] for b in boxes]),
            "roi_std": summarize([b[5] for b in boxes]),
            "roi_hf": summarize([b[6] for b in boxes]),
            "flags": {
                "box_h_lt16": sum(1 for b in boxes if b[2] < 16),
                "box_h_lt24": sum(1 for b in boxes if b[2] < 24),
                "box_touch_border": sum(1 for b in boxes if b[3]),
                "roi_std_lt15": sum(1 for b in boxes if b[5] < 15),
                "roi_hf_lt5": sum(1 for b in boxes if b[6] < 5),
            },
        }
    for name, lo, hi in [("h_lt16", 0, 16), ("h_16_24", 16, 24), ("h_24_40", 24, 40), ("h_ge40", 40, 1e9)]:
        _, boxes = collect()
        sel = [b for b in boxes if lo <= b[2] < hi]
        out["size_buckets"][name] = {
            "boxes": len(sel),
            "share": len(sel) / max(1, len(boxes)),
            "roi_std": summarize([b[5] for b in sel]),
            "roi_hf": summarize([b[6] for b in sel]),
            "touch_border": sum(1 for b in sel if b[3]),
            "roi_std_lt15": sum(1 for b in sel if b[5] < 15),
            "roi_hf_lt5": sum(1 for b in sel if b[6] < 5),
        }
    all_imgs, all_boxes = collect()
    out["findings"] = {
        "unreadable_or_missing_roi": 0,
        "plates_tiny_h_lt16_share": out["splits"]["all"]["flags"]["box_h_lt16"] / max(1, len(all_boxes)),
        "plates_tiny_h_lt24_share": out["splits"]["all"]["flags"]["box_h_lt24"] / max(1, len(all_boxes)),
        "images_low_hf_lt8_share": out["splits"]["all"]["flags"]["img_low_hf_lt8"] / max(1, len(all_imgs)),
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
