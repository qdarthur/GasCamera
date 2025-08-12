import schedule
import time
import logging
from datetime import datetime, timedelta
import os
import sys

from config import CAMERA_CONFIG, PATHS
from camera import GasMeterCamera
from ocr_reader import GasMeterOCR
from database import GasMeterDB
from chart_generator import GasMeterChartGenerator

class GasMeterMonitor:
    def __init__(self):
        self.setup_logging()
        self.camera = GasMeterCamera()
        self.ocr = GasMeterOCR()
        self.db = GasMeterDB()
        self.chart_generator = GasMeterChartGenerator()
        self.last_reading = None
        
    def setup_logging(self):
        """设置主程序日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/main.log', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
    def initialize_system(self):
        """初始化系统"""
        try:
            logging.info("开始初始化天然气表监控系统...")
            
            # 连接数据库
            if not self.db.connect():
                logging.error("数据库连接失败，系统初始化失败")
                return False
                
            # 创建数据表
            if not self.db.create_tables():
                logging.error("数据表创建失败，系统初始化失败")
                return False
                
            # 打开摄像头
            if not self.camera.open_camera():
                logging.error("摄像头打开失败，系统初始化失败")
                return False
                
            logging.info("系统初始化成功")
            return True
            
        except Exception as e:
            logging.error(f"系统初始化失败: {e}")
            return False
            
    def capture_and_process(self):
        """拍照并处理天然气表读数"""
        try:
            logging.info("开始拍照和处理...")
            
            # 拍照
            image_path, image = self.camera.capture_image()
            if not image_path or image is None:
                logging.error("拍照失败")
                return False
                
            # OCR识别
            reading, confidence = self.ocr.extract_gas_meter_reading(image)
            if reading is None:
                logging.error("OCR识别失败")
                return False
                
            # 验证读数合理性
            if not self.ocr.validate_reading(reading, self.last_reading):
                logging.warning(f"读数验证失败: {reading}")
                return False
                
            # 保存到数据库
            if self.db.insert_reading(reading, image_path, confidence):
                self.last_reading = reading
                logging.info(f"成功记录读数: {reading} m³")
                
                # 生成图表
                self.generate_charts()
                return True
            else:
                logging.error("数据库保存失败")
                return False
                
        except Exception as e:
            logging.error(f"拍照处理过程失败: {e}")
            return False
            
    def generate_charts(self):
        """生成各种图表"""
        try:
            current_time = datetime.now()
            year = current_time.year
            month = current_time.month
            
            # 获取本月数据区间 [start, next_month)
            start_date = datetime(year, month, 1)
            next_month = (start_date.replace(day=28) + timedelta(days=4)).replace(day=1)
            end_date = next_month

            # 读取本月读数
            readings = self.db.get_readings_by_date_range(start_date, end_date)

            # 生成本月每日使用量图表与综合图表
            if readings and len(readings) >= 2:
                daily_path = self.chart_generator.generate_daily_chart(readings, year, month)
                summary_path = self.chart_generator.generate_summary_chart(readings, year, month)
                logging.info(f"本月图表: 日用 {daily_path}, 综合 {summary_path}")
            else:
                logging.info("本月数据不足，跳过日/综合图表生成")

            # 生成年度月度对比图表
            monthly_stats = self.db.get_monthly_usage_for_year(year)
            if monthly_stats:
                monthly_path = self.chart_generator.generate_monthly_chart(monthly_stats, year)
                logging.info(f"年度月度图表: {monthly_path}")
            else:
                logging.info("年度月度数据不足，跳过月度图表生成")

            # 生成最近30天趋势图
            last_30_days_start = current_time - timedelta(days=30)
            last_30 = self.db.get_readings_by_date_range(last_30_days_start, current_time + timedelta(days=1))
            if last_30 and len(last_30) >= 2:
                trend_path = self.chart_generator.generate_trend_chart(last_30, days=30)
                logging.info(f"趋势图: {trend_path}")
            else:
                logging.info("近30天数据不足，跳过趋势图生成")

            logging.info("图表生成完成")
            
        except Exception as e:
            logging.error(f"图表生成失败: {e}")
            
    def cleanup(self):
        """清理资源"""
        try:
            logging.info("开始清理系统资源...")
            self.camera.close_camera()
            self.db.disconnect()
            logging.info("系统资源清理完成")
            
        except Exception as e:
            logging.error(f"资源清理失败: {e}")
            
    def run(self):
        """运行主程序"""
        try:
            if not self.initialize_system():
                logging.error("系统初始化失败，程序退出")
                return
                
            logging.info("天然气表监控系统启动成功")
            logging.info(f"拍照间隔: {CAMERA_CONFIG['interval_minutes']} 分钟")
            
            # 设置定时任务
            schedule.every(CAMERA_CONFIG['interval_minutes']).minutes.do(self.capture_and_process)
            
            # 立即执行一次
            self.capture_and_process()
            
            # 主循环
            while True:
                schedule.run_pending()
                time.sleep(1)
                
        except KeyboardInterrupt:
            logging.info("收到中断信号，程序正在退出...")
        except Exception as e:
            logging.error(f"程序运行异常: {e}")
        finally:
            self.cleanup()
            logging.info("程序已退出")

def main():
    """主函数"""
    monitor = GasMeterMonitor()
    monitor.run()

if __name__ == "__main__":
    main() 