# QRcode 项目工作原理说明

适合 OpenCV 新手的逐步说明，帮助理解两个主文件 `qr_tracker.py` 和 `qr_manager.py` 如何协同完成“预设二维码生成 + 实时检测定位 + 识别匹配”。

## 角色分工
- `qr_manager.py`：负责**配置和生成**二维码（写入 `qr_config.json`，可批量生成 PNG 图片）。
- `qr_config.json`：存放预设二维码列表，每个包含 `id/name/data/description/created_at`。
- `qr_tracker.py`：负责**读取配置并用摄像头实时检测**；识别后在画面上标出边框、角点、中心点和文本信息。

## 运行前提
- Python 依赖：`opencv-python`, `pyzbar`, `numpy`, `qrcode[pil]`, `Pillow`（`pip install -r requirements.txt`）。
- 系统依赖：`zbar` 共享库（Ubuntu/Debian 安装 `sudo apt-get install libzbar0`；macOS 安装 `brew install zbar`）。没有 `zbar` 会出现 “Unable to find zbar shared library”。

## `qr_manager.py` 工作流程
1. **读取或创建配置**：`QRCodeManager.load_config()` 读取 `qr_config.json`，缺失或格式错误则创建空配置。
2. **添加/删除/列出**：
   - `add_qrcode(qr_id, name, data, description)`：写入配置（若 ID 冲突则覆盖），并按 `id` 排序。
   - `remove_qrcode(qr_id)`：按 ID 删除。
   - `list_qrcodes()`：在终端打印当前配置。
3. **生成二维码图片**：
   - `generate_qrcode_image(qr_id, output_dir)`：用 `qrcode` 库生成单个 PNG，放到 `qr_images/`。
   - `generate_all_qrcodes()`：为配置里的所有条目生成图片。
4. **示例配置/交互模式**：
   - `python qr_manager.py --sample`：写入 10 个示例预设并可选择是否批量生成图片。
   - 无参数运行进入交互菜单，可添加/删/列/生图/保存。

## `qr_tracker.py` 工作流程（实时检测）
1. **初始化**：`QRCodeTracker.__init__` 读取 `qr_config.json`，把预设列表放到 `self.preset_qrcodes`。
2. **启动摄像头**：`start_camera(camera_id)` 打开摄像头（默认 0），设置分辨率 1280x720，打印快捷键：`q` 退出，`s` 截图。
3. **主循环**：`run(camera_id)`
   - 读取每帧 `frame`。
   - 调用 `detect_and_track(frame)` 完成检测+绘制。
   - 计算并显示 FPS 与当前检测到的二维码数量，以及预设数量。
   - 监听按键：`q` 退出，`s` 保存标注后的截图到本地。
4. **检测与匹配**：`detect_and_track(frame)`
   - 用 `pyzbar.decode(frame)` 扫描所有二维码。
   - 对每个二维码取出 `data` 与四个角点 `points`。
   - `identify_qrcode(data)`：在预设列表中按 `data` 精确匹配，命中则返回 `id/name/data`。
   - 把检测结果打包（含时间戳）并传给绘制。
5. **可视化**：`draw_qrcode_box(frame, points, qr_info, data)`
   - 把角点转成整数，绘制多边形框。
   - **颜色约定**：预设命中→绿色粗线；未预设→黄色细线。
   - 计算中心点并画红点；在左上方画黑底文本框：
     - 预设：`ID + 名称` 及 `Data` 前 30 字符。
     - 未知：标记“未识别的二维码”。
   - 在每个角点画实心圆，方便观察定位。
6. **输出日志**：在终端打印命中的预设二维码：`[时间] 识别: ID=..., 名称=..., 数据=...`。

## 典型使用顺序
1. （可选）生成示例配置和二维码图片：`python qr_manager.py --sample`
2. 确保安装 `libzbar`（否则 pyzbar 无法加载）：`sudo apt-get install libzbar0`
3. 安装 Python 依赖：`pip install -r requirements.txt`
4. 运行实时追踪：`python qr_tracker.py`
5. 将生成的 PNG 对准摄像头查看识别效果。

## 常见问题速查
- **ImportError: Unable to find zbar shared library**：未安装系统依赖 `zbar`，按上面系统依赖安装。
- **无法打开摄像头**：
  - 设备被占用或不存在；
  - 更换 `camera_id`（如 1/2）；
  - 在 Linux 检查设备 `ls /dev/video*`；
  - 权限问题（在容器/远程需映射或授权）。
- **识别率低或不稳定**：
  - 增加光照、避免反光；
  - 保证二维码清晰、尺寸≥3cm；
  - 距离 10–50cm；
  - 使用高纠错等级（示例已设 ERROR_CORRECT_H）。

## 代码入口提示
- 生成与管理：运行 `qr_manager.py`（交互或 `--sample`）。
- 实时检测：运行 `qr_tracker.py`，默认读取 `qr_config.json`。

阅读顺序建议：先看 `qr_manager.py` 理解配置格式 → 打开 `qr_config.json` 看具体数据 → 最后看 `qr_tracker.py` 的检测/绘制流程，结合摄像头实测效果。
