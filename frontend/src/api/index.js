import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 60000,
})

api.interceptors.response.use(
  res => res.data,
  err => {
    const msg = err.response?.data?.detail || err.response?.data?.message || err.message || '请求失败'
    ElMessage.error(msg)
    return Promise.reject(err)
  }
)

// 简历
export const resumeApi = {
  list: () => api.get('/resumes/'),
  create: (data) => api.post('/resumes/', data, { headers: { 'Content-Type': 'multipart/form-data' } }),
  detail: (id) => api.get(`/resumes/${id}/`),
  delete: (id) => api.delete(`/resumes/${id}/`),
  reparse: (id) => api.post(`/resumes/${id}/reparse/`),
}

// JD
export const jdApi = {
  list: () => api.get('/jds/'),
  create: (data) => api.post('/jds/', data),
  update: (id, data) => api.patch(`/jds/${id}/`, data),
  detail: (id) => api.get(`/jds/${id}/`),
  delete: (id) => api.delete(`/jds/${id}/`),
}

// 人岗匹配
export const matchingApi = {
  list: () => api.get('/matching/'),
  create: (data) => api.post('/matching/', data),
  detail: (id) => api.get(`/matching/${id}/`),
  delete: (id) => api.delete(`/matching/${id}/`),
  rescore: (id) => api.post(`/matching/${id}/rescore/`),
}

// 面试
export const interviewApi = {
  list: () => api.get('/interview/'),
  create: (data) => api.post('/interview/', data),
  detail: (id) => api.get(`/interview/${id}/`),
  questionsByRound: (id) => api.get(`/interview/${id}/questions_by_round/`),
  delete: (id) => api.delete(`/interview/${id}/`),
  regenerate: (id) => api.post(`/interview/${id}/regenerate/`),
}

// LLM 配置
export const llmApi = {
  getConfig: () => api.get('/llm/config/'),
  setConfig: (data) => api.post('/llm/config/', data),
  test: () => api.post('/llm/test/'),
}

export default api
