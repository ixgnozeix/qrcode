#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用rqt_image_view的简单启动脚本
rqt是ROS专用的高性能图像查看工具
"""

import subprocess
import sys

def main():
    try:
        print("启动rqt_image_view查看 /qr_detector/annotated ...")
        print("这是ROS原生的图像查看器,性能远超OpenCV窗口")
        print("按Ctrl+C退出")
        
        subprocess.run([
            'rqt_image_view',
            '/qr_detector/annotated'
        ])
    except KeyboardInterrupt:
        print("\n退出")
        sys.exit(0)
    except FileNotFoundError:
        print("错误: 未找到rqt_image_view")
        print("请安装: sudo apt install ros-humble-rqt-image-view")
        sys.exit(1)

if __name__ == '__main__':
    main()
