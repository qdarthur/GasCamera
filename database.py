import mysql.connector
from mysql.connector import Error
import logging
from datetime import datetime
from config import DB_CONFIG

class GasMeterDB:
    def __init__(self):
        self.connection = None
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            filename='logs/database.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
    def connect(self):
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            if self.connection.is_connected():
                logging.info("成功连接到MySQL数据库")
                return True
        except Error as e:
            logging.error(f"数据库连接失败: {e}")
            return False
            
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logging.info("数据库连接已断开")
            
    def create_tables(self):
        try:
            cursor = self.connection.cursor()
            
            create_table_query = """
            CREATE TABLE IF NOT EXISTS gas_meter_readings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                reading_value DECIMAL(10,3) NOT NULL,
                reading_date DATETIME NOT NULL,
                image_path VARCHAR(255),
                ocr_confidence DECIMAL(5,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
            cursor.execute(create_table_query)
            
            create_monthly_table_query = """
            CREATE TABLE IF NOT EXISTS monthly_usage (
                id INT AUTO_INCREMENT PRIMARY KEY,
                year INT NOT NULL,
                month INT NOT NULL,
                total_usage DECIMAL(10,3) NOT NULL,
                avg_daily_usage DECIMAL(10,3),
                days_count INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY unique_year_month (year, month)
            )
            """
            cursor.execute(create_monthly_table_query)
            
            self.connection.commit()
            logging.info("数据表创建成功")
            return True
            
        except Error as e:
            logging.error(f"创建数据表失败: {e}")
            return False
            
    def insert_reading(self, reading_value, image_path=None, ocr_confidence=None):
        try:
            cursor = self.connection.cursor()
            
            insert_query = """
            INSERT INTO gas_meter_readings (reading_value, reading_date, image_path, ocr_confidence)
            VALUES (%s, %s, %s, %s)
            """
            
            cursor.execute(insert_query, (
                reading_value,
                datetime.now(),
                image_path,
                ocr_confidence
            ))
            
            self.connection.commit()
            logging.info(f"成功插入读数: {reading_value}")
            return True
            
        except Error as e:
            logging.error(f"插入读数失败: {e}")
            return False 

    def get_readings_by_date_range(self, start_date, end_date):
        """获取指定日期范围内的读数，按时间升序返回列表[{'reading_date': dt, 'reading_value': x, 'image_path': p}]"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = (
                "SELECT reading_value, reading_date, image_path "
                "FROM gas_meter_readings "
                "WHERE reading_date >= %s AND reading_date < %s "
                "ORDER BY reading_date ASC"
            )
            cursor.execute(query, (start_date, end_date))
            rows = cursor.fetchall()
            return rows or []
        except Error as e:
            logging.error(f"查询读数失败: {e}")
            return []

    def get_monthly_usage_for_year(self, year):
        """统计某年的月度使用量：返回 [{'month': m, 'total_usage': v, 'days_count': d}]"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = (
                "SELECT MONTH(reading_date) AS month, "
                "       (MAX(reading_value) - MIN(reading_value)) AS total_usage, "
                "       COUNT(DISTINCT DATE(reading_date)) AS days_count "
                "FROM gas_meter_readings "
                "WHERE YEAR(reading_date) = %s "
                "GROUP BY MONTH(reading_date) "
                "ORDER BY month ASC"
            )
            cursor.execute(query, (year,))
            rows = cursor.fetchall()
            return rows or []
        except Error as e:
            logging.error(f"查询月度统计失败: {e}")
            return []