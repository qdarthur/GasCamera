-- 天然气表监控系统数据库初始化脚本
-- 创建数据库和表结构

-- 创建数据库
CREATE DATABASE IF NOT EXISTS gas_meter CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
USE gas_meter;

-- 创建天然气表读数记录表
CREATE TABLE IF NOT EXISTS gas_meter_readings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reading_value DECIMAL(10,3) NOT NULL COMMENT '读数数值(m³)',
    reading_date DATETIME NOT NULL COMMENT '读数时间',
    image_path VARCHAR(255) COMMENT '照片文件路径',
    ocr_confidence DECIMAL(5,2) COMMENT 'OCR识别置信度',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    INDEX idx_reading_date (reading_date),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='天然气表读数记录表';

-- 创建月度使用量统计表
CREATE TABLE IF NOT EXISTS monthly_usage (
    id INT AUTO_INCREMENT PRIMARY KEY,
    year INT NOT NULL COMMENT '年份',
    month INT NOT NULL COMMENT '月份',
    total_usage DECIMAL(10,3) NOT NULL COMMENT '月度总使用量(m³)',
    avg_daily_usage DECIMAL(10,3) COMMENT '平均日使用量(m³)',
    days_count INT COMMENT '记录天数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '记录更新时间',
    UNIQUE KEY unique_year_month (year, month),
    INDEX idx_year_month (year, month)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='月度使用量统计表';

-- 创建系统配置表
CREATE TABLE IF NOT EXISTS system_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    config_key VARCHAR(100) NOT NULL COMMENT '配置键',
    config_value TEXT COMMENT '配置值',
    description VARCHAR(255) COMMENT '配置描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY unique_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- 插入默认配置
INSERT INTO system_config (config_key, config_value, description) VALUES
('camera_interval', '5', '摄像头拍照间隔(分钟)'),
('camera_resolution_width', '1920', '摄像头分辨率宽度'),
('camera_resolution_height', '1080', '摄像头分辨率高度'),
('ocr_language', 'chi_sim+eng', 'OCR识别语言'),
('chart_generation_enabled', 'true', '是否启用图表生成'),
('data_retention_days', '365', '数据保留天数');

-- 创建用户表（可选，用于Web界面）
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    email VARCHAR(100) COMMENT '邮箱',
    role ENUM('admin', 'user', 'viewer') DEFAULT 'viewer' COMMENT '用户角色',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否激活',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    last_login DATETIME COMMENT '最后登录时间',
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- 插入默认管理员用户（密码: admin123）
INSERT INTO users (username, password_hash, email, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/5Qq8K8i', 'admin@example.com', 'admin');

-- 创建操作日志表
CREATE TABLE IF NOT EXISTS operation_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    operation_type VARCHAR(50) NOT NULL COMMENT '操作类型',
    operation_desc TEXT COMMENT '操作描述',
    user_id INT COMMENT '操作用户ID',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX idx_operation_type (operation_type),
    INDEX idx_created_at (created_at),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- 创建视图：日使用量统计
CREATE OR REPLACE VIEW daily_usage_view AS
SELECT 
    DATE(reading_date) as usage_date,
    MIN(reading_value) as start_reading,
    MAX(reading_value) as end_reading,
    MAX(reading_value) - MIN(reading_value) as daily_usage,
    COUNT(*) as reading_count
FROM gas_meter_readings 
GROUP BY DATE(reading_date)
ORDER BY usage_date DESC;

-- 创建视图：月度使用量统计
CREATE OR REPLACE VIEW monthly_usage_view AS
SELECT 
    YEAR(reading_date) as year,
    MONTH(reading_date) as month,
    MIN(reading_value) as start_reading,
    MAX(reading_value) as end_reading,
    MAX(reading_value) - MIN(reading_value) as total_usage,
    COUNT(*) as reading_count,
    COUNT(DISTINCT DATE(reading_date)) as days_count
FROM gas_meter_readings 
GROUP BY YEAR(reading_date), MONTH(reading_date)
ORDER BY year DESC, month DESC;

-- 显示创建的表
SHOW TABLES;

-- 显示表结构
DESCRIBE gas_meter_readings;
DESCRIBE monthly_usage;
DESCRIBE system_config;
DESCRIBE users;
DESCRIBE operation_logs;

-- 显示视图
SHOW FULL TABLES WHERE Table_type = 'VIEW';

print('数据库初始化完成！');
print('已创建以下表:');
print('- gas_meter_readings: 天然气表读数记录');
print('- monthly_usage: 月度使用量统计');
print('- system_config: 系统配置');
print('- users: 用户管理');
print('- operation_logs: 操作日志');
print('- daily_usage_view: 日使用量视图');
print('- monthly_usage_view: 月度使用量视图'); 