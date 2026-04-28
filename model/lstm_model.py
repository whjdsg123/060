import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
import os
import joblib

from model.config import ModelConfig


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
    编译好的Keras模型
    """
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


def train_model(model, X_train, y_train, X_val=None, y_val=None,
                batch_size=ModelConfig.BATCH_SIZE,
                epochs=ModelConfig.EPOCHS,
                model_path=None,
                callbacks=None):
    """
    训练LSTM模型
    
    参数:
    model: Keras模型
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


def save_model(model, model_path, scaler=None, scaler_path=None):
    """
    保存模型和scaler
    
    参数:
    model: Keras模型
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
    加载的Keras模型
    """
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"模型文件不存在: {model_path}")
    
    model = load_model(model_path)
    print(f"模型已从 {model_path} 加载")
    
    return model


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
    model: Keras模型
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
    model: Keras模型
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
    
    print("\n模型构建和训练测试完成!")
