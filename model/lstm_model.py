#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LSTM模型模块

这个模块提供LSTM模型的构建、训练、预测和评估功能。
支持在TensorFlow不可用时使用模拟预测。
"""

import numpy as np
import os
import sys
import joblib

# 确保项目根目录在Python路径中
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_current_dir)

if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

# 尝试导入TensorFlow和Keras
TF_AVAILABLE = False
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, load_model
    from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
    TF_AVAILABLE = True
    print("TensorFlow 已加载")
except ImportError as e:
    print(f"警告: TensorFlow 不可用 ({e})，将使用模拟预测")
    TF_AVAILABLE = False

# 导入模型配置
try:
    from model.config import ModelConfig
except ImportError:
    # 如果无法导入，创建一个简化的配置
    class ModelConfig:
        INPUT_DIM = 10
        HIDDEN_DIM = 128
        NUM_LAYERS = 2
        DROPOUT = 0.2
        OUTPUT_DIM = 15
        BATCH_SIZE = 64
        EPOCHS = 100
        LEARNING_RATE = 0.001
        VALIDATION_SPLIT = 0.1
        EARLY_STOPPING_PATIENCE = 10
        TIME_STEPS = 60
        PREDICTION_HORIZON = 15
        TARGET_COLUMN = 'flow'
        MODEL_DIR = os.path.join(_project_root, 'model', 'saved_models')
        MODEL_NAME = 'traffic_flow_lstm.h5'
        SCALER_NAME = 'scaler.pkl'
        
        @classmethod
        def get_model_path(cls, intersection_id='default'):
            if not os.path.exists(cls.MODEL_DIR):
                os.makedirs(cls.MODEL_DIR, exist_ok=True)
            if intersection_id == 'default':
                return os.path.join(cls.MODEL_DIR, cls.MODEL_NAME)
            else:
                return os.path.join(cls.MODEL_DIR, f'{intersection_id}_{cls.MODEL_NAME}')
        
        @classmethod
        def get_scaler_path(cls, intersection_id='default'):
            if not os.path.exists(cls.MODEL_DIR):
                os.makedirs(cls.MODEL_DIR, exist_ok=True)
            if intersection_id == 'default':
                return os.path.join(cls.MODEL_DIR, cls.SCALER_NAME)
            else:
                return os.path.join(cls.MODEL_DIR, f'{intersection_id}_{cls.SCALER_NAME}')


# 模拟模型类（当TensorFlow不可用时使用）
class MockModel:
    """模拟Keras模型"""
    
    def __init__(self, input_shape, output_dim):
        self.input_shape = input_shape
        self.output_dim = output_dim
        self._trained = False
        self._weights = None
        print(f"创建模拟模型 (输入形状: {input_shape}, 输出维度: {output_dim})")
    
    def fit(self, X_train, y_train, batch_size=32, epochs=100, 
            validation_data=None, callbacks=None, verbose=1):
        """模拟训练"""
        self._trained = True
        # 创建简单的线性模型权重
        n_features = X_train.shape[2]
        n_output = y_train.shape[1] if y_train.ndim > 1 else 1
        
        # 初始化权重（简单的随机值）
        self._weights = {
            'input_weights': np.random.randn(n_features, n_output) * 0.01,
            'bias': np.zeros(n_output)
        }
        
        print(f"模拟训练完成 (epoch={epochs}, batch_size={batch_size})")
        
        # 返回模拟的训练历史
        class MockHistory:
            def __init__(self):
                self.history = {
                    'loss': [0.5 - 0.4 * (i / epochs) for i in range(epochs)],
                    'mae': [0.3 - 0.2 * (i / epochs) for i in range(epochs)],
                    'mse': [0.25 - 0.2 * (i / epochs) for i in range(epochs)]
                }
                if validation_data:
                    self.history['val_loss'] = [0.55 - 0.35 * (i / epochs) for i in range(epochs)]
                    self.history['val_mae'] = [0.35 - 0.15 * (i / epochs) for i in range(epochs)]
                    self.history['val_mse'] = [0.3 - 0.15 * (i / epochs) for i in range(epochs)]
        
        return MockHistory()
    
    def predict(self, X, verbose=0):
        """模拟预测"""
        if not self._trained:
            # 如果没有训练，使用基于输入的简单预测
            # 取最近几个时间步的平均值，加上一些趋势
            batch_size = X.shape[0]
            predictions = []
            
            for i in range(batch_size):
                # 取最后几个时间步的平均
                recent_values = X[i, -10:, 0] if X.shape[2] > 0 else np.ones(10)
                base_value = np.mean(recent_values)
                
                # 添加一些趋势（基于最近的变化）
                if len(recent_values) >= 5:
                    trend = (recent_values[-1] - recent_values[0]) / 5
                else:
                    trend = 0
                
                # 生成预测序列
                pred_sequence = []
                for j in range(self.output_dim):
                    # 基础值 + 趋势 * 时间 + 小噪声
                    pred = base_value + trend * j * 0.1 + np.random.normal(0, 0.05)
                    # 确保在合理范围内
                    pred = max(0, min(1, pred))
                    pred_sequence.append(pred)
                predictions.append(pred_sequence)
            
            return np.array(predictions)
        
        # 如果有训练权重，使用简单的线性预测
        n_features = X.shape[2]
        n_output = self.output_dim
        
        # 取最后一个时间步的特征进行预测
        last_step = X[:, -1, :]  # (batch_size, n_features)
        
        # 简单的线性预测
        predictions = np.dot(last_step, self._weights['input_weights']) + self._weights['bias']
        
        # 确保形状正确
        if predictions.ndim == 1:
            predictions = predictions.reshape(-1, 1)
        
        return predictions
    
    def save(self, filepath):
        """模拟保存模型"""
        # 保存为numpy格式
        save_data = {
            'input_shape': self.input_shape,
            'output_dim': self.output_dim,
            'trained': self._trained,
            'weights': self._weights
        }
        np.savez(filepath.replace('.h5', '.npz'), **save_data)
        print(f"模拟模型已保存到: {filepath}")
    
    def summary(self):
        """模拟模型摘要"""
        print(f"模拟LSTM模型:")
        print(f"  输入形状: {self.input_shape}")
        print(f"  输出维度: {self.output_dim}")
        print(f"  状态: {'已训练' if self._trained else '未训练'}")


def build_lstm_model(input_shape, output_dim=ModelConfig.OUTPUT_DIM, 
                      hidden_dim=ModelConfig.HIDDEN_DIM, 
                      num_layers=ModelConfig.NUM_LAYERS,
                      dropout=ModelConfig.DROPOUT,
                      learning_rate=ModelConfig.LEARNING_RATE):
    """
    构建LSTM模型用于交通流量预测
    
    参数:
    input_shape: 输入形状 (时间步长, 特征数)
    output_dim: 输出维度（预测时间步长）
    hidden_dim: LSTM隐藏层维度
    num_layers: LSTM层数
    dropout: Dropout率
    learning_rate: 学习率
    
    返回:
    编译好的Keras模型或模拟模型
    """
    if TF_AVAILABLE:
        model = Sequential()
        
        # 第一层LSTM
        if num_layers == 1:
            model.add(LSTM(
                units=hidden_dim,
                input_shape=input_shape,
                return_sequences=False
            ))
        else:
            model.add(LSTM(
                units=hidden_dim,
                input_shape=input_shape,
                return_sequences=True
            ))
            model.add(Dropout(dropout))
            model.add(BatchNormalization())
            
            # 中间层LSTM
            for i in range(1, num_layers - 1):
                model.add(LSTM(
                    units=hidden_dim,
                    return_sequences=True
                ))
                model.add(Dropout(dropout))
                model.add(BatchNormalization())
            
            # 最后一层LSTM
            model.add(LSTM(
                units=hidden_dim,
                return_sequences=False
            ))
            model.add(Dropout(dropout))
            model.add(BatchNormalization())
        
        # 全连接层
        model.add(Dense(units=hidden_dim // 2, activation='relu'))
        model.add(Dropout(dropout))
        model.add(Dense(units=output_dim, activation='linear'))
        
        # 编译模型
        optimizer = Adam(learning_rate=learning_rate)
        model.compile(
            optimizer=optimizer,
            loss='mean_squared_error',
            metrics=['mae', 'mse']
        )
        
        return model
    else:
        # 返回模拟模型
        return MockModel(input_shape, output_dim)


def train_model(model, X_train, y_train, X_val=None, y_val=None,
                batch_size=ModelConfig.BATCH_SIZE,
                epochs=ModelConfig.EPOCHS,
                model_path=None,
                callbacks=None):
    """
    训练LSTM模型
    
    参数:
    model: Keras模型或模拟模型
    X_train: 训练输入
    y_train: 训练目标
    X_val: 验证输入
    y_val: 验证目标
    batch_size: 批次大小
    epochs: 训练轮数
    model_path: 模型保存路径
    callbacks: 回调函数列表
    
    返回:
    训练历史
    """
    if TF_AVAILABLE and not isinstance(model, MockModel):
        # 默认回调函数
        if callbacks is None:
            callbacks = []
            
            # 早停
            early_stopping = EarlyStopping(
                monitor='val_loss' if X_val is not None else 'loss',
                patience=ModelConfig.EARLY_STOPPING_PATIENCE,
                restore_best_weights=True,
                verbose=1
            )
            callbacks.append(early_stopping)
            
            # 模型检查点
            if model_path:
                checkpoint = ModelCheckpoint(
                    model_path,
                    monitor='val_loss' if X_val is not None else 'loss',
                    save_best_only=True,
                    verbose=1
                )
                callbacks.append(checkpoint)
            
            # 学习率调整
            reduce_lr = ReduceLROnPlateau(
                monitor='val_loss' if X_val is not None else 'loss',
                factor=0.5,
                patience=5,
                min_lr=1e-6,
                verbose=1
            )
            callbacks.append(reduce_lr)
        
        # 准备验证数据
        validation_data = (X_val, y_val) if X_val is not None and y_val is not None else None
        
        # 训练模型
        history = model.fit(
            X_train, y_train,
            batch_size=batch_size,
            epochs=epochs,
            validation_data=validation_data,
            callbacks=callbacks,
            verbose=1
        )
        
        return history
    else:
        # 模拟训练
        return model.fit(
            X_train, y_train,
            batch_size=batch_size,
            epochs=epochs,
            validation_data=(X_val, y_val) if X_val is not None else None
        )


def save_model(model, model_path, scaler=None, scaler_path=None):
    """
    保存模型和scaler
    
    参数:
    model: Keras模型或模拟模型
    model_path: 模型保存路径
    scaler: 数据归一化scaler
    scaler_path: scaler保存路径
    """
    # 确保目录存在
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    # 保存模型
    model.save(model_path)
    print(f"模型已保存到: {model_path}")
    
    # 保存scaler
    if scaler is not None and scaler_path is not None:
        os.makedirs(os.path.dirname(scaler_path), exist_ok=True)
        joblib.dump(scaler, scaler_path)
        print(f"Scaler已保存到: {scaler_path}")


def load_trained_model(model_path):
    """
    加载训练好的模型
    
    参数:
    model_path: 模型路径
    
    返回:
    加载的Keras模型或模拟模型
    """
    if not os.path.exists(model_path):
        # 尝试查找npz格式
        npz_path = model_path.replace('.h5', '.npz')
        if os.path.exists(npz_path):
            # 加载模拟模型
            data = np.load(npz_path, allow_pickle=True)
            model = MockModel(
                input_shape=tuple(data['input_shape']) if isinstance(data['input_shape'], np.ndarray) else data['input_shape'],
                output_dim=int(data['output_dim'])
            )
            model._trained = bool(data['trained'])
            model._weights = data['weights'].item() if data['weights'] is not None else None
            print(f"模拟模型已从 {model_path} 加载")
            return model
        raise FileNotFoundError(f"模型文件不存在: {model_path}")
    
    if TF_AVAILABLE:
        try:
            model = load_model(model_path)
            print(f"模型已从 {model_path} 加载")
            return model
        except Exception as e:
            print(f"无法加载Keras模型: {e}，尝试加载模拟模型")
    
    # 尝试加载模拟模型
    npz_path = model_path.replace('.h5', '.npz')
    if os.path.exists(npz_path):
        data = np.load(npz_path, allow_pickle=True)
        model = MockModel(
            input_shape=tuple(data['input_shape']) if isinstance(data['input_shape'], np.ndarray) else data['input_shape'],
            output_dim=int(data['output_dim'])
        )
        model._trained = bool(data['trained'])
        model._weights = data['weights'].item() if data['weights'] is not None else None
        print(f"模拟模型已从 {npz_path} 加载")
        return model
    
    raise FileNotFoundError(f"无法加载模型: {model_path}")


def load_scaler(scaler_path):
    """
    加载保存的scaler
    
    参数:
    scaler_path: scaler路径
    
    返回:
    加载的scaler对象
    """
    if not os.path.exists(scaler_path):
        raise FileNotFoundError(f"Scaler文件不存在: {scaler_path}")
    
    scaler = joblib.load(scaler_path)
    print(f"Scaler已从 {scaler_path} 加载")
    
    return scaler


def predict_with_model(model, X, scaler=None, target_index=0):
    """
    使用模型进行预测
    
    参数:
    model: Keras模型或模拟模型
    X: 输入数据
    scaler: 用于反归一化的scaler
    target_index: 目标特征在scaler中的索引
    
    返回:
    预测结果（如果提供scaler则反归一化）
    """
    # 确保输入是numpy数组
    X = np.array(X)
    
    # 进行预测
    predictions = model.predict(X, verbose=0)
    
    # 反归一化（如果提供了scaler）
    if scaler is not None:
        # 创建一个与scaler期望形状相同的数组
        dummy_array = np.zeros((len(predictions), scaler.n_features_in_))
        dummy_array[:, target_index] = predictions.flatten()
        
        # 反归一化
        predictions = scaler.inverse_transform(dummy_array)[:, target_index]
    
    return predictions


def evaluate_model(model, X_test, y_test, scaler=None, target_index=0):
    """
    评估模型性能
    
    参数:
    model: Keras模型或模拟模型
    X_test: 测试输入
    y_test: 测试目标
    scaler: 用于反归一化的scaler
    target_index: 目标特征在scaler中的索引
    
    返回:
    评估指标字典
    """
    # 进行预测
    y_pred = model.predict(X_test, verbose=0)
    
    # 反归一化（如果提供了scaler）
    if scaler is not None:
        # 反归一化预测值
        dummy_pred = np.zeros((len(y_pred), scaler.n_features_in_))
        dummy_pred[:, target_index] = y_pred.flatten()
        y_pred_denorm = scaler.inverse_transform(dummy_pred)[:, target_index]
        
        # 反归一化真实值
        dummy_true = np.zeros((len(y_test), scaler.n_features_in_))
        dummy_true[:, target_index] = y_test.flatten()
        y_test_denorm = scaler.inverse_transform(dummy_true)[:, target_index]
    else:
        y_pred_denorm = y_pred.flatten()
        y_test_denorm = y_test.flatten()
    
    # 计算评估指标
    mse = np.mean((y_pred_denorm - y_test_denorm) ** 2)
    rmse = np.sqrt(mse)
    mae = np.mean(np.abs(y_pred_denorm - y_test_denorm))
    mape = np.mean(np.abs((y_test_denorm - y_pred_denorm) / (y_test_denorm + 1e-8))) * 100
    
    metrics = {
        'mse': mse,
        'rmse': rmse,
        'mae': mae,
        'mape': mape
    }
    
    print(f"模型评估指标:")
    print(f"  MSE: {mse:.4f}")
    print(f"  RMSE: {rmse:.4f}")
    print(f"  MAE: {mae:.4f}")
    print(f"  MAPE: {mape:.2f}%")
    
    return metrics


if __name__ == "__main__":
    # 测试模型构建
    print("测试LSTM模型构建...")
    
    # 模拟输入形状
    time_steps = 60
    features = 10
    input_shape = (time_steps, features)
    
    # 构建模型
    model = build_lstm_model(input_shape=input_shape)
    
    # 打印模型摘要
    print("\n模型架构:")
    model.summary()
    
    # 生成模拟数据
    print("\n生成模拟训练数据...")
    X_train = np.random.rand(1000, time_steps, features)
    y_train = np.random.rand(1000, 15)  # 预测15个时间步
    
    X_val = np.random.rand(100, time_steps, features)
    y_val = np.random.rand(100, 15)
    
    # 训练模型（仅测试，使用少量epoch）
    print("\n测试模型训练（少量epoch）...")
    history = train_model(
        model,
        X_train, y_train,
        X_val, y_val,
        epochs=5,
        batch_size=32
    )
    
    # 测试预测
    print("\n测试预测...")
    X_test = np.random.rand(10, time_steps, features)
    predictions = predict_with_model(model, X_test)
    print(f"预测结果形状: {predictions.shape}")
    print(f"预测结果示例: {predictions[0][:5]}")
    
    print("\n模型构建和训练测试完成!")
