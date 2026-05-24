<template>
  <div>
    <el-card shadow="never" style="margin-bottom:20px;">
      <template #header>
        <div style="display:flex; align-items:center; justify-content:space-between;">
          <span style="font-size:18px; font-weight:500;">简历管理</span>
          <el-button type="primary" @click="showUpload = true">
            <el-icon><Upload /></el-icon> 上传简历
          </el-button>
        </div>
      </template>
      <el-table :data="resumes" v-loading="loading" stripe>
        <el-table-column prop="candidate_name" label="候选人" width="130" />
        <el-table-column prop="title" label="简历标题" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="上传时间" width="170">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewResume(row)">查看</el-button>
            <el-button size="small" @click="reparse(row)" :loading="row._loading">重新解析</el-button>
            <el-popconfirm title="确定删除？" @confirm="deleteResume(row.id)">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 上传对话框 -->
    <el-dialog v-model="showUpload" title="上传简历" width="500px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="简历标题" required>
          <el-input v-model="form.title" placeholder="例：张三_产品经理_2024" />
        </el-form-item>
        <el-form-item label="候选人姓名">
          <el-input v-model="form.candidate_name" placeholder="选填" />
        </el-form-item>
        <el-form-item label="简历文件" required>
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            accept=".pdf,.doc,.docx"
            :on-change="handleFileChange"
          >
            <el-button>选择文件（PDF / Word）</el-button>
            <template #tip>
              <div style="color:#999; font-size:12px;">支持 .pdf .doc .docx，大小不超过 10MB</div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUpload = false">取消</el-button>
        <el-button type="primary" @click="submitUpload" :loading="uploading">上传</el-button>
      </template>
    </el-dialog>

    <!-- 查看简历 -->
    <el-dialog v-model="showView" title="简历详情" width="700px">
      <div v-if="current">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="候选人">{{ current.candidate_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="statusType(current.status)" size="small">{{ statusLabel(current.status) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="标题" :span="2">{{ current.title }}</el-descriptions-item>
        </el-descriptions>
        <el-divider>简历原文</el-divider>
        <el-input
          type="textarea"
          :value="current.raw_text || '（暂无解析内容）'"
          :rows="12"
          readonly
          style="font-size:13px;"
        />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { resumeApi } from '../api'
import { ElMessage } from 'element-plus'

const resumes = ref([])
const loading = ref(false)
const showUpload = ref(false)
const showView = ref(false)
const current = ref(null)
const uploading = ref(false)
const form = ref({ title: '', candidate_name: '' })
const selectedFile = ref(null)

const statusType = (s) => ({ pending: 'info', parsed: 'success', error: 'danger' }[s] || 'info')
const statusLabel = (s) => ({ pending: '待解析', parsed: '已解析', error: '解析失败' }[s] || s)
const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN', { hour12: false }).slice(0, 16) : '-'

async function fetchResumes() {
  loading.value = true
  try {
    const data = await resumeApi.list()
    resumes.value = (data.results || data).map(r => ({ ...r, _loading: false }))
  } finally {
    loading.value = false
  }
}

function handleFileChange(file) {
  selectedFile.value = file.raw
}

async function submitUpload() {
  if (!form.value.title) return ElMessage.warning('请填写简历标题')
  if (!selectedFile.value) return ElMessage.warning('请选择文件')
  const fd = new FormData()
  fd.append('title', form.value.title)
  fd.append('candidate_name', form.value.candidate_name)
  fd.append('file', selectedFile.value)
  uploading.value = true
  try {
    await resumeApi.create(fd)
    ElMessage.success('上传成功，正在解析中...')
    showUpload.value = false
    form.value = { title: '', candidate_name: '' }
    selectedFile.value = null
    fetchResumes()
  } finally {
    uploading.value = false
  }
}

function viewResume(row) {
  current.value = row
  showView.value = true
}

async function reparse(row) {
  row._loading = true
  try {
    await resumeApi.reparse(row.id)
    ElMessage.success('已触发重新解析')
    setTimeout(fetchResumes, 2000)
  } finally {
    row._loading = false
  }
}

async function deleteResume(id) {
  await resumeApi.delete(id)
  ElMessage.success('已删除')
  fetchResumes()
}

onMounted(fetchResumes)
</script>
