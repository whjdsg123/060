#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
预测API路由模块

这个模块提供交通流量预测相关的API端点。
"""

import os
import sys

# 确保项目根目录在Python路径中
# 动态计算项目根目录：backend/app/routes/prediction.py -> 向上四级
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(_current_dir))))

if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from flask import Blueprint, jsonify, request
import numpy as np
import pandas as pd

# 导入预测模块
try:
    from model.predict import predict_traffic_flow, load_model, preprocess_data
except ImportError as e:
    print(f"警告: 无法导入预测模块: {e}")
    print("将使用模拟数据进行演示")
    
    # 创建模拟函数
    def load_model(intersection_id='default'):
        """模拟加载模型"""
        print(f"模拟加载路口 {intersection_id} 的模型")
        return None
    
    def preprocess_data(historical_data, time_steps=60):
        """模拟预处理数据"""
        return np.array(historical_data).reshape(1, -1, 10)
    
    def predict_traffic_flow(model, processed_data, scaler=None, target_index=0):
        """模拟预测交通流量"""
        # 生成15分钟的模拟预测数据
        base_flow = 800 + np.random.rand() * 400
        predictions = []
        for i in range(15):
            # 添加趋势和噪声
            trend = np.sin(i * 0.3) * 100
            noise = (np.random.rand() - 0.5) * 80
            predictions.append(int(base_flow + trend + noise))
        
        return np.array(predictions)


prediction_bp = Blueprint('prediction', __name__)


@prediction_bp.route('/health', methods=['GET'])
def health():
    """
    健康检查端点
    
    返回:
        JSON响应，包含服务状态
    """
    return jsonify({
        'status': 'ok',
        'message': 'Prediction service is running',
        'service': 'traffic-flow-prediction',
        'version': '1.0.0'
    })


@prediction_bp.route('/predict', methods=['POST'])
def predict():
    """
    单路口交通流量预测端点
    
    请求体:
        {
            "intersection_id": "intersection_1",
            "historical_data": [[...]],  // 历史流量数据
            "time_steps": 60              // 输入时间步长（可选，默认60）
        }
    
    返回:
        JSON响应，包含预测结果
    """
    try:
        data = request.get_json()
        
        if not data or 'historical_data' not in data:
            return jsonify({
                'error': 'Missing historical_data parameter',
                'message': '请提供历史流量数据'
            }), 400
        
        historical_data = np.array(data.get('historical_data', []))
        intersection_id = data.get('intersection_id', 'intersection_1')
        time_steps = data.get('time_steps', 60)
        prediction_horizon = data.get('prediction_horizon', 15)
        
        # 验证数据
        if len(historical_data) == 0:
            return jsonify({
                'error': 'Empty historical_data',
                'message': '历史数据不能为空'
            }), 400
        
        # 加载模型
        model = load_model(intersection_id)
        
        # 预处理数据
        processed_data = preprocess_data(historical_data, time_steps)
        
        # 进行预测
        predictions = predict_traffic_flow(model, processed_data)
        
        # 生成预测时间戳
        start_time = pd.Timestamp.now()
        timestamps = []
        for i in range(len(predictions)):
            timestamp = start_time + pd.Timedelta(minutes=i + 1)
            timestamps.append(timestamp.isoformat())
        
        # 计算统计信息
        stats = {
            'min_flow': int(np.min(predictions)),
            'max_flow': int(np.max(predictions)),
            'mean_flow': int(np.mean(predictions)),
            'std_flow': float(np.std(predictions))
        }
        
        # 构建响应
        result = {
            'intersection_id': intersection_id,
            'prediction_horizon': prediction_horizon,
            'time_steps': time_steps,
            'predictions': [int(p) for p in predictions],
            'timestamps': timestamps,
            'statistics': stats,
            'model_loaded': model is not None,
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '预测过程中发生错误'
        }), 500


@prediction_bp.route('/batch_predict', methods=['POST'])
def batch_predict():
    """
    批量交通流量预测端点
    
    请求体:
        {
            "intersections": [
                {
                    "intersection_id": "intersection_1",
                    "historical_data": [[...]],
                    "time_steps": 60
                },
                ...
            ]
        }
    
    返回:
        JSON响应，包含所有路口的预测结果
    """
    try:
        data = request.get_json()
        
        if not data or 'intersections' not in data:
            return jsonify({
                'error': 'Missing intersections parameter',
                'message': '请提供路口列表'
            }), 400
        
        intersections = data.get('intersections', [])
        results = []
        
        for idx, intersection in enumerate(intersections):
            intersection_id = intersection.get('intersection_id', f'intersection_{idx + 1}')
            historical_data = np.array(intersection.get('historical_data', []))
            time_steps = intersection.get('time_steps', 60)
            
            if len(historical_data) == 0:
                results.append({
                    'intersection_id': intersection_id,
                    'status': 'failed',
                    'error': 'No historical data provided',
                    'message': '未提供历史数据'
                })
                continue
            
            try:
                # 加载模型
                model = load_model(intersection_id)
                
                # 预处理数据
                processed_data = preprocess_data(historical_data, time_steps)
                
                # 进行预测
                predictions = predict_traffic_flow(model, processed_data)
                
                # 计算统计信息
                stats = {
                    'min_flow': int(np.min(predictions)),
                    'max_flow': int(np.max(predictions)),
                    'mean_flow': int(np.mean(predictions))
                }
                
                results.append({
                    'intersection_id': intersection_id,
                    'status': 'success',
                    'prediction_horizon': len(predictions),
                    'predictions': [int(p) for p in predictions],
                    'statistics': stats
                })
            except Exception as e:
                results.append({
                    'intersection_id': intersection_id,
                    'status': 'failed',
                    'error': str(e),
                    'message': f'预测失败: {str(e)}'
                })
        
        # 统计结果
        success_count = sum(1 for r in results if r['status'] == 'success')
        failed_count = len(results) - success_count
        
        return jsonify({
            'total': len(results),
            'success': success_count,
            'failed': failed_count,
            'results': results,
            'timestamp': pd.Timestamp.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '批量预测过程中发生错误'
        }), 500


@prediction_bp.route('/demo/predict', methods=['GET'])
def demo_predict():
    """
    演示预测端点（无需参数，返回模拟数据）
    
    返回:
        JSON响应，包含模拟的预测结果
    """
    # 生成模拟数据
    start_time = pd.Timestamp.now()
    predictions = []
    timestamps = []
    
    # 生成15分钟的模拟预测数据（模拟早高峰场景）
    base_flow = 900
    for i in range(15):
        # 模拟流量变化趋势
        trend = np.sin(i * 0.4) * 150
        noise = (np.random.rand() - 0.5) * 60
        flow = int(base_flow + trend + noise)
        predictions.append(max(500, flow))
        
        timestamp = start_time + pd.Timedelta(minutes=i + 1)
        timestamps.append(timestamp.isoformat())
    
    return jsonify({
        'intersection_id': 'demo_intersection',
        'prediction_horizon': 15,
        'predictions': predictions,
        'timestamps': timestamps,
        'statistics': {
            'min_flow': min(predictions),
            'max_flow': max(predictions),
            'mean_flow': int(np.mean(predictions))
        },
        'is_demo': True,
        'timestamp': pd.Timestamp.now().isoformat()
    })
