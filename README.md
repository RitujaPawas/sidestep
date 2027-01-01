# Sidestep

Human-aware robot navigation in ROS 2.

The goal is a robot that notices people and moves around them, instead of treating them
like any other obstacle. So far it can detect people and follow each one with an ID.
Moving around them comes next.

**Status:** in progress. Part 1, detecting and tracking people, is nearly finished.

## Image pipeline

`image_pub` publishes video frames and `image_proc` finds the edges in them.

| Input | Edges |
|---|---|
| ![Original video frame](docs/raw.png) | ![Edges found by image_proc](docs/edges.png) |

## Person detection

`detector` runs YOLO11l on each frame and publishes the boxes on `/detections`.
It takes about 47 ms per frame on an RTX 4060 Laptop GPU, fast enough for 10 frames
per second.

| | |
|---|---|
| ![People detected by YOLO11l, first example](docs/detection_yoloL1.png) | ![People detected by YOLO11l, second example](docs/detection_yoloL2.png) |

## Person tracking: first version

`tracker` gives each person an ID by matching boxes that overlap from one frame to
the next. `viewer` draws the IDs and saves the result as a video.

![People tracked with IDs by the simple tracker](docs/tracking_iou.gif)

This version used about 45 IDs for the 26 people in the clip. It only compares box
positions, so it fails in two ways, both shown in the GIF:

- **New ID:** the woman with the patterned bag is 47, walks behind someone, and comes
  out as 52.
- **Wrong person:** the woman with ID 42 leaves on the left, and a man arriving there
  gets her ID.

## Person tracking: TrackTrack

`yolo_tracker` finds people with YOLO11l and gives them IDs with TrackTrack, in one
node. It replaces `detector` and `tracker`. TrackTrack also predicts where people are
moving, so it can often find them again after they have been hidden.

![The same moment tracked with TrackTrack](docs/tracking_tracktrack.gif)

This is the same moment as above. The woman with the patterned bag now keeps 35 after
walking behind someone, and the man arriving on the left gets his own ID, 44.

I picked TrackTrack because it had the fewest ID switches of the six setups I tested on
this video: 19, against 32 for the first version. See the [model comparison](model_comparison/README.md#tracker-accuracy).

It still makes mistakes, mostly when people cross in a crowd.

## Person tracking: moving camera

A robot's camera moves with it, so TrackTrack was also tested on two videos filmed by
someone walking through a mall. The results were checked by eye, not scored.

| What works | What still fails |
|---|---|
| ![Three people keep their IDs while the camera moves](docs/tracking_moving_camera.gif) | ![A man gets a new ID after being hidden](docs/tracking_moving_camera_hidden.gif) |

- **Left:** the three people in the middle keep 24, 25 and 26 while the camera moves
  towards them. Just after the GIF ends, a man walks in front of the camera and takes 24.
- **Right:** the man in the white shirt starts as 5, gets hidden by someone walking past,
  and comes back as 29. The man in the red shirt keeps 8 through the whole GIF, and for about
  25 seconds of the full video.

Click a GIF to see it larger.

<br>
<br>

## Credits

All pictures and GIFs in this README are made from the MOT17-09, MOT17-11 and MOT17-12
videos by [MOTChallenge](https://motchallenge.net), licensed under
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
Except for the original frame under "Image pipeline", they are modified: edge
detection, person boxes or IDs were added, and the GIFs were shortened and resized.
They are shared under the same licence, not the project's AGPL-3.0 licence.
