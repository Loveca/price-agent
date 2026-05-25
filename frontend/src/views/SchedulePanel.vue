<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSchedule, updateSchedule } from '../api'

const form = ref({
  mode: 'interval',
  interval_minutes: 60,
  fixed_times: ['09:30', '12:00', '15:00'],
  enabled: true,
})

const loading = ref(false)

const load = async () => {
  const { data } = await getSchedule()
  form.value = { ...form.value, ...data }
}

const save = async () => {
  loading.value = true
  try {
    await updateSchedule(form.value)
    ElMessage.success('调度设置已更新')
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    loading.value = false
  }
}

const addTime = () => {
  form.value.fixed_times.push('')
}

const removeTime = (i) => {
  form.value.fixed_times.splice(i, 1)
}

onMounted(load)
</script>

<template>
  <section class="settings-panel">
    <div class="panel-title">
      <h2>调度设置</h2>
      <span>控制自动抓取任务</span>
    </div>

    <el-form :model="form" label-width="120px">
      <el-form-item label="启用调度">
        <el-switch v-model="form.enabled" />
      </el-form-item>

      <el-form-item label="触发模式">
        <el-radio-group v-model="form.mode">
          <el-radio-button value="interval">固定间隔</el-radio-button>
          <el-radio-button value="fixed_times">固定时间</el-radio-button>
        </el-radio-group>
      </el-form-item>

      <el-form-item v-if="form.mode === 'interval'" label="间隔(分钟)">
        <el-input-number v-model="form.interval_minutes" :min="5" :max="1440" />
      </el-form-item>

      <template v-if="form.mode === 'fixed_times'">
        <el-form-item v-for="(_, i) in form.fixed_times" :key="i" :label="`时间 ${i + 1}`">
          <div class="time-row">
            <el-input v-model="form.fixed_times[i]" placeholder="HH:MM" />
            <el-button @click="removeTime(i)" type="danger" plain size="small">删除</el-button>
          </div>
        </el-form-item>
        <el-form-item>
          <el-button @click="addTime" size="small">添加时间</el-button>
        </el-form-item>
      </template>

      <el-form-item>
        <el-button type="primary" :loading="loading" @click="save">保存配置</el-button>
      </el-form-item>
    </el-form>
  </section>
</template>
