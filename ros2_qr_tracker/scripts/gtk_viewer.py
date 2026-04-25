#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GTK图像查看器 - 另一种高性能显示方式
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GdkPixbuf, GLib
import threading


class ROSImageNode(Node):
    """ROS2订阅节点"""
    def __init__(self):
        super().__init__('gtk_viewer')
        self.bridge = CvBridge()
        self.latest_frame = None
        self.frame_count = 0
        
        self.sub = self.create_subscription(
            Image,
            '/qr_detector/annotated',
            self.callback,
            qos_profile_sensor_data
        )
        
        self.get_logger().info("GTK viewer started")
        
    def callback(self, msg):
        self.frame_count += 1
        if self.frame_count % 2 != 0:
            return
            
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            self.latest_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        except Exception as e:
            self.get_logger().error(f"Convert failed: {e}")
    
    def get_frame(self):
        return self.latest_frame


class GTKViewer(Gtk.Window):
    """GTK主窗口"""
    def __init__(self, ros_node):
        super().__init__(title="QR Detector - GTK Viewer")
        self.ros_node = ros_node
        
        self.set_default_size(1280, 720)
        self.connect("destroy", Gtk.main_quit)
        self.connect("key-press-event", self.on_key_press)
        
        # 创建图像widget
        self.image = Gtk.Image()
        self.add(self.image)

        # 初始占位图
        placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(placeholder, 'Waiting for images...', (150, 240),
               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        self._set_pixbuf_from_frame(placeholder)
        
        # 设置定时器更新显示
        GLib.timeout_add(33, self.update_display)  # 约30fps
        
        self.show_all()
        
    def on_key_press(self, widget, event):
        """处理按键"""
        if event.keyval == ord('q') or event.keyval == 65307:  # q或ESC
            Gtk.main_quit()
    
    def _set_pixbuf_from_frame(self, frame: np.ndarray):
        h, w, ch = frame.shape
        pixbuf = GdkPixbuf.Pixbuf.new_from_data(
            frame.tobytes(),
            GdkPixbuf.Colorspace.RGB,
            False,
            8,
            w, h,
            w * ch
        )
        window_w = self.get_allocated_width()
        window_h = self.get_allocated_height()
        if window_w > 0 and window_h > 0:
            scale = min(window_w / w, window_h / h)
            new_w = max(1, int(w * scale))
            new_h = max(1, int(h * scale))
            scaled_pixbuf = pixbuf.scale_simple(
                new_w, new_h,
                GdkPixbuf.InterpType.BILINEAR
            )
            self.image.set_from_pixbuf(scaled_pixbuf)

    def update_display(self):
        """更新图像显示"""
        frame = self.ros_node.get_frame()
        
        if frame is not None:
            self._set_pixbuf_from_frame(frame)
        
        return True  # 继续定时器


def main():
    rclpy.init()
    
    # 创建ROS节点
    ros_node = ROSImageNode()
    
    # 在单独线程运行ROS spin
    spin_thread = threading.Thread(target=rclpy.spin, args=(ros_node,), daemon=True)
    spin_thread.start()
    
    # 创建GTK窗口
    viewer = GTKViewer(ros_node)
    
    # 运行GTK主循环
    try:
        Gtk.main()
    except KeyboardInterrupt:
        pass
    finally:
        ros_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
