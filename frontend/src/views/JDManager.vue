<template>
  <div>
    <el-card shadow="never" style="margin-bottom:20px;">
      <template #header>
        <div style="display:flex; align-items:center; justify-content:space-between;">
          <span style="font-size:18px; font-weight:500;">岗位 JD 管理</span>
          <el-button type="primary" @click="openCreate">
            <el-icon><Plus /></el-icon> 新增JD
          </el-button>
        </div>
      </template>
      <el-table :data="jds" v-loading="loading" stripe>
        <el-table-column prop="title" label="岗位名称" width="180" />
        <el-table-column prop="company" label="公司" width="160" />
        <el-table-column prop="department" label="部门" width="120" />
        <el-table-column prop="location" label="地点" width="100" />
        <el-table-column prop="salary_range" label="薪资" width="120" />
        <el-table-column label="时间" width="170">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-popconfirm title="确定删除？" @confirm="deleteJD(row.id)">
              <template #reference>
                <el-button size="small" type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showForm" :title="editId ? '编辑JD' : '新增JD'" width="700px">
      <el-form :model="form" label-width="90px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="岗位名称" required>
              <el-input v-model="form.title" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="公司名称">
              <el-input v-model="form.company" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="部门">
              <el-input v-model="form.department" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="工作地点">
              <el-input v-model="form.location" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="薪资范围">
              <el-input v-model="form.salary_range" placeholder="例：15-25K" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="JD原文" required>
          <el-input v-model="form.raw_text" type="textarea" :rows="12"
            placeholder="粘贴完整的岗位描述..." />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForm = false">取消</el-button>
        <el-button type="primary" @click="submitForm" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { jdApi } from '../api'
import { ElMessage } from 'element-plus'

const jds = ref([])
const loading = ref(false)
const showForm = ref(false)
const saving = ref(false)
const editId = ref(null)
const form = ref({ title: '', company: '', department: '', location: '', salary_range: '', raw_text: '', notes: '' })
const formatDate = (d) => d ? new Date(d).toLocaleString('zh-CN', { hour12: false }).slice(0, 16) : '-'

async function fetchJDs() {
  loading.value = true
  try {
    const data = await jdApi.list()
    jds.value = data.results || data
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editId.value = null
  form.value = { title: '', company: '', department: '', location: '', salary_range: '', raw_text: '', notes: '' }
  showForm.value = true
}

function openEdit(row) {
  editId.value = row.id
  form.value = { ...row }
  showForm.value = true
}

async function submitForm() {
  if (!form.value.title) return ElMessage.warning('请填写岗位名称')
  if (!form.value.raw_text) return ElMessage.warning('请填写JD原文')
  saving.value = true
  try {
    if (editId.value) {
      await jdApi.update(editId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await jdApi.create(form.value)
      ElMessage.success('创建成功')
    }
    showForm.value = false
    fetchJDs()
  } finally {
    saving.value = false
  }
}

async function deleteJD(id) {
  await jdApi.delete(id)
  ElMessage.success('已删除')
  fetchJDs()
}

onMounted(fetchJDs)
</script>
