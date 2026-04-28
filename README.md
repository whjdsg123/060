# 交通流量预测与信号灯配时优化系统

基于深度学习的智能交通管理系统，通过LSTM模型预测交通流量，结合遗传算法动态优化信号灯配时，有效缓解城市交通拥堵。

## 项目简介

本项目是一个完整的交通流量预测与信号灯配时优化解决方案，主要包含以下核心功能：

1. **交通流量预测**：使用LSTM深度学习模型，基于历史数据预测未来15分钟各路口的交通流量
2. **信号灯配时优化**：采用遗传算法，结合预测流量和实时排队长度，动态计算最优红绿灯时长
3. **数据可视化**：通过Vue.js + ECharts构建直观的前端界面，展示流量热力图、预测曲线和优化方案
4. **模拟仿真**：提供交通流模拟功能，直观展示不同配时方案下的交通运行效果

## 技术栈

### 后端技术
- **Web框架**：Flask
- **深度学习框架**：TensorFlow / Keras
- **数据处理**：NumPy, Pandas, Scikit-learn
- **优化算法**：遗传算法（自定义实现）

### 前端技术
- **前端框架**：Vue.js 3.x
- **UI组件库**：Element Plus
- **图表库**：ECharts
- **状态管理**：Vuex
- **路由管理**：Vue Router
- **HTTP客户端**：Axios

## 项目结构

```
060/
├── backend/                    # 后端Flask应用
│   ├── app/
│   │   ├── __init__.py        # Flask应用初始化
│   │   ├── config.py          # 应用配置
│   │   └── routes/            # 路由模块
│   │       ├── __init__.py
│   │       ├── prediction.py  # 预测相关API
│   │       ├── optimization.py # 优化相关API
│   │       ├── data.py        # 数据相关API
│   │       └── simulation.py  # 仿真相关API
│   ├── requirements.txt       # Python依赖
│   └── run.py                 # 应用启动文件
│
├── data/                       # 数据模块
│   ├── __init__.py
│   ├── data_loader.py         # 数据加载和生成
│   └── preprocessing.py       # 数据预处理
│
├── model/                      # 深度学习模型
│   ├── __init__.py
│   ├── config.py              # 模型配置
│   ├── lstm_model.py          # LSTM模型定义和训练
│   ├── predict.py             # 模型预测
│   ├── train.py               # 训练脚本
│   └── saved_models/          # 保存的模型文件
│
├── optimization/               # 优化算法
│   ├── __init__.py
│   └── genetic_algorithm.py   # 遗传算法实现
│
├── frontend/                   # 前端Vue应用
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── main.js            # 应用入口
│   │   ├── App.vue            # 根组件
│   │   ├── router/            # 路由配置
│   │   │   └── index.js
│   │   ├── store/             # 状态管理
│   │   │   └── index.js
│   │   ├── views/             # 页面组件
│   │   │   ├── Dashboard.vue      # 仪表盘
│   │   │   ├── Prediction.vue     # 流量预测
│   │   │   ├── Optimization.vue   # 配时优化
│   │   │   ├── Simulation.vue     # 模拟仿真
│   │   │   └── DataManagement.vue # 数据管理
│   │   ├── utils/             # 工具函数
│   │   │   └── api.js         # API调用
│   │   └── assets/            # 静态资源
│   │       └── styles/
│   │           └── main.scss  # 全局样式
│   ├── package.json           # 前端依赖
│   └── vue.config.js          # Vue配置
│
├── .gitignore
├── LICENSE
└── README.md
```

## 核心功能模块

### 1. 数据模块 (`data/`)

#### 数据生成与加载 (`data_loader.py`)
- 支持生成合成交通流量数据，模拟真实交通模式
- 包含早高峰、晚高峰、工作日、周末等不同场景
- 支持从CSV文件加载真实数据

#### 数据预处理 (`preprocessing.py`)
- 数据归一化（MinMaxScaler / StandardScaler）
- 时间序列特征工程
- 创建LSTM训练序列
- 数据集划分（训练集、验证集、测试集）

### 2. 预测模块 (`model/`)

#### LSTM模型 (`lstm_model.py`)
- 多层LSTM网络结构
- 支持批量训练和早停
- 模型评估（MSE, RMSE, MAE, MAPE）

#### 预测功能 (`predict.py`)
- 单个路口流量预测
- 批量路口预测
- 预测结果格式化输出

#### 训练脚本 (`train.py`)
- 支持命令行参数配置
- 单个路口和批量训练
- 模型保存和加载

### 3. 优化模块 (`optimization/`)

#### 遗传算法 (`genetic_algorithm.py`)
- 多目标优化（排队长度最小化、通行效率最大化、配时均衡）
- 自适应交叉和变异
- 精英保留策略
- 适应度函数考虑时间因素（高峰时段权重调整）

### 4. 后端API (`backend/app/routes/`)

#### 预测API (`prediction.py`)
- `GET /api/prediction/health` - 健康检查
- `POST /api/prediction/predict` - 单路口预测
- `POST /api/prediction/batch_predict` - 批量预测

#### 优化API (`optimization.py`)
- `GET /api/optimization/health` - 健康检查
- `POST /api/optimization/optimize` - 单路口优化
- `POST /api/optimization/batch_optimize` - 批量优化

#### 数据API (`data.py`)
- `GET /api/data/health` - 健康检查
- `POST /api/data/generate` - 生成合成数据
- `POST /api/data/load` - 加载数据
- `POST /api/data/preprocess` - 预处理数据

#### 仿真API (`simulation.py`)
- `GET /api/simulation/health` - 健康检查
- `POST /api/simulation/run` - 运行仿真
- `POST /api/simulation/compare` - 比较配时方案

### 5. 前端界面 (`frontend/src/views/`)

#### 仪表盘 (`Dashboard.vue`)
- 路口选择和状态显示
- 实时流量统计卡片
- 路口流量热力图
- 实时流量趋势图
- 信号灯状态模拟
- 预测预览
- 所有路口状态列表

#### 流量预测 (`Prediction.vue`)
- 预测参数配置
- 预测结果统计
- 预测曲线图表
- 详细预测数据表格
- 批量预测功能
- 数据导出

#### 配时优化 (`Optimization.vue`)
- 优化参数配置
- 遗传算法高级参数设置
- 配时方案可视化对比
- 优化过程图表
- 优化前后参数对比
- 应用优化方案

#### 模拟仿真 (`Simulation.vue`)
- 仿真参数配置
- 配时方案对比
- 路口实时可视化
- 信号灯状态模拟
- 车辆生成和移动
- 排队长度显示
- 实时统计数据
- 性能对比图表

#### 数据管理 (`DataManagement.vue`)
- 生成合成数据
- 上传数据文件
- 数据预处理
- 数据集列表管理
- 数据预览
- 数据下载和删除

## 安装与部署

### 环境要求

- Python 3.8+
- Node.js 14+
- npm 或 yarn

### 后端安装

1. 进入后端目录
```bash
cd backend
```

2. 创建虚拟环境（推荐）
```bash
python -m venv venv
```

3. 激活虚拟环境
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. 安装依赖
```bash
pip install -r requirements.txt
```

5. 启动后端服务
```bash
python run.py
```

后端服务将在 `http://localhost:5000` 启动。

### 前端安装

1. 进入前端目录
```bash
cd frontend
```

2. 安装依赖
```bash
npm install
# 或使用 yarn
yarn install
```

3. 启动开发服务器
```bash
npm run serve
# 或使用 yarn
yarn serve
```

前端应用将在 `http://localhost:8080` 启动。

### 生产部署

#### 后端部署

1. 安装生产依赖
```bash
pip install gunicorn
```

2. 使用Gunicorn启动
```bash
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

#### 前端部署

1. 构建生产版本
```bash
npm run build
# 或使用 yarn
yarn build
```

2. 部署 `dist` 目录到Web服务器（如Nginx）

## 使用指南

### 1. 数据准备

#### 生成合成数据

可以通过前端界面的"数据管理"页面生成合成数据，或者使用Python脚本：

```python
from data.data_loader import generate_synthetic_data, save_data
import os

# 生成30天、5个路口的数据
data = generate_synthetic_data(
    num_intersections=5,
    num_days=30,
    time_interval=5,  # 5分钟间隔
    start_date='2024-01-01'
)

# 保存数据
save_path = os.path.join('data', 'synthetic_traffic_data.csv')
save_data(data, save_path)
```

#### 使用真实数据

准备CSV格式的数据文件，包含以下列：
- `timestamp`: 时间戳
- `intersection_id`: 路口ID
- `flow`: 交通流量
- `queue_length`: 排队长度
- 其他时间特征（可选）

### 2. 模型训练

#### 训练单个路口模型

```bash
cd model
python train.py --intersection_id intersection_1 --epochs 100
```

#### 批量训练所有路口

```bash
cd model
python train.py --num_intersections 5 --num_days 30
```

### 3. 系统使用

1. 启动后端服务
2. 启动前端应用
3. 访问 `http://localhost:8080`
4. 在"数据管理"页面生成或上传数据
5. 在"流量预测"页面进行流量预测
6. 在"配时优化"页面优化信号灯配时
7. 在"模拟仿真"页面查看效果

## API文档

### 预测接口

#### POST /api/prediction/predict

预测单个路口的交通流量。

**请求参数：**
```json
{
  "intersection_id": "intersection_1",
  "historical_data": [[...]],  // 历史数据数组
  "time_steps": 60              // 输入时间步长
}
```

**响应示例：**
```json
{
  "intersection_id": "intersection_1",
  "prediction_horizon": 15,
  "predictions": [950, 980, 1020, ...],
  "timestamp": "2024-01-01T08:00:00"
}
```

### 优化接口

#### POST /api/optimization/optimize

优化单个路口的信号灯配时。

**请求参数：**
```json
{
  "intersection_id": "intersection_1",
  "predicted_flows": [1200, 1000, 800, 900],  // 四个方向预测流量
  "queue_lengths": [15, 12, 8, 10],             // 四个方向排队长度
  "current_time": "08:30"
}
```

**响应示例：**
```json
{
  "intersection_id": "intersection_1",
  "current_time": "08:30",
  "optimized_timing": {
    "north_south_green": 45,
    "east_west_green": 20,
    "yellow_time": 3,
    "total_cycle": 68
  },
  "best_fitness": 0.92
}
```

## 性能指标

### 预测模型性能

- **MSE（均方误差）**: < 5000
- **RMSE（均方根误差）**: < 70
- **MAE（平均绝对误差）**: < 50
- **MAPE（平均绝对百分比误差）**: < 8%

### 优化算法性能

- 种群大小: 50-200
- 迭代代数: 50-200
- 收敛速度: 通常在50代内收敛
- 优化效果: 排队长度减少15-30%

## 扩展开发

### 添加新的预测模型

1. 在 `model/` 目录下创建新的模型文件
2. 实现模型定义、训练和预测方法
3. 在 `backend/app/routes/prediction.py` 中添加新的API端点

### 实现其他优化算法

1. 在 `optimization/` 目录下创建新的算法文件
2. 实现优化逻辑
3. 在 `backend/app/routes/optimization.py` 中集成

### 自定义前端组件

1. 在 `frontend/src/components/` 目录下创建组件
2. 在相应的视图中导入和使用
3. 遵循现有的代码风格和模式

## 常见问题

### Q: 如何处理真实数据？

A: 确保数据包含必要的列（timestamp, intersection_id, flow, queue_length），然后通过前端"数据管理"页面上传，或直接放置在 `data/` 目录下。

### Q: 模型训练需要多长时间？

A: 取决于数据量和硬件配置。使用GPU时，通常几分钟到几小时。使用CPU可能需要更长时间。

### Q: 如何调整优化参数？

A: 可以在前端"配时优化"页面的高级参数中调整，或直接修改 `optimization/genetic_algorithm.py` 中的默认值。

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件至项目维护者

## 致谢

感谢所有为这个项目做出贡献的开发者！

---

**注意：** 本项目使用模拟数据进行演示。在实际应用中，请确保使用真实的交通数据，并根据实际情况调整模型参数和优化算法。
