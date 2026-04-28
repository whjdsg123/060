from flask import Blueprint, jsonify, request
import numpy as np
import pandas as pd
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from model.predict import predict_traffic_flow, load_model, preprocess_data

prediction_bp = Blueprint('prediction', __name__)

@prediction_bp.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'Prediction service is running'})

@prediction_bp.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        
        if not data or 'historical_data' not in data:
            return jsonify({'error': 'Missing historical_data parameter'}), 400
        
        historical_data = np.array(data['historical_data'])
        intersection_id = data.get('intersection_id', 'intersection_1')
        time_steps = data.get('time_steps', 60)
        
        # 加载模型
        model = load_model(intersection_id)
        
        # 预处理数据
        processed_data = preprocess_data(historical_data, time_steps)
        
        # 进行预测
        predictions = predict_traffic_flow(model, processed_data)
        
        # 构建响应
        result = {
            'intersection_id': intersection_id,
            'prediction_horizon': 15,
            'predictions': predictions.tolist(),
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@prediction_bp.route('/batch_predict', methods=['POST'])
def batch_predict():
    try:
        data = request.get_json()
        
        if not data or 'intersections' not in data:
            return jsonify({'error': 'Missing intersections parameter'}), 400
        
        intersections = data['intersections']
        results = []
        
        for intersection in intersections:
            intersection_id = intersection.get('intersection_id')
            historical_data = np.array(intersection.get('historical_data', []))
            time_steps = intersection.get('time_steps', 60)
            
            if len(historical_data) == 0:
                results.append({
                    'intersection_id': intersection_id,
                    'error': 'No historical data provided'
                })
                continue
            
            try:
                model = load_model(intersection_id)
                processed_data = preprocess_data(historical_data, time_steps)
                predictions = predict_traffic_flow(model, processed_data)
                
                results.append({
                    'intersection_id': intersection_id,
                    'prediction_horizon': 15,
                    'predictions': predictions.tolist(),
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'intersection_id': intersection_id,
                    'error': str(e),
                    'status': 'failed'
                })
        
        return jsonify({
            'results': results,
            'timestamp': pd.Timestamp.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
