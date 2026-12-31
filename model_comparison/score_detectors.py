"""Score each detector against the MOT17-09 ground truth."""
import os
import cv2
import numpy as np

from detectors import MODELS


VIDEO = os.path.expanduser('~/test_videos/mot17-09.mp4')
GT_FILE = 'mot17-09-gt.txt'
LOW_CONF = 0.01       # keep weak detections too, AP needs them
REPORT_CONF = 0.25    # same setting as compare_detectors.py
IOU_MATCH = 0.5       # a box is correct if it overlaps the true box this much
MIN_VISIBLE = 0.25    # don't punish models for people who are mostly hidden
IGNORE = {2, 7, 8, 12}  # on vehicle, static person, distractor, reflection


def load_gt(path, width, height):
    """Return {frame: (people to find, boxes to ignore)}."""
    rows = np.loadtxt(path, delimiter=',', ndmin=2)
    gt = {}
    for f in np.unique(rows[:, 0]).astype(int):
        r = rows[rows[:, 0] == f]
        boxes = r[:, 2:6].copy()
        boxes[:, 2:] += boxes[:, :2]                 # width/height -> x2/y2
        boxes[:, [0, 2]] = boxes[:, [0, 2]].clip(0, width)
        boxes[:, [1, 3]] = boxes[:, [1, 3]].clip(0, height)
        person = (r[:, 7] == 1) & (r[:, 6] == 1)
        visible = r[:, 8] >= MIN_VISIBLE
        ignore = np.isin(r[:, 7], list(IGNORE)) | (person & ~visible)
        gt[f] = boxes[person & visible], boxes[ignore]
    return gt


def iou(box, boxes):
    if len(boxes) == 0:
        return np.zeros(0)
    w = np.minimum(box[2], boxes[:, 2]) - np.maximum(box[0], boxes[:, 0])
    h = np.minimum(box[3], boxes[:, 3]) - np.maximum(box[1], boxes[:, 1])
    inter = w.clip(0) * h.clip(0)
    area = (box[2] - box[0]) * (box[3] - box[1])
    areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    return inter / (area + areas - inter + 1e-9)


def match(boxes, scores, people, ignored):
    """Return [(score, correct?)] for one frame, best scores first."""
    found = np.zeros(len(people), bool)
    out = []
    for i in np.argsort(-scores):
        overlap = iou(boxes[i], people)
        overlap[found] = 0                           # each person counts once
        if len(overlap) and overlap.max() >= IOU_MATCH:
            found[overlap.argmax()] = True
            out.append((scores[i], True))
        elif (iou(boxes[i], ignored) >= IOU_MATCH).any():
            continue
        else:
            out.append((scores[i], False))
    return out


def summarise(matches, total):
    m = np.array(sorted(matches, key=lambda x: -x[0]), float).reshape(-1, 2)
    if len(m) == 0:
        return dict(ap50=0, precision=0, recall=0, best_f1=0, best_conf=0)
    tp = np.cumsum(m[:, 1])
    precision = tp / np.arange(1, len(m) + 1)
    recall = tp / total
    smooth = np.maximum.accumulate(precision[::-1])[::-1]
    ap = np.sum(np.diff(np.r_[0, recall]) * smooth)
    f1 = 2 * precision * recall / (precision + recall + 1e-9)
    n = int((m[:, 0] >= REPORT_CONF).sum())
    return dict(ap50=ap,
                precision=precision[n - 1] if n else 0,
                recall=recall[n - 1] if n else 0,
                best_f1=f1.max(), best_conf=m[f1.argmax(), 0])


def evaluate(load):
    detect = load(LOW_CONF)
    cap = cv2.VideoCapture(VIDEO)
    if not cap.isOpened():
        raise SystemExit(f'Could not open {VIDEO}')
    gt = load_gt(GT_FILE, cap.get(cv2.CAP_PROP_FRAME_WIDTH),
                 cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    none = np.zeros((0, 4))
    matches, total, frame_no = [], 0, 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_no += 1                                # MOT17 counts from 1
        people, ignored = gt.get(frame_no, (none, none))
        total += len(people)
        matches += match(*detect(frame), people, ignored)
    cap.release()
    print(f'  {frame_no} frames, {total} people to find')
    return summarise(matches, total)


if __name__ == '__main__':
    rows = []
    for name, load in MODELS.items():
        print(f'Scoring {name}...')
        rows.append((name, evaluate(load)))

    print('\n=== SCORES ===')
    print(f'{"model":14} {"AP50":>6} {"prec":>6} {"recall":>6} '
          f'{"bestF1":>7} {"at conf":>8}')
    for name, r in rows:
        print(f'{name:14} {r["ap50"]:6.3f} {r["precision"]:6.3f} '
              f'{r["recall"]:6.3f} {r["best_f1"]:7.3f} {r["best_conf"]:8.2f}')