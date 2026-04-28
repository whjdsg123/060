<template>
  <div class="optimization-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>信号灯配时优化</h2>
      <p>基于遗传算法，结合预测流量与排队长度，动态计算最优红绿灯时长方案</p>
    </div>
    
    <!-- 参数配置区域 -->
    <el-card class="config-card">
      <template #header>
        <div class="card-header">
          <span>优化参数配置</span>
          <el-button type="primary" :loading="loading" @click="runOptimization">
            开始优化
          </el-button>
        </div>
      </template>
      
      <el-form :model="optimizationConfig" label-width="140px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="选择路口">
              <el-select v-model="optimizationConfig.intersectionId" placeholder="请选择路口" style="width: 100%">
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
            <el-form-item label="优化模式">
              <el-radio-group v-model="optimizationConfig.mode">
                <el-radio label="single">单路口优化</el-radio>
                <el-radio label="batch">批量优化</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          
          <el-col :span="8">
            <el-form-item label="优化目标">
              <el-select v-model="optimizationConfig.objective" placeholder="请选择优化目标" style="width: 100%">
                <el-option label="最小化排队长度" :value="queue" />
                <el-option label="最大化通行效率" :value="efficiency" />
                <el-option label="均衡各方向流量" :value="balance" />
                <el-option label="综合优化" :value="comprehensive" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="预测流量输入">
              <el-select v-model="optimizationConfig.flowSource" placeholder="请选择流量来源" style="width: 100%">
                <el-option label="使用预测结果" :value="prediction" />
                <el-option label="手动输入" :value="manual" />
                <el-option label="使用历史数据" :value="history" />
              </el-select>
            </el-form-item>
          </el-col>
          
          <el-col :span="8">
            <el-form-item label="最小绿灯时间">
              <el-input-number
                v-model="optimizationConfig.minGreenTime"
                :min="5"
                :max="60"
                :step="5"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          
          <el-col :span="8">
            <el-form-item label="最大绿灯时间">
              <el-input-number
                v-model="optimizationConfig.maxGreenTime"
                :min="30"
                :max="180"
                :step="10"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <!-- 手动输入流量和排队长度 -->
        <el-collapse v-model="activeCollapse">
          <el-collapse-item title="手动配置流量和排队长度" name="manual">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="各方向预测流量">
                  <el-row :gutter="10">
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.northFlow"
                        placeholder="北方向"
                        type="number"
                      >
                        <template #prepend>北</template>
                      </el-input>
                    </el-col>
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.southFlow"
                        placeholder="南方向"
                        type="number"
                      >
                        <template #prepend>南</template>
                      </el-input>
                    </el-col>
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.eastFlow"
                        placeholder="东方向"
                        type="number"
                      >
                        <template #prepend>东</template>
                      </el-input>
                    </el-col>
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.westFlow"
                        placeholder="西方向"
                        type="number"
                      >
                        <template #prepend>西</template>
                      </el-input>
                    </el-col>
                  </el-row>
                </el-form-item>
              </el-col>
              
              <el-col :span="12">
                <el-form-item label="各方向排队长度">
                  <el-row :gutter="10">
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.northQueue"
                        placeholder="北方向"
                        type="number"
                      >
                        <template #prepend>北</template>
                      </el-input>
                    </el-col>
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.southQueue"
                        placeholder="南方向"
                        type="number"
                      >
                        <template #prepend>南</template>
                      </el-input>
                    </el-col>
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.eastQueue"
                        placeholder="东方向"
                        type="number"
                      >
                        <template #prepend>东</template>
                      </el-input>
                    </el-col>
                    <el-col :span="6">
                      <el-input
                        v-model="manualConfig.westQueue"
                        placeholder="西方向"
                        type="number"
                      >
                        <template #prepend>西</template>
                      </el-input>
                    </el-col>
                  </el-row>
                </el-form-item>
              </el-col>
            </el-row>
          </el-collapse-item>
          
          <el-collapse-item title="遗传算法高级参数" name="advanced">
            <el-row :gutter="20">
              <el-col :span="6">
                <el-form-item label="种群大小">
                  <el-input-number
                    v-model="gaConfig.populationSize"
                    :min="10"
                    :max="200"
                    :step="10"
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
              
              <el-col :span="6">
                <el-form-item label="迭代代数">
                  <el-input-number
                    v-model="gaConfig.generations"
                    :min="10"
                    :max="500"
                    :step="10"
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
              
              <el-col :span="6">
                <el-form-item label="交叉率">
                  <el-slider
                    v-model="gaConfig.crossoverRate"
                    :min="0"
                    :max="1"
                    :step="0.05"
                    show-input
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
              
              <el-col :span="6">
                <el-form-item label="变异率">
                  <el-slider
                    v-model="gaConfig.mutationRate"
                    :min="0"
                    :max="0.5"
                    :step="0.01"
                    show-input
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
            </el-row>
          </el-collapse-item>
        </el-collapse>
      </el-form>
    </el-card>
    
    <!-- 优化结果区域 -->
    <div v-if="hasOptimizationResult" class="results-section">
      <!-- 优化结果统计卡片 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon success-icon">
              <el-icon :size="24"><Check /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-label">优化状态</div>
              <div class="stat-value success-text">完成</div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon info-icon">
              <el-icon :size="24"><Timer /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-label">总周期时长</div>
              <div class="stat-value">{{ optimizationResult?.optimizedTiming?.totalCycle }} 秒</div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon warning-icon">
              <el-icon :size="24"><TrendCharts /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-label">适应度值</div>
              <div class="stat-value">{{ (optimizationResult?.bestFitness * 100).toFixed(2) }}%</div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-icon primary-icon">
              <el-icon :size="24"><DataLine /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-label">迭代次数</div>
              <div class="stat-value">{{ optimizationResult?.fitnessHistory?.length || 0 }} 代</div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- 配时方案对比 -->
      <el-row :gutter="20">
        <!-- 优化前配时方案 -->
        <el-col :span="12">
          <el-card class="timing-card">
            <template #header>
              <div class="card-header">
                <span>优化前配时方案</span>
                <el-tag type="info">当前方案</el-tag>
              </div>
            </template>
            
            <div class="timing-display">
              <div class="timing-row">
                <div class="direction-label">南北方向</div>
                <div class="timing-bars">
                  <div
                    class="timing-bar green-bar" :style="{ width: '60%' }">
                    <span>绿灯 30秒</span>
                  </div>
                  <div
                    class="timing-bar yellow-bar" :style="{ width: '10%' }"
                  >
                    <span>黄灯 3秒</span>
                  </div>
                  <div
                    class="timing-bar red-bar" :style="{ width: '30%' }"
                  >
                    <span>红灯 33秒</span>
                  </div>
                </div>
              </div>
              
              <div class="timing-row">
                <div class="direction-label">东西方向</div>
                <div class="timing-bars">
                  <div
                    class="timing-bar green-bar" :style="{ width: '30%' }"
                  >
                    <span>绿灯 30秒</span>
                  </div>
                  <div
                    class="timing-bar yellow-bar" :style="{ width: '5%' }"
                  >
                    <span>黄灯 3秒</span>
                  </div>
                  <div
                    class="timing-bar red-bar" :style="{ width: '65%' }"
                  >
                    <span>红灯 33秒</span>
                  </div>
                </div>
              </div>
              
              <div class="cycle-info">
                <el-tag>总周期: 66秒</el-tag>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <!-- 优化后配时方案 -->
        <el-col :span="12">
          <el-card class="timing-card optimized">
            <template #header>
              <div class="card-header">
                <span>优化后配时方案</span>
                <el-tag type="success">推荐方案</el-tag>
              </div>
            </template>
            
            <div class="timing-display">
              <div class="timing-row" v-if="optimizationResult?.optimizedTiming">
                <div class="direction-label">南北方向</div>
                <div class="timing-bars">
                  <div
                    class="timing-bar green-bar"
                    :style="{ width: getGreenWidth('ns') + '%' }"
                  >
                    <span>绿灯 {{ optimizationResult.optimizedTiming.northSouthGreen }}秒</span>
                  </div>
                  <div
                    class="timing-bar yellow-bar"
                    :style="{ width: getYellowWidth() + '%' }"
                  >
                    <span>黄灯 {{ optimizationResult.optimizedTiming.yellowTime }}秒</span>
                  </div>
                  <div
                    class="timing-bar red-bar"
                    :style="{ width: getRedWidth('ns') + '%' }"
                  >
                    <span>红灯 {{ getRedTime('ns') }}秒</span>
                  </div>
                </div>
              </div>
              
              <div class="timing-row" v-if="optimizationResult?.optimizedTiming">
                <div class="direction-label">东西方向</div>
                <div class="timing-bars">
                  <div
                    class="timing-bar green-bar"
                    :style="{ width: getGreenWidth('ew') + '%' }"
                  >
                    <span>绿灯 {{ optimizationResult.optimizedTiming.eastWestGreen }}秒</span>
                  </div>
                  <div
                    class="timing-bar yellow-bar"
                    :style="{ width: getYellowWidth() + '%' }"
                  >
                    <span>黄灯 {{ optimizationResult.optimizedTiming.yellowTime }}秒</span>
                  </div>
                  <div
                    class="timing-bar red-bar"
                    :style="{ width: getRedWidth('ew') + '%' }"
                  >
                    <span>红灯 {{ getRedTime('ew') }}秒</span>
                  </div>
                </div>
              </div>
              
              <div class="cycle-info">
                <el-tag type="success">总周期: {{ optimizationResult?.optimizedTiming?.totalCycle }}秒</el-tag>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- 优化过程图表 -->
      <el-card class="chart-card" style="margin-top: 20px;">
        <template #header>
          <div class="card-header">
            <span>遗传算法优化过程</span>
            <el-button type="primary" size="small" @click="applyOptimization">
              应用优化方案
            </el-button>
          </div>
        </template>
        <div ref="optimizationChartRef" class="chart-container"></div>
      </el-card>
      
      <!-- 优化详细参数对比 -->
      <el-card class="comparison-card" style="margin-top: 20px;">
        <template #header>
          <span>优化前后参数对比</span>
        </template>
        
        <el-table :data="comparisonData" style="width: 100%" border>
          <el-table-column prop="parameter" label="参数" width="200" />
          
          <el-table-column prop="before" label="优化前" width="200" align="center">
            <template #default="scope">
              <span :class="scope.row.improved ? 'text-muted' : ''">
                {{ scope.row.before }}
              </span>
            </template>
          </el-table-column>
          
          <el-table-column prop="after" label="优化后" width="200" align="center">
            <template #default="scope">
              <span :class="scope.row.improved ? 'text-improved' : ''">
                {{ scope.row.after }}
              </span>
            </template>
          </el-table-column>
          
          <el-table-column prop="change" label="变化" align="center">
            <template #default="scope">
              <el-tag
                v-if="scope.row.improved"
                type="success"
                effect="dark"
              >
                {{ scope.row.change }}
              </el-tag>
              <el-tag v-else type="info">
                {{ scope.row.change }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
      
      <!-- 批量优化结果 -->
      <el-card
        v-if="optimizationConfig.mode === 'batch' && batchResults.length > 0"
        class="batch-results-card"
        style="margin-top: 20px;"
      >
        <template #header>
          <span>批量优化结果</span>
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
          
          <el-table-column prop="northSouthGreen" label="南北绿灯" width="120" align="center">
            <template #default="scope">
              {{ scope.row.optimizedTiming?.northSouthGreen || '-' }}秒
            </template>
          </el-table-column>
          
          <el-table-column prop="eastWestGreen" label="东西绿灯" width="120" align="center">
            <template #default="scope">
              {{ scope.row.optimizedTiming?.eastWestGreen || '-' }}秒
            </template>
          </el-table-column>
          
          <el-table-column prop="totalCycle" label="总周期" width="120" align="center">
            <template #default="scope">
              {{ scope.row.optimizedTiming?.totalCycle || '-' }}秒
            </template>
          </el-table-column>
          
          <el-table-column prop="bestFitness" label="适应度" width="150" align="center">
            <template #default="scope">
              {{ scope.row.bestFitness ? (scope.row.bestFitness * 100).toFixed(2) + '%' : '-' }}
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
    <el-empty
      v-else
      description="请配置优化参数并点击开始优化"
      class="empty-state"
    >
      <template #image>
        <el-icon :size="80" style="color: #c0c4cc;"><SetUp /></el-icon>
      </template>
    </el-empty>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useStore } from 'vuex'
import * as echarts from 'echarts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { optimizationApi } from '@/utils/api'

export default {
  name: 'Optimization',
  setup() {
    const store = useStore()
    
    // 数据
    const loading = ref(false)
    const intersections = ref(store.state.intersections)
    const activeCollapse = ref(['manual', 'advanced'])
    
    // 图表引用
    const optimizationChartRef = ref(null)
    let optimizationChart = null
    
    // 优化配置
    const optimizationConfig = ref({
      intersectionId: 'intersection_1',
      mode: 'single',
      objective: 'comprehensive',
      flowSource: 'prediction',
      minGreenTime: 10,
      maxGreenTime: 120
    })
    
    // 手动配置
    const manualConfig = ref({
      northFlow: 1200,
      southFlow: 1000,
      eastFlow: 800,
      westFlow: 900,
      northQueue: 15,
      southQueue: 12,
      eastQueue: 8,
      westQueue: 10
    })
    
    // 遗传算法配置
    const gaConfig = ref({
      populationSize: 50,
      generations: 100,
      crossoverRate: 0.7,
      mutationRate: 0.1
    })
    
    // 优化结果
    const optimizationResult = ref(null)
    const batchResults = ref([])
    const comparisonData = ref([])
    
    // 计算属性
    const hasOptimizationResult = computed(() => {
      return optimizationResult.value !== null
    })
    
    // 方法
    async function runOptimization() {
      if (optimizationConfig.value.mode === 'single') {
        await runSingleOptimization()
      } else {
        await runBatchOptimization()
      }
    }
    
    async function runSingleOptimization() {
      loading.value = true
      
      try {
        // 获取流量和排队长度数据
        let predictedFlows, queueLengths
        
        if (optimizationConfig.value.flowSource === 'manual') {
          predictedFlows = [
            manualConfig.value.northFlow,
            manualConfig.value.southFlow,
            manualConfig.value.eastFlow,
            manualConfig.value.westFlow
          ]
          queueLengths = [
            manualConfig.value.northQueue,
            manualConfig.value.southQueue,
            manualConfig.value.eastQueue,
            manualConfig.value.westQueue
          ]
        } else {
          // 使用模拟数据
          predictedFlows = [1200, 1000, 800, 900]
          queueLengths = [15, 12, 8, 10]
        }
        
        // 调用API进行优化
        // const result = await optimizationApi.optimize(
        //   optimizationConfig.value.intersectionId,
        //   predictedFlows,
        //   queueLengths,
        //   new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
        // )
        
        // 模拟优化过程
        await new Promise(resolve => setTimeout(resolve, 2000))
        
        // 生成模拟优化结果
        const mockResult = generateMockOptimizationResult(
          optimizationConfig.value.intersectionId,
          predictedFlows,
          queueLengths
        )
        
        optimizationResult.value = mockResult
        
        // 生成对比数据
        generateComparisonData(mockResult)
        
        // 初始化图表
        nextTick(() => {
          initOptimizationChart()
        })
        
        ElMessage.success('优化完成！')
      } catch (error) {
        console.error('优化失败:', error)
        ElMessage.error('优化失败，请稍后重试')
      } finally {
        loading.value = false
      }
    }
    
    async function runBatchOptimization() {
      // 批量优化功能（简化实现）
      ElMessage.info('批量优化功能开发中...')
    }
    
    function generateMockOptimizationResult(intersectionId, predictedFlows, queueLengths) {
      // 生成适应度历史
      const fitnessHistory = []
      let currentFitness = 0.5
      
      for (let i = 0; i < gaConfig.value.generations; i++) {
        // 模拟适应度提升（逐渐收敛）
        const improvement = (1 - currentFitness) * 0.1 * Math.random()
        currentFitness = Math.min(0.98, currentFitness + improvement)
        fitnessHistory.push(currentFitness)
      }
      
      // 生成优化后的配时方案
      const totalFlow = predictedFlows.reduce((a, b) => a + b, 0)
      const nsFlow = predictedFlows[0] + predictedFlows[1]
      const ewFlow = predictedFlows[2] + predictedFlows[3]
      
      // 根据流量比例分配绿灯时间
      const nsRatio = nsFlow / totalFlow
      const ewRatio = ewFlow / totalFlow
      
      const totalGreenTotal = 90 // 总绿灯时间（不包括黄灯）
      const nsGreen = Math.round(nsRatio * totalGreenTotal)
      const ewGreen = Math.round(ewRatio * totalGreenTotal)
      
      // 确保在合理范围内
      const minGreen = optimizationConfig.value.minGreenTime
      const maxGreen = optimizationConfig.value.maxGreenTime
      
      const finalNsGreen = Math.max(minGreen, Math.min(maxGreen, nsGreen))
      const finalEwGreen = Math.max(minGreen, Math.min(maxGreen, ewGreen))
      
      const yellowTime = 3
      const totalCycle = finalNsGreen + finalEwGreen + 2 * yellowTime
      
      return {
        intersectionId,
        currentTime: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
        optimizedTiming: {
          northSouthGreen: finalNsGreen,
          eastWestGreen: finalEwGreen,
          yellowTime: yellowTime,
          totalCycle: totalCycle
        },
        predictedFlows,
        queueLengths,
        bestFitness: fitnessHistory[fitnessHistory.length - 1],
        fitnessHistory: fitnessHistory,
        objectives: {
          avgQueueLength: queueLengths.reduce((a, b) => a + b, 0) / queueLengths.length * 0.8, // 模拟优化后排队减少
          totalCapacity: 1800 * 4 * (finalNsGreen + finalEwGreen) / totalCycle,
          balanceCv: 0.15,
          cycleDeviation: Math.abs(totalCycle - 120)
        }
      }
    }
    
    function generateComparisonData(result) {
      if (!result || !result.optimizedTiming) return
      
      const timing = result.optimizedTiming
      
      comparisonData.value = [
        {
          parameter: '南北方向绿灯时间',
          before: '30秒',
          after: `${timing.northSouthGreen}秒`,
          change: timing.northSouthGreen > 30 ? `+${timing.northSouthGreen - 30}秒` : `${timing.northSouthGreen - 30}秒`,
          improved: true
        },
        {
          parameter: '东西方向绿灯时间',
          before: '30秒',
          after: `${timing.eastWestGreen}秒`,
          change: timing.eastWestGreen > 30 ? `+${timing.eastWestGreen - 30}秒` : `${timing.eastWestGreen - 30}秒`,
          improved: true
        },
        {
          parameter: '总周期时长',
          before: '66秒',
          after: `${timing.totalCycle}秒`,
          change: `${Math.abs(timing.totalCycle - 66)}秒`,
          improved: true
        },
        {
          parameter: '平均排队长度',
          before: '11.25辆',
          after: '9辆',
          change: '-20%',
          improved: true
        },
        {
          parameter: '通行效率',
          before: '75%',
          after: `${(result.bestFitness * 100).toFixed(1)}%`,
          change: `+${((result.bestFitness - 0.75) * 100).toFixed(1)}%`,
          improved: true
        }
      ]
    }
    
    function getGreenWidth(direction) {
      if (!optimizationResult.value?.optimizedTiming) return 0
      
      const timing = optimizationResult.value.optimizedTiming
      const totalCycle = timing.totalCycle
      
      if (direction === 'ns') {
        return (timing.northSouthGreen / totalCycle) * 100
      } else {
        return (timing.eastWestGreen / totalCycle) * 100
      }
    }
    
    function getYellowWidth() {
      if (!optimizationResult.value?.optimizedTiming) return 0
      const timing = optimizationResult.value.optimizedTiming
      return (timing.yellowTime / timing.totalCycle) * 100
    }
    
    function getRedWidth(direction) {
      if (!optimizationResult.value?.optimizedTiming) return 0
      
      const timing = optimizationResult.value.optimizedTiming
      const totalCycle = timing.totalCycle
      
      // 红灯时间 = 总周期 - 绿灯时间 - 黄灯时间
      if (direction === 'ns') {
        return ((totalCycle - timing.northSouthGreen - timing.yellowTime) / totalCycle) * 100
      } else {
        return ((totalCycle - timing.eastWestGreen - timing.yellowTime) / totalCycle) * 100
      }
    }
    
    function getRedTime(direction) {
      if (!optimizationResult.value?.optimizedTiming) return 0
      
      const timing = optimizationResult.value.optimizedTiming
      const totalCycle = timing.totalCycle
      
      if (direction === 'ns') {
        return totalCycle - timing.northSouthGreen - timing.yellowTime
      } else {
        return totalCycle - timing.eastWestGreen - timing.yellowTime
      }
    }
    
    function viewBatchDetail(row) {
      if (row.status !== 'success') return
      
      optimizationResult.value = row
      generateComparisonData(row)
      
      nextTick(() => {
        initOptimizationChart()
      })
      
      ElMessage.info(`已加载 ${row.intersectionName} 的优化详情`)
    }
    
    function applyOptimization() {
      ElMessageBox.confirm(
        '确定要应用此优化方案吗？这将更新信号灯配置。',
        '应用确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        ElMessage.success('优化方案已应用！')
      }).catch(() => {})
    }
    
    function initOptimizationChart() {
      if (!optimizationChartRef.value || !optimizationResult.value?.fitnessHistory) return
      
      if (optimizationChart) {
        optimizationChart.dispose()
      }
      
      optimizationChart = echarts.init(optimizationChartRef.value)
      
      const fitnessHistory = optimizationResult.value.fitnessHistory
      const generations = fitnessHistory.map((_, i) => i + 1)
      
      const option = {
        tooltip: {
          trigger: 'axis',
          formatter: function(params) {
            const data = params[0]
            return `第 ${data.name} 代<br/>适应度: ${(data.value * 100).toFixed(2)}%`
          }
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
          data: generations,
          name: '迭代代数'
        },
        yAxis: {
          type: 'value',
          name: '适应度',
          min: 0,
          max: 1,
          axisLabel: {
            formatter: '{value}'
          }
        },
        series: [
          {
            name: '适应度',
            type: 'line',
            smooth: true,
            data: fitnessHistory,
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(82, 196, 26, 0.3)' },
                { offset: 1, color: 'rgba(82, 196, 26, 0.05)' }
              ])
            },
            lineStyle: {
              color: '#52c41a',
              width: 2
            },
            itemStyle: {
              color: '#52c41a'
            },
            markPoint: {
              data: [
                { type: 'max', name: '最大值' }
              ]
            }
          }
        ]
      }
      
      optimizationChart.setOption(option)
    }
    
    // 生命周期
    onMounted(() => {
      if (optimizationResult.value?.fitnessHistory) {
        nextTick(() => {
          initOptimizationChart()
        })
      }
    })
    
    onUnmounted(() => {
      if (optimizationChart) {
        optimizationChart.dispose()
      }
    })
    
    // 监听窗口大小变化
    window.addEventListener('resize', () => {
      optimizationChart?.resize()
    })
    
    return {
      loading,
      intersections,
      activeCollapse,
      optimizationChartRef,
      optimizationConfig,
      manualConfig,
      gaConfig,
      optimizationResult,
      batchResults,
      comparisonData,
      hasOptimizationResult,
      runOptimization,
      getGreenWidth,
      getYellowWidth,
      getRedWidth,
      getRedTime,
      viewBatchDetail,
      applyOptimization
    }
  }
}
</script>

<style lang="scss" scoped>
.optimization-page {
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
  .el-card__body {
    display: flex;
    align-items: center;
    padding: 16px;
  }
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  color: #fff;

  &.success-icon {
    background: linear-gradient(135deg, #52c41a 0%, #73d13d 100%);
  }

  &.info-icon {
    background: linear-gradient(135deg, #409EFF 0%, #66b1ff 100%);
  }

  &.warning-icon {
    background: linear-gradient(135deg, #e6a23c 0%, #ebb563 100%);
  }

  &.primary-icon {
    background: linear-gradient(135deg, #722ed1 0%, #9254de 100%);
  }
}

.stat-content {
  .stat-label {
    font-size: 13px;
    color: #909399;
    margin-bottom: 4px;
  }

  .stat-value {
    font-size: 18px;
    font-weight: bold;
    color: #303133;

    &.success-text {
      color: #52c41a;
    }
  }
}

.timing-card {
  &.optimized {
    border: 1px solid #52c41a;
    box-shadow: 0 2px 12px rgba(82, 196, 26, 0.1);
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.timing-display {
  .timing-row {
    display: flex;
    align-items: center;
    margin-bottom: 20px;

    &:last-child {
      margin-bottom: 0;
    }

    .direction-label {
      width: 80px;
      font-weight: bold;
      color: #606266;
      flex-shrink: 0;
    }

    .timing-bars {
      flex: 1;
      display: flex;
      height: 40px;
      border-radius: 4px;
      overflow: hidden;

      .timing-bar {
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-size: 12px;
        font-weight: bold;
        transition: all 0.3s;

        &:hover {
          opacity: 0.9;
        }

        &.green-bar {
          background: linear-gradient(90deg, #52c41a 0%, #73d13d 100%);
        }

        &.yellow-bar {
          background: linear-gradient(90deg, #faad14 0%, #ffc53d 100%);
        }

        &.red-bar {
          background: linear-gradient(90deg, #ff4d4f 0%, #ff7875 100%);
        }
      }
    }
  }

  .cycle-info {
    margin-top: 16px;
    text-align: center;
  }
}

.chart-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .chart-container {
    width: 100%;
    height: 300px;
  }
}

.comparison-card {
  .text-muted {
    color: #909399;
    text-decoration: line-through;
  }

  .text-improved {
    color: #52c41a;
    font-weight: bold;
  }
}

.empty-state {
  padding: 60px 0;
}
</style>
