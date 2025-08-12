import cv2
import os
from datetime import datetime
from config import CAMERA_CONFIG, PATHS
import logging
import numpy as np
import requests

class GasMeterCamera:
    def __init__(self):
        self.camera = None
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            filename='logs/camera.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
    def open_camera(self):
        """打开摄像头（本地或网络流）"""
        try:
            mode = (CAMERA_CONFIG.get('mode') or 'device').lower()
            url = (CAMERA_CONFIG.get('url') or '').strip()

            # 如果提供URL且模式非snapshot，则按流方式打开
            if mode in ['stream', 'device']:
                if mode == 'stream' and url:
                    self.camera = cv2.VideoCapture(url)
                else:
                    self.camera = cv2.VideoCapture(CAMERA_CONFIG['device_id'])

                if not self.camera or not self.camera.isOpened():
                    logging.error("无法打开摄像头流/设备")
                    return False

                # 设置分辨率（若驱动支持）
                self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_CONFIG['resolution'][0])
                self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_CONFIG['resolution'][1])

                logging.info("摄像头打开成功（%s）", '网络流' if mode == 'stream' else '本地设备')
                return True

            elif mode == 'snapshot':
                # 快照模式无需打开VideoCapture
                if not url:
                    logging.error("snapshot模式需要提供 CAMERA_URL")
                    return False
                logging.info("使用HTTP快照模式，无需打开摄像头设备")
                return True

            else:
                logging.error("未知摄像头模式: %s", mode)
                return False

        except Exception as e:
            logging.error(f"打开摄像头失败: {e}")
            return False
            
    def close_camera(self):
        """关闭摄像头"""
        if self.camera:
            self.camera.release()
            logging.info("摄像头已关闭")
            
    def capture_image(self):
        """拍摄天然气表照片（支持本地、网络流、HTTP快照）"""
        try:
            mode = (CAMERA_CONFIG.get('mode') or 'device').lower()
            url = (CAMERA_CONFIG.get('url') or '').strip()

            frame = None

            if mode == 'snapshot' and url:
                frame = self._fetch_snapshot(url)
                if frame is None:
                    logging.error("从快照URL获取图像失败")
                    return None, None
            else:
                if not self.camera or not self.camera.isOpened():
                    if not self.open_camera():
                        return None, None

                # 等待摄像头稳定
                for _ in range(5):
                    ret, temp = self.camera.read()
                    if not ret:
                        continue

                # 拍照
                ret, frame = self.camera.read()
                if not ret or frame is None:
                    logging.error("拍照失败")
                    return None, None

            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"gas_meter_{timestamp}.jpg"
            filepath = os.path.join(PATHS['images_dir'], filename)

            # 保存图片
            cv2.imwrite(filepath, frame)
            logging.info(f"照片保存成功: {filepath}")

            return filepath, frame

        except Exception as e:
            logging.error(f"拍照失败: {e}")
            return None, None

    def _fetch_snapshot(self, url: str):
        """从HTTP快照URL获取单帧图像"""
        try:
            auth = None
            if CAMERA_CONFIG.get('username') and CAMERA_CONFIG.get('password'):
                auth = (CAMERA_CONFIG['username'], CAMERA_CONFIG['password'])
            resp = requests.get(url, auth=auth, timeout=10)
            if resp.status_code != 200:
                logging.error("HTTP快照返回状态码: %s", resp.status_code)
                return None
            data = np.frombuffer(resp.content, dtype=np.uint8)
            frame = cv2.imdecode(data, cv2.IMREAD_COLOR)
            return frame
        except Exception as e:
            logging.error("获取HTTP快照失败: %s", e)
            return None
            
    def preprocess_image(self, image):
        """图像预处理，提高OCR识别率"""
        try:
            # 转换为灰度图
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # 高斯模糊去噪
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # 自适应阈值处理
            thresh = cv2.adaptiveThreshold(
                blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # 形态学操作，去除小噪点
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            return cleaned
            
        except Exception as e:
            logging.error(f"图像预处理失败: {e}")
            return image 