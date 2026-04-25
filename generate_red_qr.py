#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成红色二维码的工具
"""

import qrcode
from PIL import Image
import sys
import os

def generate_red_qr(data, output_file='red_qrcode.png', size=10, border=4):
    """
    生成红色二维码
    
    参数:
    - data: 二维码数据
    - output_file: 输出文件路径
    - size: 二维码块大小（像素）
    - border: 边框大小（块数）
    """
    # 创建二维码对象
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=border,
    )
    
    qr.add_data(data)
    qr.make(fit=True)
    
    # 创建印度红二维码（中等深度，易于识别）
    # 使用RGB格式: (205, 92, 92) 是印度红，介于亮红和深红之间
    img = qr.make_image(fill_color=(205, 92, 92), back_color='white')
    
    # 保存
    img.save(output_file)
    print(f"✅ 红色二维码已生成: {output_file}")
    print(f"   数据: {data}")
    print(f"   尺寸: {img.size}")
    return img

def generate_colored_qr(data, output_file='colored_qrcode.png', fg_color=(205, 92, 92), bg_color='white', size=10, border=4):
    """
    生成自定义颜色的二维码
    
    参数:
    - fg_color: 前景色（二维码块颜色），默认为印度红(205,92,92)
    - bg_color: 背景色
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=border,
    )
    
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color=fg_color, back_color=bg_color)
    img.save(output_file)
    print(f"✅ 彩色二维码已生成: {output_file}")
    print(f"   前景色: {fg_color}, 背景色: {bg_color}")
    return img

def batch_generate_red_qr(preset_data, output_dir='red_qrcodes'):
    """
    批量生成红色二维码
    
    参数:
    - preset_data: 预设数据列表或字典
    - output_dir: 输出目录
    """
    os.makedirs(output_dir, exist_ok=True)
    
    if isinstance(preset_data, dict):
        items = preset_data.items()
    else:
        items = enumerate(preset_data)
    
    for key, data in items:
        if isinstance(data, dict):
            data_str = data.get('data', str(key))
            filename = data.get('name', str(key))
        else:
            data_str = str(data)
            filename = str(key)
        
        output_file = os.path.join(output_dir, f'{filename}_red.png')
        generate_red_qr(data_str, output_file)
    
    print(f"\n✅ 所有二维码已生成在: {output_dir}")

def main():
    if len(sys.argv) > 1:
        data = sys.argv[1]
        output = sys.argv[2] if len(sys.argv) > 2 else 'red_qrcode.png'
    else:
        # 默认示例
        data = "https://example.com"
        output = "red_qrcode.png"
    
    generate_red_qr(data, output)
    print(f"\n图像已保存到: {os.path.abspath(output)}")

if __name__ == '__main__':
    main()
