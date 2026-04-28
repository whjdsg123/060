<template>
  <div class="dashboard">
    <!-- 路口选择器 -->
    <div class="intersection-selector">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>路口选择</span>
            <el-tag :type="intersectionStatusType" size="small">
              {{ currentIntersectionStatusText }}
            </el-tag>
          </div>
        </template>
        
        <el-select
          v-model="selectedIntersection"
          placeholder="请选择路口"
          style="width: 100%"
          @change="handleIntersectionChange"
        >
          <el-option
            v-for="intersection in intersections"
            :key="intersection.id"
            :label="intersection.name"
            :value="intersection.id"
          >
            <div class="option-content">
              <span>{{ intersection.name }}</span>
              <el-tag :type="getStatusType(intersection.status)" size="small">
                {{ getStatusText(intersection.status) }}
              </el-tag>
            </div>
          </el-option>
        </el-select>
      </el-card>
    </div>
    
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon flow-icon">
            <el-icon :size="24"><TrendCharts /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentFlow }}</div>
            <div class="stat-label">当前流量 (辆/小时)</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon queue-icon">
            <el-icon :size="24"><List /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentQueue }}</div>
            <div class="stat-label">排队长度 (辆)</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon cycle-icon">
            <el-icon :size="24"><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ currentCycle }}</div>
            <div class="stat-label">信号周期 (秒)</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon efficiency-icon">
            <el-icon :size="24"><Lightning /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ efficiency }}%</div>
            <div class="stat-label">通行效率</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 图表区域 -->
    <el-row :gutter="20">
      <!-- 流量热力图 -->
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>路口流量热力图</span>
              <el-button type="primary" size="small" @click="refreshHeatmap">
                刷新
              </el-button>
            </div>
          </template>
          <div ref="heatmapRef" class="chart-container"></div>
        </el-card>
      </el-col>
      
      <!-- 实时流量趋势 -->
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>实时流量趋势</span>
              <el-tag type="success" size="small">实时更新</el-tag>
            </div>
          </template>
          <div ref="flowTrendRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 信号灯状态和预测预览 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <!-- 当前信号灯状态 -->
      <el-col :span="8">
        <el-card class="signal-card">
          <template #header>
            <span>当前信号灯状态</span>
          </template>
          
          <div class="signal-display">
            <div class="signal-direction">
              <div class="direction-label">南北方向</div>
              <div class="signal-lights">
                <div
                  class="light"
                  :class="{ active: northSouthSignal === 'red' }"
                  style="background-color: #ff4d4f;"
                ></div>
                <div
                  class="light"
                  :class="{ active: northSouthSignal === 'yellow' }"
                  style="background-color: #faad14;"
                ></div>
                <div
                  class="light"
                  :class="{ active: northSouthSignal === 'green' }"
                  style="background-color: #52c41a;"
                ></div>
              </div>
              <div class="remaining-time">{{ northSouthRemaining }}秒</div>
            </div>
            
            <div class="signal-direction">
              <div class="direction-label">东西方向</div>
              <div class="signal-lights">
                <div
                  class="light"
                  :class="{ active: eastWestSignal === 'red' }"
                  style="background-color: #ff4d4f;"
                ></div>
                <div
                  class="light"
                  :class="{ active: eastWestSignal === 'yellow' }"
                  style="background-color: #faad14;"
                ></div>
                <div
                  class="light"
                  :class="{ active: eastWestSignal === 'green' }"
                  style="background-color: #52c41a;"
                ></div>
              </div>
              <div class="remaining-time">{{ eastWestRemaining }}秒</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <!-- 预测预览 -->
      <el-col :span="16">
        <el-card class="prediction-preview-card">
          <template #header>
            <div class="card-header">
              <span>未来15分钟流量预测</span>
              <el-button type="primary" size="small" @click="goToPrediction">
                查看详情
              </el-button>
            </div>
          </template>
          <div ref="predictionPreviewRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 路口状态列表 -->
    <el-card class="intersection-list-card" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>所有路口状态</span>
          <div class="status-summary">
            <el-tag type="success" size="small">正常: {{ stats.normal }}</el-tag>
            <el-tag type="warning" size="small">预警: {{ stats.warning }}</el-tag>
            <el-tag type="danger" size="small">拥堵: {{ stats.critical }}</el-tag>
          </div>
        </div>
      </template>
      
      <el-table :data="intersections" style="width: 100%">
        <el-table-column prop="name" label="路口名称" width="300" />
        <el-table-column label="状态" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="当前流量">
          <template #default="scope">
            <el-progress
              :percentage="getFlowPercentage(scope.row.id)"
              :color="getFlowColor(scope.row.id)"
            />
          </template>
        </el-table-column>
        <el-table-column label="排队长度" width="120">
          <template #default="scope">
            {{ getQueueLength(scope.row.id) }} 辆
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button type="primary" size="small" @click="selectIntersection(scope.row.id)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'

export default {
  name: 'Dashboard',
  setup() {
    const store = useStore()
    const router = useRouter()
    
    // 图表引用
    const heatmapRef = ref(null)
    const flowTrendRef = ref(null)
    const predictionPreviewRef = ref(null)
    
    // 图表实例
    let heatmapChart = null
    let flowTrendChart = null
    let predictionPreviewChart = null
    
    // 数据
    const selectedIntersection = ref(store.state.currentIntersection)
    const intersections = ref(store.state.intersections)
    
    // 统计数据
    const currentFlow = ref(0)
    const currentQueue = ref(0)
    const currentCycle = ref(0)
    const efficiency = ref(0)
    
    // 信号灯状态
    const northSouthSignal = ref('green')
    const eastWestSignal = ref('red')
    const northSouthRemaining = ref(25)
    const eastWestRemaining = ref(35)
    
    // 定时器
    let updateInterval = null
    let signalTimer = null
    
    // 计算属性
    const currentIntersectionInfo = computed(() => {
      return intersections.value.find(i => i.id === selectedIntersection.value)
    })
    
    const intersectionStatusType = computed(() => {
      if (!currentIntersectionInfo.value) return 'info'
      return getStatusType(currentIntersectionInfo.value.status)
    })
    
    const currentIntersectionStatusText = computed(() => {
      if (!currentIntersectionInfo.value) return '未知'
      return getStatusText(currentIntersectionInfo.value.status)
    })
    
    const stats = computed(() => {
      return store.getters.intersectionStatusStats
    })
    
    // 方法
    function getStatusType(status) {
      const typeMap = {
        normal: 'success',
        warning: 'warning',
        critical: 'danger'
      }
      return typeMap[status] || 'info'
    }
    
    function getStatusText(status) {
      const textMap = {
        normal: '正常',
        warning: '预警',
        critical: '拥堵'
      }
      return textMap[status] || '未知'
    }
    
    function getFlowPercentage(intersectionId) {
      // 模拟数据
      const flows = {
        'intersection_1': 65,
        'intersection_2': 45,
        'intersection_3': 85,
        'intersection_4': 55,
        'intersection_5': 35
      }
      return flows[intersectionId] || 50
    }
    
    function getFlowColor(intersectionId) {
      const percentage = getFlowPercentage(intersectionId)
      if (percentage >= 80) return '#ff4d4f'
      if (percentage >= 60) return '#faad14'
      return '#52c41a'
    }
    
    function getQueueLength(intersectionId) {
      const queues = {
        'intersection_1': 12,
        'intersection_2': 8,
        'intersection_3': 25,
        'intersection_4': 10,
        'intersection_5': 5
      }
      return queues[intersectionId] || 10
    }
    
    function handleIntersectionChange(value) {
      store.dispatch('switchIntersection', value)
      updateStats()
      updateCharts()
      ElMessage.success(`已切换到 ${currentIntersectionInfo.value?.name}`)
    }
    
    function selectIntersection(intersectionId) {
      selectedIntersection.value = intersectionId
      handleIntersectionChange(intersectionId)
    }
    
    function refreshHeatmap() {
      ElMessage.info('正在刷新热力图数据...')
      setTimeout(() => {
        initHeatmapChart()
        ElMessage.success('热力图已刷新')
      }, 500)
    }
    
    function goToPrediction() {
      router.push('/prediction')
    }
    
    function updateStats() {
      // 模拟更新统计数据
      const baseValues = {
        'intersection_1': { flow: 1200, queue: 12, cycle: 90 },
        'intersection_2': { flow: 850, queue: 8, cycle: 85 },
        'intersection_3': { flow: 1500, queue: 25, cycle: 100 },
        'intersection_4': { flow: 950, queue: 10, cycle: 88 },
        'intersection_5': { flow: 650, queue: 5, cycle: 75 }
      }
      
      const base = baseValues[selectedIntersection.value] || baseValues['intersection_1']
      
      // 添加一些随机变化
      currentFlow.value = Math.round(base.flow * (0.9 + Math.random() * 0.2))
      currentQueue.value = Math.round(base.queue * (0.8 + Math.random() * 0.4))
      currentCycle.value = base.cycle
      efficiency.value = Math.round(70 + Math.random() * 25)
    }
    
    function initHeatmapChart() {
      if (!heatmapRef.value) return
      
      if (heatmapChart) {
        heatmapChart.dispose()
      }
      
      heatmapChart = echarts.init(heatmapRef.value)
      
      // 生成模拟热力图数据
      const hours = []
      const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
      
      for (let i = 0; i < 24; i++) {
        hours.push(`${i}:00`)
      }
      
      const data = []
      for (let dayIdx = 0; dayIdx < 7; dayIdx++) {
        for (let hourIdx = 0; hourIdx < 24; hourIdx++) {
          let value = 30 + Math.random() * 50
          
          // 早高峰
          if (dayIdx < 5 && hourIdx >= 7 && hourIdx < 9) {
            value = 70 + Math.random() * 30
          }
          
          // 晚高峰
          if (dayIdx < 5 && hourIdx >= 17 && hourIdx < 19) {
            value = 75 + Math.random() * 25
          }
          
          // 夜间
          if (hourIdx < 6 || hourIdx >= 22) {
            value = 10 + Math.random() * 20
          }
          
          data.push([hourIdx, dayIdx, Math.round(value)])
        }
      }
      
      const option = {
        tooltip: {
          position: 'top',
          formatter: function(params) {
            return `${days[params.data[1]]} ${hours[params.data[0]]}<br/>流量: ${params.data[2]}%`
          }
        },
        grid: {
          height: '50%',
          top: '10%'
        },
        xAxis: {
          type: 'category',
          data: hours,
          splitArea: {
            show: true
          }
        },
        yAxis: {
          type: 'category',
          data: days,
          splitArea: {
            show: true
          }
        },
        visualMap: {
          min: 0,
          max: 100,
          calculable: true,
          orient: 'horizontal',
          left: 'center',
          bottom: '5%',
          inRange: {
            color: ['#52c41a', '#faad14', '#ff4d4f']
          }
        },
        series: [{
          name: '流量',
          type: 'heatmap',
          data: data,
          label: {
            show: false
          },
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }
      
      heatmapChart.setOption(option)
    }
    
    function initFlowTrendChart() {
      if (!flowTrendRef.value) return
      
      if (flowTrendChart) {
        flowTrendChart.dispose()
      }
      
      flowTrendChart = echarts.init(flowTrendRef.value)
      
      // 生成模拟数据
      const times = []
      const flowData = []
      const queueData = []
      
      for (let i = 0; i < 30; i++) {
        const time = new Date()
        time.setMinutes(time.getMinutes() - (29 - i))
        times.push(time.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }))
        
        // 基础流量 + 随机变化
        const baseFlow = 800 + selectedIntersection.value.charCodeAt(13) * 50
        flowData.push(Math.round(baseFlow * (0.8 + Math.random() * 0.4)))
        
        // 排队长度与流量相关
        queueData.push(Math.round(flowData[i] * 0.01 * (0.8 + Math.random() * 0.4)))
      }
      
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross'
          }
        },
        legend: {
          data: ['流量', '排队长度'],
          top: 0
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          top: '15%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: times
        },
        yAxis: [
          {
            type: 'value',
            name: '流量 (辆/小时)',
            position: 'left'
          },
          {
            type: 'value',
            name: '排队长度 (辆)',
            position: 'right'
          }
        ],
        series: [
          {
            name: '流量',
            type: 'line',
            smooth: true,
            data: flowData,
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
                { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
              ])
            },
            lineStyle: {
              color: '#409EFF'
            }
          },
          {
            name: '排队长度',
            type: 'line',
            smooth: true,
            yAxisIndex: 1,
            data: queueData,
            lineStyle: {
              color: '#faad14'
            }
          }
        ]
      }
      
      flowTrendChart.setOption(option)
    }
    
    function initPredictionPreviewChart() {
      if (!predictionPreviewRef.value) return
      
      if (predictionPreviewChart) {
        predictionPreviewChart.dispose()
      }
      
      predictionPreviewChart = echarts.init(predictionPreviewRef.value)
      
      // 生成模拟预测数据
      const times = []
      const actualData = []
      const predictedData = []
      
      for (let i = 0; i < 15; i++) {
        const time = new Date()
        time.setMinutes(time.getMinutes() + i)
        times.push(`${time.getMinutes()}分钟`)
        
        // 实际数据（过去的15分钟）
        if (i < 5) {
          actualData.push(Math.round(900 + Math.random() * 200))
          predictedData.push(null)
        } else {
          actualData.push(null)
          // 预测数据（基于趋势）
          const baseFlow = 950 + Math.sin(i * 0.5) * 100
          predictedData.push(Math.round(baseFlow + (Math.random() - 0.5) * 80))
        }
      }
      
      const option = {
        tooltip: {
          trigger: 'axis'
        },
        legend: {
          data: ['实际流量', '预测流量'],
          top: 0
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          top: '15%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: times
        },
        yAxis: {
          type: 'value',
          name: '流量 (辆/小时)'
        },
        series: [
          {
            name: '实际流量',
            type: 'line',
            data: actualData,
            lineStyle: {
              color: '#52c41a',
              width: 2
            },
            symbol: 'circle',
            symbolSize: 6
          },
          {
            name: '预测流量',
            type: 'line',
            data: predictedData,
            lineStyle: {
              color: '#409EFF',
              width: 2,
              type: 'dashed'
            },
            symbol: 'circle',
            symbolSize: 6,
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(64, 158, 255, 0.2)' },
                { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
              ])
            }
          }
        ]
      }
      
      predictionPreviewChart.setOption(option)
    }
    
    function updateCharts() {
      initHeatmapChart()
      initFlowTrendChart()
      initPredictionPreviewChart()
    }
    
    function updateSignalLights() {
      // 模拟信号灯状态变化
      northSouthRemaining.value--
      eastWestRemaining.value--
      
      if (northSouthRemaining.value <= 0 && northSouthSignal.value === 'green') {
        northSouthSignal.value = 'yellow'
        northSouthRemaining.value = 3
      } else if (northSouthRemaining.value <= 0 && northSouthSignal.value === 'yellow') {
        northSouthSignal.value = 'red'
        eastWestSignal.value = 'green'
        northSouthRemaining.value = 60 // 红灯时间
        eastWestRemaining.value = 30 // 绿灯时间
      }
      
      if (eastWestRemaining.value <= 0 && eastWestSignal.value === 'green') {
        eastWestSignal.value = 'yellow'
        eastWestRemaining.value = 3
      } else if (eastWestRemaining.value <= 0 && eastWestSignal.value === 'yellow') {
        eastWestSignal.value = 'red'
        northSouthSignal.value = 'green'
        eastWestRemaining.value = 60 // 红灯时间
        northSouthRemaining.value = 30 // 绿灯时间
      }
    }
    
    // 生命周期
    onMounted(() => {
      updateStats()
      
      nextTick(() => {
        updateCharts()
      })
      
      // 定时更新数据
      updateInterval = setInterval(() => {
        updateStats()
        initFlowTrendChart()
      }, 5000)
      
      // 定时更新信号灯
      signalTimer = setInterval(updateSignalLights, 1000)
    })
    
    onUnmounted(() => {
      if (updateInterval) {
        clearInterval(updateInterval)
      }
      if (signalTimer) {
        clearInterval(signalTimer)
      }
      
      if (heatmapChart) {
        heatmapChart.dispose()
      }
      if (flowTrendChart) {
        flowTrendChart.dispose()
      }
      if (predictionPreviewChart) {
        predictionPreviewChart.dispose()
      }
    })
    
    // 监听窗口大小变化
    window.addEventListener('resize', () => {
      heatmapChart?.resize()
      flowTrendChart?.resize()
      predictionPreviewChart?.resize()
    })
    
    return {
      heatmapRef,
      flowTrendRef,
      predictionPreviewRef,
      selectedIntersection,
      intersections,
      currentFlow,
      currentQueue,
      currentCycle,
      efficiency,
      northSouthSignal,
      eastWestSignal,
      northSouthRemaining,
      eastWestRemaining,
      currentIntersectionInfo,
      intersectionStatusType,
      currentIntersectionStatusText,
      stats,
      getStatusType,
      getStatusText,
      getFlowPercentage,
      getFlowColor,
      getQueueLength,
      handleIntersectionChange,
      selectIntersection,
      refreshHeatmap,
      goToPrediction
    }
  }
}
</script>

<style lang="scss" scoped>
.dashboard {
  width: 100%;
}

.intersection-selector {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.option-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  .el-card__body {
    display: flex;
    align-items: center;
    padding: 20px;
  }
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  
  &.flow-icon {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
  }
  
  &.queue-icon {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: #fff;
  }
  
  &.cycle-icon {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: #fff;
  }
  
  &.efficiency-icon {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    color: #fff;
  }
}

.stat-info {
  .stat-value {
    font-size: 28px;
    font-weight: bold;
    color: #303133;
    line-height: 1.2;
  }
  
  .stat-label {
    font-size: 13px;
    color: #909399;
    margin-top: 4px;
  }
}

.chart-card {
  height: 400px;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.signal-card {
  .signal-display {
    display: flex;
    flex-direction: column;
    gap: 30px;
  }
  
  .signal-direction {
    text-align: center;
    
    .direction-label {
      font-size: 16px;
      font-weight: bold;
      color: #303133;
      margin-bottom: 12px;
    }
    
    .signal-lights {
      display: flex;
      justify-content: center;
      gap: 15px;
      margin-bottom: 8px;
      
      .light {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        opacity: 0.3;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
        
        &.active {
          opacity: 1;
          box-shadow: 0 0 20px currentColor;
        }
      }
    }
    
    .remaining-time {
      font-size: 24px;
      font-weight: bold;
      color: #409EFF;
    }
  }
}

.prediction-preview-card {
  .chart-container {
    height: 250px;
  }
}

.intersection-list-card {
  .status-summary {
    display: flex;
    gap: 10px;
  }
}
</style>
