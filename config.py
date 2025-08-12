import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 数据库配置
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'gas_meter'),
    'port': int(os.getenv('DB_PORT', 3306))
}

# 摄像头配置（支持本地设备和网络摄像头）
CAMERA_CONFIG = {
    'device_id': int(os.getenv('CAMERA_ID', 0)),  # 本地摄像头设备ID
    'mode': os.getenv('CAMERA_MODE', 'device'),   # device | stream | snapshot（自动按URL也可）
    'url': os.getenv('CAMERA_URL', ''),           # 网络摄像头URL（RTSP/MJPEG/HTTP快照）
    'username': os.getenv('CAMERA_USERNAME', ''), # 可选，HTTP基本认证用户名
    'password': os.getenv('CAMERA_PASSWORD', ''), # 可选，HTTP基本认证密码
    'resolution': (1920, 1080),                   # 分辨率
    'interval_minutes': int(os.getenv('INTERVAL_MINUTES', 5))  # 拍照间隔（分钟）
}

# 图像识别配置
OCR_CONFIG = {
    'lang': 'chi_sim+eng',  # 识别语言：中文简体+英文
    'config': '--psm 6'  # 页面分割模式
}

# 文件路径配置
PATHS = {
    'images_dir': 'captured_images',  # 图片存储目录
    'charts_dir': 'generated_charts',  # 图表存储目录
    'logs_dir': 'logs'  # 日志目录
}

# 创建必要的目录
for path in PATHS.values():
    os.makedirs(path, exist_ok=True) 