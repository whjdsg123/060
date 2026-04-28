from flask import Blueprint, jsonify, request
import numpy as np
import pandas as pd
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from data.data_loader import load_traffic_data, generate_synthetic_data, save_data
from data.preprocessing import normalize_data, create_sequences, split_data

data_bp = Blueprint('data', __name__)

@data_bp.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'Data service is running'})

@data_bp.route('/generate', methods=['POST'])
def generate_data():
    try:
        data = request.get_json()
        
        if not data:
            data = {}
        
        # 提取参数
        num_intersections = data.get('num_intersections', 5)
        num_days = data.get('num_days', 30)
        time_interval = data.get('time_interval', 5)  # 分钟
        start_date = data.get('start_date', '2024-01-01')
        
        # 生成合成数据
        synthetic_data = generate_synthetic_data(
            num_intersections=num_intersections,
            num_days=num_days,
            time_interval=time_interval,
            start_date=start_date
        )
        
        # 保存数据
        save_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'synthetic_traffic_data.csv')
        save_data(synthetic_data, save_path)
        
        # 构建响应
        result = {
            'message': 'Synthetic data generated successfully',
            'num_intersections': num_intersections,
            'num_days': num_days,
            'time_interval': f'{time_interval} minutes',
            'total_records': len(synthetic_data),
            'save_path': save_path,
            'sample_data': synthetic_data.head(10).to_dict(orient='records'),
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@data_bp.route('/load', methods=['POST'])
def load_data():
    try:
        data = request.get_json()
        
        if not data or 'file_path' not in data:
            # 尝试加载默认数据
            default_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'synthetic_traffic_data.csv')
            if os.path.exists(default_path):
                file_path = default_path
            else:
                return jsonify({'error': 'Missing file_path parameter and no default data found'}), 400
        else:
            file_path = data['file_path']
        
        # 加载数据
        traffic_data = load_traffic_data(file_path)
        
        # 构建响应
        result = {
            'message': 'Data loaded successfully',
            'file_path': file_path,
            'total_records': len(traffic_data),
            'columns': list(traffic_data.columns),
            'sample_data': traffic_data.head(10).to_dict(orient='records'),
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@data_bp.route('/preprocess', methods=['POST'])
def preprocess_data():
    try:
        data = request.get_json()
        
        if not data or 'raw_data' not in data:
            return jsonify({'error': 'Missing raw_data parameter'}), 400
        
        raw_data = pd.DataFrame(data['raw_data'])
        target_column = data.get('target_column', 'flow')
        time_steps = data.get('time_steps', 60)
        prediction_horizon = data.get('prediction_horizon', 15)
        
        # 归一化数据
        normalized_data, scaler = normalize_data(raw_data, target_column)
        
        # 创建序列
        X, y = create_sequences(normalized_data, time_steps, prediction_horizon)
        
        # 划分数据
        X_train, X_test, y_train, y_test = split_data(X, y, test_size=0.2)
        
        # 构建响应
        result = {
            'message': 'Data preprocessed successfully',
            'original_shape': raw_data.shape,
            'normalized_shape': normalized_data.shape,
            'sequences_shape': {
                'X': X.shape,
                'y': y.shape
            },
            'train_shape': {
                'X_train': X_train.shape,
                'y_train': y_train.shape
            },
            'test_shape': {
                'X_test': X_test.shape,
                'y_test': y_test.shape
            },
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
