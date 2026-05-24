<template>
  <div>
    <el-page-header @back="$router.push('/interview')" style="margin-bottom:20px;">
      <template #content>
        <span>面试方案 - {{ plan?.resume_name }} × {{ plan?.jd_company }} {{ plan?.jd_title }}</span>
      </template>
    </el-page-header>

    <div v-if="!plan" v-loading="true" style="height:200px;" />

    <template v-else>
      <el-row :gutter="20" style="margin-bottom:20px;">
        <el-col :span="24">
          <el-card shadow="never">
            <div style="display:flex; align-items:center; gap:16px;">
              <el-tag :type="statusType(plan.status)" size="large">{{ statusLabel(plan.status) }}</el-tag>
              <span style="color:#888; font-size:13px;">共 {{ allQuestions.length }} 道题</span>
              <span style="color:#888; font-size:13px;">{{ plan.jd_company }} · {{ plan.jd_title }}</span>
              <el-button size="small" @click="regenerate" :loading="regenerating" style="margin-left:auto;">重新生成</el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 面试流程时间线 -->
      <el-card shadow="never" header="面试流程" style="margin-bottom:20px;" v-if="plan.interview_flow?.length">
        <el-steps :active="99" direction="horizontal" finish-status="success">
          <el-step
            v-for="f in plan.interview_flow"
            :key="f.round"
            :title="f.name"
            :description="f.duration"
          />
        </el-steps>
      </el-card>

      <!-- 按轮次展示题目 -->
      <div v-if="roundedQuestions.length">
        <div v-for="round in roundedQuestions" :key="round.round_name" style="margin-bottom:20px;">
          <el-card shadow="never">
            <template #header>
              <div style="display:flex; align-items:center; gap:12px;">
                <el-tag type="primary">第 {{ round.round_order }} 轮</el-tag>
                <span style="font-weight:500; font-size:16px;">{{ round.round_name }}</span>
                <span style="color:#888; font-size:13px;">共 {{ round.questions.length }} 题</span>
              </div>
            </template>

            <el-collapse>
              <el-collapse-item
                v-for="(q, idx) in round.questions"
                :key="q.id"
                :name="q.id"
              >
                <template #title>
                  <div style="display:flex; align-items:center; gap:10px; width:100%;">
                    <el-tag :type="categoryType(q.category)" size="small">{{ q.category_display }}</el-tag>
                    <span style="flex:1; font-size:14px;">{{ idx + 1 }}. {{ q.question }}</span>
                    <el-rate :model-value="q.difficulty" disabled size="small" style="margin-right:8px;" />
                  </div>
                </template>
                <div style="padding:12px 0; line-height:1.8;">
                  <div v-if="q.key_points" style="margin-bottom:12px; padding:10px; background:#f8f9fa; border-radius:6px;">
                    <strong style="color:#409eff;">考察要点：</strong>{{ q.key_points }}
                  </div>
                  <div v-if="q.reference_answer">
                    <strong style="color:#67c23a;">参考答案：</strong>
                    <div style="white-space:pre-wrap; margin-top:6px; color:#444;">{{ q.reference_answer }}</div>
                  </div>
                  <div style="margin-top:8px; color:#999; font-size:12px;">
                    来源：{{ q.source_display }}
                  </div>
                </div>
              </el-collapse-item>
            </el-collapse>
          </el-card>
        </div>
      </div>

      <el-empty v-else-if="plan.status === 'done'" description="暂无题目" />
      <div v-else-if="plan.status === 'processing'" style="text-align:center; padding:40px; color:#888;">
        <el-icon class="is-loading" style="font-size:32px;"><Loading /></el-icon>
        <div style="margin-top:12px;">正在生成面试题，请稍候...</div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { interviewApi } from '../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const plan = ref(null)
const roundedQuestions = ref([])
const regenerating = ref(false)

const allQuestions = computed(() => plan.value?.questions || [])

const statusType = (s) => ({ pending: 'info', processing: 'warning', done: 'success', error: 'danger' }[s] || 'info')
const statusLabel = (s) => ({ pending: '待生成', processing: '生成中', done: '已完成', error: '生成失败' }[s] || s)
const categoryType = (c) => ({ technical: 'primary', project: 'success', behavioral: 'warning', hr: 'info', comprehensive: '' }[c] || '')

async function fetchDetail() {
  const data = await interviewApi.detail(route.params.id)
  plan.value = data
  if (data.status === 'done') {
    const rounds = await interviewApi.questionsByRound(route.params.id)
    roundedQuestions.value = rounds
  } else if (data.status === 'processing' || data.status === 'pending') {
    setTimeout(fetchDetail, 4000)
  }
}

async function regenerate() {
  regenerating.value = true
  try {
    await interviewApi.regenerate(route.params.id)
    ElMessage.success('已重新触发生成')
    plan.value.status = 'processing'
    roundedQuestions.value = []
    setTimeout(fetchDetail, 4000)
  } finally {
    regenerating.value = false
  }
}

onMounted(fetchDetail)
</script>
