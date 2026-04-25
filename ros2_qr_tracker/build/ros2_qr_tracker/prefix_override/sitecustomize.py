import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/xzx/QRcode/ros2_qr_tracker/install/ros2_qr_tracker'
