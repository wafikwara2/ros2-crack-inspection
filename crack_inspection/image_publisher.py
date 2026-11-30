import os

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')
        self.declare_parameter('image_dir', '')
        self.declare_parameter('rate_hz', 2.0)
        self.declare_parameter('loop', True)

        image_dir = self.get_parameter('image_dir').value
        exts = ('.jpg', '.jpeg', '.png', '.bmp')
        if not image_dir or not os.path.isdir(image_dir):
            raise ValueError(f'image_dir not found: "{image_dir}"')
        self.files = sorted(
            os.path.join(image_dir, f)
            for f in os.listdir(image_dir)
            if f.lower().endswith(exts)
        )
        if not self.files:
            raise ValueError(f'No images found in {image_dir}')

        self.bridge = CvBridge()
        self.pub = self.create_publisher(Image, 'camera/image_raw', 10)
        self.index = 0
        period = 1.0 / self.get_parameter('rate_hz').value
        self.timer = self.create_timer(period, self.tick)
        self.get_logger().info(f'Publishing {len(self.files)} images from {image_dir}')

    def tick(self):
        if self.index >= len(self.files):
            if self.get_parameter('loop').value:
                self.index = 0
            else:
                self.get_logger().info('Finished publishing all images.')
                self.timer.cancel()
                return
        path = self.files[self.index]
        self.index += 1
        frame = cv2.imread(path)
        if frame is None:
            self.get_logger().warn(f'Could not read {path}')
            return
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = os.path.basename(path)  # file name, for matching labels later
        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = ImagePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
