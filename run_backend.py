#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
交通流量预测与信号灯配时优化系统 - 后端启动脚本

这个脚本从项目根目录启动Flask应用，确保所有模块可以正确导入。

使用方法:
    python run_backend.py
"""

import os
import sys

# 确保项目根目录在Python路径中
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 确保必要的目录存在
os.makedirs(os.path.join(project_root, 'data'), exist_ok=True)
os.makedirs(os.path.join(project_root, 'model', 'saved_models'), exist_ok=True)

from backend.app import create_app

# 创建Flask应用
app = create_app(os.getenv('FLASK_CONFIG', 'default'))

if __name__ == '__main__':
    print("="*60)
    print("交通流量预测与信号灯配时优化系统")
    print("="*60)
    print(f"项目根目录: {project_root}")
    print(f"Python路径: {sys.path[:3]}...")
    print("="*60)
    print("启动Flask开发服务器...")
    print("访问地址: http://localhost:5000")
    print("API文档: http://localhost:5000/ (查看路由)")
    print("="*60)
    
    # 启动Flask应用
    app.run(debug=True, host='0.0.0.0', port=5000)
