# Sidestep

Human-aware robot navigation in ROS 2.

**Status:** in progress. Building Part 1, detecting and tracking people.

## Image pipeline

`image_pub` publishes video frames and `image_proc` finds the edges in them.

| Input | Edges |
|---|---|
| ![Original video frame](docs/raw.png) | ![Edges found by image_proc](docs/edges.png) |

*Video: MOT17-09 from [MOTChallenge](https://motchallenge.net), licensed under
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
The first image is an unmodified frame; the second has edge detection applied.
Both are shared under the same licence.*


## Person detection

`detector` runs YOLO11l on each frame and publishes the boxes on `/detections`.
It keeps up with 10 Hz at about 47 ms per frame on an RTX 4060 Laptop GPU.

| | |
|---|---|
| ![People detected by YOLO11l, first example](docs/detection_yoloL1.png) | ![People detected by YOLO11l, second example](docs/detection_yoloL2.png) |

*Video: MOT17-09 from [MOTChallenge](https://motchallenge.net), licensed under
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
Modified: person detection boxes added. These images are shared under the same licence.*
