<template>
  <div class="prediction-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>交通流量预测</h2>
      <p>基于LSTM深度学习模型，预测未来15分钟各路口的交通流量</p>
    </div>
    
    <!-- 参数配置区域 -->
    <el-card class="config-card">
      <template #header>
        <div class="card-header">
          <span>预测参数配置</span>
          <el-button type="primary" :loading="loading" @click="runPrediction">
            开始预测
          </el-button>
        </div>
      </template>
      
      <el-form :model="predictionConfig" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="选择路口">
              <el-select v-model="predictionConfig.intersectionId" placeholder="请选择路口" style="width: 100%">
                <el-option
                  v-for="intersection in intersections"
                  :key="intersection.id"
                  :label="intersection.name"
                  :value="intersection.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="8">
            <el-form-item label="预测时长">
              <el-select v-model="predictionConfig.predictionHorizon" placeholder="请选择预测时长" style="width: 100%">
                <el-option label="5分钟" :value="5" />
                <el-option label="10分钟" :value="10" />
                <el-option label="15分钟" :value="15" />
                <el-option label="30分钟" :value="30" />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="8">
            <el-form-item label="历史数据">
              <el-select v-model="predictionConfig.historyLength" placeholder="请选择历史数据长度" style="width: 100%">
                <el-option label="30分钟" :value="30" />
                <el-option label="60分钟" :value="60" />
                <el-option label="120分钟" :value="120" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="预测模式">
              <el-radio-group v-model="predictionConfig.mode">
                <el-radio label="single">单路口预测</el-radio>
                <el-radio label="batch">批量预测</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          
          <el-col :span="16" v-if="predictionConfig.mode === 'batch'">
            <el-form-item label="选择路口">
              <el-select
                v-model="predictionConfig.selectedIntersections"
                multiple
                collapse-tags
                collapse-tags-tooltip
                placeholder="请选择多个路口"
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
        </el-row>
      </el-form>
    </el-card>
    
    <!-- 预测结果区域 -->
    <div v-if="hasPredictionResult" class="results-section">
      <!-- 预测统计卡片 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-label">预测起始时间</div>
              <div class="stat-value">{{ predictionResult?.startTime }}</div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-label">预测时长</div>
              <div class="stat-value">{{ predictionResult?.horizon }} 分钟</div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-label">预测平均流量</div>
              <div class="stat-value">{{ predictionResult?.avgFlow }} 辆/小时</div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-label">预测峰值流量</div>
              <div class="stat-value">{{ predictionResult?.maxFlow }} 辆/小时</div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- 预测结果图表 -->
      <el-card class="chart-card">
        <template #header>
          <div class="card-header">
            <span>预测结果曲线</span>
            <el-radio-group v-model="chartType" size="small">
              <el-radio-button label="line">折线图</el-radio-button>
              <el-radio-button label="area">面积图</el-radio-button>
            </el-radio-group>
          </div>
        </template>
        <div ref="predictionChartRef" class="chart-container"></div>
      </el-card>
      
      <!-- 详细预测数据表格 -->
      <el-card class="detail-card" style="margin-top: 20px;">
        <template #header>
          <div class="card-header">
            <span>详细预测数据</span>
            <el-button type="primary" size="small" @click="exportPredictionData">
              导出数据
            </el-button>
          </div>
        </template>
        
        <el-table :data="predictionDetailData" style="width: 100%" border>
          <el-table-column prop="minute" label="时间点" width="100" align="center">
            <template #default="scope">
              <span>第 {{ scope.row.minute }} 分钟</span>
            </template>
          </el-table-column>
          
          <el-table-column prop="timestamp" label="具体时间" width="180" align="center" />
          
          <el-table-column prop="predictedFlow" label="预测流量 (辆/小时)" width="200" align="center">
            <template #default="scope">
              <el-tag :type="getFlowTagType(scope.row.predictedFlow)">
                {{ scope.row.predictedFlow }}
              </el-tag>
            </template>
          </el-table-column>
          
          <el-table-column prop="confidence" label="置信度" width="150" align="center">
            <template #default="scope">
              <el-progress
                :percentage="scope.row.confidence"
                :color="getConfidenceColor(scope.row.confidence)"
                :stroke-width="10"
              />
            </template>
          </el-table-column>
          
          <el-table-column prop="trend" label="趋势" width="100" align="center">
            <template #default="scope">
              <el-icon
                v-if="scope.row.trend === 'up'"
                style="color: #f56c6c; font-size: 20px;"
              >
                <TrendCharts />
              </el-icon>
              <el-icon
                v-else-if="scope.row.trend === 'down'"
                style="color: #67c23a; font-size: 20px;"
              >
                <TrendCharts />
              </el-icon>
              <span v-else style="color: #909399;">持平</span>
            </template>
          </el-table-column>
          
          <el-table-column prop="riskLevel" label="风险等级" align="center">
            <template #default="scope">
              <el-tag :type="getRiskTagType(scope.row.riskLevel)" effect="dark">
                {{ scope.row.riskLevel }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
      
      <!-- 批量预测结果 -->
      <el-card v-if="predictionConfig.mode === 'batch' && batchResults.length > 0" class="batch-results-card" style="margin-top: 20px;">
        <template #header>
          <span>批量预测结果</span>
        </template>
        
        <el-table :data="batchResults" style="width: 100%" border>
          <el-table-column prop="intersectionName" label="路口名称" width="300" />
          
          <el-table-column prop="status" label="状态" width="120" align="center">
            <template #default="scope">
              <el-tag :type="scope.row.status === 'success' ? 'success' : 'danger'">
                {{ scope.row.status === 'success' ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
          
          <el-table-column prop="avgFlow" label="平均预测流量" width="150" align="center" />
          
          <el-table-column prop="maxFlow" label="峰值预测流量" width="150" align="center" />
          
          <el-table-column prop="riskLevel" label="风险等级" align="center">
            <template #default="scope">
              <el-tag :type="getRiskTagType(scope.row.riskLevel)" effect="dark">
                {{ scope.row.riskLevel }}
              </el-tag>
            </template>
          </el-table-column>
          
          <el-table-column label="操作" width="150" align="center">
            <template #default="scope">
              <el-button
                type="primary"
                size="small"
                :disabled="scope.row.status !== 'success'"
                @click="viewBatchDetail(scope.row)"
              >
                查看详情
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
    
    <!-- 空状态 -->
    <el-empty v-else description="请配置预测参数并点击开始预测" class="empty-state">
      <template #image>
        <el-icon :size="80" style="color: #c0c4cc;"><TrendCharts /></el-icon>
      </template>
    </el-empty>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useStore } from 'vuex'
import * as echarts from 'echarts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { predictionApi } from '@/utils/api'

export default {
  name: 'Prediction',
  setup() {
    const store = useStore()
    
    // 数据
    const loading = ref(false)
    const chartType = ref('line')
    const intersections = ref(store.state.intersections)
    
    // 图表引用
    const predictionChartRef = ref(null)
    let predictionChart = null
    
    // 预测配置
    const predictionConfig = ref({
      intersectionId: 'intersection_1',
      predictionHorizon: 15,
      historyLength: 60,
      mode: 'single',
      selectedIntersections: []
    })
    
    // 预测结果
    const predictionResult = ref(null)
    const predictionDetailData = ref([])
    const batchResults = ref([])
    
    // 计算属性
    const hasPredictionResult = computed(() => {
      return predictionResult.value !== null
    })
    
    // 方法
    async function runPrediction() {
      if (predictionConfig.value.mode === 'single') {
        await runSinglePrediction()
      } else {
        await runBatchPrediction()
      }
    }
    
    async function runSinglePrediction() {
      loading.value = true
      
      try {
        // 生成模拟历史数据
        const historicalData = generateMockHistoricalData(
          predictionConfig.value.historyLength
        )
        
        // 调用API进行预测
        // const result = await predictionApi.predict(
        //   predictionConfig.value.intersectionId,
        //   historicalData,
        //   predictionConfig.value.historyLength
        // )
        
        // 模拟预测结果（实际项目中应使用API返回的真实数据）
        await new Promise(resolve => setTimeout(resolve, 1500))
        
        const mockResult = generateMockPredictionResult(
          predictionConfig.value.intersectionId,
          predictionConfig.value.predictionHorizon
        )
        
        predictionResult.value = mockResult
        predictionDetailData.value = mockResult.details
        
        // 更新图表
        nextTick(() => {
          initPredictionChart()
        })
        
        ElMessage.success('预测完成！')
      } catch (error) {
        console.error('预测失败:', error)
        ElMessage.error('预测失败，请稍后重试')
      } finally {
        loading.value = false
      }
    }
    
    async function runBatchPrediction() {
      if (predictionConfig.value.selectedIntersections.length === 0) {
        ElMessage.warning('请至少选择一个路口')
        return
      }
      
      loading.value = true
      
      try {
        // 模拟批量预测
        await new Promise(resolve => setTimeout(resolve, 2000))
        
        batchResults.value = predictionConfig.value.selectedIntersections.map(id => {
          const intersection = intersections.value.find(i => i.id === id)
          const result = generateMockPredictionResult(id, predictionConfig.value.predictionHorizon)
          
          return {
            intersectionId: id,
            intersectionName: intersection?.name || id,
            status: Math.random() > 0.1 ? 'success' : 'failed',
            avgFlow: result.avgFlow,
            maxFlow: result.maxFlow,
            riskLevel: getRiskLevel(result.maxFlow),
            details: result.details
          }
        })
        
        // 显示第一个成功的结果
        const firstSuccess = batchResults.value.find(r => r.status === 'success')
        if (firstSuccess) {
          predictionResult.value = {
            startTime: firstSuccess.details[0]?.timestamp,
            horizon: predictionConfig.value.predictionHorizon,
            avgFlow: firstSuccess.avgFlow,
            maxFlow: firstSuccess.maxFlow
          }
          predictionDetailData.value = firstSuccess.details
          
          nextTick(() => {
            initPredictionChart()
          })
        }
        
        ElMessage.success(`批量预测完成！成功: ${batchResults.value.filter(r => r.status === 'success').length}/${batchResults.value.length}`)
      } catch (error) {
        console.error('批量预测失败:', error)
        ElMessage.error('批量预测失败，请稍后重试')
      } finally {
        loading.value = false
      }
    }
    
    function generateMockHistoricalData(length) {
      const data = []
      for (let i = 0; i < length; i++) {
        data.push([
          800 + Math.random() * 400, // flow
          8 + Math.random() * 15, // queue_length
          new Date().getHours(), // hour
          new Date().getMinutes(), // minute
          new Date().getDay(), // day_of_week
          Math.random(), // hour_sin
          Math.random(), // hour_cos
          Math.random(), // day_of_week_sin
          Math.random(), // day_of_week_cos
          Math.random() * 0.5 // is_peak
        ])
      }
      return data
    }
    
    function generateMockPredictionResult(intersectionId, horizon) {
      const details = []
      const flows = []
      const now = new Date()
      
      for (let i = 0; i < horizon; i++) {
        const time = new Date(now.getTime() + (i + 1) * 60000)
        
        // 生成带趋势的流量数据
        const baseFlow = 800 + intersectionId.charCodeAt(13) * 30
        const trend = Math.sin(i * 0.3) * 100
        const random = (Math.random() - 0.5) * 80
        const flow = Math.round(baseFlow + trend + random)
        
        flows.push(flow)
        
        // 确定趋势
        let trendDirection = 'stable'
        if (i > 0) {
          if (flow > details[i - 1].predictedFlow) {
            trendDirection = 'up'
          } else if (flow < details[i - 1].predictedFlow) {
            trendDirection = 'down'
          }
        }
        
        details.push({
          minute: i + 1,
          timestamp: time.toLocaleString('zh-CN'),
          predictedFlow: flow,
          confidence: Math.round(85 + Math.random() * 10),
          trend: trendDirection,
          riskLevel: getRiskLevel(flow)
        })
      }
      
      return {
        intersectionId,
        startTime: details[0].timestamp,
        horizon,
        avgFlow: Math.round(flows.reduce((a, b) => a + b, 0) / flows.length),
        maxFlow: Math.max(...flows),
        minFlow: Math.min(...flows),
        details
      }
    }
    
    function getRiskLevel(flow) {
      if (flow > 1200) return '高风险'
      if (flow > 1000) return '中风险'
      if (flow > 800) return '低风险'
      return '正常'
    }
    
    function getFlowTagType(flow) {
      if (flow > 1200) return 'danger'
      if (flow > 1000) return 'warning'
      if (flow > 800) return ''
      return 'success'
    }
    
    function getConfidenceColor(confidence) {
      if (confidence >= 90) return '#67c23a'
      if (confidence >= 80) return '#409EFF'
      return '#e6a23c'
    }
    
    function getRiskTagType(riskLevel) {
      const typeMap = {
        '高风险': 'danger',
        '中风险': 'warning',
        '低风险': '',
        '正常': 'success'
      }
      return typeMap[riskLevel] || 'info'
    }
    
    function viewBatchDetail(row) {
      if (row.status !== 'success') return
      
      predictionResult.value = {
        startTime: row.details[0]?.timestamp,
        horizon: predictionConfig.value.predictionHorizon,
        avgFlow: row.avgFlow,
        maxFlow: row.maxFlow
      }
      predictionDetailData.value = row.details
      
      nextTick(() => {
        initPredictionChart()
      })
      
      ElMessage.info(`已加载 ${row.intersectionName} 的预测详情`)
    }
    
    function exportPredictionData() {
      if (!predictionDetailData.value.length) {
        ElMessage.warning('没有可导出的数据')
        return
      }
      
      ElMessageBox.confirm('确定要导出预测数据吗？', '导出确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }).then(() => {
        // 模拟导出
        const csvContent = [
          ['时间点', '具体时间', '预测流量(辆/小时)', '置信度', '趋势', '风险等级'].join(','),
          ...predictionDetailData.value.map(row => [
            `第${row.minute}分钟`,
            row.timestamp,
            row.predictedFlow,
            `${row.confidence}%`,
            row.trend,
            row.riskLevel
          ].join(','))
        ].join('\n')
        
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
        const link = document.createElement('a')
        link.href = URL.createObjectURL(blob)
        link.download = `预测数据_${new Date().toLocaleDateString()}.csv`
        link.click()
        
        ElMessage.success('数据导出成功！')
      }).catch(() => {})
    }
    
    function initPredictionChart() {
      if (!predictionChartRef.value || !predictionDetailData.value.length) return
      
      if (predictionChart) {
        predictionChart.dispose()
      }
      
      predictionChart = echarts.init(predictionChartRef.value)
      
      const times = predictionDetailData.value.map(d => `第${d.minute}分钟`)
      const flows = predictionDetailData.value.map(d => d.predictedFlow)
      const confidences = predictionDetailData.value.map(d => d.confidence)
      
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross'
          }
        },
        legend: {
          data: ['预测流量', '置信度'],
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
            name: '置信度 (%)',
            position: 'right',
            min: 0,
            max: 100
          }
        ],
        series: [
          {
            name: '预测流量',
            type: chartType.value === 'area' ? 'line' : 'line',
            smooth: true,
            data: flows,
            areaStyle: chartType.value === 'area' ? {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
                { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
              ])
            } : undefined,
            lineStyle: {
              color: '#409EFF',
              width: 2
            },
            itemStyle: {
              color: '#409EFF'
            }
          },
          {
            name: '置信度',
            type: 'line',
            smooth: true,
            yAxisIndex: 1,
            data: confidences,
            lineStyle: {
              color: '#67c23a',
              width: 2,
              type: 'dashed'
            },
            itemStyle: {
              color: '#67c23a'
            }
          }
        ]
      }
      
      predictionChart.setOption(option)
    }
    
    // 监听图表类型变化
    function watchChartType() {
      if (predictionChart && predictionDetailData.value.length) {
        initPredictionChart()
      }
    }
    
    // 生命周期
    onMounted(() => {
      // 初始化图表（如果有数据）
      if (predictionDetailData.value.length) {
        nextTick(() => {
          initPredictionChart()
        })
      }
    })
    
    onUnmounted(() => {
      if (predictionChart) {
        predictionChart.dispose()
      }
    })
    
    // 监听窗口大小变化
    window.addEventListener('resize', () => {
      predictionChart?.resize()
    })
    
    return {
      loading,
      chartType,
      intersections,
      predictionChartRef,
      predictionConfig,
      predictionResult,
      predictionDetailData,
      batchResults,
      hasPredictionResult,
      runPrediction,
      getFlowTagType,
      getConfidenceColor,
      getRiskTagType,
      viewBatchDetail,
      exportPredictionData,
      watchChartType
    }
  }
}
</script>

<style lang="scss" scoped>
.prediction-page {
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
  margin-bottom: 20px;
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.results-section {
  width: 100%;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  .stat-content {
    text-align: center;
    
    .stat-label {
      font-size: 13px;
      color: #909399;
      margin-bottom: 8px;
    }
    
    .stat-value {
      font-size: 20px;
      font-weight: bold;
      color: #303133;
    }
  }
}

.chart-card {
  margin-bottom: 20px;
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .chart-container {
    width: 100%;
    height: 350px;
  }
}

.detail-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.empty-state {
  padding: 60px 0;
}
</style>
