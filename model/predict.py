import numpy as np
import pandas as pd
import os
import sys

# 确保项目根目录在Python路径中
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_current_dir)

if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

# 导入模型配置
try:
    from model.config import ModelConfig
except ImportError:
    # 如果无法导入，创建一个简化的配置
    class ModelConfig:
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

# 导入LSTM模型模块
try:
    from model.lstm_model import load_trained_model, load_scaler, predict_with_model, MockModel, build_lstm_model
    LSTM_MODULE_AVAILABLE = True
except ImportError as e:
    print(f"警告: 无法导入LSTM模型模块: {e}")
    LSTM_MODULE_AVAILABLE = False
    
    # 如果无法导入，创建模拟函数
    def load_trained_model(model_path):
        """模拟加载模型"""
        print(f"模拟加载模型: {model_path}")
        # 返回一个模拟模型
        input_shape = (ModelConfig.TIME_STEPS, 10)
        output_dim = ModelConfig.PREDICTION_HORIZON
        model = MockModel(input_shape, output_dim)
        model._trained = True
        return model
    
    def load_scaler(scaler_path):
        """模拟加载scaler"""
        print(f"模拟加载scaler: {scaler_path}")
        return None
    
    def predict_with_model(model, X, scaler=None, target_index=0):
        """模拟预测"""
        X = np.array(X)
        # 使用输入数据生成模拟预测
        batch_size = X.shape[0]
        predictions = []
        
        for i in range(batch_size):
            # 取最后几个时间步的平均
            recent_values = X[i, -10:, 0] if X.shape[2] > 0 else np.ones(10)
            base_value = np.mean(recent_values)
            
            # 生成预测序列
            pred_sequence = []
            for j in range(ModelConfig.PREDICTION_HORIZON):
                pred = base_value * (1 + np.random.normal(0, 0.1))
                pred_sequence.append(pred)
            predictions.append(pred_sequence)
        
        result = np.array(predictions)
        
        # 如果有scaler，反归一化（简化版）
        if scaler is not None and hasattr(scaler, 'inverse_transform'):
            pass
        
        return result.flatten() if result.ndim > 1 and result.shape[0] == 1 else result

# 导入数据预处理模块
try:
    from data.preprocessing import normalize_data, create_sequences
    DATA_MODULE_AVAILABLE = True
except ImportError as e:
    print(f"警告: 无法导入数据预处理模块: {e}")
    DATA_MODULE_AVAILABLE = False
    
    # 如果无法导入，创建模拟函数
    def normalize_data(df, target_column='flow', method='minmax'):
        """模拟归一化"""
        from sklearn.preprocessing import MinMaxScaler
        
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        scaler = MinMaxScaler(feature_range=(0, 1))
        
        normalized_values = scaler.fit_transform(df[numeric_columns])
        
        normalized_df = df.copy()
        normalized_df[numeric_columns] = normalized_values
        
        return normalized_df, scaler
    
    def create_sequences(data, time_steps=60, prediction_horizon=15, target_column='flow'):
        """模拟创建时间序列"""
        if isinstance(data, pd.DataFrame):
            numeric_data = data.select_dtypes(include=[np.number]).values
        else:
            numeric_data = np.array(data)
        
        X, y = [], []
        
        for i in range(time_steps, len(numeric_data) - prediction_horizon + 1):
            X.append(numeric_data[i-time_steps:i, :])
            y.append(numeric_data[i:i+prediction_horizon, 0])
        
        return np.array(X), np.array(y)


def load_model(intersection_id='default'):
    """
    加载指定路口的模型
    
    参数:
    intersection_id: 路口ID
    
    返回:
    加载的Keras模型
    """
    model_path = ModelConfig.get_model_path(intersection_id)
    
    # 如果特定路口的模型不存在，尝试加载默认模型
    if not os.path.exists(model_path):
        default_model_path = ModelConfig.get_model_path('default')
        if os.path.exists(default_model_path):
            print(f"未找到路口 {intersection_id} 的模型，使用默认模型")
            model_path = default_model_path
        else:
            raise FileNotFoundError(f"模型文件不存在: {model_path}")
    
    return load_trained_model(model_path)


def get_scaler(intersection_id='default'):
    """
    获取指定路口的scaler
    
    参数:
    intersection_id: 路口ID
    
    返回:
    scaler对象
    """
    scaler_path = ModelConfig.get_scaler_path(intersection_id)
    
    # 如果特定路口的scaler不存在，尝试加载默认scaler
    if not os.path.exists(scaler_path):
        default_scaler_path = ModelConfig.get_scaler_path('default')
        if os.path.exists(default_scaler_path):
            print(f"未找到路口 {intersection_id} 的scaler，使用默认scaler")
            scaler_path = default_scaler_path
        else:
            return None
    
    return load_scaler(scaler_path)


def preprocess_data(historical_data, time_steps=ModelConfig.TIME_STEPS):
    """
    预处理历史数据用于预测
    
    参数:
    historical_data: 历史数据，可以是DataFrame或numpy数组
    time_steps: 输入时间步长
    
    返回:
    预处理后的数据，形状为 (1, time_steps, features)
    """
    # 转换为DataFrame（如果是numpy数组）
    if isinstance(historical_data, np.ndarray):
        # 假设数组形状为 (时间步长, 特征数)
        if historical_data.ndim == 2:
            columns = [f'feature_{i}' for i in range(historical_data.shape[1])]
            historical_data = pd.DataFrame(historical_data, columns=columns)
        else:
            raise ValueError(f"不支持的数组形状: {historical_data.shape}")
    
    # 确保有足够的历史数据
    if len(historical_data) < time_steps:
        raise ValueError(f"历史数据长度 ({len(historical_data)}) 小于所需时间步长 ({time_steps})")
    
    # 选择数值列
    numeric_data = historical_data.select_dtypes(include=[np.number])
    
    # 获取最新的time_steps个数据点
    recent_data = numeric_data.tail(time_steps).values
    
    # 重塑为模型期望的形状 (1, time_steps, features)
    processed_data = recent_data.reshape(1, time_steps, -1)
    
    return processed_data


def predict_traffic_flow(model, processed_data, scaler=None, target_index=0):
    """
    预测交通流量
    
    参数:
    model: 加载的Keras模型
    processed_data: 预处理后的数据
    scaler: 用于反归一化的scaler
    target_index: 目标特征在scaler中的索引
    
    返回:
    预测结果数组
    """
    # 进行预测
    predictions = predict_with_model(model, processed_data, scaler, target_index)
    
    # 确保预测结果是一维数组
    if predictions.ndim > 1:
        predictions = predictions.flatten()
    
    return predictions


def predict_from_dataframe(model, df, scaler=None, 
                            time_steps=ModelConfig.TIME_STEPS,
                            target_column=ModelConfig.TARGET_COLUMN):
    """
    从DataFrame预测交通流量
    
    参数:
    model: 加载的Keras模型
    df: 包含历史数据的DataFrame
    scaler: 用于反归一化的scaler
    time_steps: 输入时间步长
    target_column: 目标列名
    
    返回:
    预测结果数组
    """
    # 预处理数据
    processed_data = preprocess_data(df, time_steps)
    
    # 进行预测
    predictions = predict_traffic_flow(model, processed_data, scaler)
    
    return predictions


def batch_predict(model, data_list, scaler=None, 
                  time_steps=ModelConfig.TIME_STEPS):
    """
    批量预测
    
    参数:
    model: 加载的Keras模型
    data_list: 历史数据列表，每个元素可以是DataFrame或numpy数组
    scaler: 用于反归一化的scaler
    time_steps: 输入时间步长
    
    返回:
    预测结果列表
    """
    predictions_list = []
    
    for i, data in enumerate(data_list):
        try:
            # 预处理数据
            processed_data = preprocess_data(data, time_steps)
            
            # 进行预测
            predictions = predict_traffic_flow(model, processed_data, scaler)
            
            predictions_list.append({
                'index': i,
                'predictions': predictions.tolist(),
                'status': 'success'
            })
        except Exception as e:
            predictions_list.append({
                'index': i,
                'error': str(e),
                'status': 'failed'
            })
    
    return predictions_list


def generate_prediction_timestamps(start_time, prediction_horizon=15, time_interval=1):
    """
    生成预测时间戳
    
    参数:
    start_time: 开始时间
    prediction_horizon: 预测时间步长（分钟）
    time_interval: 时间间隔（分钟）
    
    返回:
    时间戳列表
    """
    if isinstance(start_time, str):
        start_time = pd.to_datetime(start_time)
    
    timestamps = []
    for i in range(prediction_horizon):
        timestamp = start_time + pd.Timedelta(minutes=i * time_interval)
        timestamps.append(timestamp.isoformat())
    
    return timestamps


def format_prediction_output(predictions, start_time, intersection_id='default'):
    """
    格式化预测输出
    
    参数:
    predictions: 预测结果数组
    start_time: 开始时间
    intersection_id: 路口ID
    
    返回:
    格式化的预测结果字典
    """
    # 生成时间戳
    timestamps = generate_prediction_timestamps(start_time, len(predictions))
    
    # 构建预测结果列表
    prediction_list = []
    for i, (timestamp, prediction) in enumerate(zip(timestamps, predictions)):
        prediction_list.append({
            'minute': i + 1,
            'timestamp': timestamp,
            'predicted_flow': float(prediction)
        })
    
    # 计算统计信息
    stats = {
        'min_flow': float(np.min(predictions)),
        'max_flow': float(np.max(predictions)),
        'mean_flow': float(np.mean(predictions)),
        'std_flow': float(np.std(predictions))
    }
    
    # 构建完整输出
    output = {
        'intersection_id': intersection_id,
        'prediction_start_time': start_time.isoformat() if hasattr(start_time, 'isoformat') else str(start_time),
        'prediction_horizon_minutes': len(predictions),
        'predictions': prediction_list,
        'statistics': stats,
        'prediction_timestamp': pd.Timestamp.now().isoformat()
    }
    
    return output


if __name__ == "__main__":
    # 测试预测功能
    print("测试预测功能...")
    
    # 生成模拟历史数据
    print("\n生成模拟历史数据...")
    time_steps = 60
    features = 10
    
    # 生成模拟数据（60个时间步，10个特征）
    historical_data = np.random.rand(time_steps, features)
    
    # 预处理数据
    print("\n预处理数据...")
    processed_data = preprocess_data(historical_data, time_steps)
    print(f"处理后数据形状: {processed_data.shape}")
    
    # 尝试加载模型（如果不存在，则构建一个简单模型用于测试）
    try:
        print("\n尝试加载模型...")
        model = load_model('default')
        print("模型加载成功!")
    except:
        print("\n模型不存在，构建测试模型...")
        from model.lstm_model import build_lstm_model
        
        # 构建一个简单的测试模型
        input_shape = (time_steps, features)
        model = build_lstm_model(input_shape=input_shape)
        print("测试模型构建完成!")
    
    # 进行预测
    print("\n进行预测...")
    predictions = predict_traffic_flow(model, processed_data)
    print(f"预测结果形状: {predictions.shape}")
    print(f"预测结果: {predictions}")
    
    # 格式化输出
    print("\n格式化预测输出...")
    start_time = pd.Timestamp.now()
    formatted_output = format_prediction_output(predictions, start_time, 'test_intersection')
    
    print(f"\n格式化输出:")
    print(f"  路口ID: {formatted_output['intersection_id']}")
    print(f"  预测开始时间: {formatted_output['prediction_start_time']}")
    print(f"  预测时长: {formatted_output['prediction_horizon_minutes']} 分钟")
    print(f"  预测数量: {len(formatted_output['predictions'])}")
    print(f"  统计信息: {formatted_output['statistics']}")
    
    print("\n预测功能测试完成!")
