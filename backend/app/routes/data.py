#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据API路由模块

这个模块提供数据管理相关的API端点，包括数据生成、加载和预处理。
"""

import os
import sys

# 确保项目根目录在Python路径中
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(_current_dir))))

if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from flask import Blueprint, jsonify, request
import numpy as np
import pandas as pd

# 导入数据模块
try:
    from data.data_loader import load_traffic_data, generate_synthetic_data, save_data
    from data.preprocessing import normalize_data, create_sequences, split_data
except ImportError as e:
    print(f"警告: 无法导入数据模块: {e}")
    print("将使用模拟数据进行演示")
    
    # 创建模拟数据函数
    def generate_synthetic_data(num_intersections=5, num_days=30, 
                                  time_interval=5, start_date='2024-01-01'):
        """模拟生成合成交通数据"""
        steps_per_day = int(24 * 60 / time_interval)
        total_steps = steps_per_day * num_days
        
        data = []
        for step in range(total_steps):
            for intersection in range(num_intersections):
                # 模拟流量数据
                hour = (step * time_interval) // 60 % 24
                is_morning_peak = 7 <= hour < 9
                is_evening_peak = 17 <= hour < 19
                
                base_flow = 500 + intersection * 100
                peak_factor = 1.5 if is_morning_peak or is_evening_peak else 1.0
                flow = int(base_flow * peak_factor * (0.8 + np.random.rand() * 0.4))
                
                data.append({
                    'intersection_id': f'intersection_{intersection + 1}',
                    'timestamp': pd.Timestamp(start_date) + pd.Timedelta(minutes=step * time_interval),
                    'flow': flow,
                    'queue_length': int(flow * 0.01 * (0.8 + np.random.rand() * 0.4)),
                    'hour': hour,
                    'is_peak': 1 if is_morning_peak or is_evening_peak else 0
                })
        
        return pd.DataFrame(data)
    
    def save_data(df, file_path):
        """模拟保存数据"""
        print(f"模拟保存数据到: {file_path}")
        print(f"数据量: {len(df)} 条记录")
        return True
    
    def load_traffic_data(file_path):
        """模拟加载数据"""
        print(f"模拟加载数据从: {file_path}")
        return generate_synthetic_data()
    
    def normalize_data(df, target_column='flow', method='minmax'):
        """模拟数据归一化"""
        from sklearn.preprocessing import MinMaxScaler
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        scaler = MinMaxScaler()
        
        normalized = df.copy()
        normalized[numeric_cols] = scaler.fit_transform(df[numeric_cols])
        
        return normalized, scaler
    
    def create_sequences(data, time_steps=60, prediction_horizon=15, target_column='flow'):
        """模拟创建时间序列"""
        if isinstance(data, pd.DataFrame):
            data = data.select_dtypes(include=[np.number]).values
        
        X, y = [], []
        for i in range(time_steps, len(data) - prediction_horizon + 1):
            X.append(data[i-time_steps:i, :])
            y.append(data[i:i+prediction_horizon, 0])
        
        return np.array(X), np.array(y)
    
    def split_data(X, y, test_size=0.2, validation_size=0.1, shuffle=False):
        """模拟划分数据集"""
        if shuffle:
            from sklearn.model_selection import train_test_split
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size)
            X_train, X_val, y_train, y_val = train_test_split(X_train, y_train, test_size=validation_size)
        else:
            # 按时间顺序划分
            split_idx = int(len(X) * (1 - test_size))
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # 划分验证集
            val_split_idx = int(len(X_train) * (1 - validation_size))
            X_train, X_val = X_train[:val_split_idx], X_train[val_split_idx:]
            y_train, y_val = y_train[:val_split_idx], y_train[val_split_idx:]
        
        return X_train, X_val, X_test, y_train, y_val, y_test


data_bp = Blueprint('data', __name__)


@data_bp.route('/health', methods=['GET'])
def health():
    """
    健康检查端点
    
    返回:
        JSON响应，包含服务状态
    """
    return jsonify({
        'status': 'ok',
        'message': 'Data service is running',
        'service': 'traffic-data-management',
        'version': '1.0.0'
    })


@data_bp.route('/generate', methods=['POST'])
def generate_data():
    """
    生成合成交通数据端点
    
    请求体:
        {
            "num_intersections": 5,      // 路口数量（可选，默认5）
            "num_days": 30,             // 数据天数（可选，默认30）
            "time_interval": 5,         // 时间间隔（分钟，可选，默认5）
            "start_date": "2024-01-01", // 开始日期（可选）
            "save_to_file": true        // 是否保存到文件（可选，默认true）
        }
    
    返回:
        JSON响应，包含生成的数据信息
    """
    try:
        data = request.get_json() or {}
        
        # 提取参数
        num_intersections = data.get('num_intersections', 5)
        num_days = data.get('num_days', 30)
        time_interval = data.get('time_interval', 5)
        start_date = data.get('start_date', '2024-01-01')
        save_to_file = data.get('save_to_file', True)
        
        # 验证参数
        if num_intersections < 1 or num_intersections > 100:
            return jsonify({
                'error': 'Invalid num_intersections',
                'message': '路口数量应在1到100之间'
            }), 400
        
        if num_days < 1 or num_days > 365:
            return jsonify({
                'error': 'Invalid num_days',
                'message': '天数应在1到365之间'
            }), 400
        
        # 生成合成数据
        synthetic_data = generate_synthetic_data(
            num_intersections=num_intersections,
            num_days=num_days,
            time_interval=time_interval,
            start_date=start_date
        )
        
        # 计算数据统计
        total_records = len(synthetic_data)
        intersections = synthetic_data['intersection_id'].unique().tolist()
        
        # 生成每个路口的统计
        intersection_stats = []
        for intersection_id in intersections:
            intersection_data = synthetic_data[synthetic_data['intersection_id'] == intersection_id]
            intersection_stats.append({
                'intersection_id': intersection_id,
                'record_count': len(intersection_data),
                'avg_flow': float(intersection_data['flow'].mean()),
                'max_flow': int(intersection_data['flow'].max()),
                'min_flow': int(intersection_data['flow'].min()),
                'avg_queue': float(intersection_data['queue_length'].mean())
            })
        
        # 保存数据（如果需要）
        save_path = None
        if save_to_file:
            save_dir = os.path.join(_project_root, 'data')
            os.makedirs(save_dir, exist_ok=True)
            
            timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
            save_path = os.path.join(save_dir, f'synthetic_traffic_{timestamp}.csv')
            save_data(synthetic_data, save_path)
        
        # 构建响应
        result = {
            'message': 'Synthetic data generated successfully',
            'parameters': {
                'num_intersections': num_intersections,
                'num_days': num_days,
                'time_interval_minutes': time_interval,
                'start_date': start_date
            },
            'summary': {
                'total_records': total_records,
                'intersections': intersections,
                'date_range': {
                    'start': synthetic_data['timestamp'].min().isoformat(),
                    'end': synthetic_data['timestamp'].max().isoformat()
                }
            },
            'intersection_stats': intersection_stats,
            'sample_data': synthetic_data.head(10).to_dict(orient='records'),
            'save_path': save_path,
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '数据生成过程中发生错误'
        }), 500


@data_bp.route('/load', methods=['POST'])
def load_data():
    """
    加载交通数据端点
    
    请求体:
        {
            "file_path": "data/synthetic_traffic.csv",  // 数据文件路径（可选）
            "intersection_id": "intersection_1",       // 过滤特定路口（可选）
            "start_time": "2024-01-01 00:00:00",     // 开始时间（可选）
            "end_time": "2024-01-31 23:59:59",       // 结束时间（可选）
            "limit": 1000                              // 限制返回记录数（可选）
        }
    
    返回:
        JSON响应，包含加载的数据
    """
    try:
        data = request.get_json() or {}
        
        file_path = data.get('file_path')
        intersection_id = data.get('intersection_id')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        limit = data.get('limit')
        
        # 如果没有提供文件路径，使用默认数据或生成临时数据
        if file_path:
            if not os.path.exists(file_path):
                return jsonify({
                    'error': 'File not found',
                    'message': f'文件不存在: {file_path}'
                }), 404
            traffic_data = load_traffic_data(file_path)
        else:
            # 生成临时数据
            traffic_data = generate_synthetic_data(
                num_intersections=5,
                num_days=7,
                time_interval=5
            )
        
        # 应用过滤条件
        if intersection_id:
            traffic_data = traffic_data[traffic_data['intersection_id'] == intersection_id]
        
        if start_time:
            traffic_data = traffic_data[traffic_data['timestamp'] >= pd.Timestamp(start_time)]
        
        if end_time:
            traffic_data = traffic_data[traffic_data['timestamp'] <= pd.Timestamp(end_time)]
        
        # 限制返回记录数
        if limit and limit > 0:
            traffic_data = traffic_data.head(limit)
        
        # 计算数据统计
        stats = {
            'total_records': len(traffic_data),
            'columns': list(traffic_data.columns),
            'intersections': traffic_data['intersection_id'].unique().tolist() if 'intersection_id' in traffic_data.columns else [],
            'date_range': {
                'start': traffic_data['timestamp'].min().isoformat() if 'timestamp' in traffic_data.columns else None,
                'end': traffic_data['timestamp'].max().isoformat() if 'timestamp' in traffic_data.columns else None
            }
        }
        
        # 构建响应
        result = {
            'message': 'Data loaded successfully',
            'file_path': file_path,
            'filters': {
                'intersection_id': intersection_id,
                'start_time': start_time,
                'end_time': end_time,
                'limit': limit
            },
            'statistics': stats,
            'sample_data': traffic_data.head(20).to_dict(orient='records'),
            'data_types': {col: str(dtype) for col, dtype in traffic_data.dtypes.items()},
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '数据加载过程中发生错误'
        }), 500


@data_bp.route('/preprocess', methods=['POST'])
def preprocess_data():
    """
    数据预处理端点
    
    请求体:
        {
            "raw_data": [...],              // 原始数据（DataFrame的字典格式）
            "target_column": "flow",        // 目标列名（可选，默认flow）
            "time_steps": 60,               // 输入时间步长（可选，默认60）
            "prediction_horizon": 15,       // 预测时间步长（可选，默认15）
            "test_size": 0.2,               // 测试集比例（可选，默认0.2）
            "validation_size": 0.1,         // 验证集比例（可选，默认0.1）
            "shuffle": false                // 是否打乱数据（可选，默认false）
        }
    
    返回:
        JSON响应，包含预处理结果
    """
    try:
        data = request.get_json()
        
        if not data or 'raw_data' not in data:
            return jsonify({
                'error': 'Missing raw_data parameter',
                'message': '请提供原始数据'
            }), 400
        
        raw_data = pd.DataFrame(data['raw_data'])
        target_column = data.get('target_column', 'flow')
        time_steps = data.get('time_steps', 60)
        prediction_horizon = data.get('prediction_horizon', 15)
        test_size = data.get('test_size', 0.2)
        validation_size = data.get('validation_size', 0.1)
        shuffle = data.get('shuffle', False)
        
        # 验证目标列是否存在
        if target_column not in raw_data.columns:
            return jsonify({
                'error': 'Invalid target_column',
                'message': f'目标列 "{target_column}" 不存在于数据中'
            }), 400
        
        # 归一化数据
        normalized_data, scaler = normalize_data(raw_data, target_column=target_column)
        
        # 创建时间序列
        X, y = create_sequences(
            normalized_data,
            time_steps=time_steps,
            prediction_horizon=prediction_horizon,
            target_column=target_column
        )
        
        # 划分数据集
        X_train, X_val, X_test, y_train, y_val, y_test = split_data(
            X, y,
            test_size=test_size,
            validation_size=validation_size,
            shuffle=shuffle
        )
        
        # 构建响应
        result = {
            'message': 'Data preprocessed successfully',
            'parameters': {
                'target_column': target_column,
                'time_steps': time_steps,
                'prediction_horizon': prediction_horizon,
                'test_size': test_size,
                'validation_size': validation_size,
                'shuffle': shuffle
            },
            'original_shape': list(raw_data.shape),
            'normalized_shape': list(normalized_data.shape),
            'sequences_shape': {
                'X': list(X.shape),
                'y': list(y.shape)
            },
            'train_shape': {
                'X_train': list(X_train.shape),
                'y_train': list(y_train.shape)
            },
            'validation_shape': {
                'X_val': list(X_val.shape) if X_val is not None else None,
                'y_val': list(y_val.shape) if y_val is not None else None
            },
            'test_shape': {
                'X_test': list(X_test.shape),
                'y_test': list(y_test.shape)
            },
            'columns_normalized': list(normalized_data.columns),
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '数据预处理过程中发生错误'
        }), 500


@data_bp.route('/demo/generate', methods=['GET'])
def demo_generate():
    """
    演示数据生成端点（无需参数，返回模拟数据）
    
    返回:
        JSON响应，包含模拟的生成数据
    """
    # 生成7天、5个路口的演示数据
    demo_data = generate_synthetic_data(
        num_intersections=5,
        num_days=7,
        time_interval=15  # 15分钟间隔，减少数据量
    )
    
    # 计算统计
    intersection_stats = []
    for intersection_id in demo_data['intersection_id'].unique():
        intersection_data = demo_data[demo_data['intersection_id'] == intersection_id]
        intersection_stats.append({
            'intersection_id': intersection_id,
            'record_count': len(intersection_data),
            'avg_flow': float(intersection_data['flow'].mean()),
            'peak_hours': {
                'morning_peak_avg': float(intersection_data[
                    (intersection_data['hour'] >= 7) & (intersection_data['hour'] < 9)
                ]['flow'].mean()),
                'evening_peak_avg': float(intersection_data[
                    (intersection_data['hour'] >= 17) & (intersection_data['hour'] < 19)
                ]['flow'].mean())
            }
        })
    
    return jsonify({
        'message': 'Demo data generated successfully',
        'is_demo': True,
        'summary': {
            'total_records': len(demo_data),
            'intersections': 5,
            'days': 7,
            'time_interval': '15分钟'
        },
        'intersection_stats': intersection_stats,
        'sample_data': demo_data.head(10).to_dict(orient='records'),
        'timestamp': pd.Timestamp.now().isoformat()
    })


@data_bp.route('/statistics', methods=['POST'])
def get_statistics():
    """
    获取数据统计端点
    
    请求体:
        {
            "data": [...],                      // 数据（可选）
            "file_path": "data/traffic.csv",   // 文件路径（可选）
            "group_by": "intersection_id",     // 分组列（可选）
            "aggregations": ["mean", "sum"]    // 聚合函数（可选）
        }
    
    返回:
        JSON响应，包含数据统计
    """
    try:
        data = request.get_json() or {}
        
        # 加载数据
        if 'data' in data:
            df = pd.DataFrame(data['data'])
        elif 'file_path' in data:
            df = load_traffic_data(data['file_path'])
        else:
            # 使用默认演示数据
            df = generate_synthetic_data(num_intersections=3, num_days=3)
        
        group_by = data.get('group_by', 'intersection_id')
        aggregations = data.get('aggregations', ['mean', 'sum', 'min', 'max', 'std'])
        
        # 选择数值列
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # 基本统计
        basic_stats = df[numeric_cols].describe().to_dict()
        
        # 分组统计
        grouped_stats = {}
        if group_by in df.columns:
            # 定义聚合函数
            agg_funcs = {}
            for col in numeric_cols:
                agg_funcs[col] = aggregations
            
            grouped_stats = df.groupby(group_by).agg(agg_funcs).to_dict()
        
        # 时间趋势（如果有时间列）
        time_trend = None
        if 'timestamp' in df.columns:
            df['hour'] = df['timestamp'].dt.hour
            hourly_stats = df.groupby('hour')['flow'].agg(['mean', 'std']).reset_index()
            time_trend = hourly_stats.to_dict(orient='records')
        
        result = {
            'message': 'Statistics calculated successfully',
            'basic_statistics': basic_stats,
            'grouped_statistics': grouped_stats,
            'time_trend': time_trend,
            'columns': {
                'numeric': numeric_cols,
                'categorical': [col for col in df.columns if col not in numeric_cols]
            },
            'data_shape': list(df.shape),
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '统计计算过程中发生错误'
        }), 500
