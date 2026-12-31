"""Try a few TrackTrack settings to stop IDs moving to another person.

Needs compare_trackers.py, score_detectors.py and mot17-09-gt.txt in the same folder.
"""
import numpy as np
import yaml

from compare_trackers import WEIGHTS, evaluate

REID = dict(with_reid=True, model='auto')       # also compare appearance
SETTINGS = {
    'default': {},
    'reid': REID,
    'short memory': dict(track_buffer=15),
    'reid + short': dict(REID, track_buffer=15),
}


def load(name, changes):
    from ultralytics import YOLO
    from ultralytics.utils import ROOT
    config = yaml.safe_load((ROOT / 'cfg/trackers/tracktrack.yaml').read_text())
    if name == 'default':
        print('  settings:', config)
    unknown = [k for k in changes if k not in config]
    if unknown:
        raise KeyError(f'this version has no setting called {unknown}')
    config.update(changes)
    path = f'tt_{name.replace(" ", "_").replace("+", "and")}.yaml'
    with open(path, 'w') as f:
        yaml.safe_dump(config, f)
    model = YOLO(WEIGHTS)

    def step(frame):
        b = model.track(frame, device=0, conf=0.1, classes=[0], persist=True,
                        tracker=path, verbose=False)[0].boxes
        if b.id is None:
            return np.zeros((0, 4)), []
        return b.xyxy.cpu().numpy(), b.id.int().tolist()
    return step


if __name__ == '__main__':
    rows = []
    for name, changes in SETTINGS.items():
        print(f'Running {name}...')
        try:
            rows.append((name, evaluate(lambda: load(name, changes))))
        except Exception as e:
            print(f'  skipped: {type(e).__name__}: {e}')
    print('\n=== TRACKTRACK SETTINGS ===')
    print(f'{"setting":18} {"IDF1":>6} {"switches":>9} {"IDs used":>9} {"ms":>6}')
    for name, r in rows:
        print(f'{name:18} {r["idf1"]:6.3f} {r["switches"]:9d} {r["ids"]:9d} '
              f'{r["ms"]:6.1f}')