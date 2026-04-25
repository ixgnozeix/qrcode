#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
独立的ROS2图像查看器 - 使用更可靠的显示方法
直接订阅话题并用OpenCV显示，无需复杂的节点逻辑
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
import threading
import time


class SimpleImageViewer(Node):
    def __init__(self):
        super().__init__('simple_viewer')
        self.bridge = CvBridge()
        self.latest_frame = None
        self.lock = threading.Lock()
        self.frame_count = 0
        self.display_interval = 0.033  # 约30fps显示
        self.last_display_time = 0
        
        # 订阅叠加后的图像 - 使用sensor_data QoS匹配发布者
        self.sub = self.create_subscription(
            Image,
            '/qr_detector/annotated',
            self.callback,
            qos_profile_sensor_data
        )
        
        self.get_logger().info("Simple viewer started, subscribing to /qr_detector/annotated")
        self.get_logger().info("Window name: QR Detector - Press 'q' to quit")
        
    def callback(self, msg):
        self.frame_count += 1
        # 限制回调处理频率,避免积压
        if self.frame_count % 2 != 0:
            return
            
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            with self.lock:
                self.latest_frame = frame.copy()  # 显式复制避免数据竞争
        except Exception as e:
            self.get_logger().error(f"Convert failed: {e}")
    
    def show_loop(self):
        """在主线程运行显示循环"""
        cv2.namedWindow('QR Detector', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('QR Detector', 1280, 720)
        
        self.get_logger().info("Display window created and ready")
        
        while rclpy.ok():
            current_time = time.time()
            
            # 控制显示帧率
            if current_time - self.last_display_time >= self.display_interval:
                with self.lock:
                    frame_to_show = self.latest_frame
                
                if frame_to_show is not None:
                    cv2.imshow('QR Detector', frame_to_show)
                    self.last_display_time = current_time
                else:
                    # 显示等待画面
                    placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
                    cv2.putText(placeholder, 'Waiting for images...', (150, 240),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                    cv2.imshow('QR Detector', placeholder)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                self.get_logger().info("User pressed 'q', exiting...")
                break
        
        cv2.destroyAllWindows()


def main():
    rclpy.init()
    node = SimpleImageViewer()
    
    # 在单独线程中运行ROS spin
    spin_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spin_thread.start()
    
    # 主线程运行显示循环（OpenCV必须在主线程）
    try:
        node.show_loop()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
        spin_thread.join(timeout=1)


if __name__ == '__main__':
    main()
