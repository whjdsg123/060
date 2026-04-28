#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
优化API路由模块

这个模块提供信号灯配时优化相关的API端点。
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

# 导入优化模块
try:
    from optimization.genetic_algorithm import (
        GeneticAlgorithmOptimizer, 
        TrafficSignalConfig,
        optimize_traffic_signal
    )
except ImportError as e:
    print(f"警告: 无法导入优化模块: {e}")
    print("将使用模拟数据进行演示")
    
    # 创建模拟优化函数
    def optimize_traffic_signal(predicted_flows, queue_lengths, 
                                  intersection_id='default',
                                  current_time=None,
                                  **kwargs):
        """模拟信号灯配时优化"""
        if current_time is None:
            current_time = pd.Timestamp.now().strftime('%H:%M')
        
        # 根据流量比例计算绿灯时间
        total_flow = sum(predicted_flows)
        ns_flow = predicted_flows[0] + predicted_flows[1]
        ew_flow = predicted_flows[2] + predicted_flows[3]
        
        # 基础配时
        base_green = 30
        min_green = 10
        max_green = 120
        
        # 根据流量比例分配
        if total_flow > 0:
            ns_ratio = ns_flow / total_flow
            ew_ratio = ew_flow / total_flow
        else:
            ns_ratio = 0.5
            ew_ratio = 0.5
        
        # 计算绿灯时间
        total_green = 90
        ns_green = int(max(min_green, min(max_green, ns_ratio * total_green)))
        ew_green = int(max(min_green, min(max_green, ew_ratio * total_green)))
        
        # 黄灯时间
        yellow_time = 3
        
        # 生成适应度历史（模拟收敛过程）
        fitness_history = []
        current_fitness = 0.5
        for i in range(100):
            improvement = (1 - current_fitness) * 0.05
            current_fitness = min(0.95, current_fitness + improvement)
            fitness_history.append(current_fitness)
        
        return {
            'intersection_id': intersection_id,
            'current_time': current_time,
            'optimized_timing': {
                'north_south_green': ns_green,
                'east_west_green': ew_green,
                'yellow_time': yellow_time,
                'total_cycle': ns_green + ew_green + 2 * yellow_time
            },
            'predicted_flows': list(predicted_flows),
            'queue_lengths': list(queue_lengths),
            'best_fitness': fitness_history[-1],
            'fitness_history': fitness_history,
            'is_demo': True
        }


optimization_bp = Blueprint('optimization', __name__)


@optimization_bp.route('/health', methods=['GET'])
def health():
    """
    健康检查端点
    
    返回:
        JSON响应，包含服务状态
    """
    return jsonify({
        'status': 'ok',
        'message': 'Optimization service is running',
        'service': 'traffic-signal-optimization',
        'version': '1.0.0',
        'algorithm': 'Genetic Algorithm'
    })


@optimization_bp.route('/optimize', methods=['POST'])
def optimize():
    """
    单路口信号灯配时优化端点
    
    请求体:
        {
            "intersection_id": "intersection_1",
            "predicted_flows": [1200, 1000, 800, 900],  // 四个方向预测流量
            "queue_lengths": [15, 12, 8, 10],           // 四个方向排队长度
            "current_time": "08:30",                     // 当前时间（可选）
            "ga_params": {                                // 遗传算法参数（可选）
                "population_size": 50,
                "generations": 100,
                "mutation_rate": 0.1,
                "crossover_rate": 0.7
            }
        }
    
    返回:
        JSON响应，包含优化结果
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Missing request data',
                'message': '请提供请求数据'
            }), 400
        
        # 提取参数
        intersection_id = data.get('intersection_id', 'intersection_1')
        predicted_flows = np.array(data.get('predicted_flows', []))
        queue_lengths = np.array(data.get('queue_lengths', []))
        current_time = data.get('current_time', pd.Timestamp.now().strftime('%H:%M'))
        
        # 遗传算法参数
        ga_params = data.get('ga_params', {})
        population_size = ga_params.get('population_size', 50)
        generations = ga_params.get('generations', 100)
        mutation_rate = ga_params.get('mutation_rate', 0.1)
        crossover_rate = ga_params.get('crossover_rate', 0.7)
        
        # 验证数据
        if len(predicted_flows) == 0:
            return jsonify({
                'error': 'Missing predicted_flows parameter',
                'message': '请提供预测流量数据'
            }), 400
        
        # 确保排队长度数组长度正确
        if len(queue_lengths) == 0:
            queue_lengths = np.zeros(len(predicted_flows))
        elif len(queue_lengths) != len(predicted_flows):
            # 填充或截断
            if len(queue_lengths) < len(predicted_flows):
                queue_lengths = np.pad(queue_lengths, (0, len(predicted_flows) - len(queue_lengths)), 'constant')
            else:
                queue_lengths = queue_lengths[:len(predicted_flows)]
        
        # 执行优化
        result = optimize_traffic_signal(
            predicted_flows=predicted_flows,
            queue_lengths=queue_lengths,
            intersection_id=intersection_id,
            current_time=current_time,
            population_size=population_size,
            generations=generations,
            mutation_rate=mutation_rate,
            crossover_rate=crossover_rate
        )
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '优化过程中发生错误'
        }), 500


@optimization_bp.route('/batch_optimize', methods=['POST'])
def batch_optimize():
    """
    批量信号灯配时优化端点
    
    请求体:
        {
            "intersections": [
                {
                    "intersection_id": "intersection_1",
                    "predicted_flows": [1200, 1000, 800, 900],
                    "queue_lengths": [15, 12, 8, 10],
                    "current_time": "08:30"
                },
                ...
            ]
        }
    
    返回:
        JSON响应，包含所有路口的优化结果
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
            predicted_flows = np.array(intersection.get('predicted_flows', []))
            queue_lengths = np.array(intersection.get('queue_lengths', []))
            current_time = intersection.get('current_time', pd.Timestamp.now().strftime('%H:%M'))
            
            if len(predicted_flows) == 0:
                results.append({
                    'intersection_id': intersection_id,
                    'status': 'failed',
                    'error': 'No predicted flows provided',
                    'message': '未提供预测流量数据'
                })
                continue
            
            try:
                # 确保排队长度正确
                if len(queue_lengths) == 0:
                    queue_lengths = np.zeros(len(predicted_flows))
                
                # 执行优化
                result = optimize_traffic_signal(
                    predicted_flows=predicted_flows,
                    queue_lengths=queue_lengths,
                    intersection_id=intersection_id,
                    current_time=current_time
                )
                
                result['status'] = 'success'
                results.append(result)
            
            except Exception as e:
                results.append({
                    'intersection_id': intersection_id,
                    'status': 'failed',
                    'error': str(e),
                    'message': f'优化失败: {str(e)}'
                })
        
        # 统计结果
        success_count = sum(1 for r in results if r.get('status') == 'success')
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
            'message': '批量优化过程中发生错误'
        }), 500


@optimization_bp.route('/demo/optimize', methods=['GET'])
def demo_optimize():
    """
    演示优化端点（无需参数，返回模拟数据）
    
    返回:
        JSON响应，包含模拟的优化结果
    """
    # 模拟早高峰场景
    predicted_flows = np.array([1500, 1300, 600, 700])  # 南北方向流量大
    queue_lengths = np.array([20, 18, 5, 6])
    
    result = optimize_traffic_signal(
        predicted_flows=predicted_flows,
        queue_lengths=queue_lengths,
        intersection_id='demo_intersection',
        current_time='08:30'
    )
    
    # 添加演示标记
    result['is_demo'] = True
    result['scenario'] = '早高峰场景 - 南北方向流量较大'
    
    return jsonify(result)


@optimization_bp.route('/compare', methods=['POST'])
def compare_timing():
    """
    配时方案比较端点
    
    请求体:
        {
            "intersection_id": "intersection_1",
            "predicted_flows": [1200, 1000, 800, 900],
            "queue_lengths": [15, 12, 8, 10],
            "current_timing": {
                "north_south_green": 30,
                "east_west_green": 30,
                "yellow_time": 3
            },
            "optimized_timing": {
                "north_south_green": 45,
                "east_west_green": 20,
                "yellow_time": 3
            }
        }
    
    返回:
        JSON响应，包含方案比较结果
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Missing request data',
                'message': '请提供请求数据'
            }), 400
        
        intersection_id = data.get('intersection_id', 'intersection_1')
        predicted_flows = np.array(data.get('predicted_flows', [1000, 800, 600, 700]))
        queue_lengths = np.array(data.get('queue_lengths', [10, 8, 5, 6]))
        current_timing = data.get('current_timing', {
            'north_south_green': 30,
            'east_west_green': 30,
            'yellow_time': 3
        })
        optimized_timing = data.get('optimized_timing')
        
        # 如果没有提供优化方案，执行优化
        if optimized_timing is None:
            opt_result = optimize_traffic_signal(
                predicted_flows=predicted_flows,
                queue_lengths=queue_lengths,
                intersection_id=intersection_id
            )
            optimized_timing = opt_result['optimized_timing']
        
        # 计算性能指标
        def calculate_metrics(timing, flows, queues):
            total_cycle = timing['north_south_green'] + timing['east_west_green'] + 2 * timing['yellow_time']
            
            # 计算通行能力
            ns_green_ratio = timing['north_south_green'] / total_cycle
            ew_green_ratio = timing['east_west_green'] / total_cycle
            
            # 计算流量匹配度
            total_flow = np.sum(flows)
            if total_flow > 0:
                ns_flow_ratio = (flows[0] + flows[1]) / total_flow
                ew_flow_ratio = (flows[2] + flows[3]) / total_flow
            else:
                ns_flow_ratio = 0.5
                ew_flow_ratio = 0.5
            
            flow_match = 1 - (abs(ns_green_ratio - ns_flow_ratio) + abs(ew_green_ratio - ew_flow_ratio)) / 2
            
            # 计算估计的排队减少
            estimated_queue_reduction = min(0.5, flow_match * 0.6)
            
            return {
                'total_cycle': total_cycle,
                'north_south_green': timing['north_south_green'],
                'east_west_green': timing['east_west_green'],
                'yellow_time': timing['yellow_time'],
                'ns_green_ratio': round(ns_green_ratio * 100, 1),
                'ew_green_ratio': round(ew_green_ratio * 100, 1),
                'flow_match_score': round(flow_match * 100, 1),
                'estimated_queue_reduction': round(estimated_queue_reduction * 100, 1)
            }
        
        current_metrics = calculate_metrics(current_timing, predicted_flows, queue_lengths)
        optimized_metrics = calculate_metrics(optimized_timing, predicted_flows, queue_lengths)
        
        # 计算改进
        improvements = {
            'flow_match_improvement': round(
                optimized_metrics['flow_match_score'] - current_metrics['flow_match_score'], 
                1
            ),
            'queue_reduction_improvement': round(
                optimized_metrics['estimated_queue_reduction'] - current_metrics['estimated_queue_reduction'],
                1
            ),
            'cycle_change': round(
                optimized_metrics['total_cycle'] - current_metrics['total_cycle'],
                1
            )
        }
        
        return jsonify({
            'intersection_id': intersection_id,
            'current_timing': current_metrics,
            'optimized_timing': optimized_metrics,
            'improvements': improvements,
            'predicted_flows': [int(f) for f in predicted_flows],
            'queue_lengths': [int(q) for q in queue_lengths],
            'timestamp': pd.Timestamp.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '方案比较过程中发生错误'
        }), 500
