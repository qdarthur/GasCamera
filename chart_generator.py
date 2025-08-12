import matplotlib
matplotlib.use('Agg')  # 无头环境使用Agg后端，避免导入失败
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import logging
from config import PATHS

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

class GasMeterChartGenerator:
    def __init__(self):
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            filename='logs/chart.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
    def generate_daily_chart(self, data, year, month):
        """生成日使用量图表"""
        try:
            plt.figure(figsize=(12, 8))
            
            # 准备数据
            dates = [row['reading_date'] for row in data]
            readings = [row['reading_value'] for row in data]
            
            # 计算日使用量
            daily_usage = []
            daily_dates = []
            
            for i in range(1, len(readings)):
                usage = readings[i] - readings[i-1]
                if usage >= 0:  # 只记录正数使用量
                    daily_usage.append(usage)
                    daily_dates.append(dates[i])
                    
            if not daily_usage:
                logging.warning("没有有效的日使用量数据")
                return None
                
            # 绘制图表
            plt.plot(daily_dates, daily_usage, 'o-', linewidth=2, markersize=6)
            plt.fill_between(daily_dates, daily_usage, alpha=0.3)
            
            plt.title(f'{year}年{month}月天然气日使用量', fontsize=16, fontweight='bold')
            plt.xlabel('日期', fontsize=12)
            plt.ylabel('使用量 (m³)', fontsize=12)
            plt.grid(True, alpha=0.3)
            
            # 格式化x轴日期
            plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            plt.gca().xaxis.set_major_locator(mdates.DayLocator(interval=1))
            plt.xticks(rotation=45)
            
            # 添加数值标签
            for i, (date, usage) in enumerate(zip(daily_dates, daily_usage)):
                plt.annotate(f'{usage:.2f}', (date, usage), 
                            textcoords="offset points", xytext=(0,10), 
                            ha='center', fontsize=8)
                            
            plt.tight_layout()
            
            # 保存图表
            filename = f'daily_usage_{year}_{month:02d}.png'
            filepath = os.path.join(PATHS['charts_dir'], filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            logging.info(f"日使用量图表生成成功: {filepath}")
            return filepath
            
        except Exception as e:
            logging.error(f"生成日使用量图表失败: {e}")
            return None
            
    def generate_monthly_chart(self, monthly_data, year):
        """生成月度使用量对比图表"""
        try:
            plt.figure(figsize=(14, 8))
            
            months = []
            usages = []
            
            for month_data in monthly_data:
                if month_data:
                    months.append(month_data['month'])
                    usages.append(month_data['total_usage'])
                    
            if not months:
                logging.warning("没有月度数据")
                return None
                
            # 创建柱状图
            bars = plt.bar(months, usages, color='skyblue', edgecolor='navy', alpha=0.7)
            
            plt.title(f'{year}年天然气月度使用量', fontsize=16, fontweight='bold')
            plt.xlabel('月份', fontsize=12)
            plt.ylabel('总使用量 (m³)', fontsize=12)
            plt.grid(True, alpha=0.3)
            
            # 设置x轴刻度
            plt.xticks(months)
            
            # 添加数值标签
            for bar, usage in zip(bars, usages):
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'{usage:.1f}', ha='center', va='bottom', fontweight='bold')
                        
            plt.tight_layout()
            
            # 保存图表
            filename = f'monthly_usage_{year}.png'
            filepath = os.path.join(PATHS['charts_dir'], filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            logging.info(f"月度使用量图表生成成功: {filepath}")
            return filepath
            
        except Exception as e:
            logging.error(f"生成月度使用量图表失败: {e}")
            return None
            
    def generate_trend_chart(self, data, days=30):
        """生成使用量趋势图表"""
        try:
            plt.figure(figsize=(14, 8))
            
            # 准备数据
            dates = [row['reading_date'] for row in data]
            readings = [row['reading_value'] for row in data]
            
            # 计算累计使用量
            if len(readings) > 1:
                base_reading = readings[0]
                cumulative_usage = [reading - base_reading for reading in readings]
                
                # 绘制趋势线
                plt.plot(dates, cumulative_usage, 'o-', linewidth=2, markersize=6, color='green')
                
                # 添加趋势线
                if len(cumulative_usage) > 1:
                    z = np.polyfit(range(len(cumulative_usage)), cumulative_usage, 1)
                    p = np.poly1d(z)
                    plt.plot(dates, p(range(len(cumulative_usage))), "--", color='red', alpha=0.7)
                    
                plt.title(f'天然气使用量趋势图 (最近{days}天)', fontsize=16, fontweight='bold')
                plt.xlabel('日期', fontsize=12)
                plt.ylabel('累计使用量 (m³)', fontsize=12)
                plt.grid(True, alpha=0.3)
                
                # 格式化x轴日期
                plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
                plt.gca().xaxis.set_major_locator(mdates.DayLocator(interval=max(1, days//10)))
                plt.xticks(rotation=45)
                
                plt.tight_layout()
                
                # 保存图表
                filename = f'trend_chart_{datetime.now().strftime("%Y%m%d")}.png'
                filepath = os.path.join(PATHS['charts_dir'], filename)
                plt.savefig(filepath, dpi=300, bbox_inches='tight')
                plt.close()
                
                logging.info(f"趋势图表生成成功: {filepath}")
                return filepath
            else:
                logging.warning("数据不足，无法生成趋势图")
                return None
                
        except Exception as e:
            logging.error(f"生成趋势图表失败: {e}")
            return None
            
    def generate_summary_chart(self, data, year, month):
        """生成综合统计图表"""
        try:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle(f'{year}年{month}月天然气使用情况统计', fontsize=18, fontweight='bold')
            
            # 准备数据
            dates = [row['reading_date'] for row in data]
            readings = [row['reading_value'] for row in data]
            
            if len(readings) < 2:
                logging.warning("数据不足，无法生成综合统计图")
                return None
                
            # 1. 读数变化趋势
            ax1.plot(dates, readings, 'o-', color='blue', linewidth=2)
            ax1.set_title('天然气表读数变化')
            ax1.set_xlabel('日期')
            ax1.set_ylabel('读数 (m³)')
            ax1.grid(True, alpha=0.3)
            ax1.tick_params(axis='x', rotation=45)
            
            # 2. 日使用量分布
            daily_usage = []
            for i in range(1, len(readings)):
                usage = readings[i] - readings[i-1]
                if usage >= 0:
                    daily_usage.append(usage)
                    
            if daily_usage:
                ax2.hist(daily_usage, bins=min(10, len(daily_usage)), color='lightgreen', alpha=0.7, edgecolor='black')
                ax2.set_title('日使用量分布')
                ax2.set_xlabel('使用量 (m³)')
                ax2.set_ylabel('频次')
                ax2.grid(True, alpha=0.3)
                
            # 3. 累计使用量
            base_reading = readings[0]
            cumulative = [reading - base_reading for reading in readings]
            ax3.plot(dates, cumulative, 'o-', color='red', linewidth=2)
            ax3.set_title('累计使用量')
            ax3.set_xlabel('日期')
            ax3.set_ylabel('累计使用量 (m³)')
            ax3.grid(True, alpha=0.3)
            ax3.tick_params(axis='x', rotation=45)
            
            # 4. 使用量统计信息
            if daily_usage:
                stats_text = f"""
                统计信息:
                总使用量: {cumulative[-1]:.2f} m³
                平均日使用量: {np.mean(daily_usage):.2f} m³
                最大日使用量: {np.max(daily_usage):.2f} m³
                最小日使用量: {np.min(daily_usage):.2f} m³
                标准差: {np.std(daily_usage):.2f} m³
                """
                ax4.text(0.1, 0.5, stats_text, transform=ax4.transAxes, fontsize=12,
                         verticalalignment='center', bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue"))
                ax4.set_title('统计信息')
                ax4.axis('off')
                
            plt.tight_layout()
            
            # 保存图表
            filename = f'summary_chart_{year}_{month:02d}.png'
            filepath = os.path.join(PATHS['charts_dir'], filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            logging.info(f"综合统计图表生成成功: {filepath}")
            return filepath
            
        except Exception as e:
            logging.error(f"生成综合统计图表失败: {e}")
            return None 