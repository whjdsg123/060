#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
仿真API路由模块

这个模块提供交通仿真相关的API端点。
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
from datetime import datetime, timedelta
import uuid

simulation_bp = Blueprint('simulation', __name__)

# 存储正在运行的仿真会话
_simulation_sessions = {}


class TrafficSimulation:
    """交通仿真器"""
    
    def __init__(self, config):
        """
        初始化仿真器
        
        Args:
            config: 仿真配置字典
        """
        self.id = config.get('id', str(uuid.uuid4())[:8])
        self.intersection_id = config.get('intersection_id', 'intersection_1')
        self.duration = config.get('duration', 300)  # 秒
        self.current_time = 0  # 当前仿真时间（秒）
        self.is_running = False
        self.is_completed = False
        
        # 信号灯配置
        self.signal_config = config.get('signal_config', {
            'north_south_green': 30,
            'east_west_green': 30,
            'yellow_time': 3
        })
        
        # 基础配时（用于比较）
        self.base_signal_config = config.get('base_signal_config', {
            'north_south_green': 30,
            'east_west_green': 30,
            'yellow_time': 3
        })
        
        # 流量配置
        self.flow_config = config.get('flow_config', {
            'north': 800,      # 北往南
            'south': 750,      # 南往北
            'east': 500,       # 东往西
            'west': 450        # 西往东
        })
        
        # 信号灯状态
        self.current_phase = 0  # 0: 南北绿灯, 1: 南北黄灯, 2: 东西绿灯, 3: 东西黄灯
        self.phase_timer = 0
        self.signal_states = {
            'north_south': 'green',
            'east_west': 'red'
        }
        
        # 车辆数据
        self.vehicles = {}
        self.vehicle_id_counter = 0
        
        # 队列数据
        self.queues = {
            'north': [],
            'south': [],
            'east': [],
            'west': []
        }
        
        # 统计数据
        self.statistics = {
            'total_vehicles_generated': 0,
            'total_vehicles_passed': 0,
            'average_queue_length': 0,
            'max_queue_length': 0,
            'average_wait_time': 0,
            'max_wait_time': 0,
            'throughput_rate': 0.0
        }
        
        # 历史数据点（用于图表）
        self.history = {
            'timestamps': [],
            'queue_lengths': {
                'north': [],
                'south': [],
                'east': [],
                'west': []
            },
            'signal_phases': []
        }
        
        # 基期仿真数据（用于比较）
        self.base_statistics = None
        self.base_history = None
        
    def calculate_cycle_length(self, config):
        """计算周期长度"""
        return (
            config['north_south_green'] + 
            config['east_west_green'] + 
            2 * config['yellow_time']
        )
    
    def get_current_phase_duration(self, config):
        """获取当前阶段的时长"""
        phase_durations = [
            config['north_south_green'],
            config['yellow_time'],
            config['east_west_green'],
            config['yellow_time']
        ]
        return phase_durations[self.current_phase]
    
    def update_signal_state(self, config):
        """更新信号灯状态"""
        phase_durations = [
            config['north_south_green'],
            config['yellow_time'],
            config['east_west_green'],
            config['yellow_time']
        ]
        
        if self.phase_timer >= phase_durations[self.current_phase]:
            self.current_phase = (self.current_phase + 1) % 4
            self.phase_timer = 0
        
        # 设置信号灯颜色
        if self.current_phase in [0, 1]:  # 南北通行阶段
            self.signal_states['north_south'] = 'green' if self.current_phase == 0 else 'yellow'
            self.signal_states['east_west'] = 'red'
        else:  # 东西通行阶段
            self.signal_states['east_west'] = 'green' if self.current_phase == 2 else 'yellow'
            self.signal_states['north_south'] = 'red'
    
    def generate_vehicles(self, time_step=1):
        """生成车辆"""
        for direction, base_flow in self.flow_config.items():
            # 按时间步长转换流量（辆/小时 -> 辆/时间步）
            vehicles_per_step = (base_flow / 3600) * time_step
            
            # 随机生成车辆（考虑随机波动）
            if np.random.random() < vehicles_per_step - int(vehicles_per_step):
                num_vehicles = int(vehicles_per_step) + 1
            else:
                num_vehicles = int(vehicles_per_step)
            
            # 添加高峰波动
            hour = (self.current_time // 3600) % 24
            peak_factor = 1.0
            if 7 <= hour < 9 or 17 <= hour < 19:
                peak_factor = 1.5
            
            num_vehicles = int(num_vehicles * peak_factor * (0.7 + np.random.random() * 0.6))
            
            for _ in range(num_vehicles):
                vehicle = {
                    'id': self.vehicle_id_counter,
                    'direction': direction,
                    'entry_time': self.current_time,
                    'position': len(self.queues[direction]),
                    'is_waiting': True,
                    'passed_time': None
                }
                self.queues[direction].append(vehicle)
                self.vehicles[self.vehicle_id_counter] = vehicle
                self.vehicle_id_counter += 1
                self.statistics['total_vehicles_generated'] += 1
    
    def move_vehicles(self, time_step=1):
        """移动车辆"""
        # 绿灯方向的车辆通过
        green_directions = []
        if self.signal_states['north_south'] in ['green', 'yellow']:
            green_directions.extend(['north', 'south'])
        if self.signal_states['east_west'] in ['green', 'yellow']:
            green_directions.extend(['east', 'west'])
        
        # 每秒通过3辆车（简化模型）
        vehicles_per_second = 3
        total_can_pass = int(vehicles_per_second * time_step)
        
        for direction in green_directions:
            queue = self.queues[direction]
            # 从前向后让车辆通过
            num_to_pass = min(total_can_pass, len(queue))
            for _ in range(num_to_pass):
                if queue:
                    vehicle = queue.pop(0)
                    vehicle['is_waiting'] = False
                    vehicle['passed_time'] = self.current_time
                    self.statistics['total_vehicles_passed'] += 1
    
    def update_statistics(self):
        """更新统计数据"""
        # 计算排队长度
        queue_lengths = {k: len(v) for k, v in self.queues.items()}
        avg_queue = np.mean(list(queue_lengths.values()))
        max_queue = max(queue_lengths.values())
        
        self.statistics['average_queue_length'] = (
            self.statistics['average_queue_length'] * (self.current_time / (self.current_time + 1)) +
            avg_queue * (1 / (self.current_time + 1))
        )
        self.statistics['max_queue_length'] = max(self.statistics['max_queue_length'], max_queue)
        
        # 计算等待时间
        waiting_vehicles = [v for v in self.vehicles.values() if v['is_waiting']]
        if waiting_vehicles:
            wait_times = [self.current_time - v['entry_time'] for v in waiting_vehicles]
            self.statistics['average_wait_time'] = np.mean(wait_times)
            self.statistics['max_wait_time'] = max(self.statistics['max_wait_time'], max(wait_times) if wait_times else 0)
        
        # 计算通行率
        if self.statistics['total_vehicles_generated'] > 0:
            self.statistics['throughput_rate'] = (
                self.statistics['total_vehicles_passed'] / self.statistics['total_vehicles_generated']
            )
        
        # 记录历史数据点
        self.history['timestamps'].append(self.current_time)
        for direction, length in queue_lengths.items():
            self.history['queue_lengths'][direction].append(length)
        self.history['signal_phases'].append({
            'phase': self.current_phase,
            'north_south': self.signal_states['north_south'],
            'east_west': self.signal_states['east_west']
        })
    
    def step(self, time_step=1):
        """执行一个仿真步长"""
        # 更新信号灯状态
        self.phase_timer += time_step
        self.update_signal_state(self.signal_config)
        
        # 生成车辆
        self.generate_vehicles(time_step)
        
        # 移动车辆
        self.move_vehicles(time_step)
        
        # 更新时间
        self.current_time += time_step
        
        # 更新统计
        self.update_statistics()
        
        # 检查是否完成
        if self.current_time >= self.duration:
            self.is_completed = True
            self.is_running = False
    
    def run_base_simulation(self):
        """运行基期仿真（使用基础配时方案）"""
        # 保存当前状态
        saved_config = self.signal_config.copy()
        saved_phase = self.current_phase
        saved_timer = self.phase_timer
        saved_queues = {k: v.copy() for k, v in self.queues.items()}
        saved_vehicles = self.vehicles.copy()
        saved_stats = self.statistics.copy()
        saved_history = {
            'timestamps': self.history['timestamps'].copy(),
            'queue_lengths': {k: v.copy() for k, v in self.history['queue_lengths'].items()},
            'signal_phases': self.history['signal_phases'].copy()
        }
        saved_time = self.current_time
        
        # 切换到基础配置
        self.signal_config = self.base_signal_config.copy()
        self.current_phase = 0
        self.phase_timer = 0
        self.queues = {k: [] for k in self.queues}
        self.vehicles = {}
        self.vehicle_id_counter = 0
        self.current_time = 0
        self.statistics = {
            'total_vehicles_generated': 0,
            'total_vehicles_passed': 0,
            'average_queue_length': 0,
            'max_queue_length': 0,
            'average_wait_time': 0,
            'max_wait_time': 0,
            'throughput_rate': 0.0
        }
        self.history = {
            'timestamps': [],
            'queue_lengths': {k: [] for k in self.queues},
            'signal_phases': []
        }
        
        # 运行仿真
        while self.current_time < self.duration:
            self.phase_timer += 1
            self.update_signal_state(self.signal_config)
            self.generate_vehicles(1)
            self.move_vehicles(1)
            self.current_time += 1
            self.update_statistics()
        
        # 保存基期结果
        self.base_statistics = self.statistics.copy()
        self.base_history = {
            'timestamps': self.history['timestamps'].copy(),
            'queue_lengths': {k: v.copy() for k, v in self.history['queue_lengths'].items()},
            'signal_phases': self.history['signal_phases'].copy()
        }
        
        # 恢复原始状态
        self.signal_config = saved_config
        self.current_phase = saved_phase
        self.phase_timer = saved_timer
        self.queues = saved_queues
        self.vehicles = saved_vehicles
        self.vehicle_id_counter = max(saved_vehicles.keys()) + 1 if saved_vehicles else 0
        self.current_time = saved_time
        self.statistics = saved_stats
        self.history = saved_history
    
    def get_state(self):
        """获取当前状态"""
        return {
            'id': self.id,
            'intersection_id': self.intersection_id,
            'is_running': self.is_running,
            'is_completed': self.is_completed,
            'current_time': self.current_time,
            'duration': self.duration,
            'progress': round((self.current_time / self.duration) * 100, 1) if self.duration > 0 else 0,
            'signal_states': self.signal_states.copy(),
            'current_phase': self.current_phase,
            'phase_timer': self.phase_timer,
            'queue_lengths': {k: len(v) for k, v in self.queues.items()},
            'statistics': self.statistics.copy(),
            'signal_config': self.signal_config.copy(),
            'flow_config': self.flow_config.copy(),
            'base_comparison': {
                'available': self.base_statistics is not None,
                'base_statistics': self.base_statistics,
                'improvements': {
                    'queue_reduction': round(
                        ((self.base_statistics['average_queue_length'] - self.statistics['average_queue_length']) / 
                         self.base_statistics['average_queue_length']) * 100, 1
                    ) if self.base_statistics and self.base_statistics['average_queue_length'] > 0 else 0,
                    'wait_time_reduction': round(
                        ((self.base_statistics['average_wait_time'] - self.statistics['average_wait_time']) / 
                         self.base_statistics['average_wait_time']) * 100, 1
                    ) if self.base_statistics and self.base_statistics['average_wait_time'] > 0 else 0,
                    'throughput_improvement': round(
                        (self.statistics['throughput_rate'] - self.base_statistics['throughput_rate']) * 100, 1
                    ) if self.base_statistics else 0
                }
            } if self.base_statistics else None,
            'recent_history': {
                'timestamps': self.history['timestamps'][-50:],
                'queue_lengths': {k: v[-50:] for k, v in self.history['queue_lengths'].items()},
                'signal_phases': self.history['signal_phases'][-50:]
            }
        }


@simulation_bp.route('/health', methods=['GET'])
def health():
    """
    健康检查端点
    
    返回:
        JSON响应，包含服务状态
    """
    return jsonify({
        'status': 'ok',
        'message': 'Simulation service is running',
        'service': 'traffic-simulation',
        'version': '1.0.0',
        'active_sessions': len(_simulation_sessions)
    })


@simulation_bp.route('/start', methods=['POST'])
def start_simulation():
    """
    启动仿真端点
    
    请求体:
        {
            "intersection_id": "intersection_1",       // 路口ID（可选）
            "duration": 300,                            // 仿真时长（秒，可选，默认300）
            "signal_config": {                          // 信号灯配置（可选）
                "north_south_green": 45,
                "east_west_green": 20,
                "yellow_time": 3
            },
            "base_signal_config": {                     // 基础配时方案（用于比较，可选）
                "north_south_green": 30,
                "east_west_green": 30,
                "yellow_time": 3
            },
            "flow_config": {                            // 流量配置（可选）
                "north": 800,
                "south": 750,
                "east": 500,
                "west": 450
            },
            "run_base_comparison": true                 // 是否运行基期比较（可选，默认true）
        }
    
    返回:
        JSON响应，包含仿真状态
    """
    try:
        data = request.get_json() or {}
        
        # 创建仿真配置
        config = {
            'id': str(uuid.uuid4())[:8],
            'intersection_id': data.get('intersection_id', 'intersection_1'),
            'duration': data.get('duration', 300),
            'signal_config': data.get('signal_config', {
                'north_south_green': 30,
                'east_west_green': 30,
                'yellow_time': 3
            }),
            'base_signal_config': data.get('base_signal_config', {
                'north_south_green': 30,
                'east_west_green': 30,
                'yellow_time': 3
            }),
            'flow_config': data.get('flow_config', {
                'north': 800,
                'south': 750,
                'east': 500,
                'west': 450
            })
        }
        
        run_base_comparison = data.get('run_base_comparison', True)
        
        # 创建仿真器
        simulation = TrafficSimulation(config)
        
        # 如果需要，先运行基期仿真
        if run_base_comparison:
            simulation.run_base_simulation()
        
        # 开始实时仿真
        simulation.is_running = True
        
        # 存储仿真会话
        _simulation_sessions[simulation.id] = simulation
        
        return jsonify(simulation.get_state())
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '启动仿真过程中发生错误'
        }), 500


@simulation_bp.route('/state/<sim_id>', methods=['GET'])
def get_simulation_state(sim_id):
    """
    获取仿真状态端点
    
    参数:
        sim_id: 仿真ID
    
    返回:
        JSON响应，包含当前仿真状态
    """
    if sim_id not in _simulation_sessions:
        return jsonify({
            'error': 'Simulation not found',
            'message': f'未找到仿真会话: {sim_id}'
        }), 404
    
    simulation = _simulation_sessions[sim_id]
    return jsonify(simulation.get_state())


@simulation_bp.route('/step/<sim_id>', methods=['POST'])
def step_simulation(sim_id):
    """
    执行仿真步长端点
    
    参数:
        sim_id: 仿真ID
    
    请求体:
        {
            "time_step": 1  // 时间步长（秒，可选，默认1）
        }
    
    返回:
        JSON响应，包含更新后的仿真状态
    """
    if sim_id not in _simulation_sessions:
        return jsonify({
            'error': 'Simulation not found',
            'message': f'未找到仿真会话: {sim_id}'
        }), 404
    
    try:
        simulation = _simulation_sessions[sim_id]
        data = request.get_json() or {}
        time_step = data.get('time_step', 1)
        
        # 执行步长
        simulation.step(time_step)
        
        return jsonify(simulation.get_state())
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '执行仿真步长过程中发生错误'
        }), 500


@simulation_bp.route('/pause/<sim_id>', methods=['POST'])
def pause_simulation(sim_id):
    """
    暂停仿真端点
    
    参数:
        sim_id: 仿真ID
    
    返回:
        JSON响应，包含更新后的仿真状态
    """
    if sim_id not in _simulation_sessions:
        return jsonify({
            'error': 'Simulation not found',
            'message': f'未找到仿真会话: {sim_id}'
        }), 404
    
    simulation = _simulation_sessions[sim_id]
    simulation.is_running = False
    
    return jsonify(simulation.get_state())


@simulation_bp.route('/resume/<sim_id>', methods=['POST'])
def resume_simulation(sim_id):
    """
    恢复仿真端点
    
    参数:
        sim_id: 仿真ID
    
    返回:
        JSON响应，包含更新后的仿真状态
    """
    if sim_id not in _simulation_sessions:
        return jsonify({
            'error': 'Simulation not found',
            'message': f'未找到仿真会话: {sim_id}'
        }), 404
    
    simulation = _simulation_sessions[sim_id]
    if not simulation.is_completed:
        simulation.is_running = True
    
    return jsonify(simulation.get_state())


@simulation_bp.route('/stop/<sim_id>', methods=['POST'])
def stop_simulation(sim_id):
    """
    停止仿真端点
    
    参数:
        sim_id: 仿真ID
    
    返回:
        JSON响应，包含最终仿真状态
    """
    if sim_id not in _simulation_sessions:
        return jsonify({
            'error': 'Simulation not found',
            'message': f'未找到仿真会话: {sim_id}'
        }), 404
    
    simulation = _simulation_sessions[sim_id]
    simulation.is_running = False
    simulation.is_completed = True
    
    # 获取最终状态后删除会话
    state = simulation.get_state()
    del _simulation_sessions[sim_id]
    
    return jsonify(state)


@simulation_bp.route('/list', methods=['GET'])
def list_simulations():
    """
    列出所有仿真会话端点
    
    返回:
        JSON响应，包含所有仿真会话列表
    """
    sessions = []
    for sim_id, simulation in _simulation_sessions.items():
        state = simulation.get_state()
        sessions.append({
            'id': sim_id,
            'intersection_id': state['intersection_id'],
            'is_running': state['is_running'],
            'is_completed': state['is_completed'],
            'progress': state['progress'],
            'current_time': state['current_time'],
            'duration': state['duration']
        })
    
    return jsonify({
        'total': len(sessions),
        'sessions': sessions,
        'timestamp': pd.Timestamp.now().isoformat()
    })


@simulation_bp.route('/demo/run', methods=['GET'])
def demo_run():
    """
    演示仿真端点（无需参数，运行完整仿真并返回结果）
    
    返回:
        JSON响应，包含完整的仿真结果
    """
    try:
        # 创建演示配置 - 优化后的配时方案
        config = {
            'id': 'demo_' + str(uuid.uuid4())[:6],
            'intersection_id': 'demo_intersection',
            'duration': 120,  # 2分钟仿真
            'signal_config': {
                'north_south_green': 45,
                'east_west_green': 20,
                'yellow_time': 3
            },
            'base_signal_config': {
                'north_south_green': 30,
                'east_west_green': 30,
                'yellow_time': 3
            },
            'flow_config': {
                'north': 1200,
                'south': 1100,
                'east': 500,
                'west': 450
            }
        }
        
        # 创建仿真器
        simulation = TrafficSimulation(config)
        
        # 运行基期仿真
        simulation.run_base_simulation()
        
        # 运行优化方案仿真
        simulation.is_running = True
        while simulation.current_time < simulation.duration:
            simulation.step(1)
        
        simulation.is_running = False
        simulation.is_completed = True
        
        # 存储演示会话
        _simulation_sessions[simulation.id] = simulation
        
        # 获取完整状态
        state = simulation.get_state()
        
        # 添加演示信息
        state['is_demo'] = True
        state['scenario'] = '早高峰场景 - 南北方向流量较大'
        state['description'] = '''
            演示说明：
            - 原始配时：南北绿灯30秒，东西绿灯30秒（均等分配）
            - 优化配时：南北绿灯45秒，东西绿灯20秒（按需分配）
            - 流量设置：南北方向流量约为东西方向的2倍
            - 预期效果：优化配时应能显著减少排队长度和等待时间
        '''
        
        return jsonify(state)
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '演示仿真过程中发生错误'
        }), 500


@simulation_bp.route('/compare_timings', methods=['POST'])
def compare_timings():
    """
    比较多个配时方案端点
    
    请求体:
        {
            "intersection_id": "intersection_1",
            "duration": 300,
            "flow_config": {
                "north": 800,
                "south": 750,
                "east": 500,
                "west": 450
            },
            "timing_schemes": [
                {
                    "name": "方案A - 均等分配",
                    "config": {
                        "north_south_green": 30,
                        "east_west_green": 30,
                        "yellow_time": 3
                    }
                },
                {
                    "name": "方案B - 偏南北",
                    "config": {
                        "north_south_green": 45,
                        "east_west_green": 20,
                        "yellow_time": 3
                    }
                }
            ]
        }
    
    返回:
        JSON响应，包含方案比较结果
    """
    try:
        data = request.get_json()
        
        if not data or 'timing_schemes' not in data:
            return jsonify({
                'error': 'Missing timing_schemes parameter',
                'message': '请提供配时方案列表'
            }), 400
        
        intersection_id = data.get('intersection_id', 'comparison_intersection')
        duration = data.get('duration', 300)
        flow_config = data.get('flow_config', {
            'north': 800,
            'south': 750,
            'east': 500,
            'west': 450
        })
        timing_schemes = data['timing_schemes']
        
        results = []
        best_scheme = None
        best_score = -float('inf')
        
        for scheme in timing_schemes:
            scheme_name = scheme.get('name', '未命名方案')
            scheme_config = scheme.get('config', {
                'north_south_green': 30,
                'east_west_green': 30,
                'yellow_time': 3
            })
            
            # 创建仿真器
            config = {
                'id': f'compare_{str(uuid.uuid4())[:6]}',
                'intersection_id': intersection_id,
                'duration': duration,
                'signal_config': scheme_config,
                'flow_config': flow_config
            }
            
            simulation = TrafficSimulation(config)
            simulation.is_running = True
            
            # 运行仿真
            while simulation.current_time < simulation.duration:
                simulation.step(1)
            
            simulation.is_running = False
            simulation.is_completed = True
            
            # 计算综合评分
            # 评分依据：排队长度（越低越好）、等待时间（越低越好）、通行率（越高越好）
            stats = simulation.statistics
            score = (
                -stats['average_queue_length'] * 10 +  # 排队惩罚
                -stats['average_wait_time'] +            # 等待时间惩罚
                stats['throughput_rate'] * 100           # 通行率奖励
            )
            
            result = {
                'name': scheme_name,
                'config': scheme_config,
                'cycle_length': simulation.calculate_cycle_length(scheme_config),
                'statistics': stats,
                'score': round(score, 2)
            }
            
            results.append(result)
            
            # 追踪最佳方案
            if score > best_score:
                best_score = score
                best_scheme = scheme_name
        
        # 对结果按评分排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        # 计算改进百分比（相对于最差方案）
        if len(results) >= 2:
            worst_score = results[-1]['score']
            best_score_result = results[0]['score']
            
            if worst_score != best_score_result:
                for r in results:
                    r['improvement_vs_worst'] = round(
                        ((r['score'] - worst_score) / abs(best_score_result - worst_score)) * 100, 1
                    )
        
        return jsonify({
            'message': 'Timing schemes compared successfully',
            'parameters': {
                'intersection_id': intersection_id,
                'duration': duration,
                'flow_config': flow_config
            },
            'total_schemes': len(results),
            'best_scheme': best_scheme,
            'results': results,
            'timestamp': pd.Timestamp.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'message': '方案比较过程中发生错误'
        }), 500
