import os

class ModelConfig:
    # 模型架构参数
    INPUT_DIM = 10  # 输入特征数量
    HIDDEN_DIM = 128  # LSTM隐藏层维度
    NUM_LAYERS = 2  # LSTM层数
    DROPOUT = 0.2  # Dropout率
    OUTPUT_DIM = 15  # 输出维度（预测15分钟）
    
    # 训练参数
    BATCH_SIZE = 64
    EPOCHS = 100
    LEARNING_RATE = 0.001
    VALIDATION_SPLIT = 0.1
    EARLY_STOPPING_PATIENCE = 10
    
    # 数据参数
    TIME_STEPS = 60  # 输入时间步长（分钟）
    PREDICTION_HORIZON = 15  # 预测时间步长（分钟）
    TARGET_COLUMN = 'flow'
    
    # 路径配置
    MODEL_DIR = os.path.join(os.path.dirname(__file__), 'saved_models')
    MODEL_NAME = 'traffic_flow_lstm.h5'
    SCALER_NAME = 'scaler.pkl'
    
    @classmethod
    def get_model_path(cls, intersection_id='default'):
        """
        获取模型保存路径
        
        参数:
        intersection_id: 路口ID，用于为不同路口保存不同模型
        
        返回:
        模型文件的完整路径
        """
        if not os.path.exists(cls.MODEL_DIR):
            os.makedirs(cls.MODEL_DIR, exist_ok=True)
        
        if intersection_id == 'default':
            return os.path.join(cls.MODEL_DIR, cls.MODEL_NAME)
        else:
            return os.path.join(cls.MODEL_DIR, f'{intersection_id}_{cls.MODEL_NAME}')
    
    @classmethod
    def get_scaler_path(cls, intersection_id='default'):
        """
        获取scaler保存路径
        
        参数:
        intersection_id: 路口ID
        
        返回:
        scaler文件的完整路径
        """
        if not os.path.exists(cls.MODEL_DIR):
            os.makedirs(cls.MODEL_DIR, exist_ok=True)
        
        if intersection_id == 'default':
            return os.path.join(cls.MODEL_DIR, cls.SCALER_NAME)
        else:
            return os.path.join(cls.MODEL_DIR, f'{intersection_id}_{cls.SCALER_NAME}')
