<template>
  <div class="simulation-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>交通模拟仿真</h2>
      <p>通过模拟不同配时方案下的交通流量变化，直观展示优化效果</p>
    </div>
    
    <!-- 仿真参数配置 -->
    <el-card class="config-card">
      <template #header>
        <div class="card-header">
          <span>仿真参数配置</span>
          <div class="control-buttons">
            <el-button-group>
              <el-button
                type="primary"
                :icon="isRunning ? 'Pause' : 'VideoPlay'"
                @click="toggleSimulation"
              >
                {{ isRunning ? '暂停' : '开始仿真' }}
              </el-button>
              <el-button type="default" icon="Refresh" @click="resetSimulation">
                重置
              </el-button>
              <el-button type="success" icon="ZoomIn" @click="zoomIn">
                放大
              </el-button>
              <el-button type="success" icon="ZoomOut" @click="zoomOut">
                缩小
              </el-button>
            </el-button-group>
          </div>
        </div>
      </template>
      
      <el-form :model="simulationConfig" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="选择路口">
              <el-select
                v-model="simulationConfig.intersectionId"
                placeholder="请选择路口"
                style="width: 100%"
              >
                <el-option
                  v-for="intersection in intersections"
                  :key="intersection.id"
                  :label="intersection.name"
                  :value="intersection.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="6">
            <el-form-item label="仿真时长">
              <el-select
                v-model="simulationConfig.duration"
                placeholder="请选择仿真时长"
                style="width: 100%"
              >
                <el-option label="1分钟" :value="60" />
                <el-option label="5分钟" :value="300" />
                <el-option label="10分钟" :value="600" />
                <el-option label="30分钟" :value="1800" />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="6">
            <el-form-item label="仿真速度">
              <el-slider
                v-model="simulationConfig.speed"
                :min="1"
                :max="10"
                :step="1"
                show-input
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          
          <el-col :span="6">
            <el-form-item label="初始流量">
              <el-select
                v-model="simulationConfig.flowLevel"
                placeholder="请选择流量等级"
                style="width: 100%"
              >
                <el-option label="低流量" :value="'low'" />
                <el-option label="中流量" :value="'medium'" />
                <el-option label="高流量" :value="'high'" />
                <el-option label="拥堵" :value="'congested'" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </el-card>
    
    <!-- 配时方案对比 -->
    <el-card class="comparison-card" style="margin-top: 20px;">
      <template #header>
        <span>配时方案对比</span>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="12">
          <div class="timing-option">
            <div class="option-header">
              <span class="option-label">当前方案</span>
              <el-tag type="info">基准方案</el-tag>
            </div>
            
            <div class="timing-visualization">
              <div class="direction">
                <div class="direction-label">南北方向</div>
                <div class="timing-bars">
                  <div
                    class="bar green"
                    :style="{ width: currentTiming.nsGreenPercent + '%' }"
                  >
                    <span>绿灯 {{ currentTiming.northSouthGreen }}秒</span>
                  </div>
                  <div
                    class="bar yellow"
                    :style="{ width: currentTiming.yellowPercent + '%' }"
                  >
                    <span>黄灯 {{ currentTiming.yellowTime }}秒</span>
                  </div>
                  <div
                    class="bar red"
                    :style="{ width: currentTiming.nsRedPercent + '%' }"
                  >
                    <span>红灯 {{ currentTiming.northSouthRed }}秒</span>
                  </div>
                </div>
              </div>
              
              <div class="direction">
                <div class="direction-label">东西方向</div>
                <div class="timing-bars">
                  <div
                    class="bar green"
                    :style="{ width: currentTiming.ewGreenPercent + '%' }"
                  >
                    <span>绿灯 {{ currentTiming.eastWestGreen }}秒</span>
                  </div>
                  <div
                    class="bar yellow"
                    :style="{ width: currentTiming.yellowPercent + '%' }"
                  >
                    <span>黄灯 {{ currentTiming.yellowTime }}秒</span>
                  </div>
                  <div
                    class="bar red"
                    :style="{ width: currentTiming.ewRedPercent + '%' }"
                  >
                    <span>红灯 {{ currentTiming.eastWestRed }}秒</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-col>
        
        <el-col :span="12">
          <div class="timing-option optimized">
            <div class="option-header">
              <span class="option-label">优化方案</span>
              <el-tag type="success">推荐方案</el-tag>
            </div>
            
            <div class="timing-visualization">
              <div class="direction">
                <div class="direction-label">南北方向</div>
                <div class="timing-bars">
                  <div
                    class="bar green"
                    :style="{ width: optimizedTiming.nsGreenPercent + '%' }"
                  >
                    <span>绿灯 {{ optimizedTiming.northSouthGreen }}秒</span>
                  </div>
                  <div
                    class="bar yellow"
                    :style="{ width: optimizedTiming.yellowPercent + '%' }"
                  >
                    <span>黄灯 {{ optimizedTiming.yellowTime }}秒</span>
                  </div>
                  <div
                    class="bar red"
                    :style="{ width: optimizedTiming.nsRedPercent + '%' }"
                  >
                    <span>红灯 {{ optimizedTiming.northSouthRed }}秒</span>
                  </div>
                </div>
              </div>
              
              <div class="direction">
                <div class="direction-label">东西方向</div>
                <div class="timing-bars">
                  <div
                    class="bar green"
                    :style="{ width: optimizedTiming.ewGreenPercent + '%' }"
                  >
                    <span>绿灯 {{ optimizedTiming.eastWestGreen }}秒</span>
                  </div>
                  <div
                    class="bar yellow"
                    :style="{ width: optimizedTiming.yellowPercent + '%' }"
                  >
                    <span>黄灯 {{ optimizedTiming.yellowTime }}秒</span>
                  </div>
                  <div
                    class="bar red"
                    :style="{ width: optimizedTiming.ewRedPercent + '%' }"
                  >
                    <span>红灯 {{ optimizedTiming.eastWestRed }}秒</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>
    
    <!-- 仿真可视化区域 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <!-- 路口可视化 -->
      <el-col :span="16">
        <el-card class="visualization-card">
          <template #header>
            <div class="card-header">
              <span>路口实时仿真</span>
              <div class="simulation-info">
                <el-tag :type="isRunning ? 'success' : 'info'">
                  {{ isRunning ? '仿真进行中' : '仿真已暂停' }}
                </el-tag>
                <span class="time-display">仿真时间: {{ simulationTime }}秒</span>
              </div>
            </div>
          </template>
          
          <div class="intersection-container" :style="{ transform: `scale(${zoomLevel})` }">
            <!-- 路口可视化 -->
            <div class="intersection">
              <!-- 道路 -->
              <div class="road north-south">
                <div class="lane north-bound"></div>
                <div class="lane south-bound"></div>
              </div>
              
              <div class="road east-west">
                <div class="lane east-bound"></div>
                <div class="lane west-bound"></div>
              </div>
              
              <!-- 路口中心 -->
              <div class="intersection-center"></div>
              
              <!-- 信号灯 -->
              <div class="traffic-signal north-signal">
                <div
                  class="light"
                  :class="{ active: northSignal === 'red' }"
                  style="background-color: #ff4d4f;"
                ></div>
                <div
                  class="light"
                  :class="{ active: northSignal === 'yellow' }"
                  style="background-color: #faad14;"
                ></div>
                <div
                  class="light"
                  :class="{ active: northSignal === 'green' }"
                  style="background-color: #52c41a;"
                ></div>
              </div>
              
              <div class="traffic-signal east-signal">
                <div
                  class="light"
                  :class="{ active: eastSignal === 'red' }"
                  style="background-color: #ff4d4f;"
                ></div>
                <div
                  class="light"
                  :class="{ active: eastSignal === 'yellow' }"
                  style="background-color: #faad14;"
                ></div>
                <div
                  class="light"
                  :class="{ active: eastSignal === 'green' }"
                  style="background-color: #52c41a;"
                ></div>
              </div>
              
              <!-- 车辆 -->
              <div
                v-for="(car, index) in cars"
                :key="car.id"
                class="car"
                :class="car.direction"
                :style="car.style"
              >
                <div class="car-body"></div>
              </div>
            </div>
          </div>
          
          <!-- 排队长度显示 -->
          <div class="queue-display">
            <div class="queue-item">
              <span class="direction-label">北方向排队:</span>
              <el-progress
                :percentage="queuePercentages.north"
                :color="getQueueColor(queuePercentages.north)"
                :stroke-width="12"
              />
              <span class="queue-count">{{ queueLengths.north }} 辆</span>
            </div>
            
            <div class="queue-item">
              <span class="direction-label">南方向排队:</span>
              <el-progress
                :percentage="queuePercentages.south"
                :color="getQueueColor(queuePercentages.south)"
                :stroke-width="12"
              />
              <span class="queue-count">{{ queueLengths.south }} 辆</span>
            </div>
            
            <div class="queue-item">
              <span class="direction-label">东方向排队:</span>
              <el-progress
                :percentage="queuePercentages.east"
                :color="getQueueColor(queuePercentages.east)"
                :stroke-width="12"
              />
              <span class="queue-count">{{ queueLengths.east }} 辆</span>
            </div>
            
            <div class="queue-item">
              <span class="direction-label">西方向排队:</span>
              <el-progress
                :percentage="queuePercentages.west"
                :color="getQueueColor(queuePercentages.west)"
                :stroke-width="12"
              />
              <span class="queue-count">{{ queueLengths.west }} 辆</span>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <!-- 实时统计数据 -->
      <el-col :span="8">
        <el-card class="stats-card">
          <template #header>
            <span>实时统计</span>
          </template>
          
          <div class="stats-content">
            <div class="stat-item">
              <div class="stat-label">当前方案</div>
              <div class="stat-value">{{ currentTiming.totalCycle }}秒</div>
            </div>
            
            <div class="stat-item">
              <div class="stat-label">优化方案</div>
              <div class="stat-value optimized">{{ optimizedTiming.totalCycle }}秒</div>
            </div>
            
            <div class="stat-item">
              <div class="stat-label">总排队车辆</div>
              <div class="stat-value">{{ totalQueue }}</div>
            </div>
            
            <div class="stat-item">
              <div class="stat-label">已通过车辆</div>
              <div class="stat-value">{{ passedCars }}</div>
            </div>
            
            <div class="stat-item">
              <div class="stat-label">平均等待时间</div>
              <div class="stat-value">{{ avgWaitTime }}秒</div>
            </div>
            
            <div class="stat-item">
              <div class="stat-label">通行效率</div>
              <div class="stat-value">{{ efficiency }}%</div>
            </div>
          </div>
        </el-card>
        
        <!-- 性能对比图表 -->
        <el-card class="comparison-chart-card" style="margin-top: 20px;">
          <template #header>
            <span>方案性能对比</span>
          </template>
          
          <div ref="comparisonChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 排队长度趋势图 -->
    <el-card class="trend-card" style="margin-top: 20px;">
      <template #header>
        <span>排队长度趋势</span>
      </template>
      
      <div ref="queueTrendRef" class="chart-container"></div>
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useStore } from 'vuex'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { simulationApi } from '@/utils/api'

export default {
  name: 'Simulation',
  setup() {
    const store = useStore()
    
    // 数据
    const isRunning = ref(false)
    const intersections = ref(store.state.intersections)
    const simulationTime = ref(0)
    const zoomLevel = ref(1)
    
    // 图表引用
    const comparisonChartRef = ref(null)
    const queueTrendRef = ref(null)
    let comparisonChart = null
    let queueTrendChart = null
    
    // 仿真定时器
    let simulationInterval = null
    
    // 仿真配置
    const simulationConfig = ref({
      intersectionId: 'intersection_1',
      duration: 300,
      speed: 5,
      flowLevel: 'medium'
    })
    
    // 当前配时方案
    const currentTiming = ref({
      northSouthGreen: 30,
      eastWestGreen: 30,
      yellowTime: 3,
      northSouthRed: 33,
      eastWestRed: 33,
      totalCycle: 66,
      nsGreenPercent: 45,
      ewGreenPercent: 45,
      yellowPercent: 5,
      nsRedPercent: 50,
      ewRedPercent: 50
    })
    
    // 优化配时方案
    const optimizedTiming = ref({
      northSouthGreen: 45,
      eastWestGreen: 20,
      yellowTime: 3,
      northSouthRed: 23,
      eastWestRed: 48,
      totalCycle: 68,
      nsGreenPercent: 66,
      ewGreenPercent: 29,
      yellowPercent: 5,
      nsRedPercent: 34,
      ewRedPercent: 71
    })
    
    // 信号灯状态
    const northSignal = ref('green')
    const eastSignal = ref('red')
    
    // 车辆数据
    const cars = ref([])
    let carIdCounter = 0
    
    // 排队长度
    const queueLengths = ref({
      north: 5,
      south: 4,
      east: 3,
      west: 6
    })
    
    const queuePercentages = computed(() => ({
      north: Math.min(100, (queueLengths.value.north / 30) * 100),
      south: Math.min(100, (queueLengths.value.south / 30) * 100),
      east: Math.min(100, (queueLengths.value.east / 30) * 100),
      west: Math.min(100, (queueLengths.value.west / 30) * 100)
    }))
    
    // 统计数据
    const totalQueue = computed(() => {
      return queueLengths.value.north + queueLengths.value.south + 
             queueLengths.value.east + queueLengths.value.west
    })
    
    const passedCars = ref(0)
    const avgWaitTime = ref(15)
    const efficiency = ref(75)
    
    // 历史数据（用于图表）
    const queueHistory = ref({
      north: [],
      south: [],
      east: [],
      west: []
    })
    
    const timeLabels = ref([])
    
    // 方法
    function getQueueColor(percentage) {
      if (percentage >= 80) return '#ff4d4f'
      if (percentage >= 50) return '#faad14'
      return '#52c41a'
    }
    
    function toggleSimulation() {
      isRunning.value = !isRunning.value
      
      if (isRunning.value) {
        startSimulation()
      } else {
        stopSimulation()
      }
    }
    
    function startSimulation() {
      ElMessage.success('仿真已开始')
      
      // 启动仿真循环
      simulationInterval = setInterval(() => {
        updateSimulation()
      }, 1000 / simulationConfig.value.speed)
    }
    
    function stopSimulation() {
      ElMessage.info('仿真已暂停')
      
      if (simulationInterval) {
        clearInterval(simulationInterval)
        simulationInterval = null
      }
    }
    
    function resetSimulation() {
      stopSimulation()
      isRunning.value = false
      simulationTime.value = 0
      passedCars.value = 0
      
      // 重置排队长度
      queueLengths.value = {
        north: 5,
        south: 4,
        east: 3,
        west: 6
      }
      
      // 重置信号灯
      northSignal.value = 'green'
      eastSignal.value = 'red'
      
      // 清空车辆
      cars.value = []
      
      // 清空历史数据
      queueHistory.value = {
        north: [],
        south: [],
        east: [],
        west: []
      }
      timeLabels.value = []
      
      // 重置图表
      initCharts()
      
      ElMessage.success('仿真已重置')
    }
    
    function zoomIn() {
      if (zoomLevel.value < 2) {
        zoomLevel.value += 0.1
      }
    }
    
    function zoomOut() {
      if (zoomLevel.value > 0.5) {
        zoomLevel.value -= 0.1
      }
    }
    
    function updateSimulation() {
      simulationTime.value++
      
      // 模拟信号灯变化
      updateTrafficLights()
      
      // 模拟车辆生成和移动
      generateCars()
      moveCars()
      
      // 更新排队长度
      updateQueueLengths()
      
      // 记录历史数据
      recordHistory()
      
      // 更新图表
      if (simulationTime.value % 5 === 0) {
        updateCharts()
      }
      
      // 检查是否达到仿真时长
      if (simulationTime.value >= simulationConfig.value.duration) {
        stopSimulation()
        isRunning.value = false
        ElMessage.success('仿真已完成')
      }
    }
    
    let signalTimer = 0
    let currentPhase = 'ns-green'
    
    function updateTrafficLights() {
      signalTimer++
      
      // 简化的信号灯控制逻辑
      if (currentPhase === 'ns-green' && signalTimer >= currentTiming.value.northSouthGreen) {
        currentPhase = 'ns-yellow'
        northSignal.value = 'yellow'
        signalTimer = 0
      } else if (currentPhase === 'ns-yellow' && signalTimer >= currentTiming.value.yellowTime) {
        currentPhase = 'ew-green'
        northSignal.value = 'red'
        eastSignal.value = 'green'
        signalTimer = 0
      } else if (currentPhase === 'ew-green' && signalTimer >= currentTiming.value.eastWestGreen) {
        currentPhase = 'ew-yellow'
        eastSignal.value = 'yellow'
        signalTimer = 0
      } else if (currentPhase === 'ew-yellow' && signalTimer >= currentTiming.value.yellowTime) {
        currentPhase = 'ns-green'
        eastSignal.value = 'red'
        northSignal.value = 'green'
        signalTimer = 0
      }
    }
    
    function generateCars() {
      // 根据流量等级生成车辆
      const flowRate = {
        low: 0.1,
        medium: 0.3,
        high: 0.6,
        congested: 0.9
      }
      
      const rate = flowRate[simulationConfig.value.flowLevel]
      
      // 为每个方向生成车辆
      const directions = ['north', 'south', 'east', 'west']
      
      directions.forEach(direction => {
        if (Math.random() < rate) {
          addCar(direction)
        }
      })
    }
    
    function addCar(direction) {
      const newCar = {
        id: carIdCounter++,
        direction: direction,
        position: 0,
        speed: 0,
        style: getCarStyle(direction, 0)
      }
      
      cars.value.push(newCar)
      
      // 增加对应方向的排队长度
      if (direction === 'north') queueLengths.value.north++
      else if (direction === 'south') queueLengths.value.south++
      else if (direction === 'east') queueLengths.value.east++
      else if (direction === 'west') queueLengths.value.west++
    }
    
    function getCarStyle(direction, position) {
      const basePositions = {
        north: { top: '-20px', left: '140px', transform: 'rotate(180deg)' },
        south: { top: '180px', left: '160px', transform: 'rotate(0deg)' },
        east: { top: '140px', left: '180px', transform: 'rotate(-90deg)' },
        west: { top: '160px', left: '-20px', transform: 'rotate(90deg)' }
      }
      
      const base = basePositions[direction]
      
      // 根据位置调整
      let style = { ...base }
      
      if (direction === 'north') {
        style.top = `${-20 - position * 20}px`
      } else if (direction === 'south') {
        style.top = `${180 + position * 20}px`
      } else if (direction === 'east') {
        style.left = `${180 + position * 20}px`
      } else if (direction === 'west') {
        style.left = `${-20 - position * 20}px`
      }
      
      return style
    }
    
    function moveCars() {
      // 简化的车辆移动逻辑
      cars.value = cars.value.filter(car => {
        // 如果是绿灯方向，车辆可以通过
        const isGreen = 
          (car.direction === 'north' || car.direction === 'south') && northSignal.value === 'green'
          || (car.direction === 'east' || car.direction === 'west') && eastSignal.value === 'green'
        
        if (isGreen && car.position === 0) {
          // 车辆通过路口
          passedCars.value++
          
          // 减少对应方向的排队长度
          if (car.direction === 'north') queueLengths.value.north--
          else if (car.direction === 'south') queueLengths.value.south--
          else if (car.direction === 'east') queueLengths.value.east--
          else if (car.direction === 'west') queueLengths.value.west--
          
          return false // 移除车辆
        }
        
        return true
      })
    }
    
    function updateQueueLengths() {
      // 随机调整排队长度
      Object.keys(queueLengths.value).forEach(direction => {
        if (Math.random() < 0.1) {
          const change = Math.random() < 0.5 ? 1 : -1
          queueLengths.value[direction] = Math.max(0, queueLengths.value[direction] + change)
        }
      })
      
      // 更新统计数据
      avgWaitTime.value = Math.round(10 + totalQueue.value * 0.5)
      efficiency.value = Math.round(85 - totalQueue.value * 0.5)
    }
    
    function recordHistory() {
      // 每10秒记录一次数据
      if (simulationTime.value % 10 === 0) {
        queueHistory.value.north.push(queueLengths.value.north)
        queueHistory.value.south.push(queueLengths.value.south)
        queueHistory.value.east.push(queueLengths.value.east)
        queueHistory.value.west.push(queueLengths.value.west)
        
        timeLabels.value.push(`${simulationTime.value}秒`)
        
        // 保持最近50个数据点
        if (timeLabels.value.length > 50) {
          timeLabels.value.shift()
          queueHistory.value.north.shift()
          queueHistory.value.south.shift()
          queueHistory.value.east.shift()
          queueHistory.value.west.shift()
        }
      }
    }
    
    function initCharts() {
      // 性能对比图表
      if (comparisonChartRef.value) {
        if (comparisonChart) {
          comparisonChart.dispose()
        }
        
        comparisonChart = echarts.init(comparisonChartRef.value)
        
        const option = {
          tooltip: {
            trigger: 'axis',
            axisPointer: {
              type: 'shadow'
            }
          },
          legend: {
            data: ['当前方案', '优化方案'],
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
            data: ['平均排队', '通行效率', '等待时间']
          },
          yAxis: {
            type: 'value'
          },
          series: [
            {
              name: '当前方案',
              type: 'bar',
              data: [15, 75, 25],
              itemStyle: {
                color: '#409EFF'
              }
            },
            {
              name: '优化方案',
              type: 'bar',
              data: [8, 92, 12],
              itemStyle: {
                color: '#52c41a'
              }
            }
          ]
        }
        
        comparisonChart.setOption(option)
      }
      
      // 排队长度趋势图
      if (queueTrendRef.value) {
        if (queueTrendChart) {
          queueTrendChart.dispose()
        }
        
        queueTrendChart = echarts.init(queueTrendRef.value)
        
        const option = {
          tooltip: {
            trigger: 'axis'
          },
          legend: {
            data: ['北方向', '南方向', '东方向', '西方向'],
            top: 0
          },
          grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            top: '10%',
            containLabel: true
          },
          xAxis: {
            type: 'category',
            boundaryGap: false,
            data: timeLabels.value
          },
          yAxis: {
            type: 'value',
            name: '排队车辆数'
          },
          series: [
            {
              name: '北方向',
              type: 'line',
              smooth: true,
              data: queueHistory.value.north,
              lineStyle: { color: '#ff4d4f' }
            },
            {
              name: '南方向',
              type: 'line',
              smooth: true,
              data: queueHistory.value.south,
              lineStyle: { color: '#faad14' }
            },
            {
              name: '东方向',
              type: 'line',
              smooth: true,
              data: queueHistory.value.east,
              lineStyle: { color: '#52c41a' }
            },
            {
              name: '西方向',
              type: 'line',
              smooth: true,
              data: queueHistory.value.west,
              lineStyle: { color: '#409EFF' }
            }
          ]
        }
        
        queueTrendChart.setOption(option)
      }
    }
    
    function updateCharts() {
      if (queueTrendChart && timeLabels.value.length > 0) {
        queueTrendChart.setOption({
          xAxis: {
            data: timeLabels.value
          },
          series: [
            { data: queueHistory.value.north },
            { data: queueHistory.value.south },
            { data: queueHistory.value.east },
            { data: queueHistory.value.west }
          ]
        })
      }
    }
    
    // 生命周期
    onMounted(() => {
      nextTick(() => {
        initCharts()
      })
    })
    
    onUnmounted(() => {
      stopSimulation()
      
      if (comparisonChart) {
        comparisonChart.dispose()
      }
      if (queueTrendChart) {
        queueTrendChart.dispose()
      }
    })
    
    // 监听窗口大小变化
    window.addEventListener('resize', () => {
      comparisonChart?.resize()
      queueTrendChart?.resize()
    })
    
    return {
      isRunning,
      intersections,
      simulationTime,
      zoomLevel,
      comparisonChartRef,
      queueTrendRef,
      simulationConfig,
      currentTiming,
      optimizedTiming,
      northSignal,
      eastSignal,
      cars,
      queueLengths,
      queuePercentages,
      totalQueue,
      passedCars,
      avgWaitTime,
      efficiency,
      getQueueColor,
      toggleSimulation,
      resetSimulation,
      zoomIn,
      zoomOut
    }
  }
}
</script>

<style lang="scss" scoped>
.simulation-page {
  width: 100%;
}

.page-header {
  margin-bottom: 20px;

  h2 {
    margin: 0 0 8px 0;
    font-size: 24px;
    color: #303133;
  }

  p {
    margin: 0;
    color: #909399;
    font-size: 14px;
  }
}

.config-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .control-buttons {
    display: flex;
    gap: 10px;
  }
}

.comparison-card {
  .timing-option {
    padding: 15px;
    border: 1px solid #ebeef5;
    border-radius: 4px;

    &.optimized {
      border-color: #52c41a;
      background-color: #f6ffed;
    }

    .option-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 15px;

      .option-label {
        font-weight: bold;
        font-size: 16px;
      }
    }

    .timing-visualization {
      .direction {
        margin-bottom: 12px;

        &:last-child {
          margin-bottom: 0;
        }

        .direction-label {
          font-size: 13px;
          color: #606266;
          margin-bottom: 5px;
        }

        .timing-bars {
          display: flex;
          height: 30px;
          border-radius: 4px;
          overflow: hidden;

          .bar {
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-size: 11px;
            font-weight: bold;
            transition: all 0.3s;

            &.green {
              background: linear-gradient(90deg, #52c41a 0%, #73d13d 100%);
            }

            &.yellow {
              background: linear-gradient(90deg, #faad14 0%, #ffc53d 100%);
            }

            &.red {
              background: linear-gradient(90deg, #ff4d4f 0%, #ff7875 100%);
            }
          }
        }
      }
    }
  }
}

.visualization-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .simulation-info {
      display: flex;
      align-items: center;
      gap: 15px;

      .time-display {
        font-size: 14px;
        color: #606266;
      }
    }
  }
}

.intersection-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40px;
  overflow: hidden;
  transform-origin: center center;
  transition: transform 0.3s;
}

.intersection {
  position: relative;
  width: 300px;
  height: 300px;

  .road {
    position: absolute;
    background-color: #505050;

    &.north-south {
      top: 0;
      bottom: 0;
      left: 110px;
      width: 80px;

      .lane {
        position: absolute;
        top: 0;
        bottom: 0;
        width: 35px;

        &.north-bound {
          left: 0;
          border-right: 2px dashed #ffd700;
        }

        &.south-bound {
          right: 0;
          border-left: 2px dashed #ffd700;
        }
      }
    }

    &.east-west {
      left: 0;
      right: 0;
      top: 110px;
      height: 80px;

      .lane {
        position: absolute;
        left: 0;
        right: 0;
        height: 35px;

        &.east-bound {
          top: 0;
          border-bottom: 2px dashed #ffd700;
        }

        &.west-bound {
          bottom: 0;
          border-top: 2px dashed #ffd700;
        }
      }
    }
  }

  .intersection-center {
    position: absolute;
    top: 110px;
    left: 110px;
    width: 80px;
    height: 80px;
    background-color: #3a3a3a;
    border: 2px solid #ffd700;
  }

  .traffic-signal {
    position: absolute;
    display: flex;
    flex-direction: column;
    gap: 5px;
    padding: 8px;
    background-color: #1a1a1a;
    border-radius: 8px;

    .light {
      width: 16px;
      height: 16px;
      border-radius: 50%;
      opacity: 0.3;
      transition: opacity 0.3s;

      &.active {
        opacity: 1;
        box-shadow: 0 0 10px currentColor;
      }
    }

    &.north-signal {
      top: 20px;
      left: 100px;
    }

    &.east-signal {
      top: 100px;
      right: 20px;
    }
  }

  .car {
    position: absolute;
    z-index: 10;

    .car-body {
      width: 12px;
      height: 18px;
      background-color: #409EFF;
      border-radius: 3px;
    }

    &.north {
      transform: rotate(180deg);
    }

    &.south {
      transform: rotate(0deg);
    }

    &.east {
      transform: rotate(-90deg);
    }

    &.west {
      transform: rotate(90deg);
    }
  }
}

.queue-display {
  margin-top: 20px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;

  .queue-item {
    display: flex;
    align-items: center;
    margin-bottom: 12px;

    &:last-child {
      margin-bottom: 0;
    }

    .direction-label {
      width: 90px;
      font-size: 13px;
      color: #606266;
      flex-shrink: 0;
    }

    .queue-count {
      width: 60px;
      margin-left: 10px;
      font-size: 13px;
      font-weight: bold;
      text-align: right;
      flex-shrink: 0;
    }

    .el-progress {
      flex: 1;
      margin: 0 10px;
    }
  }
}

.stats-card {
  .stats-content {
    .stat-item {
      padding: 12px 0;
      border-bottom: 1px solid #ebeef5;

      &:last-child {
        border-bottom: none;
      }

      .stat-label {
        font-size: 13px;
        color: #909399;
        margin-bottom: 4px;
      }

      .stat-value {
        font-size: 20px;
        font-weight: bold;
        color: #303133;

        &.optimized {
          color: #52c41a;
        }
      }
    }
  }
}

.comparison-chart-card,
.trend-card {
  .chart-container {
    width: 100%;
    height: 250px;
  }
}
</style>
