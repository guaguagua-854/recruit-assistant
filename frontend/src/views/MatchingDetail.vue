<template>
  <div>
    <el-page-header @back="$router.push('/matching')" style="margin-bottom:20px;">
      <template #content>
        <span>匹配详情 - {{ detail?.resume_name }} vs {{ detail?.jd_title }}</span>
      </template>
    </el-page-header>

    <div v-if="!detail" v-loading="true" style="height:300px;" />

    <template v-else>
      <el-row :gutter="20">
        <!-- 左列：总分 + 综合建议 -->
        <el-col :span="8">
          <el-card shadow="never" style="margin-bottom:16px; text-align:center;">
            <div style="font-size:14px; color:#888; margin-bottom:8px;">综合推荐分数</div>
            <div :style="`font-size:64px; font-weight:700; ${scoreColor(detail.total_score)}`">
              {{ detail.total_score ?? '-' }}
            </div>
            <div style="color:#888; font-size:13px; margin-top:4px;">满分 10 分</div>
            <el-tag :type="statusType(detail.status)" style="margin-top:12px;">{{ statusLabel(detail.status) }}</el-tag>
            <div v-if="detail.status === 'error'" style="color:#f56c6c; font-size:12px; margin-top:8px;">
              {{ detail.error_message }}
            </div>
          </el-card>
          <el-card shadow="never" header="综合建议">
            <div style="font-size:14px; line-height:1.8; color:#333; white-space:pre-wrap;">
              {{ detail.overall_suggestion || '（暂无）' }}
            </div>
          </el-card>
        </el-col>

        <!-- 右列：雷达图 + 维度详情 -->
        <el-col :span="16">
          <el-card shadow="never" style="margin-bottom:16px;">
            <div ref="radarEl" style="height:360px;" />
          </el-card>

          <el-card shadow="never" header="各维度评分详情">
            <el-collapse>
              <el-collapse-item
                v-for="d in detail.dimensions"
                :key="d.id"
                :name="d.id"
              >
                <template #title>
                  <div style="display:flex; align-items:center; gap:12px; width:100%;">
                    <span style="font-weight:500; min-width:90px;">{{ d.dimension_label }}</span>
                    <el-progress
                      :percentage="d.score * 10"
                      :color="progressColor(d.score)"
                      :stroke-width="10"
                      style="flex:1;"
                    />
                    <span :style="`color:${scoreColorRaw(d.score)}; font-weight:600; min-width:36px; text-align:right;`">
                      {{ d.score }}
                    </span>
                  </div>
                </template>
                <div style="padding:8px 0;">
                  <p style="margin:0 0 8px;"><strong>评分原因：</strong>{{ d.reason || '-' }}</p>
                  <p style="margin:0;" v-if="d.suggestion"><strong>优化建议：</strong>{{ d.suggestion }}</p>
                </div>
              </el-collapse-item>
            </el-collapse>
          </el-card>
        </el-col>
      </el-row>

      <div style="margin-top:16px;">
        <el-button @click="rescore" :loading="rescoring">重新评分</el-button>
        <el-button @click="$router.push('/matching')">返回列表</el-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { matchingApi } from '../api'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const route = useRoute()
const detail = ref(null)
const radarEl = ref(null)
const rescoring = ref(false)
let chart = null

const statusType = (s) => ({ pending: 'info', processing: 'warning', done: 'success', error: 'danger' }[s] || 'info')
const statusLabel = (s) => ({ pending: '待评分', processing: '评分中', done: '已完成', error: '评分失败' }[s] || s)
const scoreColor = (s) => {
  if (s === null || s === undefined) return 'color:#888'
  if (s >= 8) return 'color:#67c23a'
  if (s >= 6) return 'color:#e6a23c'
  return 'color:#f56c6c'
}
const scoreColorRaw = (s) => {
  if (s >= 8) return '#67c23a'
  if (s >= 6) return '#e6a23c'
  return '#f56c6c'
}
const progressColor = (s) => {
  if (s >= 8) return '#67c23a'
  if (s >= 6) return '#e6a23c'
  return '#f56c6c'
}

function renderRadar() {
  if (!radarEl.value || !detail.value?.dimensions?.length) return
  nextTick(() => {
    if (!chart) chart = echarts.init(radarEl.value)
    const dims = detail.value.dimensions
    chart.setOption({
      title: { text: '各维度评分雷达图', left: 'center', textStyle: { fontSize: 14 } },
      radar: {
        indicator: dims.map(d => ({ name: d.dimension_label, max: 10 })),
        radius: '65%',
      },
      series: [{
        type: 'radar',
        data: [{
          value: dims.map(d => d.score),
          name: '评分',
          areaStyle: { opacity: 0.2 },
          lineStyle: { color: '#409eff' },
          itemStyle: { color: '#409eff' },
        }],
      }],
    })
  })
}

async function fetchDetail() {
  const data = await matchingApi.detail(route.params.id)
  detail.value = data
  if (data.status === 'done') renderRadar()
  if (data.status === 'processing' || data.status === 'pending') {
    setTimeout(fetchDetail, 3000)
  }
}

async function rescore() {
  rescoring.value = true
  try {
    await matchingApi.rescore(route.params.id)
    ElMessage.success('已重新触发评分')
    detail.value.status = 'processing'
    setTimeout(fetchDetail, 3000)
  } finally {
    rescoring.value = false
  }
}

onMounted(fetchDetail)
</script>
