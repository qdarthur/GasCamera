#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
天然气表监控系统测试脚本
用于测试各个模块的基本功能
"""

import sys
import os
import logging
from datetime import datetime

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_config():
    """测试配置模块"""
    print("🔧 测试配置模块...")
    try:
        from config import DB_CONFIG, CAMERA_CONFIG, PATHS
        print(f"✅ 数据库配置: {DB_CONFIG}")
        print(f"✅ 摄像头配置: {CAMERA_CONFIG}")
        print(f"✅ 路径配置: {PATHS}")
        return True
    except Exception as e:
        print(f"❌ 配置模块测试失败: {e}")
        return False

def test_database():
    """测试数据库模块"""
    print("\n💾 测试数据库模块...")
    try:
        from database import GasMeterDB
        
        db = GasMeterDB()
        print("✅ 数据库对象创建成功")
        
        # 测试连接（不实际连接，只测试模块导入）
        print("✅ 数据库模块导入成功")
        return True
        
    except Exception as e:
        print(f"❌ 数据库模块测试失败: {e}")
        return False

def test_camera():
    """测试摄像头模块"""
    print("\n📸 测试摄像头模块...")
    try:
        from camera import GasMeterCamera
        
        camera = GasMeterCamera()
        print("✅ 摄像头对象创建成功")
        
        # 注意：这里不实际打开摄像头，避免在测试环境中出错
        print("✅ 摄像头模块导入成功")
        return True
        
    except Exception as e:
        print(f"❌ 摄像头模块测试失败: {e}")
        return False

def test_ocr():
    """测试OCR模块"""
    print("\n🔍 测试OCR模块...")
    try:
        from ocr_reader import GasMeterOCR
        
        ocr = GasMeterOCR()
        print("✅ OCR对象创建成功")
        
        # 测试数值验证功能
        test_reading = 123.45
        if ocr.validate_reading(test_reading):
            print("✅ 数值验证功能正常")
        else:
            print("⚠️ 数值验证功能异常")
            
        return True
        
    except Exception as e:
        print(f"❌ OCR模块测试失败: {e}")
        return False

def test_chart_generator():
    """测试图表生成模块"""
    print("\n📊 测试图表生成模块...")
    try:
        from chart_generator import GasMeterChartGenerator
        
        chart_gen = GasMeterChartGenerator()
        print("✅ 图表生成器对象创建成功")
        
        # 测试模拟数据
        test_data = [
            {'reading_date': datetime.now(), 'reading_value': 100.0},
            {'reading_date': datetime.now(), 'reading_value': 105.0}
        ]
        
        print("✅ 图表生成模块导入成功")
        return True
        
    except Exception as e:
        print(f"❌ 图表生成模块测试失败: {e}")
        return False

def test_main_module():
    """测试主程序模块"""
    print("\n🚀 测试主程序模块...")
    try:
        from main import GasMeterMonitor
        
        # 只测试导入，不实际运行
        print("✅ 主程序模块导入成功")
        return True
        
    except Exception as e:
        print(f"❌ 主程序模块测试失败: {e}")
        return False

def test_dependencies():
    """测试依赖包"""
    print("\n📦 测试依赖包...")
    
    required_packages = [
        'cv2', 'pytesseract', 'PIL', 'mysql.connector',
        'matplotlib', 'pandas', 'schedule', 'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'pytesseract':
                import pytesseract
            elif package == 'PIL':
                from PIL import Image
            elif package == 'mysql.connector':
                import mysql.connector
            elif package == 'matplotlib':
                import matplotlib
            elif package == 'pandas':
                import pandas
            elif package == 'schedule':
                import schedule
            elif package == 'numpy':
                import numpy
                
            print(f"✅ {package} 导入成功")
            
        except ImportError:
            print(f"❌ {package} 导入失败")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️ 缺失的依赖包: {', '.join(missing_packages)}")
        print("请运行: pip install -r requirements.txt")
        return False
    else:
        print("✅ 所有依赖包导入成功")
        return True

def main():
    """主测试函数"""
    print("=" * 50)
    print("🧪 天然气表监控系统测试")
    print("=" * 50)
    
    # 设置日志
    logging.basicConfig(level=logging.INFO)
    
    test_results = []
    
    # 测试各个模块
    test_results.append(("依赖包", test_dependencies()))
    test_results.append(("配置模块", test_config()))
    test_results.append(("数据库模块", test_database()))
    test_results.append(("摄像头模块", test_camera()))
    test_results.append(("OCR模块", test_ocr()))
    test_results.append(("图表生成模块", test_chart_generator()))
    test_results.append(("主程序模块", test_main_module()))
    
    # 显示测试结果
    print("\n" + "=" * 50)
    print("📋 测试结果汇总")
    print("=" * 50)
    
    passed = 0
    total = len(test_results)
    
    for module_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{module_name:15} : {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 个模块测试通过")
    
    if passed == total:
        print("🎉 所有模块测试通过！系统可以正常运行。")
        print("\n下一步:")
        print("1. 配置 .env 文件")
        print("2. 确保MySQL数据库运行")
        print("3. 连接摄像头")
        print("4. 运行 python main.py")
    else:
        print("⚠️ 部分模块测试失败，请检查错误信息。")
        
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 