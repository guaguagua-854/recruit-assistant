<template>
  <div>
    <el-card shadow="never" style="margin-bottom:20px;">
      <template #header>
        <div style="display:flex; align-items:center; justify-content:space-between;">
          <span style="font-size:18px; font-weight:500;">人岗匹配评价</span>
          <el-button type="primary" @click="showCreate = true">
            <el-icon><Plus /></el-icon> 发起评分
          </el-button>
        </div>
      </template>

      <el-table :data="results" v-loading="loading" stripe>
        <el-table-column label="候选人" width="120">
          <template #default="{ row }">{{ row.resume_name || row.resume_title }}</template>
        </el-table-column>
        <el-table-column label="岗位" width="160">
          <template #default="{ row }">{{ row.jd_company }} - {{ row.jd_title }}</template>
        </el-table-column>
        <el-table-column label="总分" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.total_score !== null" :style="scoreColor(row.total_score)" style="font-size:20px; font-weight:600;">
              {{ row.total_score }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="使用模型" width="160">
          <template #default="{ row }">{{ row.llm_provider || '-' }}</template>
        </el-table-column>
        <el-table-column label="时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/matching/${row.id}`)">详情</el-button>
            <el-button size="small" @click="rescore(row)" :disabled="row.status === 'processing'">重评</el-button>
            <el-popconfirm title="确定删除？" @confirm="deleteResult(row.id)">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 发起评分对话框 -->
    <el-dialog v-model="showCreate" title="发起人岗匹配评分" width="480px">
      <el-form :model="createForm" label-width="90px">
        <el-form-item label="选择简历" required>
          <el-select v-model="createForm.resume" placeholder="请选择" style="width:100%;" filterable>
            <el-option v-for="r in resumeOptions" :key="r.id" :label="`${r.candidate_name} - ${r.title}`" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="选择JD" required>
          <el-select v-model="createForm.jd" placeholder="请选择" style="width:100%;" filterable>
            <el-option v-for="j in jdOptions" :key="j.id" :label="`${j.company} - ${j.title}`" :value="j.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="submitCreate" :loading="creating">开始评分</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { matchingApi, resumeApi, jdApi } from '../api'
import { ElMessage } from 'element-plus'

const results = ref([])
const loading = ref(false)
const showCreate = ref(false)
const creating = ref(false)
const resumeOptions = ref([])
const jdOptions = ref([])
const createForm = ref({ resume: null, jd: null })

const statusType = (s) => ({ pending: 'info', processing: 'warning', done: 'success', error: 'danger' }[s] || 'info')
const statusLabel = (s) => ({ pending: '待评分', processing: '评分中', done: '已完成', error: '评分失败' }[s] || s)
const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN', { hour12: false }).slice(0, 16) : '-'
const scoreColor = (s) => {
  if (s >= 8) return 'color:#67c23a'
  if (s >= 6) return 'color:#e6a23c'
  return 'color:#f56c6c'
}

async function fetchAll() {
  loading.value = true
  try {
    const [matchData, resumeData, jdData] = await Promise.all([
      matchingApi.list(), resumeApi.list(), jdApi.list()
    ])
    results.value = matchData.results || matchData
    resumeOptions.value = resumeData.results || resumeData
    jdOptions.value = jdData.results || jdData
  } finally {
    loading.value = false
  }
}

async function submitCreate() {
  if (!createForm.value.resume || !createForm.value.jd) return ElMessage.warning('请选择简历和JD')
  creating.value = true
  try {
    const r = await matchingApi.create(createForm.value)
    ElMessage.success('评分已触发，正在评分中...')
    showCreate.value = false
    results.value.unshift(r)
    // 轮询刷新状态
    startPolling(r.id)
  } finally {
    creating.value = false
  }
}

function startPolling(id) {
  const timer = setInterval(async () => {
    try {
      const r = await matchingApi.detail(id)
      const idx = results.value.findIndex(x => x.id === id)
      if (idx >= 0) results.value[idx] = r
      if (r.status === 'done' || r.status === 'error') clearInterval(timer)
    } catch {
      clearInterval(timer)
    }
  }, 3000)
}

async function rescore(row) {
  await matchingApi.rescore(row.id)
  ElMessage.success('已重新触发评分')
  startPolling(row.id)
}

async function deleteResult(id) {
  await matchingApi.delete(id)
  ElMessage.success('已删除')
  results.value = results.value.filter(r => r.id !== id)
}

onMounted(fetchAll)
</script>
