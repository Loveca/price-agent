<script setup>
import { ref, onMounted } from 'vue'
import { fetchNews } from '../api'

const news = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(20)
const loading = ref(false)
const dialog = ref(false)
const detail = ref(null)

const load = async () => {
  loading.value = true
  try {
    const { data } = await fetchNews({ page: page.value, size: size.value })
    news.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

const showDetail = (item) => {
  detail.value = item
  dialog.value = true
}

const onPageChange = (p) => {
  page.value = p
  load()
}

onMounted(load)
</script>

<template>
  <section class="page-panel">
    <div class="panel-title">
      <h2>涨价新闻列表</h2>
      <span>{{ total }} 条记录</span>
    </div>

    <el-table :data="news" v-loading="loading" stripe @row-click="showDetail" class="news-table">
      <el-table-column prop="title" label="标题" min-width="320" show-overflow-tooltip />
      <el-table-column prop="commodity" label="商品" width="120" />
      <el-table-column prop="price_change" label="涨幅" width="150" show-overflow-tooltip />
      <el-table-column prop="source" label="来源" width="110" />
      <el-table-column prop="publish_time" label="发布时间" width="180" />
    </el-table>

    <el-pagination
      class="pagination"
      background
      layout="prev,pager,next"
      :total="total"
      :page-size="size"
      :current-page="page"
      @current-change="onPageChange"
    />

    <el-dialog v-model="dialog" :title="detail?.title" width="760px" top="5vh">
      <div v-if="detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="商品">{{ detail.commodity || '-' }}</el-descriptions-item>
          <el-descriptions-item label="涨幅">{{ detail.price_change || '-' }}</el-descriptions-item>
          <el-descriptions-item label="涨价原因">{{ detail.reason || '-' }}</el-descriptions-item>
          <el-descriptions-item label="影响行业">{{ detail.affected_industry || '-' }}</el-descriptions-item>
          <el-descriptions-item label="来源">{{ detail.source }}</el-descriptions-item>
          <el-descriptions-item label="发布时间">{{ detail.publish_time }}</el-descriptions-item>
        </el-descriptions>

        <div v-if="detail.content" class="news-content">{{ detail.content }}</div>

        <h3 v-if="detail.related_stocks?.length" class="section-title">相关标的</h3>
        <el-table v-if="detail.related_stocks?.length" :data="detail.related_stocks" size="small">
          <el-table-column prop="code" label="代码" width="100" />
          <el-table-column prop="name" label="名称" width="140" />
          <el-table-column prop="relevance" label="关联度" width="110">
            <template #default="{ row }">
              <el-tag :type="row.relevance === 'high' ? 'danger' : row.relevance === 'medium' ? 'warning' : 'info'" size="small">
                {{ row.relevance }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="reason" label="关联原因" min-width="220" />
        </el-table>

        <div v-if="detail.url" class="source-link">
          <el-link :href="detail.url" target="_blank" type="primary">查看原文</el-link>
        </div>
      </div>
    </el-dialog>
  </section>
</template>
