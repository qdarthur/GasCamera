import pytesseract
import cv2
import re
import logging
from config import OCR_CONFIG
import numpy as np

class GasMeterOCR:
    def __init__(self):
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            filename='logs/ocr.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
    def extract_gas_meter_reading(self, image):
        """从天然气表图像中提取读数"""
        try:
            # 图像预处理
            processed_image = self.preprocess_for_ocr(image)
            
            # OCR识别
            text = pytesseract.image_to_string(
                processed_image, 
                lang=OCR_CONFIG['lang'],
                config=OCR_CONFIG['config']
            )
            
            logging.info(f"OCR识别结果: {text}")
            
            # 提取数值
            reading = self.parse_gas_meter_value(text)
            
            if reading is not None:
                logging.info(f"成功提取天然气表读数: {reading}")
                return reading, 0.8  # 返回读数和置信度
            else:
                logging.warning("未能识别出有效的天然气表读数")
                return None, 0.0
                
        except Exception as e:
            logging.error(f"OCR识别失败: {e}")
            return None, 0.0
            
    def preprocess_for_ocr(self, image):
        """为OCR优化图像预处理"""
        try:
            # 转换为灰度图
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
                
            # 调整对比度和亮度
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # 降噪
            denoised = cv2.fastNlMeansDenoising(enhanced)
            
            # 锐化
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            sharpened = cv2.filter2D(denoised, -1, kernel)
            
            # 二值化
            _, binary = cv2.threshold(sharpened, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            return binary
            
        except Exception as e:
            logging.error(f"图像预处理失败: {e}")
            return image
            
    def parse_gas_meter_value(self, text):
        """解析OCR文本，提取天然气表数值"""
        try:
            # 清理文本
            cleaned_text = re.sub(r'[^\d.]', '', text)
            
            # 查找可能的数值模式
            # 天然气表通常是3-6位数字，可能包含小数点
            patterns = [
                r'\d{3,6}',  # 3-6位数字
                r'\d{1,3}\.\d{1,3}',  # 带小数点的数值
                r'\d{2,4}',  # 2-4位数字
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, cleaned_text)
                if matches:
                    # 选择最长的匹配结果
                    best_match = max(matches, key=len)
                    
                    # 验证数值合理性
                    try:
                        value = float(best_match)
                        if 0 < value < 999999:  # 天然气表读数范围检查
                            return value
                    except ValueError:
                        continue
                        
            # 如果没有找到标准模式，尝试其他方法
            numbers = re.findall(r'\d+', text)
            if numbers:
                # 选择最长的数字串
                longest_number = max(numbers, key=len)
                if len(longest_number) >= 3:  # 至少3位数字
                    try:
                        value = float(longest_number)
                        if 0 < value < 999999:
                            return value
                    except ValueError:
                        pass
                        
            return None
            
        except Exception as e:
            logging.error(f"解析数值失败: {e}")
            return None
            
    def validate_reading(self, reading, previous_reading=None):
        """验证读数的合理性"""
        try:
            if reading is None or reading <= 0:
                return False
                
            # 检查是否在合理范围内
            if reading > 999999:
                return False
                
            # 如果有前一个读数，检查变化是否合理
            if previous_reading is not None:
                change = reading - previous_reading
                # 天然气表读数通常只会增加，变化幅度不应过大
                if change < 0 or change > 1000:  # 假设单次变化不超过1000
                    logging.warning(f"读数变化异常: {previous_reading} -> {reading}")
                    return False
                    
            return True
            
        except Exception as e:
            logging.error(f"验证读数失败: {e}")
            return False 