#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROS 2 Humble QR code detector node.
Subscribes to a Realsense color image topic, decodes QR codes with pyzbar,
optionally overlays results, and publishes detections as JSON on `qr_detections`.
"""

import json
from pathlib import Path
from typing import List, Dict, Any

import cv2
import numpy as np
from pyzbar import pyzbar

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge, CvBridgeError
from ament_index_python.packages import get_package_share_directory


class QRDetectorNode(Node):
    """订阅图像话题并进行二维码检测的节点"""

    def __init__(self):
        super().__init__('qr_detector')

        # 参数声明
        self.declare_parameter('image_topic', '/camera/color/image_raw')
        self.declare_parameter('config_file', '')
        self.declare_parameter('display', False)
        self.declare_parameter('publish_annotated', True)
        self.declare_parameter('publish_raw_when_no_detections', True)
        self.declare_parameter('skip_frames', 3)
        self.declare_parameter('detection_scale', 0.8)

        image_topic = self.get_parameter('image_topic').get_parameter_value().string_value
        config_file = self.get_parameter('config_file').get_parameter_value().string_value

        # 解析布尔参数
        display_param = self.get_parameter('display').get_parameter_value()
        if hasattr(display_param, 'bool_value'):
            self.display = display_param.bool_value
        elif hasattr(display_param, 'string_value'):
            self.display = display_param.string_value.lower() in ['true', '1', 'yes', 'on']
        else:
            self.display = False

        publish_annotated_param = self.get_parameter('publish_annotated').get_parameter_value()
        if hasattr(publish_annotated_param, 'bool_value'):
            self.publish_annotated = publish_annotated_param.bool_value
        elif hasattr(publish_annotated_param, 'string_value'):
            self.publish_annotated = publish_annotated_param.string_value.lower() in ['true', '1', 'yes', 'on']
        else:
            self.publish_annotated = True

        publish_raw_param = self.get_parameter('publish_raw_when_no_detections').get_parameter_value()
        if hasattr(publish_raw_param, 'bool_value'):
            self.publish_raw_when_no_detections = publish_raw_param.bool_value
        elif hasattr(publish_raw_param, 'string_value'):
            self.publish_raw_when_no_detections = publish_raw_param.string_value.lower() in ['true', '1', 'yes', 'on']
        else:
            self.publish_raw_when_no_detections = False

        self.skip_frames = self.get_parameter('skip_frames').get_parameter_value().integer_value
        self.detection_scale = self.get_parameter('detection_scale').get_parameter_value().double_value
        self.frame_count = 0
        self.last_detections = []

        # 解析配置路径
        if config_file:
            config_path = Path(config_file)
        else:
            share_dir = Path(get_package_share_directory('ros2_qr_tracker'))
            config_path = share_dir / 'config' / 'qr_config.json'

        self.preset_qrcodes = self.load_config(config_path)
        self.bridge = CvBridge()

        # QoS配置
        qos = qos_profile_sensor_data

        self.image_sub = self.create_subscription(Image, image_topic, self.image_callback, qos)
        self.detection_pub = self.create_publisher(String, '/qr_detections', 10)
        self.annotated_pub = self.create_publisher(Image, '/qr_detector/annotated', qos)

        self.get_logger().info(f"QRDetectorNode started. Subscribing to: {image_topic}")
        self.get_logger().info(f"Loaded {len(self.preset_qrcodes)} preset QR codes from {config_path}")
        self.get_logger().info(f"Skip frames: {self.skip_frames}, Detection scale: {self.detection_scale}")
        self.get_logger().info(f"Display: {self.display}, Publish annotated: {self.publish_annotated}, Publish raw when no detections: {self.publish_raw_when_no_detections}")

        if self.display:
            cv2.namedWindow('qr_detector', cv2.WINDOW_NORMAL)
            self.get_logger().info("Display window enabled")

    def load_config(self, path: Path) -> List[Dict[str, Any]]:
        """Load preset QR codes from JSON config."""
        try:
            with path.open('r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get('preset_qrcodes', [])
        except FileNotFoundError:
            self.get_logger().warn(f"Config file not found: {path}")
        except json.JSONDecodeError:
            self.get_logger().warn(f"Config file format error: {path}")
        return []

    def identify_qrcode(self, data: str):
        """Return preset info if data matches configured entries."""
        for qr in self.preset_qrcodes:
            if qr.get('data') == data:
                return {'id': qr.get('id'), 'name': qr.get('name'), 'data': qr.get('data')}
        return None

    def image_callback(self, msg: Image) -> None:
        """Receive ROS Image, decode QR codes, publish results."""
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except CvBridgeError as e:
            self.get_logger().warn(f"CvBridge conversion failed: {e}")
            return

        if not hasattr(self, '_logged_first_frame'):
            self._logged_first_frame = True
            self.get_logger().info(f"First frame: shape={frame.shape}, encoding={msg.encoding}")

        # 跳帧优化
        self.frame_count += 1
        if self.frame_count % self.skip_frames == 0:
            detections = self.detect_qrcodes(frame, msg)
            self.last_detections = detections
        else:
            detections = self.last_detections

        if detections:
            payload = json.dumps(detections, ensure_ascii=False)
            self.detection_pub.publish(String(data=payload))
            matched = [d for d in detections if d.get('info')]
            if matched:
                summary = ", ".join([f"ID={m['info']['id']}({m['info']['name']})" for m in matched])
                self.get_logger().info(f"Matched: {summary}")

        # 仅在需要发布或显示时才处理图像
        if (self.publish_annotated or self.display) and detections:
            annotated = frame.copy()
            self.overlay_detections(annotated, detections)

            if self.publish_annotated:
                try:
                    msg_out = self.bridge.cv2_to_imgmsg(annotated, encoding='bgr8')
                    msg_out.header = msg.header
                    self.annotated_pub.publish(msg_out)
                except CvBridgeError as e:
                    self.get_logger().warn(f"Publish failed: {e}")

            if self.display:
                try:
                    cv2.imshow('qr_detector', annotated)
                    cv2.waitKey(1)
                except Exception as e:
                    self.get_logger().error(f"imshow failed: {e}")
        elif self.publish_annotated and self.publish_raw_when_no_detections:
            # 无检测时按需发布原始图像（可关闭以减轻CPU/带宽）
            try:
                msg_out = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
                msg_out.header = msg.header
                self.annotated_pub.publish(msg_out)
            except CvBridgeError as e:
                self.get_logger().warn(f"Publish failed: {e}")

    def detect_qrcodes(self, frame: np.ndarray, msg: Image) -> List[Dict[str, Any]]:
        """Use pyzbar to find QR codes in the frame."""
        results = []
        
        # 降采样加速检测; pyzbar对灰度也能处理，先转灰度再decode减少通道计算
        if self.detection_scale < 1.0:
            h, w = frame.shape[:2]
            detect_frame = cv2.resize(frame, (int(w * self.detection_scale), int(h * self.detection_scale)))
            scale_inv = 1.0 / self.detection_scale
        else:
            detect_frame = frame
            scale_inv = 1.0

        gray = cv2.cvtColor(detect_frame, cv2.COLOR_BGR2GRAY)
        barcodes = pyzbar.decode(gray)
        timestamp = self._ros_time_to_sec(msg.header.stamp)

        for barcode in barcodes:
            data = barcode.data.decode('utf-8')
            points = [[int(point.x * scale_inv), int(point.y * scale_inv)] for point in barcode.polygon]
            qr_info = self.identify_qrcode(data)

            results.append({
                'data': data,
                'type': barcode.type,
                'points': points,
                'info': qr_info,
                'timestamp': timestamp,
                'frame_id': msg.header.frame_id,
            })
        return results

    def overlay_detections(self, frame: np.ndarray, detections: List[Dict[str, Any]]) -> None:
        """Draw boxes, centers, and labels on the frame."""
        for det in detections:
            pts = np.array(det['points'], dtype=np.int32)
            color = (0, 255, 0) if det.get('info') else (0, 255, 255)
            thickness = 3 if det.get('info') else 2
            cv2.polylines(frame, [pts], True, color, thickness)

            center = np.mean(pts, axis=0).astype(int)
            cv2.circle(frame, tuple(center), 5, (0, 0, 255), -1)

            if det.get('info'):
                text1 = f"ID: {det['info']['id']} - {det['info']['name']}"
            else:
                text1 = "未识别的二维码"
            text2 = f"Data: {det['data'][:30]}..."

            x0, y0 = pts[0]
            text_y = max(y0 - 10, 30)
            cv2.rectangle(frame, (x0, text_y - 50), (x0 + 420, text_y + 5), (0, 0, 0), -1)
            cv2.putText(frame, text1, (x0 + 5, text_y - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, text2, (x0 + 5, text_y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

            for p in pts:
                cv2.circle(frame, tuple(p), 6, color, -1)

    @staticmethod
    def _ros_time_to_sec(stamp) -> float:
        """Convert ROS 2 builtin_interfaces/Time to float seconds."""
        return float(stamp.sec) + float(stamp.nanosec) * 1e-9


def main(args=None):
    rclpy.init(args=args)
    node = QRDetectorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node.display:
            cv2.destroyAllWindows()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
