import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    // 可以在这里添加token等认证信息
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('响应错误:', error)
    
    let message = '请求失败'
    
    if (error.response) {
      switch (error.response.status) {
        case 400:
          message = error.response.data.error || '请求参数错误'
          break
        case 404:
          message = '请求的资源不存在'
          break
        case 500:
          message = error.response.data.error || '服务器内部错误'
          break
        default:
          message = `请求失败 (${error.response.status})`
      }
    } else if (error.request) {
      message = '网络连接失败，请检查网络连接'
    }
    
    ElMessage.error(message)
    
    return Promise.reject(error)
  }
)

// 预测相关API
export const predictionApi = {
  // 健康检查
  health() {
    return api.get('/prediction/health')
  },
  
  // 单个路口预测
  predict(intersectionId, historicalData, timeSteps = 60) {
    return api.post('/prediction/predict', {
      intersection_id: intersectionId,
      historical_data: historicalData,
      time_steps: timeSteps
    })
  },
  
  // 批量预测
  batchPredict(intersections) {
    return api.post('/prediction/batch_predict', {
      intersections
    })
  }
}

// 优化相关API
export const optimizationApi = {
  // 健康检查
  health() {
    return api.get('/optimization/health')
  },
  
  // 单个路口优化
  optimize(intersectionId, predictedFlows, queueLengths, currentTime) {
    return api.post('/optimization/optimize', {
      intersection_id: intersectionId,
      predicted_flows: predictedFlows,
      queue_lengths: queueLengths,
      current_time: currentTime
    })
  },
  
  // 批量优化
  batchOptimize(intersections) {
    return api.post('/optimization/batch_optimize', {
      intersections
    })
  }
}

// 数据相关API
export const dataApi = {
  // 健康检查
  health() {
    return api.get('/data/health')
  },
  
  // 生成合成数据
  generateData(params = {}) {
    return api.post('/data/generate', {
      num_intersections: params.num_intersections || 5,
      num_days: params.num_days || 30,
      time_interval: params.time_interval || 5,
      start_date: params.start_date || '2024-01-01'
    })
  },
  
  // 加载数据
  loadData(filePath) {
    return api.post('/data/load', {
      file_path: filePath
    })
  },
  
  // 预处理数据
  preprocessData(rawData, options = {}) {
    return api.post('/data/preprocess', {
      raw_data: rawData,
      target_column: options.target_column || 'flow',
      time_steps: options.time_steps || 60,
      prediction_horizon: options.prediction_horizon || 15
    })
  }
}

// 仿真相关API
export const simulationApi = {
  // 健康检查
  health() {
    return api.get('/simulation/health')
  },
  
  // 运行仿真
  runSimulation(params) {
    return api.post('/simulation/run', {
      intersection_id: params.intersection_id || 'intersection_1',
      initial_flows: params.initial_flows || [100, 80, 120, 90],
      timing_plan: params.timing_plan || {
        north_south_green: 30,
        east_west_green: 30,
        yellow_time: 3
      },
      simulation_duration: params.simulation_duration || 300,
      time_step: params.time_step || 1
    })
  },
  
  // 比较不同配时方案
  compareTimingPlans(params) {
    return api.post('/simulation/compare', {
      intersection_id: params.intersection_id || 'intersection_1',
      initial_flows: params.initial_flows || [100, 80, 120, 90],
      timing_plans: params.timing_plans || [],
      simulation_duration: params.simulation_duration || 300,
      time_step: params.time_step || 1
    })
  }
}

// 导出默认的api实例
export default api
