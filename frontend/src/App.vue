<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getStats, triggerAgent } from './api'
import { useRouter } from 'vue-router'

const router = useRouter()
const stats = ref({ total_news: 0, price_increase_news: 0 })
const triggering = ref(false)

const loadStats = async () => {
  const { data } = await getStats()
  stats.value = data
}

const onTrigger = async () => {
  triggering.value = true
  try {
    const { data } = await triggerAgent()
    await loadStats()
    ElMessage.success(data.message || '执行完成')
    router.push('/')
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '执行失败')
  } finally {
    triggering.value = false
  }
}

onMounted(loadStats)
</script>

<template>
  <el-container class="app-shell">
    <el-header class="app-header">
      <span class="brand" @click="router.push('/')">商品涨价新闻 Agent</span>
      <div class="header-actions">
        <el-tag type="success">今日新闻 {{ stats.total_news }}</el-tag>
        <el-tag type="danger">涨价新闻 {{ stats.price_increase_news }}</el-tag>
        <el-button type="primary" :loading="triggering" @click="onTrigger" size="small">手动触发</el-button>
        <el-button text class="header-link" @click="router.push('/schedule')">调度设置</el-button>
      </div>
    </el-header>
    <el-main>
      <router-view @refresh="loadStats" />
    </el-main>
  </el-container>
</template>
