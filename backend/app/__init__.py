from flask import Flask
from flask_cors import CORS
from backend.app.config import config

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    CORS(app)
    
    # 注册蓝图
    from backend.app.routes.prediction import prediction_bp
    from backend.app.routes.optimization import optimization_bp
    from backend.app.routes.data import data_bp
    from backend.app.routes.simulation import simulation_bp
    
    app.register_blueprint(prediction_bp, url_prefix='/api/prediction')
    app.register_blueprint(optimization_bp, url_prefix='/api/optimization')
    app.register_blueprint(data_bp, url_prefix='/api/data')
    app.register_blueprint(simulation_bp, url_prefix='/api/simulation')
    
    return app
