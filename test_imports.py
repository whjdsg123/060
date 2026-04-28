#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
系统模块导入测试脚本

这个脚本测试所有核心模块是否可以正确导入。
"""

import os
import sys

# 确保项目根目录在Python路径中
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

print("="*60)
print("系统模块导入测试")
print("="*60)
print(f"项目根目录: {project_root}")
print(f"Python版本: {sys.version}")
print("="*60)

# 测试结果字典
test_results = {}


def test_import(module_name, import_func):
    """测试模块导入"""
    print(f"\n测试 {module_name}...")
    try:
        import_func()
        print(f"  ✓ {module_name} 导入成功")
        test_results[module_name] = 'success'
        return True
    except Exception as e:
        print(f"  ✗ {module_name} 导入失败: {e}")
        test_results[module_name] = f'failed: {e}'
        return False


# 1. 测试数据模块
def test_data_module():
    from data.data_loader import load_traffic_data, generate_synthetic_data, save_data, get_intersection_data
    from data.preprocessing import normalize_data, create_sequences, split_data, add_time_features, handle_missing_values
    
    # 测试生成合成数据
    print("    - 测试 generate_synthetic_data...")
    df = generate_synthetic_data(num_intersections=2, num_days=1, time_interval=15)
    print(f"      生成数据形状: {df.shape}")
    
    # 测试添加时间特征
    print("    - 测试 add_time_features...")
    df_with_features = add_time_features(df, 'timestamp')
    print(f"      特征数: {len(df_with_features.columns)}")
    
    # 测试归一化
    print("    - 测试 normalize_data...")
    normalized_df, scaler = normalize_data(df_with_features, target_column='flow')
    print(f"      归一化完成，scaler类型: {type(scaler).__name__}")
    
    return True


test_import("数据模块 (data)", test_data_module)


# 2. 测试优化模块
def test_optimization_module():
    from optimization.genetic_algorithm import (
        TrafficSignalConfig, 
        GeneticAlgorithmOptimizer, 
        optimize_traffic_signal
    )
    
    # 测试创建配置
    print("    - 测试 TrafficSignalConfig...")
    config = TrafficSignalConfig(
        intersection_id='test_intersection',
        predicted_flows=np.array([1200, 1000, 800, 900]),
        queue_lengths=np.array([15, 12, 8, 10]),
        current_time='08:30'
    )
    print(f"      配置创建成功，路口ID: {config.intersection_id}")
    
    # 测试简化优化（使用较少代数）
    print("    - 测试 optimize_traffic_signal (简化版)...")
    result = optimize_traffic_signal(
        predicted_flows=np.array([1200, 1000, 800, 900]),
        queue_lengths=np.array([15, 12, 8, 10]),
        intersection_id='test',
        current_time='08:30',
        generations=10,  # 使用较少代数进行测试
        population_size=20
    )
    print(f"      优化完成，最优配时: {result['optimized_timing']}")
    
    return True


import numpy as np
test_import("优化模块 (optimization)", test_optimization_module)


# 3. 测试模型模块
def test_model_module():
    from model.config import ModelConfig
    from model.lstm_model import (
        build_lstm_model, 
        train_model, 
        predict_with_model,
        TF_AVAILABLE,
        MockModel
    )
    
    print(f"    - TensorFlow可用: {TF_AVAILABLE}")
    
    # 测试模型构建
    print("    - 测试 build_lstm_model...")
    input_shape = (60, 10)  # 60个时间步，10个特征
    output_dim = 15
    
    model = build_lstm_model(input_shape=input_shape, output_dim=output_dim)
    print(f"      模型类型: {type(model).__name__}")
    
    # 测试预测
    print("    - 测试 predict_with_model...")
    X_test = np.random.rand(5, 60, 10)
    predictions = predict_with_model(model, X_test)
    print(f"      预测结果形状: {predictions.shape}")
    
    return True


test_import("模型模块 (model)", test_model_module)


# 4. 测试后端应用
def test_backend_module():
    from backend.app import create_app
    
    print("    - 测试 create_app...")
    app = create_app('default')
    print(f"      Flask应用创建成功")
    print(f"      路由数量: {len(list(app.url_map.iter_rules())) - 1}")  # 减去static路由
    
    # 测试路由
    print("    - 测试路由注册...")
    routes = []
    for rule in app.url_map.iter_rules():
        if rule.endpoint != 'static':
            routes.append(str(rule))
    print(f"      路由: {sorted(routes)[:5]}...")
    
    return True


test_import("后端应用 (backend.app)", test_backend_module)


# 5. 测试路由模块
def test_routes_module():
    # 测试各个路由蓝图
    from backend.app.routes.data import data_bp
    from backend.app.routes.prediction import prediction_bp
    from backend.app.routes.optimization import optimization_bp
    from backend.app.routes.simulation import simulation_bp
    
    print(f"    - data_bp路由数: {len(list(data_bp.url_map.iter_rules()))}")
    print(f"    - prediction_bp路由数: {len(list(prediction_bp.url_map.iter_rules()))}")
    print(f"    - optimization_bp路由数: {len(list(optimization_bp.url_map.iter_rules()))}")
    print(f"    - simulation_bp路由数: {len(list(simulation_bp.url_map.iter_rules()))}")
    
    return True


test_import("路由模块 (backend.app.routes)", test_routes_module)


# 打印测试结果汇总
print("\n" + "="*60)
print("测试结果汇总")
print("="*60)

success_count = 0
failed_count = 0

for module, result in test_results.items():
    if result == 'success':
        print(f"✓ {module}")
        success_count += 1
    else:
        print(f"✗ {module}: {result}")
        failed_count += 1

print("-"*60)
print(f"总计: {len(test_results)} 个模块")
print(f"成功: {success_count} 个")
print(f"失败: {failed_count} 个")
print("="*60)

if failed_count == 0:
    print("\n🎉 所有模块导入测试通过！")
    print("\n您现在可以运行以下命令启动系统：")
    print("  1. 启动后端API服务:")
    print("     python run_backend.py")
    print("\n  2. 启动前端Vue应用:")
    print("     cd frontend")
    print("     npm install")
    print("     npm run serve")
    print("\n  3. API测试端点:")
    print("     http://localhost:5000/api/data/health")
    print("     http://localhost:5000/api/prediction/health")
    print("     http://localhost:5000/api/optimization/health")
    print("     http://localhost:5000/api/simulation/health")
else:
    print("\n⚠️ 部分模块导入失败，请检查错误信息。")
