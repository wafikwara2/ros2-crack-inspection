import json
import time

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String

from crack_inspection.yolo_onnx import YoloOnnx


class Detector(Node):
    def __init__(self):
        super().__init__('detector')
        self.declare_parameter('model_path', '')
        self.declare_parameter('conf', 0.25)
        self.declare_parameter('iou', 0.45)

        model_path = self.get_parameter('model_path').value
        if not model_path:
            raise ValueError('Set the model_path parameter to your .onnx file')
        self.det = YoloOnnx(
            model_path,
            conf=self.get_parameter('conf').value,
            iou=self.get_parameter('iou').value,
        )
        self.bridge = CvBridge()
        self.sub = self.create_subscription(Image, 'camera/image_raw', self.on_image, 10)
        self.pub_img = self.create_publisher(Image, 'detections/image', 10)
        self.pub_info = self.create_publisher(String, 'detections/summary', 10)
        self.get_logger().info(f'Detector ready (input size {self.det.size}).')

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        t0 = time.perf_counter()
        dets = self.det.detect(frame)
        ms = (time.perf_counter() - t0) * 1000.0

        out = frame.copy()
        for (x1, y1, x2, y2, s) in dets:
            cv2.rectangle(out, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            cv2.putText(out, f'{s:.2f}', (int(x1), max(12, int(y1) - 4)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        img_msg = self.bridge.cv2_to_imgmsg(out, encoding='bgr8')
        img_msg.header = msg.header
        self.pub_img.publish(img_msg)

        info = {
            'frame': msg.header.frame_id,
            'detections': len(dets),
            'best_conf': round(max((d[4] for d in dets), default=0.0), 2),
            'inference_ms': round(ms, 1),
        }
        self.pub_info.publish(String(data=json.dumps(info)))
        self.get_logger().info(json.dumps(info))


def main(args=None):
    rclpy.init(args=args)
    node = Detector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
