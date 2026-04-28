from flask import Blueprint, jsonify, request
import numpy as np
import pandas as pd
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

simulation_bp = Blueprint('simulation', __name__)

@simulation_bp.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'Simulation service is running'})

@simulation_bp.route('/run', methods=['POST'])
def run_simulation():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Missing request data'}), 400
        
        # 提取参数
        intersection_id = data.get('intersection_id', 'intersection_1')
        initial_flows = np.array(data.get('initial_flows', [100, 80, 120, 90]))  # 四个方向的初始流量
        timing_plan = data.get('timing_plan', {
            'north_south_green': 30,
            'east_west_green': 30,
            'yellow_time': 3
        })
        simulation_duration = data.get('simulation_duration', 300)  # 模拟时长（秒）
        time_step = data.get('time_step', 1)  # 时间步长（秒）
        
        # 运行模拟
        simulation_results = run_traffic_simulation(
            intersection_id=intersection_id,
            initial_flows=initial_flows,
            timing_plan=timing_plan,
            simulation_duration=simulation_duration,
            time_step=time_step
        )
        
        # 构建响应
        result = {
            'intersection_id': intersection_id,
            'timing_plan': timing_plan,
            'simulation_duration': simulation_duration,
            'time_step': time_step,
            'simulation_results': simulation_results,
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@simulation_bp.route('/compare', methods=['POST'])
def compare_timing_plans():
    try:
        data = request.get_json()
        
        if not data or 'timing_plans' not in data:
            return jsonify({'error': 'Missing timing_plans parameter'}), 400
        
        # 提取参数
        intersection_id = data.get('intersection_id', 'intersection_1')
        initial_flows = np.array(data.get('initial_flows', [100, 80, 120, 90]))
        timing_plans = data['timing_plans']
        simulation_duration = data.get('simulation_duration', 300)
        time_step = data.get('time_step', 1)
        
        # 比较不同配时方案
        comparison_results = []
        
        for plan in timing_plans:
            plan_name = plan.get('name', f'Plan {len(comparison_results) + 1}')
            timing_params = plan.get('timing', {
                'north_south_green': 30,
                'east_west_green': 30,
                'yellow_time': 3
            })
            
            # 运行模拟
            results = run_traffic_simulation(
                intersection_id=intersection_id,
                initial_flows=initial_flows,
                timing_plan=timing_params,
                simulation_duration=simulation_duration,
                time_step=time_step
            )
            
            # 计算性能指标
            avg_queue_length = np.mean(results['queue_lengths'])
            max_queue_length = np.max(results['queue_lengths'])
            total_throughput = np.sum(results['throughput'])
            avg_wait_time = np.mean(results['wait_times'])
            
            comparison_results.append({
                'plan_name': plan_name,
                'timing_params': timing_params,
                'performance_metrics': {
                    'avg_queue_length': float(avg_queue_length),
                    'max_queue_length': float(max_queue_length),
                    'total_throughput': float(total_throughput),
                    'avg_wait_time': float(avg_wait_time)
                },
                'simulation_results': results
            })
        
        # 构建响应
        result = {
            'intersection_id': intersection_id,
            'initial_flows': initial_flows.tolist(),
            'simulation_duration': simulation_duration,
            'time_step': time_step,
            'comparison_results': comparison_results,
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def run_traffic_simulation(intersection_id, initial_flows, timing_plan, simulation_duration, time_step):
    """
    运行交通流量模拟
    """
    # 初始化参数
    num_directions = 4  # 北、南、东、西
    queue_lengths = np.zeros((num_directions, int(simulation_duration / time_step)))
    wait_times = np.zeros((num_directions, int(simulation_duration / time_step)))
    throughput = np.zeros((num_directions, int(simulation_duration / time_step)))
    
    # 初始排队长度
    queue_lengths[:, 0] = initial_flows * 0.1  # 假设初始排队长度是流量的10%
    
    # 信号灯周期
    cycle_length = (timing_plan['north_south_green'] + 
                     timing_plan['east_west_green'] + 
                     2 * timing_plan['yellow_time'])
    
    # 模拟每个时间步
    for t in range(1, int(simulation_duration / time_step)):
        current_time = t * time_step
        cycle_time = current_time % cycle_length
        
        # 判断当前相位
        if cycle_time < timing_plan['north_south_green']:
            # 南北方向绿灯
            green_directions = [0, 1]  # 北、南
            red_directions = [2, 3]  # 东、西
        elif cycle_time < (timing_plan['north_south_green'] + timing_plan['yellow_time']):
            # 南北方向黄灯
            green_directions = []
            red_directions = [0, 1, 2, 3]
        elif cycle_time < (timing_plan['north_south_green'] + timing_plan['yellow_time'] + 
                          timing_plan['east_west_green']):
            # 东西方向绿灯
            green_directions = [2, 3]  # 东、西
            red_directions = [0, 1]  # 北、南
        else:
            # 东西方向黄灯
            green_directions = []
            red_directions = [0, 1, 2, 3]
        
        # 更新排队长度和等待时间
        for d in range(num_directions):
            # 随机生成新到达的车辆
            arrival_rate = initial_flows[d] / 3600  # 每秒到达率
            new_arrivals = np.random.poisson(arrival_rate * time_step)
            
            if d in green_directions:
                # 绿灯方向，车辆可以离开
                discharge_rate = 0.5  # 每秒离开率
                departures = min(queue_lengths[d, t-1] + new_arrivals, discharge_rate * time_step)
                
                queue_lengths[d, t] = queue_lengths[d, t-1] + new_arrivals - departures
                throughput[d, t] = departures
                
                # 等待时间重置
                wait_times[d, t] = 0
            else:
                # 红灯方向，车辆排队
                queue_lengths[d, t] = queue_lengths[d, t-1] + new_arrivals
                wait_times[d, t] = wait_times[d, t-1] + time_step
                throughput[d, t] = 0
    
    # 构建模拟结果
    time_points = np.arange(0, simulation_duration, time_step)
    
    results = {
        'time_points': time_points.tolist(),
        'queue_lengths': {
            'north': queue_lengths[0, :].tolist(),
            'south': queue_lengths[1, :].tolist(),
            'east': queue_lengths[2, :].tolist(),
            'west': queue_lengths[3, :].tolist()
        },
        'wait_times': {
            'north': wait_times[0, :].tolist(),
            'south': wait_times[1, :].tolist(),
            'east': wait_times[2, :].tolist(),
            'west': wait_times[3, :].tolist()
        },
        'throughput': {
            'north': throughput[0, :].tolist(),
            'south': throughput[1, :].tolist(),
            'east': throughput[2, :].tolist(),
            'west': throughput[3, :].tolist()
        }
    }
    
    return results
