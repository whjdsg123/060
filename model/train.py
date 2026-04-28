import numpy as np
import pandas as pd
import os
import sys
import argparse

# 添加项目根目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from model.config import ModelConfig
from model.lstm_model import (
    build_lstm_model, train_model, save_model, 
    evaluate_model, load_trained_model
)
from data.data_loader import load_traffic_data, get_intersection_data, generate_synthetic_data
from data.preprocessing import (
    normalize_data, create_sequences, split_data, 
    add_time_features, handle_missing_values
)


def train_intersection_model(intersection_id, data, 
                              time_steps=ModelConfig.TIME_STEPS,
                              prediction_horizon=ModelConfig.PREDICTION_HORIZON,
                              target_column=ModelConfig.TARGET_COLUMN,
                              epochs=ModelConfig.EPOCHS,
                              batch_size=ModelConfig.BATCH_SIZE,
                              model_path=None,
                              scaler_path=None):
    """
    训练单个路口的模型
    
    参数:
    intersection_id: 路口ID
    data: 包含所有路口数据的DataFrame
    time_steps: 输入时间步长
    prediction_horizon: 预测时间步长
    target_column: 目标列名
    epochs: 训练轮数
    batch_size: 批次大小
    model_path: 模型保存路径
    scaler_path: scaler保存路径
    
    返回:
    训练好的模型和评估指标
    """
    print(f"\n{'='*60}")
    print(f"开始训练路口 {intersection_id} 的模型")
    print(f"{'='*60}")
    
    # 获取指定路口的数据
    print("\n1. 提取路口数据...")
    intersection_data = get_intersection_data(data, intersection_id)
    print(f"   数据量: {len(intersection_data)} 条记录")
    
    # 添加时间特征
    print("\n2. 添加时间特征...")
    if 'timestamp' in intersection_data.columns:
        intersection_data = add_time_features(intersection_data, 'timestamp')
        print(f"   添加后特征数: {len(intersection_data.columns)}")
    
    # 处理缺失值
    print("\n3. 处理缺失值...")
    intersection_data = handle_missing_values(intersection_data, method='interpolate')
    print(f"   处理后数据量: {len(intersection_data)} 条记录")
    
    # 归一化数据
    print("\n4. 归一化数据...")
    normalized_data, scaler = normalize_data(intersection_data, target_column=target_column)
    print(f"   归一化完成，使用MinMaxScaler")
    
    # 创建时间序列
    print("\n5. 创建时间序列...")
    X, y = create_sequences(
        normalized_data,
        time_steps=time_steps,
        prediction_horizon=prediction_horizon,
        target_column=target_column
    )
    print(f"   输入序列形状: {X.shape}")
    print(f"   目标序列形状: {y.shape}")
    
    # 划分数据集
    print("\n6. 划分数据集...")
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(
        X, y, test_size=0.2, validation_size=0.1, shuffle=False
    )
    print(f"   训练集: {X_train.shape[0]} 样本")
    print(f"   验证集: {X_val.shape[0]} 样本" if X_val is not None else "   验证集: 无")
    print(f"   测试集: {X_test.shape[0]} 样本")
    
    # 构建模型
    print("\n7. 构建LSTM模型...")
    input_shape = (X_train.shape[1], X_train.shape[2])
    model = build_lstm_model(
        input_shape=input_shape,
        output_dim=prediction_horizon
    )
    model.summary()
    
    # 训练模型
    print("\n8. 训练模型...")
    history = train_model(
        model,
        X_train, y_train,
        X_val, y_val,
        batch_size=batch_size,
        epochs=epochs,
        model_path=model_path
    )
    
    # 评估模型
    print("\n9. 评估模型...")
    metrics = evaluate_model(
        model,
        X_test, y_test,
        scaler=scaler,
        target_index=list(normalized_data.columns).index(target_column)
    )
    
    # 保存模型和scaler
    print("\n10. 保存模型...")
    if model_path is None:
        model_path = ModelConfig.get_model_path(intersection_id)
    if scaler_path is None:
        scaler_path = ModelConfig.get_scaler_path(intersection_id)
    
    save_model(model, model_path, scaler, scaler_path)
    
    print(f"\n{'='*60}")
    print(f"路口 {intersection_id} 模型训练完成!")
    print(f"{'='*60}")
    
    return model, scaler, metrics, history


def train_all_intersections(data, 
                             time_steps=ModelConfig.TIME_STEPS,
                             prediction_horizon=ModelConfig.PREDICTION_HORIZON,
                             target_column=ModelConfig.TARGET_COLUMN,
                             epochs=ModelConfig.EPOCHS,
                             batch_size=ModelConfig.BATCH_SIZE,
                             save_dir=None):
    """
    训练所有路口的模型
    
    参数:
    data: 包含所有路口数据的DataFrame
    time_steps: 输入时间步长
    prediction_horizon: 预测时间步长
    target_column: 目标列名
    epochs: 训练轮数
    batch_size: 批次大小
    save_dir: 保存目录
    
    返回:
    所有路口的训练结果字典
    """
    # 获取所有路口ID
    intersection_ids = data['intersection_id'].unique()
    print(f"发现 {len(intersection_ids)} 个路口: {intersection_ids.tolist()}")
    
    # 训练每个路口的模型
    results = {}
    
    for intersection_id in intersection_ids:
        try:
            model, scaler, metrics, history = train_intersection_model(
                intersection_id=intersection_id,
                data=data,
                time_steps=time_steps,
                prediction_horizon=prediction_horizon,
                target_column=target_column,
                epochs=epochs,
                batch_size=batch_size
            )
            
            results[intersection_id] = {
                'status': 'success',
                'metrics': metrics,
                'history': history.history
            }
        except Exception as e:
            results[intersection_id] = {
                'status': 'failed',
                'error': str(e)
            }
            print(f"训练路口 {intersection_id} 时出错: {str(e)}")
    
    # 打印汇总
    print(f"\n{'='*60}")
    print(f"训练汇总")
    print(f"{'='*60}")
    
    success_count = sum(1 for r in results.values() if r['status'] == 'success')
    failed_count = len(results) - success_count
    
    print(f"总路口数: {len(results)}")
    print(f"成功: {success_count}")
    print(f"失败: {failed_count}")
    
    for intersection_id, result in results.items():
        if result['status'] == 'success':
            print(f"\n路口 {intersection_id}:")
            print(f"  MAPE: {result['metrics']['mape']:.2f}%")
            print(f"  RMSE: {result['metrics']['rmse']:.4f}")
    
    return results


def main():
    """
    主函数：解析命令行参数并执行训练
    """
    parser = argparse.ArgumentParser(description='训练交通流量预测LSTM模型')
    
    # 数据参数
    parser.add_argument('--data_path', type=str, default=None,
                        help='数据文件路径（如果不提供则生成合成数据）')
    parser.add_argument('--num_intersections', type=int, default=5,
                        help='生成合成数据时的路口数量')
    parser.add_argument('--num_days', type=int, default=30,
                        help='生成合成数据时的天数')
    
    # 模型参数
    parser.add_argument('--time_steps', type=int, default=ModelConfig.TIME_STEPS,
                        help='输入时间步长（分钟）')
    parser.add_argument('--prediction_horizon', type=int, default=ModelConfig.PREDICTION_HORIZON,
                        help='预测时间步长（分钟）')
    parser.add_argument('--target_column', type=str, default=ModelConfig.TARGET_COLUMN,
                        help='目标列名')
    
    # 训练参数
    parser.add_argument('--epochs', type=int, default=ModelConfig.EPOCHS,
                        help='训练轮数')
    parser.add_argument('--batch_size', type=int, default=ModelConfig.BATCH_SIZE,
                        help='批次大小')
    
    # 其他参数
    parser.add_argument('--intersection_id', type=str, default=None,
                        help='指定训练单个路口的模型（如果不指定则训练所有路口）')
    parser.add_argument('--save_dir', type=str, default=ModelConfig.MODEL_DIR,
                        help='模型保存目录')
    
    args = parser.parse_args()
    
    # 加载或生成数据
    print(f"\n{'='*60}")
    print(f"交通流量预测模型训练")
    print(f"{'='*60}")
    
    if args.data_path and os.path.exists(args.data_path):
        print(f"\n加载数据从: {args.data_path}")
        data = load_traffic_data(args.data_path)
    else:
        print(f"\n生成合成数据...")
        print(f"  路口数量: {args.num_intersections}")
        print(f"  天数: {args.num_days}")
        data = generate_synthetic_data(
            num_intersections=args.num_intersections,
            num_days=args.num_days,
            time_interval=5
        )
        print(f"生成数据量: {len(data)} 条记录")
    
    # 训练模型
    if args.intersection_id:
        # 训练单个路口
        results = train_intersection_model(
            intersection_id=args.intersection_id,
            data=data,
            time_steps=args.time_steps,
            prediction_horizon=args.prediction_horizon,
            target_column=args.target_column,
            epochs=args.epochs,
            batch_size=args.batch_size
        )
    else:
        # 训练所有路口
        results = train_all_intersections(
            data=data,
            time_steps=args.time_steps,
            prediction_horizon=args.prediction_horizon,
            target_column=args.target_column,
            epochs=args.epochs,
            batch_size=args.batch_size,
            save_dir=args.save_dir
        )
    
    print(f"\n{'='*60}")
    print(f"训练完成!")
    print(f"{'='*60}")
    
    return results


if __name__ == "__main__":
    main()
