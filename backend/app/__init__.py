#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Flask应用初始化模块

这个模块创建Flask应用实例，配置CORS，并注册所有蓝图。
"""

import os
import sys

# 确保项目根目录在Python路径中
# 这个模块可能从不同的路径运行，所以需要动态计算项目根目录
_current_dir = os.path.dirname(os.path.abspath(__file__))
# backend/app/__init__.py -> 向上三级到项目根目录
_project_root = os.path.dirname(os.path.dirname(os.path.dirname(_current_dir)))

if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from flask import Flask
from flask_cors import CORS

# 导入配置 - 使用相对于项目根目录的导入
try:
    # 尝试从包导入
    from backend.app.config import config
except ImportError:
    # 如果失败，尝试直接导入
    sys.path.insert(0, os.path.dirname(_current_dir))
    from config import config


def create_app(config_name='default'):
    """
    创建并配置Flask应用实例
    
    参数:
        config_name: 配置名称，可选值为 'development', 'production', 'default'
    
    返回:
        配置好的Flask应用实例
    """
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 配置CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:8080", "http://127.0.0.1:8080"],
            "supports_credentials": true
        }
    })
    
    # 注册蓝图 - 使用延迟导入避免循环依赖
    from backend.app.routes.prediction import prediction_bp
    from backend.app.routes.optimization import optimization_bp
    from backend.app.routes.data import data_bp
    from backend.app.routes.simulation import simulation_bp
    
    # 注册蓝图
    app.register_blueprint(prediction_bp, url_prefix='/api/prediction')
    app.register_blueprint(optimization_bp, url_prefix='/api/optimization')
    app.register_blueprint(data_bp, url_prefix='/api/data')
    app.register_blueprint(simulation_bp, url_prefix='/api/simulation')
    
    # 添加根路由用于健康检查
    @app.route('/')
    def index():
        return {
            'name': '交通流量预测与信号灯配时优化系统',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'prediction': '/api/prediction',
                'optimization': '/api/optimization',
                'data': '/api/data',
                'simulation': '/api/simulation'
            }
        }
    
    @app.route('/health')
    def health_check():
        return {
            'status': 'healthy',
            'timestamp': __import__('datetime').datetime.now().isoformat()
        }
    
    return app
