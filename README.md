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




## Person tracking: moving camera

A robot's camera moves, so the same tracker was run on two videos filmed by someone
walking through a mall.

| What works | What still fails |
|---|---|
| ![Three people keep their IDs while the camera moves](docs/tracking_moving_camera.gif) | ![A man gets a new ID after being hidden](docs/tracking_moving_camera_hidden.gif) |

- **Left:** the three people in the middle keep 24, 25 and 26 while the camera walks
  towards them. Just after the GIF ends, a man walks in front of the camera and takes 24.
- **Right:** the man in the white shirt is 5, gets hidden by someone walking past, and
  comes back as 29. The man in the red shirt keeps 8 through the whole GIF, and for about
  25 seconds of the full video.

Click a GIF to see it larger.

These videos were checked by eye, not scored.


## Credits

All pictures and GIFs in this README are made from the MOT17-09, MOT17-11 and MOT17-12
videos by [MOTChallenge](https://motchallenge.net), licensed under
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
Except for the original frame under "Image pipeline", they are modified: edge
detection, person boxes or IDs were added, and the GIFs were shortened and resized.
They are shared under the same licence, not the project's AGPL-3.0 licence.

<br>
<br>




## Credits

All pictures and GIFs in this README are made from the MOT17-09 video by
[MOTChallenge](https://motchallenge.net), licensed under
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
Except for the original frame under "Image pipeline", they are modified: edge
detection, person boxes or IDs were added, and the GIF were shortened and resized.
They are shared under the same licence, not the project's AGPL-3.0 licence.