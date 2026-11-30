import argparse
import glob
import os
import time

import cv2
import numpy as np
import onnxruntime as ort


def letterbox(img, size=640, color=114):
    h, w = img.shape[:2]
    r = min(size / h, size / w)
    nh, nw = int(round(h * r)), int(round(w * r))
    resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    top = (size - nh) // 2
    left = (size - nw) // 2
    out = np.full((size, size, 3), color, dtype=np.uint8)
    out[top:top + nh, left:left + nw] = resized
    return out, r, left, top


class YoloOnnx:
    def __init__(self, model_path, conf=0.25, iou=0.45, size=640):
        self.session = ort.InferenceSession(
            model_path, providers=['CPUExecutionProvider'])
        inp = self.session.get_inputs()[0]
        self.input_name = inp.name
        self.input_type = inp.type
        self.input_shape = inp.shape
        if isinstance(inp.shape[2], int) and isinstance(inp.shape[3], int):
            self.size = int(inp.shape[2])
        else:
            self.size = size
        self.conf = conf
        self.iou = iou

    def detect(self, bgr):
        h0, w0 = bgr.shape[:2]
        img, r, left, top = letterbox(bgr, self.size)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        x = rgb.astype(np.float32) / 255.0
        x = np.transpose(x, (2, 0, 1))[None]
        if 'float16' in self.input_type:
            x = x.astype(np.float16)
        out = self.session.run(None, {self.input_name: x})[0]
        preds = np.squeeze(out, 0).T.astype(np.float32)  # (8400, 4 + classes)
        scores = preds[:, 4:].max(axis=1)
        keep = scores >= self.conf
        preds, scores = preds[keep], scores[keep]
        if len(preds) == 0:
            return []
        cx, cy, bw, bh = preds[:, 0], preds[:, 1], preds[:, 2], preds[:, 3]
        x1 = np.clip((cx - bw / 2 - left) / r, 0, w0)
        y1 = np.clip((cy - bh / 2 - top) / r, 0, h0)
        x2 = np.clip((cx + bw / 2 - left) / r, 0, w0)
        y2 = np.clip((cy + bh / 2 - top) / r, 0, h0)
        boxes = [[float(a), float(b), float(c - a), float(d - b)]
                 for a, b, c, d in zip(x1, y1, x2, y2)]
        idx = cv2.dnn.NMSBoxes(boxes, scores.tolist(), self.conf, self.iou)
        results = []
        for i in np.array(idx).flatten():
            bx, by, bww, bhh = boxes[i]
            results.append((bx, by, bx + bww, by + bhh, float(scores[i])))
        return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--images', required=True)
    ap.add_argument('--conf', type=float, default=0.25)
    ap.add_argument('--save', default='')
    args = ap.parse_args()

    det = YoloOnnx(args.model, conf=args.conf)
    print('input :', det.input_name, det.input_shape, det.input_type)
    for o in det.session.get_outputs():
        print('output:', o.name, o.shape, o.type)
    if args.save:
        os.makedirs(args.save, exist_ok=True)

    files = sorted(glob.glob(os.path.join(args.images, '*.*')))
    for f in files:
        img = cv2.imread(f)
        if img is None:
            continue
        t0 = time.perf_counter()
        dets = det.detect(img)
        ms = (time.perf_counter() - t0) * 1000.0
        best = max((d[4] for d in dets), default=0.0)
        print(f'{os.path.basename(f)}: {len(dets)} detections, '
              f'best conf {best:.2f}, {ms:.0f} ms')
        if args.save:
            for (x1, y1, x2, y2, s) in dets:
                cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)),
                              (0, 255, 0), 2)
                cv2.putText(img, f'{s:.2f}', (int(x1), max(12, int(y1) - 4)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imwrite(os.path.join(args.save, os.path.basename(f)), img)


if __name__ == '__main__':
    main()
