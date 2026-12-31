"""Detect people with YOLO11 and publish their boxes."""

import os
import time

import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from ultralytics import YOLO
from vision_msgs.msg import (Detection2D, Detection2DArray,
                             ObjectHypothesisWithPose)


class DetectorNode(Node):
    def __init__(self):
        super().__init__('detector')
        self.declare_parameter('weights', 'yolo11l.pt')
        weights = os.path.expanduser(self.get_parameter('weights').value)
        self.bridge = CvBridge()
        self.model = YOLO(weights)
        self.count = 0

        self.det_pub = self.create_publisher(Detection2DArray, 'detections', 10)
        self.img_pub = self.create_publisher(Image, 'camera/image_detections', 10)
        self.create_subscription(Image, 'camera/image_raw', self.on_image, 1)
        self.get_logger().info('Detector ready')

    def on_image(self, msg):
        start = time.perf_counter()
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        result = self.model(frame, device=0, conf=0.4,
                            classes=[0], verbose=False)[0]
        model_ms = (time.perf_counter() - start) * 1000

        out = Detection2DArray()
        out.header = msg.header                 # keep the original capture time
        for box in result.boxes:
            x, y, w, h = box.xywh[0].tolist()   # x, y = centre of the box
            det = Detection2D()
            det.header = msg.header
            det.bbox.center.position.x = x
            det.bbox.center.position.y = y
            det.bbox.size_x = w
            det.bbox.size_y = h
            hyp = ObjectHypothesisWithPose()
            hyp.hypothesis.class_id = 'person'
            hyp.hypothesis.score = float(box.conf[0])
            det.results.append(hyp)
            out.detections.append(det)
        self.det_pub.publish(out)

        img = self.bridge.cv2_to_imgmsg(result.plot(), encoding='bgr8')
        img.header = msg.header
        self.img_pub.publish(img)

        self.count += 1
        if self.count % 10 == 0:
            ms = (time.perf_counter() - start) * 1000
            self.get_logger().info(
                f'Processed {self.count}: {len(out.detections)} people, '
                f'model {model_ms:.1f} ms, total {ms:.1f} ms')


def main(args=None):
    rclpy.init(args=args)
    node = DetectorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()