#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROS 2 Humble image viewer node.
Subscribes to a target image topic (default: /qr_detector/annotated)
and displays it via OpenCV, similar于原生 qr_tracker.py 的窗口体验。
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2


class ImageViewerNode(Node):
    def __init__(self):
        super().__init__('qr_image_viewer')
        self.declare_parameter('image_topic', '/qr_detector/annotated')
        self.bridge = CvBridge()
        self.window_name = 'qr_detector'

        # 为了保证窗口响应
        try:
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
            try:
                cv2.startWindowThread()
            except Exception:
                pass
        except Exception as e:
            self.get_logger().warn(f"Failed to create window: {e}")

        topic = self.get_parameter('image_topic').get_parameter_value().string_value
        # 使用sensor_data QoS确保与相机/检测器话题兼容
        self.sub = self.create_subscription(Image, topic, self.cb, qos_profile_sensor_data)
        self.get_logger().info(f"ImageViewer subscribing to: {topic} with sensor_data QoS")

        self._first_logged = False

    def cb(self, msg: Image):
        try:
            # 直接按消息编码转换；若失败，再尝试bgr8
            try:
                frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')
            except CvBridgeError:
                frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except CvBridgeError as e:
            self.get_logger().warn(f"CvBridge convert failed: {e}")
            return

        if not self._first_logged:
            self._first_logged = True
            self.get_logger().info(f"Viewer first frame: shape={getattr(frame,'shape',None)}, encoding={msg.encoding}, frame_id={msg.header.frame_id}")

        try:
            cv2.imshow(self.window_name, frame)
            cv2.waitKey(1)
        except Exception as e:
            self.get_logger().error(f"imshow failed: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = ImageViewerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
