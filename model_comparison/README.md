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