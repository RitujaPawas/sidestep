
"""Find the edges in each camera image and publish them."""
import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class ImageProcessor(Node):
    def __init__(self):
        super().__init__('image_processor')
        self.count = 0
        self.bridge = CvBridge()
        self.subscription = self.create_subscription(
            Image, 'camera/image_raw', self.image_callback, 10)
        self.publisher_ = self.create_publisher(Image, 'camera/image_edges', 10)

    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)

        out = self.bridge.cv2_to_imgmsg(edges, encoding='mono8')
        out.header = msg.header          # carry the original timestamp forward
        self.publisher_.publish(out)
        self.count += 1
        if self.count % 10 == 0:
            self.get_logger().info(f'Received {self.count}')


def main(args=None):
    rclpy.init(args=args)
    node = ImageProcessor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()