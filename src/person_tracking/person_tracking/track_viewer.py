"""Draw track IDs on the camera images and save them as a video."""

import os

import cv2
import rclpy
from cv_bridge import CvBridge
from message_filters import Subscriber, TimeSynchronizer
from rclpy.node import Node
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray


class TrackViewer(Node):
    def __init__(self):
        super().__init__('track_viewer')
        self.declare_parameter('output', '~/test_videos/tracks.mp4')
        self.declare_parameter('fps', 10.0)
        self.output = os.path.abspath(
            os.path.expanduser(self.get_parameter('output').value))
        os.makedirs(os.path.dirname(self.output), exist_ok=True)
        self.fps = self.get_parameter('fps').value
        self.video = None
        self.saved = 0

        self.bridge = CvBridge()
        self.pub = self.create_publisher(Image, 'camera/image_tracks', 10)
        self.subs = [Subscriber(self, Image, 'camera/image_raw'),
                     Subscriber(self, Detection2DArray, 'tracks')]
        self.sync = TimeSynchronizer(self.subs, 10)
        self.sync.registerCallback(self.on_pair)
        self.get_logger().info(f'Viewer ready, saving to {self.output}')

    def on_pair(self, image, tracks):
        frame = self.bridge.imgmsg_to_cv2(image, desired_encoding='bgr8').copy()
        for det in tracks.detections:
            c = det.bbox.center.position
            w, h = det.bbox.size_x, det.bbox.size_y
            x1, y1 = int(c.x - w / 2), int(c.y - h / 2)
            x2, y2 = int(c.x + w / 2), int(c.y + h / 2)
            n = int(det.id)
            colour = (n * 67 % 206 + 50, n * 131 % 206 + 50, n * 29 % 206 + 50)
            cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 3)
            cv2.putText(frame, det.id, (x1, max(y1 - 8, 25)),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, colour, 3)

        if self.video is None:                  # first frame: now we know the size
            height, width = frame.shape[:2]
            self.video = cv2.VideoWriter(
                self.output, cv2.VideoWriter_fourcc(*'mp4v'),
                self.fps, (width, height))
            if not self.video.isOpened():
                raise RuntimeError(f'Cannot write video to {self.output}')
        self.video.write(frame)
        self.saved += 1
        if self.saved % 50 == 0:
            self.get_logger().info(f'Saved {self.saved} frames')

        out = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        out.header = image.header
        self.pub.publish(out)

    def close_video(self):
        if self.video is None:
            print('No frames received, so no video was saved')
        else:
            self.video.release()
            print(f'Saved {self.saved} frames to {self.output}')


def main(args=None):
    rclpy.init(args=args)
    node = TrackViewer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.close_video()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
