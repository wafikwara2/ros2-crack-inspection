import json

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Bool, String


class QualityChecker(Node):
    def __init__(self):
        super().__init__('quality_checker')
        self.declare_parameter('blur_threshold', 100.0)
        self.declare_parameter('brightness_min', 40.0)
        self.declare_parameter('brightness_max', 220.0)

        self.bridge = CvBridge()
        self.sub = self.create_subscription(Image, 'camera/image_raw', self.on_image, 10)
        self.pub_flag = self.create_publisher(Bool, 'recapture_request', 10)
        self.pub_info = self.create_publisher(String, 'image_quality', 10)
        self.get_logger().info('Quality checker started.')

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, (256, 256))  # fixed size so blur scores are comparable

        blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())  # low = blurry
        brightness = float(gray.mean())

        too_blurry = blur_score < self.get_parameter('blur_threshold').value
        too_dark = brightness < self.get_parameter('brightness_min').value
        too_bright = brightness > self.get_parameter('brightness_max').value
        recapture = too_blurry or too_dark or too_bright

        reasons = []
        if too_blurry:
            reasons.append('blurry')
        if too_dark:
            reasons.append('too_dark')
        if too_bright:
            reasons.append('too_bright')

        info = {
            'frame': msg.header.frame_id,
            'blur_score': round(blur_score, 1),
            'brightness': round(brightness, 1),
            'recapture': recapture,
            'reasons': reasons,
        }
        self.pub_flag.publish(Bool(data=recapture))
        self.pub_info.publish(String(data=json.dumps(info)))
        self.get_logger().info(json.dumps(info))


def main(args=None):
    rclpy.init(args=args)
    node = QualityChecker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
