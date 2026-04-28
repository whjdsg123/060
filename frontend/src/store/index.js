import { createStore } from 'vuex'

export default createStore({
  state: {
    // 当前选中的路口
    currentIntersection: 'intersection_1',
    
    // 路口列表
    intersections: [
      { id: 'intersection_1', name: '路口1 - 中山路与人民路', status: 'normal' },
      { id: 'intersection_2', name: '路口2 - 解放路与建国路', status: 'normal' },
      { id: 'intersection_3', name: '路口3 - 和平路与文化路', status: 'warning' },
      { id: 'intersection_4', name: '路口4 - 建设路与迎宾路', status: 'normal' },
      { id: 'intersection_5', name: '路口5 - 环城路与体育路', status: 'normal' }
    ],
    
    // 实时流量数据
    realTimeFlow: {},
    
    // 预测数据
    predictionData: {},
    
    // 优化结果
    optimizationResult: {},
    
    // 模拟数据
    simulationData: {},
    
    // 加载状态
    loading: {
      prediction: false,
      optimization: false,
      simulation: false,
      data: false
    }
  },
  
  getters: {
    // 获取当前路口信息
    currentIntersectionInfo: (state) => {
      return state.intersections.find(i => i.id === state.currentIntersection)
    },
    
    // 获取所有路口状态统计
    intersectionStatusStats: (state) => {
      const stats = {
        total: state.intersections.length,
        normal: 0,
        warning: 0,
        critical: 0
      }
      
      state.intersections.forEach(i => {
        stats[i.status]++
      })
      
      return stats
    }
  },
  
  mutations: {
    // 设置当前路口
    SET_CURRENT_INTERSECTION(state, intersectionId) {
      state.currentIntersection = intersectionId
    },
    
    // 设置实时流量数据
    SET_REAL_TIME_FLOW(state, { intersectionId, data }) {
      state.realTimeFlow[intersectionId] = data
    },
    
    // 设置预测数据
    SET_PREDICTION_DATA(state, { intersectionId, data }) {
      state.predictionData[intersectionId] = data
    },
    
    // 设置优化结果
    SET_OPTIMIZATION_RESULT(state, { intersectionId, data }) {
      state.optimizationResult[intersectionId] = data
    },
    
    // 设置模拟数据
    SET_SIMULATION_DATA(state, { intersectionId, data }) {
      state.simulationData[intersectionId] = data
    },
    
    // 设置加载状态
    SET_LOADING(state, { type, status }) {
      state.loading[type] = status
    },
    
    // 更新路口状态
    UPDATE_INTERSECTION_STATUS(state, { intersectionId, status }) {
      const intersection = state.intersections.find(i => i.id === intersectionId)
      if (intersection) {
        intersection.status = status
      }
    }
  },
  
  actions: {
    // 切换当前路口
    switchIntersection({ commit }, intersectionId) {
      commit('SET_CURRENT_INTERSECTION', intersectionId)
    },
    
    // 更新实时流量数据
    updateRealTimeFlow({ commit }, { intersectionId, data }) {
      commit('SET_REAL_TIME_FLOW', { intersectionId, data })
    },
    
    // 更新预测数据
    updatePredictionData({ commit }, { intersectionId, data }) {
      commit('SET_PREDICTION_DATA', { intersectionId, data })
    },
    
    // 更新优化结果
    updateOptimizationResult({ commit }, { intersectionId, data }) {
      commit('SET_OPTIMIZATION_RESULT', { intersectionId, data })
    },
    
    // 更新模拟数据
    updateSimulationData({ commit }, { intersectionId, data }) {
      commit('SET_SIMULATION_DATA', { intersectionId, data })
    },
    
    // 设置加载状态
    setLoading({ commit }, { type, status }) {
      commit('SET_LOADING', { type, status })
    }
  },
  
  modules: {
  }
})
