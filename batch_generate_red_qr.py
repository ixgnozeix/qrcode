#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从配置文件批量生成红色二维码
"""

import json
import os
import sys
from pathlib import Path
from generate_red_qr import generate_red_qr, generate_colored_qr

def load_config(config_file):
    """加载配置文件"""
    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def generate_qrcodes_from_config(config_file, output_dir='red_qrcodes', color='dark_red'):
    """
    从配置文件生成红色二维码
    
    参数:
    - config_file: 配置文件路径
    - output_dir: 输出目录
    - color: 二维码颜色（默认红色）
    """
    config = load_config(config_file)
    os.makedirs(output_dir, exist_ok=True)
    
    qrcodes = config.get('preset_qrcodes', [])
    
    if not qrcodes:
        print("❌ 配置文件中未找到preset_qrcodes")
        return
    
    print(f"📋 开始生成 {len(qrcodes)} 个{color}色二维码...\n")
    
    for qr_info in qrcodes:
        qr_id = qr_info.get('id', 'unknown')
        qr_name = qr_info.get('name', f'qr_{qr_id}')
        qr_data = qr_info.get('data', '')
        
        if not qr_data:
            print(f"⚠️  跳过: {qr_name} (无数据)")
            continue
        
        output_file = os.path.join(output_dir, f'{qr_id}_{qr_name}.png')
        
        try:
            generate_red_qr(qr_data, output_file)
            print(f"   ✓ ID={qr_id}, 名称={qr_name}")
        except Exception as e:
            print(f"   ✗ 生成失败: {qr_name} - {e}")
    
    print(f"\n✅ 所有二维码已生成到: {os.path.abspath(output_dir)}")
    
    # 列出生成的文件
    files = os.listdir(output_dir)
    print(f"\n📂 生成的文件列表:")
    for f in sorted(files):
        fpath = os.path.join(output_dir, f)
        fsize = os.path.getsize(fpath)
        print(f"   - {f} ({fsize} bytes)")

def main():
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else 'red_qrcodes'
        color = sys.argv[3] if len(sys.argv) > 3 else 'red'
    else:
        config_file = '/home/xzx/QRcode/qr_config.json'
        output_dir = 'red_qrcodes'
        color = 'red'
    
    if not os.path.exists(config_file):
        print(f"❌ 配置文件不存在: {config_file}")
        sys.exit(1)
    
    generate_qrcodes_from_config(config_file, output_dir, color)

if __name__ == '__main__':
    main()
