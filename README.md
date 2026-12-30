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
