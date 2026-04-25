#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
二维码追踪识别系统
支持多视角检测和识别预设的二维码
"""

import cv2
import numpy as np
from pyzbar import pyzbar
import json
import time
from datetime import datetime


class QRCodeTracker:
    """二维码追踪器类"""
    
    def __init__(self, config_file='qr_config.json'):
        """
        初始化二维码追踪器
        
        Args:
            config_file: 配置文件路径，包含预设的二维码信息
        """
        self.config_file = config_file
        self.preset_qrcodes = self.load_config()
        self.cap = None
        self.detected_qrcodes = {}
        
    def load_config(self):
        """从配置文件加载预设的二维码信息"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get('preset_qrcodes', [])
        except FileNotFoundError:
            print(f"警告: 配置文件 {self.config_file} 不存在，使用空配置")
            return []
        except json.JSONDecodeError:
            print(f"警告: 配置文件 {self.config_file} 格式错误")
            return []
    
    def identify_qrcode(self, data):
        """
        识别二维码是否在预设列表中
        
        Args:
            data: 二维码数据
            
        Returns:
            dict: 包含id, name, data的字典，如果不在预设列表中则返回None
        """
        for qr in self.preset_qrcodes:
            if qr['data'] == data:
                return {
                    'id': qr['id'],
                    'name': qr['name'],
                    'data': qr['data']
                }
        return None
    
    def draw_qrcode_box(self, frame, points, qr_info, data):
        """
        在画面上绘制二维码边框和信息
        
        Args:
            frame: 视频帧
            points: 二维码的四个角点
            qr_info: 识别到的二维码信息
            data: 二维码原始数据
        """
        if len(points) > 0:
            # 转换点坐标为整数
            points = points.astype(int)
            
            # 绘制边框
            if qr_info:
                # 预设二维码用绿色
                color = (0, 255, 0)
                thickness = 3
            else:
                # 未预设二维码用黄色
                color = (0, 255, 255)
                thickness = 2
            
            # 绘制四边形
            cv2.polylines(frame, [points], True, color, thickness)
            
            # 计算中心点
            center = np.mean(points, axis=0).astype(int)
            
            # 绘制中心点
            cv2.circle(frame, tuple(center), 5, (0, 0, 255), -1)
            
            # 准备显示文本
            if qr_info:
                text1 = f"ID: {qr_info['id']} - {qr_info['name']}"
                text2 = f"Data: {data[:30]}..."  # 限制显示长度
            else:
                text1 = "未识别的二维码"
                text2 = f"Data: {data[:30]}..."
            
            # 绘制背景矩形
            text_y = max(points[0][1] - 10, 30)
            cv2.rectangle(frame, 
                         (points[0][0], text_y - 50),
                         (points[0][0] + 400, text_y + 5),
                         (0, 0, 0), -1)
            
            # 绘制文本
            cv2.putText(frame, text1, 
                       (points[0][0] + 5, text_y - 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, text2,
                       (points[0][0] + 5, text_y - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # 在四个角点绘制小圆点
            for point in points:
                cv2.circle(frame, tuple(point), 8, color, -1)
    
    def detect_and_track(self, frame):
        """
        检测和追踪画面中的二维码
        
        Args:
            frame: 输入的视频帧
            
        Returns:
            frame: 处理后的视频帧
            detected: 检测到的二维码列表
        """
        detected = []
        
        # 使用pyzbar检测二维码
        barcodes = pyzbar.decode(frame)
        
        for barcode in barcodes:
            # 获取二维码数据
            barcode_data = barcode.data.decode('utf-8')
            barcode_type = barcode.type
            
            # 获取二维码位置（四个角点）
            points = np.array([[point.x, point.y] for point in barcode.polygon])
            
            # 识别是否为预设二维码
            qr_info = self.identify_qrcode(barcode_data)
            
            # 记录检测信息
            detection = {
                'data': barcode_data,
                'type': barcode_type,
                'points': points,
                'info': qr_info,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            detected.append(detection)
            
            # 绘制边框和信息
            self.draw_qrcode_box(frame, points, qr_info, barcode_data)
        
        return frame, detected
    
    def start_camera(self, camera_id=0):
        """
        启动摄像头
        
        Args:
            camera_id: 摄像头ID，默认为0
        """
        self.cap = cv2.VideoCapture(camera_id)
        
        if not self.cap.isOpened():
            raise RuntimeError(f"无法打开摄像头 {camera_id}")
        
        # 设置分辨率
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("摄像头已启动")
        print("按 'q' 退出程序")
        print("按 's' 保存当前帧")
        print("-" * 50)
    
    def run(self, camera_id=0):
        """
        运行二维码追踪系统
        
        Args:
            camera_id: 摄像头ID
        """
        self.start_camera(camera_id)
        
        fps_time = time.time()
        fps_counter = 0
        fps = 0
        
        while True:
            ret, frame = self.cap.read()
            
            if not ret:
                print("无法读取摄像头画面")
                break
            
            # 检测和追踪二维码
            processed_frame, detected = self.detect_and_track(frame)
            
            # 计算FPS
            fps_counter += 1
            if time.time() - fps_time > 1:
                fps = fps_counter
                fps_counter = 0
                fps_time = time.time()
            
            # 显示FPS和检测数量
            info_text = f"FPS: {fps} | 检测到: {len(detected)} 个二维码"
            cv2.putText(processed_frame, info_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # 显示预设二维码数量
            preset_text = f"预设: {len(self.preset_qrcodes)} 个"
            cv2.putText(processed_frame, preset_text, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            # 显示画面
            cv2.imshow('QR Code Tracker', processed_frame)
            
            # 键盘控制
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("退出程序")
                break
            elif key == ord('s'):
                # 保存当前帧
                filename = f"qr_snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                cv2.imwrite(filename, processed_frame)
                print(f"已保存截图: {filename}")
            
            # 打印检测到的二维码信息
            if detected:
                for det in detected:
                    if det['info']:
                        print(f"[{det['timestamp']}] 识别: ID={det['info']['id']}, "
                              f"名称={det['info']['name']}, 数据={det['data']}")
        
        # 释放资源
        self.cap.release()
        cv2.destroyAllWindows()


def main():
    """主函数"""
    print("=" * 50)
    print("二维码追踪识别系统")
    print("=" * 50)
    
    # 创建追踪器实例
    tracker = QRCodeTracker('qr_config.json')
    
    print(f"已加载 {len(tracker.preset_qrcodes)} 个预设二维码")
    
    # 运行追踪系统
    try:
        tracker.run(camera_id=0)
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
