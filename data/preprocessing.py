import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.model_selection import train_test_split


def normalize_data(df, target_column='flow', method='minmax'):
    """
    归一化数据
    
    参数:
    df: pandas DataFrame
    target_column: 目标列名
    method: 归一化方法 ('minmax' 或 'standard')
    
    返回:
    normalized_df: 归一化后的数据框
    scaler: 用于反归一化的scaler对象
    """
    # 选择数值列
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # 确保目标列在数值列中
    if target_column not in numeric_columns:
        raise ValueError(f"目标列 '{target_column}' 不是数值列")
    
    # 创建scaler
    if method == 'minmax':
        scaler = MinMaxScaler(feature_range=(0, 1))
    elif method == 'standard':
        scaler = StandardScaler()
    else:
        raise ValueError(f"不支持的归一化方法: {method}")
    
    # 归一化数值列
    normalized_values = scaler.fit_transform(df[numeric_columns])
    
    # 创建归一化后的数据框
    normalized_df = df.copy()
    normalized_df[numeric_columns] = normalized_values
    
    return normalized_df, scaler


def denormalize_data(normalized_values, scaler, feature_index=0):
    """
    反归一化数据
    
    参数:
    normalized_values: 归一化后的值
    scaler: 用于归一化的scaler对象
    feature_index: 目标特征在scaler中的索引
    
    返回:
    反归一化后的值
    """
    # 确保输入是numpy数组
    normalized_values = np.array(normalized_values)
    
    # 如果是一维数组，转换为二维
    if normalized_values.ndim == 1:
        normalized_values = normalized_values.reshape(-1, 1)
    
    # 创建一个与scaler期望形状相同的数组
    # 这里假设我们只反归一化一个特征
    dummy_array = np.zeros((len(normalized_values), scaler.n_features_in_))
    dummy_array[:, feature_index] = normalized_values.flatten()
    
    # 反归一化
    denormalized = scaler.inverse_transform(dummy_array)
    
    # 返回目标特征
    return denormalized[:, feature_index]


def create_sequences(data, time_steps=60, prediction_horizon=15, target_column='flow'):
    """
    创建用于LSTM训练的时间序列数据
    
    参数:
    data: pandas DataFrame 或 numpy数组
    time_steps: 输入时间步长
    prediction_horizon: 预测时间步长
    target_column: 目标列名（仅当data是DataFrame时使用）
    
    返回:
    X: 输入序列 (样本数, 时间步长, 特征数)
    y: 目标序列 (样本数, 预测步长)
    """
    # 转换为numpy数组
    if isinstance(data, pd.DataFrame):
        # 确保目标列存在
        if target_column not in data.columns:
            raise ValueError(f"目标列 '{target_column}' 不存在于数据框中")
        
        # 选择数值列
        numeric_data = data.select_dtypes(include=[np.number]).values
        
        # 找到目标列的索引
        target_idx = data.columns.get_loc(target_column)
    else:
        numeric_data = np.array(data)
        target_idx = 0  # 假设第一列是目标列
    
    X, y = [], []
    
    # 创建序列
    for i in range(time_steps, len(numeric_data) - prediction_horizon + 1):
        # 输入序列：过去time_steps个时间步的所有特征
        X.append(numeric_data[i-time_steps:i, :])
        
        # 目标序列：未来prediction_horizon个时间步的目标列
        y.append(numeric_data[i:i+prediction_horizon, target_idx])
    
    return np.array(X), np.array(y)


def split_data(X, y, test_size=0.2, validation_size=0.1, shuffle=False, random_state=42):
    """
    划分数据集为训练集、验证集和测试集
    
    参数:
    X: 输入特征
    y: 目标值
    test_size: 测试集比例
    validation_size: 验证集比例（相对于训练集）
    shuffle: 是否打乱数据
    random_state: 随机种子
    
    返回:
    X_train, X_val, X_test, y_train, y_val, y_test
    """
    # 首先划分训练集和测试集
    if shuffle:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, shuffle=True
        )
    else:
        # 时间序列数据通常不打乱，按时间顺序划分
        split_idx = int(len(X) * (1 - test_size))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
    
    # 然后划分训练集和验证集
    if validation_size > 0:
        if shuffle:
            X_train, X_val, y_train, y_val = train_test_split(
                X_train, y_train, test_size=validation_size, random_state=random_state, shuffle=True
            )
        else:
            split_idx = int(len(X_train) * (1 - validation_size))
            X_train, X_val = X_train[:split_idx], X_train[split_idx:]
            y_train, y_val = y_train[:split_idx], y_train[split_idx:]
    else:
        X_val, y_val = None, None
    
    return X_train, X_val, X_test, y_train, y_val, y_test


def add_time_features(df, timestamp_column='timestamp'):
    """
    添加时间特征
    
    参数:
    df: pandas DataFrame
    timestamp_column: 时间戳列名
    
    返回:
    包含额外时间特征的数据框
    """
    df = df.copy()
    
    # 确保时间戳列是datetime类型
    if not pd.api.types.is_datetime64_any_dtype(df[timestamp_column]):
        df[timestamp_column] = pd.to_datetime(df[timestamp_column])
    
    # 提取时间特征
    df['hour'] = df[timestamp_column].dt.hour
    df['minute'] = df[timestamp_column].dt.minute
    df['day_of_week'] = df[timestamp_column].dt.dayofweek  # 0=周一, 6=周日
    df['day_of_month'] = df[timestamp_column].dt.day
    df['month'] = df[timestamp_column].dt.month
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    
    # 高峰时段特征
    df['is_morning_peak'] = ((df['hour'] >= 7) & (df['hour'] < 9)).astype(int)
    df['is_evening_peak'] = ((df['hour'] >= 17) & (df['hour'] < 19)).astype(int)
    
    # 时间正弦余弦编码（用于捕捉周期性）
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
    df['day_of_week_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
    df['day_of_week_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
    
    return df


def handle_missing_values(df, method='interpolate', limit_direction='both'):
    """
    处理缺失值
    
    参数:
    df: pandas DataFrame
    method: 处理方法 ('interpolate', 'ffill', 'bfill', 'drop')
    limit_direction: 插值方向
    
    返回:
    处理后的数据框
    """
    df = df.copy()
    
    if method == 'interpolate':
        # 线性插值
        df = df.interpolate(method='time', limit_direction=limit_direction)
    elif method == 'ffill':
        # 向前填充
        df = df.ffill()
    elif method == 'bfill':
        # 向后填充
        df = df.bfill()
    elif method == 'drop':
        # 删除包含缺失值的行
        df = df.dropna()
    else:
        raise ValueError(f"不支持的缺失值处理方法: {method}")
    
    return df


if __name__ == "__main__":
    # 测试预处理功能
    from data_loader import generate_synthetic_data
    
    print("生成测试数据...")
    test_data = generate_synthetic_data(
        num_intersections=1,
        num_days=7,
        time_interval=5,
        start_date='2024-01-01'
    )
    
    print(f"原始数据形状: {test_data.shape}")
    
    # 添加时间特征
    print("\n添加时间特征...")
    data_with_features = add_time_features(test_data)
    print(f"添加特征后数据形状: {data_with_features.shape}")
    print(f"特征列: {data_with_features.columns.tolist()}")
    
    # 归一化数据
    print("\n归一化数据...")
    normalized_data, scaler = normalize_data(data_with_features, target_column='flow')
    print(f"归一化后数据形状: {normalized_data.shape}")
    print(f"流量列归一化后范围: [{normalized_data['flow'].min():.4f}, {normalized_data['flow'].max():.4f}]")
    
    # 创建序列
    print("\n创建时间序列...")
    time_steps = 60
    prediction_horizon = 15
    X, y = create_sequences(
        normalized_data, 
        time_steps=time_steps, 
        prediction_horizon=prediction_horizon,
        target_column='flow'
    )
    
    print(f"输入序列形状: {X.shape}")
    print(f"目标序列形状: {y.shape}")
    
    # 划分数据
    print("\n划分数据集...")
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(
        X, y, test_size=0.2, validation_size=0.1, shuffle=False
    )
    
    print(f"训练集形状: X={X_train.shape}, y={y_train.shape}")
    if X_val is not None:
        print(f"验证集形状: X={X_val.shape}, y={y_val.shape}")
    print(f"测试集形状: X={X_test.shape}, y={y_test.shape}")
    
    print("\n预处理测试完成!")
