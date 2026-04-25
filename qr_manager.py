#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
二维码预设管理工具
用于生成、管理和更新预设的二维码配置
"""

import json
import qrcode
import os
from datetime import datetime


class QRCodeManager:
    """二维码管理器类"""
    
    def __init__(self, config_file='qr_config.json'):
        """
        初始化二维码管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"警告: 配置文件格式错误，创建新配置")
                return {'preset_qrcodes': []}
        else:
            return {'preset_qrcodes': []}
    
    def save_config(self):
        """保存配置文件"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
        print(f"配置已保存到 {self.config_file}")
    
    def add_qrcode(self, qr_id, name, data, description=''):
        """
        添加一个预设二维码
        
        Args:
            qr_id: 二维码ID (1-10)
            name: 二维码名称
            data: 二维码数据内容
            description: 描述信息
        """
        # 检查ID是否已存在
        for qr in self.config['preset_qrcodes']:
            if qr['id'] == qr_id:
                print(f"警告: ID {qr_id} 已存在，将被覆盖")
                self.config['preset_qrcodes'].remove(qr)
                break
        
        # 添加新的二维码
        qr_info = {
            'id': qr_id,
            'name': name,
            'data': data,
            'description': description,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        self.config['preset_qrcodes'].append(qr_info)
        self.config['preset_qrcodes'].sort(key=lambda x: x['id'])
        
        print(f"已添加二维码: ID={qr_id}, 名称={name}")
    
    def remove_qrcode(self, qr_id):
        """
        删除一个预设二维码
        
        Args:
            qr_id: 二维码ID
        """
        for qr in self.config['preset_qrcodes']:
            if qr['id'] == qr_id:
                self.config['preset_qrcodes'].remove(qr)
                print(f"已删除二维码: ID={qr_id}")
                return True
        
        print(f"未找到ID为 {qr_id} 的二维码")
        return False
    
    def list_qrcodes(self):
        """列出所有预设二维码"""
        if not self.config['preset_qrcodes']:
            print("没有预设的二维码")
            return
        
        print("\n预设的二维码列表:")
        print("-" * 80)
        for qr in self.config['preset_qrcodes']:
            print(f"ID: {qr['id']}")
            print(f"  名称: {qr['name']}")
            print(f"  数据: {qr['data']}")
            print(f"  描述: {qr.get('description', '无')}")
            print(f"  创建时间: {qr.get('created_at', '未知')}")
            print("-" * 80)
    
    def generate_qrcode_image(self, qr_id, output_dir='qr_images'):
        """
        生成二维码图片
        
        Args:
            qr_id: 二维码ID
            output_dir: 输出目录
        """
        # 查找二维码
        qr_info = None
        for qr in self.config['preset_qrcodes']:
            if qr['id'] == qr_id:
                qr_info = qr
                break
        
        if not qr_info:
            print(f"未找到ID为 {qr_id} 的二维码")
            return None
        
        # 创建输出目录
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 生成二维码
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_info['data'])
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # 保存图片
        filename = f"{output_dir}/qr_{qr_id}_{qr_info['name']}.png"
        img.save(filename)
        
        print(f"已生成二维码图片: {filename}")
        return filename
    
    def generate_all_qrcodes(self, output_dir='qr_images'):
        """
        生成所有预设二维码的图片
        
        Args:
            output_dir: 输出目录
        """
        if not self.config['preset_qrcodes']:
            print("没有预设的二维码")
            return
        
        print(f"开始生成所有二维码图片到 {output_dir} 目录...")
        
        for qr in self.config['preset_qrcodes']:
            self.generate_qrcode_image(qr['id'], output_dir)
        
        print(f"完成! 共生成 {len(self.config['preset_qrcodes'])} 个二维码图片")


def create_sample_config():
    """创建示例配置（10个预设二维码）"""
    manager = QRCodeManager()
    
    # 添加10个示例二维码
    sample_qrcodes = [
        (1, "产品A", "PRODUCT-A-12345", "产品A的追踪码"),
        (2, "产品B", "PRODUCT-B-67890", "产品B的追踪码"),
        (3, "仓库入口", "WAREHOUSE-ENTRANCE", "仓库入口标识"),
        (4, "仓库出口", "WAREHOUSE-EXIT", "仓库出口标识"),
        (5, "工位01", "WORKSTATION-01", "第1号工作站"),
        (6, "工位02", "WORKSTATION-02", "第2号工作站"),
        (7, "设备A", "EQUIPMENT-A-001", "设备A的标识码"),
        (8, "设备B", "EQUIPMENT-B-002", "设备B的标识码"),
        (9, "检验点", "INSPECTION-POINT", "质量检验点"),
        (10, "包装区", "PACKING-AREA", "产品包装区域"),
    ]
    
    print("创建示例配置...")
    for qr_id, name, data, desc in sample_qrcodes:
        manager.add_qrcode(qr_id, name, data, desc)
    
    manager.save_config()
    manager.list_qrcodes()
    
    # 询问是否生成二维码图片
    print("\n是否生成所有二维码图片? (y/n): ", end='')
    choice = input().strip().lower()
    
    if choice == 'y':
        manager.generate_all_qrcodes()


def interactive_mode():
    """交互式管理模式"""
    manager = QRCodeManager()
    
    while True:
        print("\n" + "=" * 50)
        print("二维码管理工具")
        print("=" * 50)
        print("1. 列出所有二维码")
        print("2. 添加二维码")
        print("3. 删除二维码")
        print("4. 生成单个二维码图片")
        print("5. 生成所有二维码图片")
        print("6. 保存配置")
        print("7. 创建示例配置")
        print("0. 退出")
        print("-" * 50)
        
        choice = input("请选择操作 (0-7): ").strip()
        
        if choice == '0':
            print("再见!")
            break
        elif choice == '1':
            manager.list_qrcodes()
        elif choice == '2':
            try:
                qr_id = int(input("输入ID (1-10): "))
                name = input("输入名称: ").strip()
                data = input("输入数据内容: ").strip()
                desc = input("输入描述 (可选): ").strip()
                manager.add_qrcode(qr_id, name, data, desc)
            except ValueError:
                print("错误: ID必须是数字")
        elif choice == '3':
            try:
                qr_id = int(input("输入要删除的ID: "))
                manager.remove_qrcode(qr_id)
            except ValueError:
                print("错误: ID必须是数字")
        elif choice == '4':
            try:
                qr_id = int(input("输入要生成图片的ID: "))
                manager.generate_qrcode_image(qr_id)
            except ValueError:
                print("错误: ID必须是数字")
        elif choice == '5':
            manager.generate_all_qrcodes()
        elif choice == '6':
            manager.save_config()
        elif choice == '7':
            print("警告: 这将覆盖现有配置!")
            confirm = input("确认创建示例配置? (y/n): ").strip().lower()
            if confirm == 'y':
                create_sample_config()
        else:
            print("无效选择，请重试")


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--sample':
        # 创建示例配置
        create_sample_config()
    else:
        # 进入交互模式
        interactive_mode()


if __name__ == '__main__':
    main()
