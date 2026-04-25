#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高性能图像查看器 - 使用Qt后端实现流畅显示
"""

import sys
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from PyQt5.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget
from PyQt5.QtCore import QTimer, Qt, pyqtSignal, QObject
from PyQt5.QtGui import QImage, QPixmap
import threading


class ImageSignal(QObject):
    """信号对象用于线程间通信"""
    new_image = pyqtSignal(np.ndarray)


class ROSImageSubscriber(Node):
    """ROS2订阅节点"""
    def __init__(self, signal_obj):
        super().__init__('fast_viewer')
        self.bridge = CvBridge()
        self.signal = signal_obj
        self.frame_count = 0
        
        self.sub = self.create_subscription(
            Image,
            '/qr_detector/annotated',
            self.callback,
            qos_profile_sensor_data
        )
        
        self.get_logger().info("Fast viewer started, subscribing to /qr_detector/annotated")
        
    def callback(self, msg):
        self.frame_count += 1
        # 每2帧处理一次
        if self.frame_count % 2 != 0:
            return
            
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            # RGB转换在主线程处理
            self.signal.new_image.emit(frame)
        except Exception as e:
            self.get_logger().error(f"Convert failed: {e}")


class FastViewer(QMainWindow):
    """Qt主窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle('QR Detector - Fast Viewer')
        self.setGeometry(100, 100, 1280, 720)
        
        # 中央widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # 图像标签
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setScaledContents(False)
        layout.addWidget(self.image_label)
        
        # 初始占位图
        placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(placeholder, 'Waiting for images...', (150, 240),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        self.update_image(placeholder)
        
        self.show()
        
    def update_image(self, cv_img):
        """更新显示图像"""
        # BGR to RGB
        rgb_image = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        
        # 转换为QImage
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        # 缩放到窗口大小保持比例
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(
            self.image_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.image_label.setPixmap(scaled_pixmap)
    
    def keyPressEvent(self, event):
        """处理按键事件"""
        if event.key() == Qt.Key_Q or event.key() == Qt.Key_Escape:
            self.close()


def main():
    # 初始化ROS2
    rclpy.init()
    
    # 创建Qt应用
    app = QApplication(sys.argv)
    
    # 创建信号对象
    signal_obj = ImageSignal()
    
    # 创建主窗口
    viewer = FastViewer()
    
    # 连接信号到槽
    signal_obj.new_image.connect(viewer.update_image)
    
    # 创建ROS节点
    ros_node = ROSImageSubscriber(signal_obj)
    
    # 在单独线程运行ROS spin
    def spin_ros():
        try:
            rclpy.spin(ros_node)
        except Exception as e:
            print(f"ROS spin error: {e}")
    
    spin_thread = threading.Thread(target=spin_ros, daemon=True)
    spin_thread.start()
    
    # 运行Qt事件循环
    try:
        exit_code = app.exec_()
    finally:
        ros_node.destroy_node()
        rclpy.shutdown()
        spin_thread.join(timeout=1)
        sys.exit(exit_code)


if __name__ == '__main__':
    main()
