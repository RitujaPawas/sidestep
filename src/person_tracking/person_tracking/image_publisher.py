"""Publish frames from a video file or live camera as ROS images."""

import os
import threading
import time

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')
        self.declare_parameter('source', '~/test_videos/mot17-09.mp4')
        self.declare_parameter('rate', 10.0)
        self.declare_parameter('loop', False)
        self.source = os.path.expanduser(self.get_parameter('source').value)
        rate = self.get_parameter('rate').value
        self.loop = self.get_parameter('loop').value
        self.live = '://' in self.source       # a web address means live camera

        self.count = 0
        self.latest = None
        self.bridge = CvBridge()
        self.publisher_ = self.create_publisher(Image, 'camera/image_raw', 10)

        self.cap = cv2.VideoCapture(self.source)
        if not self.cap.isOpened():
            self.get_logger().error(f'Could not open {self.source}')
            return

        if self.live:
            # Keep reading in the background so we always have the newest frame
            threading.Thread(target=self.read_live, daemon=True).start()
            self.step = 1
        else:
            # Skip frames so a 30 fps video plays at real speed at 10 Hz
            fps = self.cap.get(cv2.CAP_PROP_FPS) or rate
            self.step = max(1, round(fps / rate))
        self.get_logger().info(
            f'{"Live" if self.live else "File"}: {self.source}, {rate} Hz, '
            f'using 1 in {self.step} frames')
        self.timer = self.create_timer(1.0 / rate, self.timer_callback)

    def read_live(self):
        while True:
            ok, frame = self.cap.read()
            if ok:
                self.latest = frame, self.get_clock().now().to_msg()
            else:
                self.get_logger().warning('Camera lost, trying again')
                time.sleep(1.0)
                self.cap.open(self.source)

    def next_file_frame(self):
        for _ in range(self.step - 1):
            self.cap.grab()
        ok, frame = self.cap.read()
        if ok:
            return frame, self.get_clock().now().to_msg()
        if self.loop:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        else:
            self.get_logger().info(f'Video finished, sent {self.count} frames')
            self.timer.cancel()
        return None

    def timer_callback(self):
        if self.live:
            item, self.latest = self.latest, None
        else:
            item = self.next_file_frame()
        if item is None:
            return
        frame, stamp = item
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = stamp
        msg.header.frame_id = 'camera_link'
        self.publisher_.publish(msg)
        self.count += 1
        if self.count % 10 == 0:
            self.get_logger().info(f'Sent {self.count}')


def main(args=None):
    rclpy.init(args=args)
    node = ImagePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
