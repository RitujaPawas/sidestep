# Sidestep

Human-aware robot navigation in ROS 2.

**Status:** in progress. Building Part 1, detecting and tracking people.

## Image pipeline

`image_pub` publishes video frames and `image_proc` finds the edges in them.

| Input | Edges |
|---|---|
| ![Original video frame](docs/raw.png) | ![Edges found by image_proc](docs/edges.png) |




## Person detection

`detector` runs YOLO11l on each frame and publishes the boxes on `/detections`.
It keeps up with 10 Hz at about 47 ms per frame on an RTX 4060 Laptop GPU.

| | |
|---|---|
| ![People detected by YOLO11l, first example](docs/detection_yoloL1.png) | ![People detected by YOLO11l, second example](docs/detection_yoloL2.png) |



## Person tracking: first version

`tracker` gives each person an ID by matching boxes that overlap from one frame to
the next. `viewer` draws the IDs and saves the result as a video.

![People tracked with IDs by the simple tracker](docs/tracking_iou.gif)

This baseline gave out about 45 IDs for the 26 people in the clip. The GIF shows
both ways it fails, because it only compares box positions:

- **New ID:** the woman with the patterned bag is 47, walks behind someone, and comes
  out as 52.
- **Wrong person:** 42 leaves on the left, and a man arriving there gets her ID.


<!-- Main README.md: add this below "Person tracking: first version", above Credits -->

## Person tracking: TrackTrack

`yolo_tracker` finds people with YOLO11l and gives them IDs with TrackTrack, in one
node. It replaces `detector` and `tracker`. TrackTrack also predicts where people are
moving, so it can find them again after they were hidden.

![The same moment tracked with TrackTrack](docs/tracking_tracktrack.gif)

This is the same moment as above. The woman with the patterned bag now keeps 35 after
walking behind someone, and the man arriving on the left gets his own ID, 44.

Scored on all 30 frames per second, TrackTrack made 41% fewer ID switches than the first
version (19 instead of 32). See the [model comparison](model_comparison/README.md#tracker-accuracy).

It still makes mistakes, mostly when people cross in a crowd.


<br>
<br>




## Credits

All pictures and GIFs in this README are made from the MOT17-09 video by
[MOTChallenge](https://motchallenge.net), licensed under
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
Except for the original frame under "Image pipeline", they are modified: edge
detection, person boxes or IDs were added, and the GIF were shortened and resized.
They are shared under the same licence, not the project's AGPL-3.0 licence.