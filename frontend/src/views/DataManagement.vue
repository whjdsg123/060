<template>
  <div class="data-management-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>数据管理</h2>
      <p>管理交通流量数据，生成合成数据，加载和预处理数据</p>
    </div>
    
    <!-- 操作按钮区域 -->
    <el-card class="action-card">
      <template #header>
        <span>数据操作</span>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="6">
          <el-button
            type="primary"
            size="large"
            :loading="generating"
            icon="DocumentAdd"
            style="width: 100%"
            @click="openGenerateDialog"
          >
            生成合成数据
          </el-button>
        </el-col>
        
        <el-col :span="6">
          <el-upload
            :auto-upload="false"
            :on-change="handleFileChange"
            :limit="1"
            accept=".csv,.json,.xlsx"
            style="width: 100%"
          >
            <el-button
              type="success"
              size="large"
              icon="Upload"
              style="width: 100%"
            >
              上传数据文件
            </el-button>
          </el-upload>
        </el-col>
        
        <el-col :span="6">
          <el-button
            type="warning"
            size="large"
            :loading="processing"
            icon="SetUp"
            style="width: 100%"
            @click="preprocessData"
          >
            预处理数据
          </el-button>
        </el-col>
        
        <el-col :span="6">
          <el-button
            type="danger"
            size="large"
            icon="Delete"
            style="width: 100%"
            @click="clearData"
          >
            清除数据
          </el-button>
        </el-col>
      </el-row>
    </el-card>
    
    <!-- 数据统计卡片 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon data-icon">
            <el-icon :size="24"><FolderOpened /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">数据集数量</div>
            <div class="stat-value">{{ dataStats.datasetCount }}</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon record-icon">
            <el-icon :size="24"><Document /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">总记录数</div>
            <div class="stat-value">{{ dataStats.totalRecords.toLocaleString() }}</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon time-icon">
            <el-icon :size="24"><Timer /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">数据时间跨度</div>
            <div class="stat-value">{{ dataStats.timeSpan }}</div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon update-icon">
            <el-icon :size="24"><Refresh /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">最后更新</div>
            <div class="stat-value">{{ dataStats.lastUpdate }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 数据列表 -->
    <el-card class="list-card" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>数据集列表</span>
          <el-input
            v-model="searchKeyword"
            placeholder="搜索数据集"
            style="width: 200px;"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>
      </template>
      
      <el-table
        :data="filteredDatasets"
        style="width: 100%"
        v-loading="loading"
        stripe
      >
        <el-table-column prop="name" label="数据集名称" min-width="200" />
        
        <el-table-column prop="type" label="数据类型" width="120" align="center">
          <template #default="scope">
            <el-tag :type="getTypeTagType(scope.row.type)">
              {{ scope.row.type }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="records" label="记录数" width="120" align="center">
          <template #default="scope">
            {{ scope.row.records.toLocaleString() }}
          </template>
        </el-table-column>
        
        <el-table-column prop="size" label="文件大小" width="100" align="center">
          <template #default="scope">
            {{ formatFileSize(scope.row.size) }}
          </template>
        </el-table-column>
        
        <el-table-column prop="createTime" label="创建时间" width="180" align="center">
          <template #default="scope">
            {{ formatDateTime(scope.row.createTime) }}
          </template>
        </el-table-column>
        
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getStatusTagType(scope.row.status)" effect="dark">
              {{ scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="200" align="center" fixed="right">
          <template #default="scope">
            <el-button-group>
              <el-button
                type="primary"
                size="small"
                :icon="View"
                @click="viewDataset(scope.row)"
              >
                预览
              </el-button>
              <el-button
                type="success"
                size="small"
                :icon="Download"
                @click="downloadDataset(scope.row)"
              >
                下载
              </el-button>
              <el-button
                type="danger"
                size="small"
                :icon="Delete"
                @click="deleteDataset(scope.row)"
              >
                删除
              </el-button>
            </el-button-group>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="datasets.length"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 生成数据对话框 -->
    <el-dialog
      v-model="generateDialogVisible"
      title="生成合成数据"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="generateConfig" label-width="150px">
        <el-form-item label="数据集名称">
          <el-input
            v-model="generateConfig.name"
            placeholder="请输入数据集名称"
          />
        </el-form-item>
        
        <el-form-item label="路口数量">
          <el-input-number
            v-model="generateConfig.intersections"
            :min="1"
            :max="50"
            :step="1"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="数据天数">
          <el-input-number
            v-model="generateConfig.days"
            :min="1"
            :max="365"
            :step="1"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="时间间隔">
          <el-select
            v-model="generateConfig.interval"
            placeholder="请选择时间间隔"
            style="width: 100%"
          >
            <el-option label="1分钟" :value="1" />
            <el-option label="5分钟" :value="5" />
            <el-option label="10分钟" :value="10" />
            <el-option label="15分钟" :value="15" />
            <el-option label="30分钟" :value="30" />
            <el-option label="1小时" :value="60" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="开始日期">
          <el-date-picker
            v-model="generateConfig.startDate"
            type="date"
            placeholder="选择开始日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="流量模式">
          <el-radio-group v-model="generateConfig.flowPattern">
            <el-radio label="normal">正常模式</el-radio>
            <el-radio label="peak">高峰模式</el-radio>
            <el-radio label="random">随机模式</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="generateDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="generating" @click="generateData">
          生成数据
        </el-button>
      </template>
    </el-dialog>
    
    <!-- 数据预览对话框 -->
    <el-dialog
      v-model="previewDialogVisible"
      :title="'数据预览: ' + currentPreviewDataset?.name"
      width="80%"
      top="5vh"
    >
      <div v-if="currentPreviewDataset">
        <el-descriptions :column="3" border style="margin-bottom: 20px;">
          <el-descriptions-item label="数据集名称">
            {{ currentPreviewDataset.name }}
          </el-descriptions-item>
          <el-descriptions-item label="数据类型">
            <el-tag :type="getTypeTagType(currentPreviewDataset.type)">
              {{ currentPreviewDataset.type }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="记录数">
            {{ currentPreviewDataset.records.toLocaleString() }}
          </el-descriptions-item>
          <el-descriptions-item label="文件大小">
            {{ formatFileSize(currentPreviewDataset.size) }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDateTime(currentPreviewDataset.createTime) }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(currentPreviewDataset.status)" effect="dark">
              {{ currentPreviewDataset.status }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
        
        <el-table
          :data="previewData"
          style="width: 100%"
          border
          max-height="400"
        >
          <el-table-column
            v-for="column in previewColumns"
            :key="column.prop"
            :prop="column.prop"
            :label="column.label"
            :width="column.width"
            align="center"
          />
        </el-table>
        
        <div style="margin-top: 15px; text-align: center; color: #909399; font-size: 13px;">
          仅显示前 100 条记录，共 {{ currentPreviewDataset.records.toLocaleString() }} 条记录
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { dataApi } from '@/utils/api'

export default {
  name: 'DataManagement',
  setup() {
    // 状态
    const loading = ref(false)
    const generating = ref(false)
    const processing = ref(false)
    
    // 搜索
    const searchKeyword = ref('')
    
    // 分页
    const currentPage = ref(1)
    const pageSize = ref(10)
    
    // 对话框
    const generateDialogVisible = ref(false)
    const previewDialogVisible = ref(false)
    
    // 当前预览的数据集
    const currentPreviewDataset = ref(null)
    const previewData = ref([])
    const previewColumns = ref([
      { prop: 'timestamp', label: '时间戳', width: 180 },
      { prop: 'intersection_id', label: '路口ID', width: 120 },
      { prop: 'flow', label: '流量', width: 100 },
      { prop: 'queue_length', label: '排队长度', width: 100 },
      { prop: 'hour', label: '小时', width: 80 },
      { prop: 'day_of_week', label: '星期', width: 80 }
    ])
    
    // 生成配置
    const generateConfig = ref({
      name: '',
      intersections: 5,
      days: 30,
      interval: 5,
      startDate: new Date().toISOString().split('T')[0],
      flowPattern: 'normal'
    })
    
    // 数据集列表
    const datasets = ref([
      {
        id: 1,
        name: 'synthetic_traffic_2024_01.csv',
        type: '合成数据',
        records: 43200,
        size: 5242880,
        createTime: new Date(),
        status: '已处理',
        description: '2024年1月合成交通流量数据'
      },
      {
        id: 2,
        name: 'real_traffic_2023_12.csv',
        type: '真实数据',
        records: 86400,
        size: 10485760,
        createTime: new Date(Date.now() - 86400000),
        status: '原始数据',
        description: '2023年12月真实交通流量数据'
      },
      {
        id: 3,
        name: 'peak_hour_data.csv',
        type: '高峰数据',
        records: 7200,
        size: 1048576,
        createTime: new Date(Date.now() - 172800000),
        status: '已处理',
        description: '早晚高峰时段数据'
      },
      {
        id: 4,
        name: 'weekend_traffic.csv',
        type: '周末数据',
        records: 17280,
        size: 2097152,
        createTime: new Date(Date.now() - 259200000),
        status: '原始数据',
        description: '周末交通流量数据'
      }
    ])
    
    // 数据统计
    const dataStats = ref({
      datasetCount: 4,
      totalRecords: 154080,
      timeSpan: '30天',
      lastUpdate: '今天 10:30'
    })
    
    // 计算属性
    const filteredDatasets = computed(() => {
      if (!searchKeyword.value) {
        return datasets.value
      }
      
      const keyword = searchKeyword.value.toLowerCase()
      return datasets.value.filter(dataset => 
        dataset.name.toLowerCase().includes(keyword) ||
        dataset.type.toLowerCase().includes(keyword) ||
        dataset.description?.toLowerCase().includes(keyword)
      )
    })
    
    // 方法
    function openGenerateDialog() {
      // 生成默认名称
      const now = new Date()
      const dateStr = now.toISOString().split('T')[0].replace(/-/g, '_')
      generateConfig.value.name = `synthetic_traffic_${dateStr}.csv`
      
      generateDialogVisible.value = true
    }
    
    async function generateData() {
      if (!generateConfig.value.name) {
        ElMessage.warning('请输入数据集名称')
        return
      }
      
      generating.value = true
      
      try {
        // 调用API生成数据
        // const result = await dataApi.generateData({
        //   num_intersections: generateConfig.value.intersections,
        //   num_days: generateConfig.value.days,
        //   time_interval: generateConfig.value.interval,
        //   start_date: generateConfig.value.startDate
        // })
        
        // 模拟API调用
        await new Promise(resolve => setTimeout(resolve, 2000))
        
        // 计算记录数
        const recordsPerDay = (24 * 60) / generateConfig.value.interval
        const totalRecords = recordsPerDay * generateConfig.value.days * generateConfig.value.intersections
        
        // 添加新数据集
        const newDataset = {
          id: datasets.value.length + 1,
          name: generateConfig.value.name,
          type: '合成数据',
          records: totalRecords,
          size: totalRecords * 100, // 估算大小
          createTime: new Date(),
          status: '原始数据',
          description: `合成数据 - ${generateConfig.value.intersections}个路口, ${generateConfig.value.days}天`
        }
        
        datasets.value.unshift(newDataset)
        
        // 更新统计
        dataStats.value.datasetCount++
        dataStats.value.totalRecords += totalRecords
        dataStats.value.lastUpdate = '刚刚'
        
        generateDialogVisible.value = false
        ElMessage.success('数据生成成功！')
      } catch (error) {
        console.error('生成数据失败:', error)
        ElMessage.error('数据生成失败，请稍后重试')
      } finally {
        generating.value = false
      }
    }
    
    function handleFileChange(file) {
      ElMessage.info(`已选择文件: ${file.name}`)
      // 这里可以添加文件上传逻辑
    }
    
    async function preprocessData() {
      if (datasets.value.length === 0) {
        ElMessage.warning('没有可处理的数据集')
        return
      }
      
      processing.value = true
      
      try {
        // 模拟预处理
        await new Promise(resolve => setTimeout(resolve, 1500))
        
        // 更新状态
        datasets.value.forEach(dataset => {
          if (dataset.status === '原始数据') {
            dataset.status = '已处理'
          }
        })
        
        ElMessage.success('数据预处理完成！')
      } catch (error) {
        console.error('预处理失败:', error)
        ElMessage.error('数据预处理失败，请稍后重试')
      } finally {
        processing.value = false
      }
    }
    
    function clearData() {
      ElMessageBox.confirm(
        '确定要清除所有数据吗？此操作不可恢复。',
        '确认清除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        datasets.value = []
        dataStats.value.datasetCount = 0
        dataStats.value.totalRecords = 0
        ElMessage.success('数据已清除')
      }).catch(() => {})
    }
    
    function viewDataset(dataset) {
      currentPreviewDataset.value = dataset
      
      // 生成模拟预览数据
      previewData.value = []
      for (let i = 0; i < 100; i++) {
        const date = new Date()
        date.setMinutes(date.getMinutes() + i * 5)
        
        previewData.value.push({
          timestamp: date.toISOString(),
          intersection_id: `intersection_${(i % 5) + 1}`,
          flow: Math.floor(600 + Math.random() * 800),
          queue_length: Math.floor(5 + Math.random() * 20),
          hour: date.getHours(),
          day_of_week: date.getDay()
        })
      }
      
      previewDialogVisible.value = true
    }
    
    function downloadDataset(dataset) {
      ElMessage.info(`正在下载: ${dataset.name}`)
      // 这里可以添加下载逻辑
    }
    
    function deleteDataset(dataset) {
      ElMessageBox.confirm(
        `确定要删除数据集 "${dataset.name}" 吗？`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        const index = datasets.value.findIndex(d => d.id === dataset.id)
        if (index !== -1) {
          dataStats.value.totalRecords -= datasets.value[index].records
          datasets.value.splice(index, 1)
          dataStats.value.datasetCount--
          ElMessage.success('数据集已删除')
        }
      }).catch(() => {})
    }
    
    function getTypeTagType(type) {
      const typeMap = {
        '合成数据': 'primary',
        '真实数据': 'success',
        '高峰数据': 'warning',
        '周末数据': 'info'
      }
      return typeMap[type] || 'info'
    }
    
    function getStatusTagType(status) {
      const statusMap = {
        '已处理': 'success',
        '原始数据': 'info',
        '处理中': 'warning'
      }
      return statusMap[status] || 'info'
    }
    
    function formatFileSize(bytes) {
      if (bytes === 0) return '0 B'
      
      const k = 1024
      const sizes = ['B', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }
    
    function formatDateTime(date) {
      if (!(date instanceof Date)) {
        date = new Date(date)
      }
      
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
    function handleSizeChange(val) {
      pageSize.value = val
    }
    
    function handleCurrentChange(val) {
      currentPage.value = val
    }
    
    // 生命周期
    onMounted(() => {
      // 初始化
    })
    
    return {
      loading,
      generating,
      processing,
      searchKeyword,
      currentPage,
      pageSize,
      generateDialogVisible,
      previewDialogVisible,
      currentPreviewDataset,
      previewData,
      previewColumns,
      generateConfig,
      datasets,
      dataStats,
      filteredDatasets,
      openGenerateDialog,
      generateData,
      handleFileChange,
      preprocessData,
      clearData,
      viewDataset,
      downloadDataset,
      deleteDataset,
      getTypeTagType,
      getStatusTagType,
      formatFileSize,
      formatDateTime,
      handleSizeChange,
      handleCurrentChange
    }
  }
}
</script>

<style lang="scss" scoped>
.data-management-page {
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

.action-card {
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

  &.data-icon {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }

  &.record-icon {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  }

  &.time-icon {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  }

  &.update-icon {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  }
}

.stat-content {
  .stat-label {
    font-size: 13px;
    color: #909399;
    margin-bottom: 4px;
  }

  .stat-value {
    font-size: 20px;
    font-weight: bold;
    color: #303133;
  }
}

.list-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
