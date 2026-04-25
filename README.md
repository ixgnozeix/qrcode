# 二维码追踪识别系统

基于计算机视觉的实时二维码检测、定位和识别系统。支持多视角追踪，可识别预设的10个二维码。

## 功能特点

✅ **实时检测**: 使用摄像头实时检测画面中的二维码  
✅ **多视角支持**: 在不同角度和距离下都能准确识别  
✅ **精确定位**: 标记二维码的四个角点和中心位置  
✅ **预设识别**: 识别并匹配预设的10个二维码  
✅ **可视化显示**: 实时显示检测框、标签和信息  
✅ **管理工具**: 提供交互式工具管理预设二维码  
✅ **二维码生成**: 自动生成预设二维码的图片文件

## 技术实现

### 核心技术
- **OpenCV**: 图像处理和摄像头捕获
- **pyzbar**: 二维码解码和检测
- **NumPy**: 数值计算和坐标处理
- **qrcode**: 生成二维码图片

### 检测原理
1. 实时捕获摄像头画面
2. 使用 pyzbar 库检测二维码并解码
3. 获取二维码的四个角点坐标
4. 与预设列表匹配识别
5. 绘制边框和信息标注

## 安装依赖

### 系统依赖 (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install -y python3-opencv libzbar0
```

### 系统依赖 (macOS)
```bash
brew install zbar
```

### Python 依赖
```bash
pip install -r requirements.txt
```

或手动安装:
```bash
pip install opencv-python pyzbar numpy qrcode[pil] Pillow
```

## 快速开始

### 1. 创建示例配置
```bash
python qr_manager.py --sample
```

这将创建包含10个示例二维码的配置文件，并可选择生成对应的二维码图片。

### 2. 运行追踪系统
```bash
python qr_tracker.py
```

### 3. 操作说明
- **按 'q'**: 退出程序
- **按 's'**: 保存当前截图
- 将预设的二维码图片对准摄像头即可自动识别

## 使用管理工具

### 交互式管理模式
```bash
python qr_manager.py
```

功能菜单:
1. 列出所有二维码
2. 添加二维码
3. 删除二维码
4. 生成单个二维码图片
5. 生成所有二维码图片
6. 保存配置
7. 创建示例配置

### 程序化管理示例
```python
from qr_manager import QRCodeManager

# 创建管理器
manager = QRCodeManager('qr_config.json')

# 添加二维码
manager.add_qrcode(1, "产品A", "PRODUCT-A-12345", "产品A的追踪码")

# 保存配置
manager.save_config()

# 生成图片
manager.generate_qrcode_image(1, output_dir='qr_images')
```

## 配置文件说明

配置文件 `qr_config.json` 格式:
```json
{
  "preset_qrcodes": [
    {
      "id": 1,
      "name": "产品A",
      "data": "PRODUCT-A-12345",
      "description": "产品A的追踪码",
      "created_at": "2026-01-23 10:00:00"
    }
  ]
}
```

### 字段说明
- `id`: 二维码唯一标识 (1-10)
- `name`: 显示名称
- `data`: 二维码实际数据内容
- `description`: 描述信息
- `created_at`: 创建时间

## 项目结构

```
QRcode/
├── qr_tracker.py          # 主程序 - 实时追踪识别
├── qr_manager.py          # 管理工具 - 配置和生成二维码
├── qr_config.json         # 配置文件 - 预设二维码信息
├── requirements.txt       # Python依赖
├── README.md             # 说明文档
└── qr_images/            # 生成的二维码图片 (自动创建)
```

## 工作原理

### 检测流程
```
摄像头捕获 → 图像解码 → 提取坐标 → 匹配预设 → 可视化显示
```

### 识别逻辑
1. **检测**: pyzbar 扫描画面中的所有二维码
2. **定位**: 获取每个二维码的四个角点坐标
3. **解码**: 读取二维码的数据内容
4. **匹配**: 与配置文件中的预设列表对比
5. **标注**: 
   - 预设二维码: 绿色边框 + ID和名称
   - 未知二维码: 黄色边框 + 数据内容

### 多视角支持
- 利用 pyzbar 的鲁棒性，支持不同角度检测
- 透视变换不影响解码
- 可在一定距离范围内识别
- 支持部分遮挡情况下的检测

## 自定义配置

### 修改摄像头
```python
# 在 qr_tracker.py 中修改
tracker.run(camera_id=0)  # 0是默认摄像头，可改为1,2等
```

### 修改分辨率
```python
# 在 QRCodeTracker.start_camera() 方法中
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)   # 宽度
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)  # 高度
```

### 自定义显示颜色
```python
# 在 draw_qrcode_box() 方法中修改
color = (0, 255, 0)  # BGR格式: (蓝, 绿, 红)
```

## 应用场景

- **仓储管理**: 追踪货物位置和状态
- **生产流程**: 识别工位和设备
- **质量追溯**: 产品批次跟踪
- **访客管理**: 身份识别和定位
- **展览导览**: 展品信息识别
- **物流配送**: 包裹分拣和追踪

## 性能优化建议

1. **光照条件**: 保持良好的照明，避免强光反射
2. **二维码大小**: 建议至少 3x3 厘米
3. **摄像头距离**: 10-50厘米为最佳识别距离
4. **二维码质量**: 使用高纠错等级 (ERROR_CORRECT_H)
5. **背景对比**: 保持二维码与背景有明显对比

## 故障排查

### 无法打开摄像头
```bash
# 检查摄像头设备
ls /dev/video*

# 测试摄像头
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

### 无法识别二维码
- 检查二维码是否清晰
- 调整摄像头距离和角度
- 确保光照充足
- 验证二维码数据是否正确

### pyzbar 安装失败
```bash
# Ubuntu/Debian
sudo apt-get install libzbar0

# macOS
brew install zbar
```

## 扩展功能

### 添加数据库支持
可以将检测记录保存到数据库:
```python
# 示例: 使用 SQLite
import sqlite3

conn = sqlite3.connect('qr_records.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS detections (
        id INTEGER PRIMARY KEY,
        qr_id INTEGER,
        timestamp TEXT,
        data TEXT
    )
''')
```

### 添加网络通知
检测到特定二维码时发送通知:
```python
import requests

def send_notification(qr_info):
    requests.post('http://your-api.com/notify', json=qr_info)
```

## 许可证

本项目仅供学习和研究使用。

## 作者

QR Code Tracker System

## 更新日志

### v1.0.0 (2026-01-23)
- 初始版本发布
- 实现实时检测和识别
- 支持10个预设二维码
- 提供管理工具和配置系统

## ROS 2 Humble 集成（Realsense 取图 + 二维码识别）

### 环境依赖（Ubuntu 22.04 + Humble）
- ROS 2 Humble (含 `rclpy`, `cv_bridge`, `sensor_msgs`, `std_msgs`)
- 系统库：`libzbar0`
- Python库：`python3-opencv`, `python3-pyzbar`, `python3-numpy`, `python3-pil`
- 建议：`realsense2_camera` 驱动包（`ros-humble-realsense2-camera`）

快速安装示例：
```bash
sudo apt update
sudo apt install -y ros-humble-rclpy ros-humble-cv-bridge ros-humble-image-transport ros-humble-realsense2-camera \
    python3-opencv python3-pyzbar python3-numpy python3-pil libzbar0
```

### 工作空间与编译
```bash
# 创建 colcon 工作空间
mkdir -p ~/qr_ros2_ws/src
cd ~/qr_ros2_ws/src

# 将本仓库中的 ros2_qr_tracker 包放入 src（拷贝或软链接均可）
ln -s /home/xzx/QRcode/ros2_qr_tracker .

cd ..
colcon build --symlink-install
source install/setup.bash
```

### 运行步骤
1) 启动 Realsense 相机节点（示例使用彩色图像话题）：
```bash
ros2 launch realsense2_camera rs_launch.py enable_sync:=true
```
常见彩色话题：`/camera/color/image_raw`（可在 `ros2 topic list` 中确认）。

2) 启动二维码检测节点：
```bash
ros2 launch ros2_qr_tracker qr_detector.launch.py \
    image_topic:=/camera/color/image_raw \
    display:=false
```
参数说明：
- `image_topic`：订阅的图像话题（默认 `/camera/color/image_raw`）。
- `config_file`：二维码预设配置路径（默认包内 `config/qr_config.json`）。
- `display`：是否弹出 OpenCV 窗口叠加显示（默认 false；服务器/ssh 环境保持 false）。

3) 查看识别结果：
- 终端日志：匹配到的预设二维码会打印 `ID/名称/数据`。
- 话题输出：`/qr_detections`（类型 `std_msgs/String`，内容为 JSON 数组），示例：
```json
[
  {
    "data": "PRODUCT-A-12345",
    "type": "QRCODE",
    "points": [[x1,y1],[x2,y2],[x3,y3],[x4,y4]],
    "info": {"id":1,"name":"产品A","data":"PRODUCT-A-12345"},
    "timestamp": 1700000000.12,
    "frame_id": "camera_color_optical_frame"
  }
]
```

### 包结构（ROS 部分）
```
ros2_qr_tracker/
├── package.xml              # 依赖声明
├── CMakeLists.txt           # 构建入口
├── setup.py / setup.cfg     # Python 包安装
├── config/qr_config.json    # 预设二维码列表
├── launch/qr_detector.launch.py
└── ros2_qr_tracker/qr_detector_node.py  # ROS 2 节点实现
```

### 常见问题
- `Unable to find zbar shared library`：安装 `libzbar0`（已在依赖列表）。
- `cv_bridge` 相关导入错误：确认已安装 `ros-humble-cv-bridge`，并在同一 ROS 环境下 `source install/setup.bash`。
- 摄像头话题不匹配：用 `ros2 topic list` 确认 Realsense 的彩色图像话题，并通过 `image_topic:=...` 参数传入。
