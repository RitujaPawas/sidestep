"""Compare detector speed on one video and save each result as an MP4."""

import os
import time
import cv2

from detectors import MODELS


VIDEO = os.path.expanduser('~/test_videos/mot17-09.mp4')
MAX_FRAMES = 525
WARMUP = 10          # first frames are slow, so leave them out of the average
CONF = 0.25


def run(name, load):
    detect = load(CONF)
    cap = cv2.VideoCapture(VIDEO)
    if not cap.isOpened():
        raise SystemExit(f'Could not open {VIDEO}')

    fps = cap.get(cv2.CAP_PROP_FPS)
    size = (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    out = cv2.VideoWriter(f'{name}.mp4',
                          cv2.VideoWriter_fourcc(*'mp4v'), fps, size)
    times, people = [], []

    while len(people) < MAX_FRAMES:
        ok, frame = cap.read()
        if not ok:
            break

        start = time.perf_counter()
        boxes, _ = detect(frame)
        times.append((time.perf_counter() - start) * 1000)
        people.append(len(boxes))

        for x1, y1, x2, y2 in boxes.astype(int).tolist():
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
        out.write(frame)

    cap.release()
    out.release()

    timed = times[WARMUP:]
    return (f'{name:14} {sum(timed) / len(timed):6.1f} ms   '
            f'{sum(people) / len(people):5.2f} people/frame   '
            f'{people.count(0)}/{len(people)} empty')


def main():
    results = []
    for name, load in MODELS.items():
        print(f'Running {name}...')
        results.append(run(name, load))

    print('\n=== RESULTS ===')
    print('\n'.join(results))


if __name__ == '__main__':
    main()