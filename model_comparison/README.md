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

## Tracker accuracy

`python compare_trackers.py`

| Tracker | IDF1 | ID switches | IDs used | Time per frame |
|---|---|---|---|---|
| **TrackTrack** | **0.788** | **19** | 39 | 26.7 ms |
| ByteTrack | 0.742 | 24 | **38** | 14.6 ms |
| BoT-SORT | 0.728 | 27 | 41 | 22.8 ms |
| Simple tracker, memory 30 | 0.726 | 31 | 41 | 13.7 ms |
| Simple tracker | 0.721 | 32 | 52 | 14.1 ms |
| BoT-SORT + ReID | 0.719 | 32 | 44 | 23.5 ms |

IDF1 measures how consistently each person keeps the right ID. There are 26 people
in the clip, so 26 IDs would be ideal. Times include detection with yolo11l. They
come from a different run than the detector table, so small differences between the
two don't mean anything.

"Simple tracker" is the overlap-only tracker written for this project, from
`tracker_node.py`. It remembers a hidden person for 10 frames. "Memory 30" is the same
tracker, but it remembers them for 30.

**Choice: TrackTrack.** It has the best IDF1 and 41% fewer ID switches than the
simple tracker (19 instead of 32). It is also the slowest, but fits the 100 ms available at 10 Hz.

**Limits:** one clip, default settings, and all 30 frames per second. A robot running
at 10 Hz sees more movement between frames, which is harder to track.


## TrackTrack settings

`python tune_tracktrack.py`

| Setting | IDF1 | ID switches | IDs used |
|---|---|---|---|
| **Default** | **0.788** | **19** | 39 |
| Short memory (15 frames) | 0.780 | 20 | 41 |
| ReID | 0.772 | 21 | **35** |
| ReID + short memory | 0.769 | 21 | 39 |

ReID also compares how people look. Short memory forgets a hidden person after 15
frames instead of 30.

**Choice: the default settings.** Nothing scored better. The differences are small and
come from one clip, so more tuning would risk fitting this video only.

<br>


## Data

The scripts use MOT17-09 from the [MOT17 dataset](https://motchallenge.net/data/MOT17/),
which is not included here. After downloading it, run this from the `MOT17-09-SDP` folder:

```bash
mkdir -p ~/test_videos
ffmpeg -framerate 30 -i img1/%06d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p ~/test_videos/mot17-09.mp4
cp gt/gt.txt <path to this folder>/mot17-09-gt.txt
```
