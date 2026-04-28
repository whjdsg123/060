import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'traffic-flow-prediction-secret-key-2024'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///traffic.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_HEADERS = 'Content-Type'
    
    # 数据配置
    DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
    MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'model', 'saved_models')
    
    # 预测配置
    PREDICTION_HORIZON = 15  # 预测15分钟
    TIME_STEPS = 60  # 输入时间步长（分钟）
    
    # 优化配置
    MAX_QUEUE_LENGTH = 50  # 最大排队长度
    MIN_GREEN_TIME = 10  # 最小绿灯时间（秒）
    MAX_GREEN_TIME = 120  # 最大绿灯时间（秒）
    
    # 遗传算法配置
    GA_POPULATION_SIZE = 50
    GA_GENERATIONS = 100
    GA_MUTATION_RATE = 0.1
    GA_CROSSOVER_RATE = 0.7

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
