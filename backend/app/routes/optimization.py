from flask import Blueprint, jsonify, request
import numpy as np
import pandas as pd
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from optimization.genetic_algorithm import GeneticAlgorithmOptimizer, TrafficSignalConfig

optimization_bp = Blueprint('optimization', __name__)

@optimization_bp.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'Optimization service is running'})

@optimization_bp.route('/optimize', methods=['POST'])
def optimize():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Missing request data'}), 400
        
        # 提取参数
        intersection_id = data.get('intersection_id', 'intersection_1')
        predicted_flows = np.array(data.get('predicted_flows', []))
        queue_lengths = np.array(data.get('queue_lengths', []))
        current_time = data.get('current_time', pd.Timestamp.now().strftime('%H:%M'))
        
        # 验证数据
        if len(predicted_flows) == 0:
            return jsonify({'error': 'Missing predicted_flows parameter'}), 400
        
        if len(queue_lengths) == 0:
            # 如果没有提供排队长度，使用默认值
            queue_lengths = np.zeros(len(predicted_flows))
        
        # 创建配置
        config = TrafficSignalConfig(
            intersection_id=intersection_id,
            predicted_flows=predicted_flows,
            queue_lengths=queue_lengths,
            current_time=current_time
        )
        
        # 创建优化器
        optimizer = GeneticAlgorithmOptimizer(config)
        
        # 执行优化
        best_solution, fitness_history = optimizer.optimize()
        
        # 解析最优解
        optimized_timing = optimizer.decode_solution(best_solution)
        
        # 构建响应
        result = {
            'intersection_id': intersection_id,
            'current_time': current_time,
            'optimized_timing': {
                'north_south_green': int(optimized_timing[0]),
                'east_west_green': int(optimized_timing[1]),
                'yellow_time': int(optimized_timing[2]),
                'total_cycle': int(sum(optimized_timing))
            },
            'predicted_flows': predicted_flows.tolist(),
            'queue_lengths': queue_lengths.tolist(),
            'fitness': float(best_solution[1]) if isinstance(best_solution, tuple) else float(best_solution),
            'fitness_history': [float(f) for f in fitness_history],
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@optimization_bp.route('/batch_optimize', methods=['POST'])
def batch_optimize():
    try:
        data = request.get_json()
        
        if not data or 'intersections' not in data:
            return jsonify({'error': 'Missing intersections parameter'}), 400
        
        intersections = data['intersections']
        results = []
        
        for intersection in intersections:
            intersection_id = intersection.get('intersection_id')
            predicted_flows = np.array(intersection.get('predicted_flows', []))
            queue_lengths = np.array(intersection.get('queue_lengths', []))
            current_time = intersection.get('current_time', pd.Timestamp.now().strftime('%H:%M'))
            
            if len(predicted_flows) == 0:
                results.append({
                    'intersection_id': intersection_id,
                    'error': 'No predicted flows provided',
                    'status': 'failed'
                })
                continue
            
            try:
                if len(queue_lengths) == 0:
                    queue_lengths = np.zeros(len(predicted_flows))
                
                config = TrafficSignalConfig(
                    intersection_id=intersection_id,
                    predicted_flows=predicted_flows,
                    queue_lengths=queue_lengths,
                    current_time=current_time
                )
                
                optimizer = GeneticAlgorithmOptimizer(config)
                best_solution, fitness_history = optimizer.optimize()
                optimized_timing = optimizer.decode_solution(best_solution)
                
                results.append({
                    'intersection_id': intersection_id,
                    'current_time': current_time,
                    'optimized_timing': {
                        'north_south_green': int(optimized_timing[0]),
                        'east_west_green': int(optimized_timing[1]),
                        'yellow_time': int(optimized_timing[2]),
                        'total_cycle': int(sum(optimized_timing))
                    },
                    'predicted_flows': predicted_flows.tolist(),
                    'queue_lengths': queue_lengths.tolist(),
                    'fitness': float(best_solution[1]) if isinstance(best_solution, tuple) else float(best_solution),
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
