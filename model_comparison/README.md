# Model comparison

Scripts used to choose the detector and tracker. They don't need ROS.

## Detector speed

`python compare_detectors.py`

| Model | Time per frame | People per frame |
|---|---|---|
| yolo11n | 10.5 ms | 8.92 |
| yolo11l | 15.1 ms | 9.44 |
| rfdetr-nano | 18.0 ms | 11.07 |
| rtdetr-l | 20.5 ms | 14.32 |
| rfdetr-medium | 22.7 ms | 12.63 |

MOT17-09, 525 frames at 1080p, confidence 0.25, RTX 4060 8GB Laptop GPU.
People per frame is a count, not an accuracy score.


## Detector accuracy

`python score_detectors.py`

| Model | AP50 | Precision | Recall | Best F1 | At confidence |
|---|---|---|---|---|---|
| **yolo11l** | **0.984** | 0.940 | 0.984 | 0.972 | 0.38 |
| rfdetr-medium | 0.982 | 0.735 | 0.981 | 0.968 | 0.50 |
| rtdetr-l | 0.975 | 0.632 | 0.979 | 0.952 | 0.60 |
| yolo11n | 0.957 | 0.891 | 0.938 | 0.925 | 0.40 |
| rfdetr-nano | 0.947 | 0.758 | 0.946 | 0.921 | 0.44 |

Precision and recall are at confidence 0.25. A box counts as correct if it
overlaps the true box by at least 0.5 IoU.

**Choice: yolo11l.** It has the best AP50 and is faster than rfdetr-medium, its
closest rival.

**Limits:** one 18-second clip, and people who are mostly hidden are not counted.

The script needs `mot17-09-gt.txt`, which is `gt/gt.txt` from MOT17-09 in the
[MOT17 dataset](https://motchallenge.net/data/MOT17/), renamed. The dataset is
not included here.