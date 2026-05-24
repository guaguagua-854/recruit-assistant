<template>
  <div>
    <el-card shadow="never" style="margin-bottom:20px;">
      <template #header>
        <div style="display:flex; align-items:center; justify-content:space-between;">
          <span style="font-size:18px; font-weight:500;">模拟面试题生成</span>
          <el-button type="primary" @click="showCreate = true">
            <el-icon><Plus /></el-icon> 生成面试方案
          </el-button>
        </div>
      </template>

      <el-table :data="plans" v-loading="loading" stripe>
        <el-table-column label="候选人" width="120">
          <template #default="{ row }">{{ row.resume_name || row.resume_title }}</template>
        </el-table-column>
        <el-table-column label="岗位" width="200">
          <template #default="{ row }">{{ row.jd_company }} - {{ row.jd_title }}</template>
        </el-table-column>
        <el-table-column label="题目数" width="90" align="center">
          <template #default="{ row }">{{ row.questions?.length ?? '-' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/interview/${row.id}`)">查看</el-button>
            <el-button size="small" @click="regenerate(row)" :disabled="row.status === 'processing'">重生</el-button>
            <el-popconfirm title="确定删除？" @confirm="deletePlan(row.id)">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 创建对话框 -->
    <el-dialog v-model="showCreate" title="生成面试方案" width="520px">
      <el-form :model="createForm" label-width="100px">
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
        <el-form-item label="公司业务背景">
          <el-input v-model="createForm.company_context" type="textarea" :rows="3"
            placeholder="选填：补充公司的业务方向、技术栈、团队文化等，有助于生成更准确的面试题" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="submitCreate" :loading="creating">开始生成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { interviewApi, resumeApi, jdApi } from '../api'
import { ElMessage } from 'element-plus'

const plans = ref([])
const loading = ref(false)
const showCreate = ref(false)
const creating = ref(false)
const resumeOptions = ref([])
const jdOptions = ref([])
const createForm = ref({ resume: null, jd: null, company_context: '' })

const statusType = (s) => ({ pending: 'info', processing: 'warning', done: 'success', error: 'danger' }[s] || 'info')
const statusLabel = (s) => ({ pending: '待生成', processing: '生成中', done: '已完成', error: '生成失败' }[s] || s)
const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN', { hour12: false }).slice(0, 16) : '-'

async function fetchAll() {
  loading.value = true
  try {
    const [planData, resumeData, jdData] = await Promise.all([
      interviewApi.list(), resumeApi.list(), jdApi.list()
    ])
    plans.value = planData.results || planData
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
    const plan = await interviewApi.create(createForm.value)
    ElMessage.success('已开始生成，稍后刷新查看...')
    showCreate.value = false
    plans.value.unshift(plan)
    startPolling(plan.id)
  } finally {
    creating.value = false
  }
}

function startPolling(id) {
  const timer = setInterval(async () => {
    try {
      const r = await interviewApi.detail(id)
      const idx = plans.value.findIndex(x => x.id === id)
      if (idx >= 0) plans.value[idx] = r
      if (r.status === 'done' || r.status === 'error') clearInterval(timer)
    } catch {
      clearInterval(timer)
    }
  }, 4000)
}

async function regenerate(row) {
  await interviewApi.regenerate(row.id)
  ElMessage.success('已重新触发生成')
  startPolling(row.id)
}

async function deletePlan(id) {
  await interviewApi.delete(id)
  ElMessage.success('已删除')
  plans.value = plans.value.filter(p => p.id !== id)
}

onMounted(fetchAll)
</script>
