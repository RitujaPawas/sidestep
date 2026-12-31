"""Detect people with YOLO11 and give each one an ID with TrackTrack."""
import os
import time

import numpy as np
import rclpy
# YOLO would otherwise load this mid-video, which drops frames
import torchvision  # noqa: F401
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from ultralytics import YOLO
from vision_msgs.msg import (Detection2D, Detection2DArray,
                             ObjectHypothesisWithPose)


class YoloTrackerNode(Node):
    def __init__(self):
        super().__init__('yolo_tracker')
        self.declare_parameter('weights', 'yolo11l.pt')
        weights = os.path.expanduser(self.get_parameter('weights').value)
        self.bridge = CvBridge()
        self.model = YOLO(weights)
        # The first run is slow, so do it before the video starts
        blank = np.zeros((1080, 1920, 3), np.uint8)
        self.model.predict(blank, device=0, verbose=False)
        self.count = 0
        self.seen = set()
        self.pub = self.create_publisher(Detection2DArray, 'tracks', 10)
        self.create_subscription(Image, 'camera/image_raw', self.on_image, 1)
        self.get_logger().info('YOLO tracker ready')

    def on_image(self, msg):
        start = time.perf_counter()
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        boxes = self.model.track(frame, device=0, conf=0.1, classes=[0],
                                 persist=True, tracker='tracktrack.yaml',
                                 verbose=False)[0].boxes

        out = Detection2DArray()
        out.header = msg.header
        if boxes.id is not None:
            for box in boxes:
                x, y, w, h = box.xywh[0].tolist()
                det = Detection2D()
                det.header = msg.header
                det.id = str(int(box.id[0]))
                det.bbox.center.position.x = x
                det.bbox.center.position.y = y
                det.bbox.size_x = w
                det.bbox.size_y = h
                hyp = ObjectHypothesisWithPose()
                hyp.hypothesis.class_id = 'person'
                hyp.hypothesis.score = float(box.conf[0])
                det.results.append(hyp)
                out.detections.append(det)
                self.seen.add(det.id)
        self.pub.publish(out)

        self.count += 1
        if self.count % 10 == 0:
            ms = (time.perf_counter() - start) * 1000
            self.get_logger().info(
                f'Frame {self.count}: {len(out.detections)} people, '
                f'{len(self.seen)} IDs so far, {ms:.1f} ms')


def main(args=None):
    rclpy.init(args=args)
    node = YoloTrackerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()