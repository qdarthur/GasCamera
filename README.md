# 天然气表监控系统

这是一个自动化的天然气表监控系统，能够定时拍照、识别读数、存储数据并生成使用量图表。

## 功能特点

- 📸 **自动拍照**: 每5分钟自动拍摄天然气表照片
- 🔍 **智能识别**: 使用OCR技术自动识别表上数值
- 💾 **数据存储**: 将读数保存到MySQL数据库
- 📊 **图表生成**: 自动生成日、月、年使用量图表
- 🕒 **定时运行**: 支持系统常驻运行
- 📝 **详细日志**: 完整的操作日志记录

## 系统要求

- Python 3.7+
- MySQL 5.7+
- 网络摄像头
- Windows 10/11 (推荐)

## 安装步骤

### 1. 克隆项目
```bash
git clone <项目地址>
cd 树莓派
```

### 2. 安装Python依赖
```bash
pip install -r requirements.txt
```

### 3. 安装Tesseract OCR
- 下载并安装 [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
- 确保安装中文语言包
- 将Tesseract添加到系统PATH

### 4. 配置数据库
- 创建MySQL数据库
- 复制 `env_example.txt` 为 `.env`
- 修改数据库连接信息

### 5. 配置摄像头
- 确保摄像头正常工作
- 调整摄像头位置对准天然气表
- 支持本地设备或网络摄像头：
  - 本地：设置 `CAMERA_ID=0`，`CAMERA_MODE=device`（默认）
  - 网络流：设置 `CAMERA_MODE=stream`，并配置 `CAMERA_URL`（RTSP/MJPEG）
  - 快照URL：设置 `CAMERA_MODE=snapshot`，并配置 `CAMERA_URL`（HTTP JPEG快照）

## 配置说明

### 环境变量配置
复制 `env_example.txt` 为 `.env` 并修改以下配置：

```env
# 数据库配置
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=gas_meter
DB_PORT=3306

# 摄像头配置（选择一种方式）
# 本地摄像头
CAMERA_MODE=device
CAMERA_ID=0

# 网络摄像头（按需选择其一）
# CAMERA_MODE=stream
# CAMERA_URL=rtsp://192.168.1.10:554/stream1
# 或
# CAMERA_MODE=snapshot
# CAMERA_URL=http://192.168.1.10/snapshot.jpg

# 可选：HTTP基本认证（针对snapshot）
# CAMERA_USERNAME=admin
# CAMERA_PASSWORD=123456

INTERVAL_MINUTES=5

# 图像识别配置
OCR_LANG=chi_sim+eng
```

### 摄像头设置
- `CAMERA_ID`: 摄像头设备ID，通常为0
- `INTERVAL_MINUTES`: 拍照间隔时间（分钟）
- `RESOLUTION`: 拍照分辨率

## 使用方法

### 启动程序
```bash
# 方法1: 直接运行
python main.py

# 方法2: 使用启动脚本
start.bat
```

### 程序功能
1. **自动初始化**: 连接数据库、打开摄像头
2. **定时拍照**: 按设定间隔自动拍照
3. **OCR识别**: 识别照片中的天然气表数值
4. **数据存储**: 将读数保存到数据库
5. **图表生成**: 生成各种统计图表

## 目录结构

```
树莓派/
├── main.py              # 主程序
├── config.py            # 配置文件
├── camera.py            # 摄像头控制
├── ocr_reader.py        # OCR识别
├── database.py          # 数据库操作
├── chart_generator.py   # 图表生成
├── requirements.txt     # Python依赖
├── env_example.txt     # 环境变量示例
├── start.bat           # Windows启动脚本
├── README.md           # 说明文档
├── captured_images/    # 拍摄的照片
├── generated_charts/   # 生成的图表
└── logs/               # 日志文件
```

## 数据库结构

### gas_meter_readings 表
- `id`: 主键
- `reading_value`: 读数数值
- `reading_date`: 读数时间
- `image_path`: 照片路径
- `ocr_confidence`: OCR置信度
- `created_at`: 创建时间

### monthly_usage 表
- `id`: 主键
- `year`: 年份
- `month`: 月份
- `total_usage`: 月度总使用量
- `avg_daily_usage`: 平均日使用量
- `days_count`: 记录天数

## 图表类型

1. **日使用量图表**: 显示每日天然气使用量
2. **月度对比图表**: 对比不同月份的使用量
3. **趋势分析图表**: 分析使用量变化趋势
4. **综合统计图表**: 包含多种统计信息的综合图表

## 故障排除

### 常见问题

1. **摄像头无法打开**
   - 检查摄像头是否被其他程序占用
   - 确认摄像头驱动正常
   - 修改 `CAMERA_ID` 参数

2. **OCR识别失败**
   - 检查Tesseract是否正确安装
   - 确认中文语言包已安装
   - 调整摄像头位置和角度

3. **数据库连接失败**
   - 检查MySQL服务是否运行
   - 确认数据库连接信息正确
   - 检查防火墙设置

4. **程序无法启动**
   - 检查Python版本是否符合要求
   - 确认所有依赖包已安装
   - 查看错误日志

### 日志文件
- `logs/main.log`: 主程序日志
- `logs/camera.log`: 摄像头操作日志
- `logs/ocr.log`: OCR识别日志
- `logs/database.log`: 数据库操作日志
- `logs/chart.log`: 图表生成日志

## 开发说明

### 模块说明
- `GasMeterCamera`: 摄像头控制和图像采集
- `GasMeterOCR`: OCR文字识别和数值提取
- `GasMeterDB`: 数据库连接和操作
- `GasMeterChartGenerator`: 图表生成和可视化
- `GasMeterMonitor`: 主控制逻辑

### 扩展功能
- 支持多种天然气表类型
- 添加异常检测和报警
- 集成Web界面
- 支持多摄像头监控
- 添加数据导出功能

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 联系方式

如有问题或建议，请提交Issue或联系开发者。 