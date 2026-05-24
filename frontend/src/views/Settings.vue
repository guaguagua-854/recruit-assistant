<template>
  <div>
    <el-card shadow="never" style="margin-bottom:20px;">
      <template #header>
        <span style="font-size:18px; font-weight:500;">系统设置 - LLM 大模型配置</span>
      </template>

      <el-form :model="form" label-width="130px" style="max-width:580px;">
        <el-form-item label="模型服务商">
          <el-select v-model="form.provider" @change="onProviderChange" style="width:100%;">
            <el-option label="DeepSeek" value="deepseek" />
            <el-option label="OpenAI" value="openai" />
            <el-option label="通义千问 (Qianwen)" value="qianwen" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        <el-form-item label="Base URL">
          <el-input v-model="form.base_url" placeholder="API 基础地址" />
        </el-form-item>
        <el-form-item label="模型名称">
          <el-input v-model="form.model" placeholder="例：deepseek-chat, gpt-4o" />
        </el-form-item>
        <el-form-item label="API Key">
          <el-input v-model="form.api_key" type="password" show-password placeholder="填写后将立即生效" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="saveConfig" :loading="saving">保存配置</el-button>
          <el-button @click="testConnection" :loading="testing">测试连接</el-button>
        </el-form-item>
      </el-form>

      <el-alert v-if="testResult" :title="testResult.success ? '连接成功' : '连接失败'"
        :type="testResult.success ? 'success' : 'error'"
        :description="testResult.success ? testResult.response : testResult.error"
        show-icon style="margin-top:16px; max-width:580px;" />
    </el-card>

    <!-- 快速预设 -->
    <el-card shadow="never">
      <template #header>常用配置预设</template>
      <el-row :gutter="12">
        <el-col :span="8" v-for="preset in presets" :key="preset.provider">
          <el-card shadow="hover" style="cursor:pointer; text-align:center; padding:8px;" @click="applyPreset(preset)">
            <div style="font-weight:500; font-size:15px; margin-bottom:4px;">{{ preset.name }}</div>
            <div style="color:#888; font-size:12px;">{{ preset.model }}</div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { llmApi } from '../api'
import { ElMessage } from 'element-plus'

const form = ref({ provider: 'deepseek', base_url: '', model: '', api_key: '' })
const saving = ref(false)
const testing = ref(false)
const testResult = ref(null)

const presets = [
  { name: 'DeepSeek', provider: 'deepseek', model: 'deepseek-chat', base_url: 'https://api.deepseek.com' },
  { name: 'OpenAI GPT-4o', provider: 'openai', model: 'gpt-4o', base_url: 'https://api.openai.com/v1' },
  { name: '通义千问', provider: 'qianwen', model: 'qwen-plus', base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1' },
]

const providerDefaults = {
  deepseek: { model: 'deepseek-chat', base_url: 'https://api.deepseek.com' },
  openai: { model: 'gpt-4o', base_url: 'https://api.openai.com/v1' },
  qianwen: { model: 'qwen-plus', base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1' },
}

function onProviderChange(val) {
  if (providerDefaults[val]) {
    form.value.model = providerDefaults[val].model
    form.value.base_url = providerDefaults[val].base_url
  }
}

function applyPreset(preset) {
  form.value.provider = preset.provider
  form.value.model = preset.model
  form.value.base_url = preset.base_url
}

async function saveConfig() {
  saving.value = true
  try {
    await llmApi.setConfig(form.value)
    ElMessage.success('配置已保存')
  } finally {
    saving.value = false
  }
}

async function testConnection() {
  testing.value = true
  testResult.value = null
  try {
    const res = await llmApi.test()
    testResult.value = res
  } catch (e) {
    testResult.value = { success: false, error: e.message }
  } finally {
    testing.value = false
  }
}

onMounted(async () => {
  try {
    const cfg = await llmApi.getConfig()
    form.value = { ...form.value, ...cfg, api_key: '' }
  } catch {}
})
</script>
