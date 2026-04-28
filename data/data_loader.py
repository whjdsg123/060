import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta


def load_traffic_data(file_path):
    """
    加载交通流量数据
    
    参数:
    file_path: 数据文件路径
    
    返回:
    pandas DataFrame: 包含交通流量数据的数据框
    """
    try:
        # 尝试读取CSV文件
        df = pd.read_csv(file_path)
        
        # 确保时间列是datetime类型
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        elif 'time' in df.columns:
            df['time'] = pd.to_datetime(df['time'])
        
        return df
    except Exception as e:
        raise Exception(f"无法加载数据: {str(e)}")


def generate_synthetic_data(num_intersections=5, num_days=30, time_interval=5, start_date='2024-01-01'):
    """
    生成合成交通流量数据
    
    参数:
    num_intersections: 路口数量
    num_days: 数据天数
    time_interval: 时间间隔（分钟）
    start_date: 开始日期
    
    返回:
    pandas DataFrame: 包含合成交通流量数据的数据框
    """
    # 计算总时间步数
    steps_per_day = int(24 * 60 / time_interval)
    total_steps = steps_per_day * num_days
    
    # 生成时间戳
    start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
    timestamps = [start_datetime + timedelta(minutes=i * time_interval) for i in range(total_steps)]
    
    # 创建数据框
    data = []
    
    for intersection_id in range(num_intersections):
        # 为每个路口生成不同的流量模式
        base_flow = 50 + intersection_id * 20  # 基础流量
        
        for step, timestamp in enumerate(timestamps):
            # 提取时间特征
            hour = timestamp.hour
            minute = timestamp.minute
            day_of_week = timestamp.weekday()  # 0=周一, 6=周日
            
            # 计算高峰时段因子
            # 早高峰: 7:00-9:00
            # 晚高峰: 17:00-19:00
            morning_peak = 1.5 if 7 <= hour < 9 else 1.0
            evening_peak = 1.5 if 17 <= hour < 19 else 1.0
            peak_factor = morning_peak * evening_peak
            
            # 工作日因子（周末流量较低）
            weekday_factor = 1.0 if day_of_week < 5 else 0.7
            
            # 随机噪声
            noise = np.random.normal(0, 0.1)
            
            # 计算流量
            flow = int(base_flow * peak_factor * weekday_factor * (1 + noise))
            flow = max(0, flow)  # 确保流量非负
            
            # 计算排队长度（与流量相关）
            queue_length = int(flow * 0.1 * (1 + np.random.normal(0, 0.2)))
            queue_length = max(0, queue_length)
            
            # 添加到数据列表
            data.append({
                'intersection_id': f'intersection_{intersection_id + 1}',
                'timestamp': timestamp,
                'flow': flow,
                'queue_length': queue_length,
                'hour': hour,
                'minute': minute,
                'day_of_week': day_of_week,
                'is_weekend': 1 if day_of_week >= 5 else 0,
                'is_morning_peak': 1 if 7 <= hour < 9 else 0,
                'is_evening_peak': 1 if 17 <= hour < 19 else 0
            })
    
    # 转换为数据框
    df = pd.DataFrame(data)
    
    return df


def save_data(df, file_path):
    """
    保存数据到CSV文件
    
    参数:
    df: pandas DataFrame
    file_path: 保存路径
    """
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # 保存数据
        df.to_csv(file_path, index=False)
        print(f"数据已保存到: {file_path}")
    except Exception as e:
        raise Exception(f"无法保存数据: {str(e)}")


def get_intersection_data(df, intersection_id):
    """
    获取指定路口的数据
    
    参数:
    df: pandas DataFrame
    intersection_id: 路口ID
    
    返回:
    pandas DataFrame: 指定路口的数据
    """
    return df[df['intersection_id'] == intersection_id].sort_values('timestamp')


def aggregate_by_time(df, time_interval='15T'):
    """
    按时间间隔聚合数据
    
    参数:
    df: pandas DataFrame
    time_interval: 时间间隔，如 '5T' (5分钟), '15T' (15分钟), '1H' (1小时)
    
    返回:
    pandas DataFrame: 聚合后的数据
    """
    # 确保时间列存在
    if 'timestamp' not in df.columns:
        raise ValueError("数据框中缺少'timestamp'列")
    
    # 设置时间索引
    df = df.set_index('timestamp')
    
    # 按路口和时间间隔聚合
    aggregated = df.groupby([
        'intersection_id',
        pd.Grouper(freq=time_interval)
    ]).agg({
        'flow': ['mean', 'sum', 'max', 'min'],
        'queue_length': ['mean', 'sum', 'max', 'min']
    }).reset_index()
    
    # 展平列名
    aggregated.columns = ['_'.join(col).strip() if col[1] else col[0] for col in aggregated.columns.values]
    
    return aggregated


if __name__ == "__main__":
    # 测试数据生成功能
    print("生成合成交通流量数据...")
    synthetic_data = generate_synthetic_data(
        num_intersections=5,
        num_days=30,
        time_interval=5,
        start_date='2024-01-01'
    )
    
    print(f"生成数据形状: {synthetic_data.shape}")
    print(f"数据列: {synthetic_data.columns.tolist()}")
    print(f"前5行数据:")
    print(synthetic_data.head())
    
    # 保存数据
    save_path = os.path.join(os.path.dirname(__file__), 'synthetic_traffic_data.csv')
    save_data(synthetic_data, save_path)
    
    print("数据生成和保存完成!")
