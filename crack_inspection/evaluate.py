import argparse
import glob
import os
import statistics as st
import time

import cv2
import numpy as np

try:
    from crack_inspection.yolo_onnx import YoloOnnx
except ImportError:
    from yolo_onnx import YoloOnnx

KINDS = ['clean', 'dark', 'bright', 'blur']


def degrade(img, kind):
    if kind == 'dark':
        return np.clip(img.astype(np.float32) * 0.35, 0, 255).astype(np.uint8)
    if kind == 'bright':
        return np.clip(img.astype(np.float32) * 1.8 + 30, 0, 255).astype(np.uint8)
    if kind == 'blur':
        return cv2.GaussianBlur(img, (0, 0), 3)
    return img


def quality(img, blur_thr, bmin, bmax):
    gray = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (256, 256))
    blur = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    br = float(gray.mean())
    flagged = blur < blur_thr or br < bmin or br > bmax
    return flagged, blur, br

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--images', required=True)
    ap.add_argument('--conf', type=float, default=0.25)
    ap.add_argument('--blur', type=float, default=100.0)
    ap.add_argument('--bmin', type=float, default=40.0)
    ap.add_argument('--bmax', type=float, default=220.0)
    ap.add_argument('--export', default='')
    args = ap.parse_args()

    det = YoloOnnx(args.model, conf=args.conf)
    files = sorted(glob.glob(os.path.join(args.images, '*.*')))
    if args.export:
        os.makedirs(args.export, exist_ok=True)

    print('condition   N  flagged%  det%(all)  det%(unflagged)  '
          'mean_ms  med_blur  med_bright')
    for kind in KINDS:
        rows = []
        for f in files:
            img = cv2.imread(f)
            if img is None:
                continue
            img = degrade(img, kind)
            if args.export and kind != 'clean':
                name = f'{kind}_{os.path.basename(f)}'
                cv2.imwrite(os.path.join(args.export, name), img)
            flagged, blur, br = quality(img, args.blur, args.bmin, args.bmax)
            t0 = time.perf_counter()
            n = len(det.detect(img))
            ms = (time.perf_counter() - t0) * 1000.0
            rows.append((flagged, n > 0, ms, blur, br))
        if not rows:
            continue
        N = len(rows)
        flagged_pct = 100.0 * sum(r[0] for r in rows) / N
        det_all = 100.0 * sum(r[1] for r in rows) / N
        ok = [r for r in rows if not r[0]]
        det_ok = (100.0 * sum(r[1] for r in ok) / len(ok)) if ok else float('nan')
        print(f'{kind:9s} {N:3d}  {flagged_pct:7.1f}  {det_all:9.1f}  {det_ok:14.1f}  '
              f'{st.mean(r[2] for r in rows):7.0f}  {st.median(r[3] for r in rows):8.1f}  '
              f'{st.median(r[4] for r in rows):9.1f}')


if __name__ == '__main__':
    main()
