<template>
  <div id="app">
    <el-container class="main-container">
      <!-- 侧边栏 -->
      <el-aside width="220px" class="sidebar">
        <div class="logo">
          <el-icon :size="32"><TrafficCone /></el-icon>
          <span class="logo-text">交通优化系统</span>
        </div>
        
        <el-menu
          :default-active="activeMenu"
          class="sidebar-menu"
          background-color="#304156"
          text-color="#bfcbd9"
          active-text-color="#409EFF"
          router
        >
          <el-menu-item index="/">
            <el-icon><DataAnalysis /></el-icon>
            <span>仪表盘</span>
          </el-menu-item>
          
          <el-menu-item index="/prediction">
            <el-icon><TrendCharts /></el-icon>
            <span>流量预测</span>
          </el-menu-item>
          
          <el-menu-item index="/optimization">
            <el-icon><SetUp /></el-icon>
            <span>配时优化</span>
          </el-menu-item>
          
          <el-menu-item index="/simulation">
            <el-icon><VideoPlay /></el-icon>
            <span>模拟仿真</span>
          </el-menu-item>
          
          <el-menu-item index="/data">
            <el-icon><FolderOpened /></el-icon>
            <span>数据管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      
      <!-- 主内容区 -->
      <el-container>
        <!-- 顶部导航栏 -->
        <el-header class="header">
          <div class="header-left">
            <el-breadcrumb separator="/">
              <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
              <el-breadcrumb-item v-if="currentRouteName">{{ currentRouteName }}</el-breadcrumb-item>
            </el-breadcrumb>
          </div>
          
          <div class="header-right">
            <div class="time-display">
              <el-icon><Clock /></el-icon>
              <span>{{ currentTime }}</span>
            </div>
            
            <el-dropdown>
              <span class="user-info">
                <el-avatar :size="32" icon="User" />
                <span class="username">管理员</span>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item>个人设置</el-dropdown-item>
                  <el-dropdown-item divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </el-header>
        
        <!-- 主要内容 -->
        <el-main class="main-content">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'

export default {
  name: 'App',
  setup() {
    const route = useRoute()
    const currentTime = ref('')
    let timeInterval = null
    
    const activeMenu = computed(() => {
      return route.path
    })
    
    const currentRouteName = computed(() => {
      const nameMap = {
        '/': '',
        '/prediction': '流量预测',
        '/optimization': '配时优化',
        '/simulation': '模拟仿真',
        '/data': '数据管理'
      }
      return nameMap[route.path] || ''
    })
    
    const updateTime = () => {
      const now = new Date()
      currentTime.value = now.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
      })
    }
    
    onMounted(() => {
      updateTime()
      timeInterval = setInterval(updateTime, 1000)
    })
    
    onUnmounted(() => {
      if (timeInterval) {
        clearInterval(timeInterval)
      }
    })
    
    return {
      activeMenu,
      currentRouteName,
      currentTime
    }
  }
}
</script>

<style lang="scss">
#app {
  width: 100%;
  height: 100%;
}

.main-container {
  height: 100vh;
}

.sidebar {
  background-color: #304156;
  
  .logo {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: #263445;
    color: #fff;
    font-size: 18px;
    font-weight: bold;
    
    .logo-text {
      margin-left: 10px;
    }
  }
  
  .sidebar-menu {
    border-right: none;
  }
}

.header {
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  
  .header-left {
    display: flex;
    align-items: center;
  }
  
  .header-right {
    display: flex;
    align-items: center;
    gap: 20px;
    
    .time-display {
      display: flex;
      align-items: center;
      color: #606266;
      font-size: 14px;
      
      .el-icon {
        margin-right: 5px;
      }
    }
    
    .user-info {
      display: flex;
      align-items: center;
      cursor: pointer;
      
      .username {
        margin-left: 8px;
        font-size: 14px;
        color: #606266;
      }
    }
  }
}

.main-content {
  background-color: #f0f2f5;
  padding: 20px;
  overflow-y: auto;
}
</style>
