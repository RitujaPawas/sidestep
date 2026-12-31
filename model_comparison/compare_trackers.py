"""Compare trackers on MOT17-09 using the same yolo11l detections.

Needs score_detectors.py and mot17-09-gt.txt in the same folder.
"""
import time

import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment

from score_detectors import GT_FILE, IOU_MATCH, MIN_VISIBLE, VIDEO, iou, load_gt

WEIGHTS = 'yolo11l.pt'


class SimpleTracker:
    """The overlap-only tracker from tracker_node.py."""

    def __init__(self, memory):
        self.memory, self.tracks, self.next_id = memory, {}, 1

    def update(self, boxes):
        pairs = sorted(((float(o), tid, i)
                        for tid, t in self.tracks.items()
                        for i, o in enumerate(iou(t['box'], boxes))),
                       reverse=True)
        matched, used = {}, set()
        for overlap, tid, i in pairs:
            if overlap < 0.3:
                break
            if tid not in used and i not in matched:
                matched[i] = tid
                used.add(tid)
        for tid in list(self.tracks):
            if tid not in used:
                self.tracks[tid]['missed'] += 1
                if self.tracks[tid]['missed'] > self.memory:
                    del self.tracks[tid]
        keep, ids = [], []
        for i, box in enumerate(boxes):
            if i not in matched:
                matched[i] = self.next_id
                self.tracks[self.next_id] = {'hits': 0}
                self.next_id += 1
            t = self.tracks[matched[i]]
            t.update(box=box, hits=t['hits'] + 1, missed=0)
            if t['hits'] >= 3:
                keep.append(i)
                ids.append(matched[i])
        return boxes[keep], ids


def load_simple(memory):
    from ultralytics import YOLO
    model, tracker = YOLO(WEIGHTS), SimpleTracker(memory)

    def step(frame):
        b = model(frame, device=0, conf=0.4, classes=[0], verbose=False)[0].boxes
        return tracker.update(b.xyxy.cpu().numpy())
    return step


def load_builtin(name, reid=False):
    import yaml
    from ultralytics import YOLO
    from ultralytics.utils import ROOT
    model = YOLO(WEIGHTS)
    config = yaml.safe_load((ROOT / 'cfg/trackers' / f'{name}.yaml').read_text())
    if reid:
        config.update(with_reid=True, model='auto')    # also compare appearance
    path = f'my_{name}{"_reid" if reid else ""}.yaml'
    with open(path, 'w') as f:
        yaml.safe_dump(config, f)

    def step(frame):
        # conf is low because these trackers also use weak detections
        b = model.track(frame, device=0, conf=0.1, classes=[0], persist=True,
                        tracker=path, verbose=False)[0].boxes
        if b.id is None:
            return np.zeros((0, 4)), []
        return b.xyxy.cpu().numpy(), b.id.int().tolist()
    return step


TRACKERS = {
    'simple': lambda: load_simple(10),
    'simple, memory 30': lambda: load_simple(30),
    'bytetrack': lambda: load_builtin('bytetrack'),
    'botsort': lambda: load_builtin('botsort'),
    'botsort + reid': lambda: load_builtin('botsort', reid=True),
    'tracktrack': lambda: load_builtin('tracktrack'),
}


def load_people(width, height):
    """Per frame: visible people, their true IDs, and boxes to ignore."""
    rows = np.loadtxt(GT_FILE, delimiter=',', ndmin=2)
    boxes = load_gt(GT_FILE, width, height)
    out = {}
    for f, (people, ignored) in boxes.items():
        r = rows[rows[:, 0] == f]
        ok = (r[:, 7] == 1) & (r[:, 6] == 1) & (r[:, 8] >= MIN_VISIBLE)
        out[f] = people, r[ok, 1].astype(int).tolist(), ignored
    return out


class Scorer:
    def __init__(self):
        self.last, self.together = {}, {}
        self.switches = self.n_true = self.n_pred = 0
        self.true_ids, self.used_ids = set(), set()

    def add(self, boxes, ids, people, true_ids, ignored):
        table = np.array([iou(p, boxes) for p in people]).reshape(
            len(people), len(boxes))
        pairs, rows, cols = [], set(), set()
        for r, t in enumerate(true_ids):               # keep last frame's ID
            if self.last.get(t) in ids:
                c = ids.index(self.last[t])
                if table[r, c] >= IOU_MATCH and c not in cols:
                    pairs.append((r, c))
                    rows.add(r)
                    cols.add(c)
        cost = np.where(table >= IOU_MATCH, table, 0)
        cost[list(rows), :] = 0
        cost[:, list(cols)] = 0
        for r, c in zip(*linear_sum_assignment(-cost)):
            if cost[r, c] > 0:
                pairs.append((r, c))
                cols.add(c)
        for r, c in pairs:
            t, i = true_ids[r], ids[c]
            if t in self.last and self.last[t] != i:
                self.switches += 1
            self.last[t] = i
            self.used_ids.add(i)
        for r, t in enumerate(true_ids):
            for c in np.flatnonzero(table[r] >= IOU_MATCH):
                key = t, ids[c]
                self.together[key] = self.together.get(key, 0) + 1
        self.true_ids.update(true_ids)
        self.n_true += len(true_ids)
        self.n_pred += sum(c in cols or not (iou(b, ignored) >= IOU_MATCH).any()
                           for c, b in enumerate(boxes))

    def result(self):
        ts = sorted({t for t, _ in self.together})
        ps = sorted({p for _, p in self.together})
        m = np.zeros((len(ts), len(ps)))
        for (t, p), n in self.together.items():
            m[ts.index(t), ps.index(p)] = n
        right = m[linear_sum_assignment(-m)].sum() if m.size else 0
        return dict(idf1=2 * right / max(self.n_true + self.n_pred, 1),
                    switches=self.switches, ids=len(self.used_ids),
                    people=len(self.true_ids))


def evaluate(load):
    step = load()
    cap = cv2.VideoCapture(VIDEO)
    if not cap.isOpened():
        raise SystemExit(f'Could not open {VIDEO}')
    truth = load_people(cap.get(cv2.CAP_PROP_FRAME_WIDTH),
                        cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    nothing = np.zeros((0, 4)), [], np.zeros((0, 4))
    scorer, times, n = Scorer(), [], 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        n += 1
        start = time.perf_counter()
        boxes, ids = step(frame)
        times.append((time.perf_counter() - start) * 1000)
        scorer.add(boxes, ids, *truth.get(n, nothing))
    cap.release()
    return dict(scorer.result(), ms=np.mean(times[10:] or times))


if __name__ == '__main__':
    rows = []
    for name, load in TRACKERS.items():
        print(f'Running {name}...')
        try:
            rows.append((name, evaluate(load)))
        except Exception as e:                # one failure shouldn't stop the rest
            print(f'  skipped: {type(e).__name__}: {e}')

    print('\n=== TRACKERS ===')
    print(f'{"tracker":18} {"IDF1":>6} {"switches":>9} {"IDs used":>9} '
          f'{"people":>7} {"ms":>6}')
    for name, r in rows:
        print(f'{name:18} {r["idf1"]:6.3f} {r["switches"]:9d} {r["ids"]:9d} '
              f'{r["people"]:7d} {r["ms"]:6.1f}')